package com.bledinkstudios.bellmourn

import android.content.Context
import android.net.nsd.NsdManager
import android.net.nsd.NsdServiceInfo
import android.net.wifi.WifiManager
import android.os.Build
import android.os.Handler
import android.os.Looper
import org.json.JSONObject
import java.io.BufferedReader
import java.io.BufferedWriter
import java.io.InputStreamReader
import java.io.OutputStreamWriter
import java.net.Inet4Address
import java.net.InetSocketAddress
import java.net.NetworkInterface
import java.net.ServerSocket
import java.net.Socket
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.Executors

/**
 * Co-op over the local network, with no server and no internet: the host opens a TCP server and announces it with
 * Network Service Discovery (mDNS, "_bellmourn._tcp"); a guest on the same Wi-Fi (or on the host's mobile hotspot)
 * discovers it, picks it from the list and connects straight to it. Messages are JSON lines.
 * The game (js/net/transport.js NativeLan) sends with BMNative.netSend(peer, text) and receives through
 * window.__bmNet(peer, text); connection events arrive as bridge events "net" (peer, closed, found, error).
 */
class NetManager(private val ctx: Context, private val bridge: NativeBridge, private val toJs: (String) -> Unit) {
    private val main = Handler(Looper.getMainLooper())
    private val nsd = ctx.getSystemService(Context.NSD_SERVICE) as NsdManager
    private val io = Executors.newCachedThreadPool()
    private val conns = ConcurrentHashMap<String, Conn>()
    private var server: ServerSocket? = null
    private var reg: NsdManager.RegistrationListener? = null
    private var disc: NsdManager.DiscoveryListener? = null
    private var lock: WifiManager.MulticastLock? = null
    private var nextPeer = 1

    private inner class Conn(val id: String, val sock: Socket) {
        val out = BufferedWriter(OutputStreamWriter(sock.getOutputStream(), Charsets.UTF_8))
        val writer = Executors.newSingleThreadExecutor()
        fun send(text: String) { writer.execute { try { out.write(text); out.write("\n"); out.flush() } catch (e: Exception) { drop("write failed") } } }
        fun read() {
            io.execute {
                try {
                    val r = BufferedReader(InputStreamReader(sock.getInputStream(), Charsets.UTF_8))
                    while (true) { val line = r.readLine() ?: break; deliver(id, line) }
                } catch (e: Exception) { /* closed */ }
                drop("closed")
            }
        }
        fun drop(why: String) { if (conns.remove(id) != null) { try { sock.close() } catch (e: Exception) {}; writer.shutdown(); event(JSONObject().put("type", "closed").put("peer", id).put("why", why)) } }
    }

    private fun deliver(peer: String, line: String) { val js = "window.__bmNet&&window.__bmNet(" + JSONObject.quote(peer) + "," + JSONObject.quote(line) + ")"; main.post { toJs(js) } }
    private fun event(d: JSONObject) = main.post { bridge.emit("net", d) }

    /** Host: open the server, announce it; returns the port and this phone's local address. */
    fun host(name: String, ok: (JSONObject) -> Unit, fail: (String, String) -> Unit) {
        close()
        io.execute {
            try {
                val ss = ServerSocket(); ss.reuseAddress = true; ss.bind(InetSocketAddress(0)); server = ss
                val port = ss.localPort
                main.post {
                    val info = NsdServiceInfo().apply { serviceName = "Bellmourn " + name.take(20); serviceType = TYPE; setPort(port) }
                    val l = object : NsdManager.RegistrationListener {
                        override fun onServiceRegistered(i: NsdServiceInfo) {}
                        override fun onRegistrationFailed(i: NsdServiceInfo, code: Int) { event(JSONObject().put("type", "error").put("message", "announce failed $code")) }
                        override fun onServiceUnregistered(i: NsdServiceInfo) {}
                        override fun onUnregistrationFailed(i: NsdServiceInfo, code: Int) {}
                    }
                    reg = l; try { nsd.registerService(info, NsdManager.PROTOCOL_DNS_SD, l) } catch (e: Exception) { event(JSONObject().put("type", "error").put("message", "announce: " + e.message)) }
                    ok(JSONObject().put("port", port).put("address", localAddress() ?: JSONObject.NULL))
                }
                while (!ss.isClosed) {
                    val s = try { ss.accept() } catch (e: Exception) { break }
                    s.tcpNoDelay = true
                    if (conns.size >= MAX_GUESTS) { try { s.close() } catch (e: Exception) {}; continue }
                    val id = "p" + (nextPeer++); val c = Conn(id, s); conns[id] = c; c.read()
                    event(JSONObject().put("type", "peer").put("peer", id).put("address", s.inetAddress.hostAddress))
                }
            } catch (e: Exception) { main.post { fail("host-failed", e.message ?: "could not open a server") } }
        }
    }

    /** Guest: look for hosts on this network; each found host arrives as a "found" event. */
    fun discover(ok: () -> Unit, fail: (String, String) -> Unit) {
        stopDiscover()
        try {
            val wifi = ctx.applicationContext.getSystemService(Context.WIFI_SERVICE) as WifiManager
            lock = wifi.createMulticastLock("bellmourn-coop").apply { setReferenceCounted(false); acquire() }
        } catch (e: Exception) { /* discovery may still work without it */ }
        val l = object : NsdManager.DiscoveryListener {
            override fun onDiscoveryStarted(t: String) {}
            override fun onDiscoveryStopped(t: String) {}
            override fun onStartDiscoveryFailed(t: String, code: Int) { event(JSONObject().put("type", "error").put("message", "search failed $code")) }
            override fun onStopDiscoveryFailed(t: String, code: Int) {}
            override fun onServiceLost(i: NsdServiceInfo) {}
            override fun onServiceFound(i: NsdServiceInfo) { if (i.serviceType.contains("_bellmourn")) resolve(i) }
        }
        disc = l
        try { nsd.discoverServices(TYPE, NsdManager.PROTOCOL_DNS_SD, l); ok() } catch (e: Exception) { fail("discover-failed", e.message ?: "") }
    }

    @Suppress("DEPRECATION")
    private fun resolve(i: NsdServiceInfo) {
        val found = { s: NsdServiceInfo ->
            val host = (if (Build.VERSION.SDK_INT >= 34) s.hostAddresses.firstOrNull { it is Inet4Address } ?: s.hostAddresses.firstOrNull() else s.host)?.hostAddress
            if (host != null) event(JSONObject().put("type", "found").put("name", s.serviceName.removePrefix("Bellmourn ")).put("host", host).put("port", s.port))
        }
        if (Build.VERSION.SDK_INT >= 34) {
            val cb = object : NsdManager.ServiceInfoCallback {
                override fun onServiceInfoCallbackRegistrationFailed(code: Int) {}
                override fun onServiceUpdated(s: NsdServiceInfo) { found(s); try { nsd.unregisterServiceInfoCallback(this) } catch (e: Exception) {} }
                override fun onServiceLost() {}
                override fun onServiceInfoCallbackUnregistered() {}
            }
            try { nsd.registerServiceInfoCallback(i, io, cb) } catch (e: Exception) {}
        } else {
            nsd.resolveService(i, object : NsdManager.ResolveListener {
                override fun onResolveFailed(s: NsdServiceInfo, code: Int) {}
                override fun onServiceResolved(s: NsdServiceInfo) { found(s) }
            })
        }
    }

    fun stopDiscover() {
        disc?.let { try { nsd.stopServiceDiscovery(it) } catch (e: Exception) {} }; disc = null
        lock?.let { try { it.release() } catch (e: Exception) {} }; lock = null
    }

    /** Guest: connect to a host found by discover() (or any address and port). */
    fun join(host: String, port: Int, ok: () -> Unit, fail: (String, String) -> Unit) {
        stopDiscover()
        io.execute {
            try {
                val s = Socket(); s.tcpNoDelay = true; s.connect(InetSocketAddress(host, port), 6000)
                val c = Conn("h", s); conns["h"] = c; c.read()
                main.post { ok(); event(JSONObject().put("type", "peer").put("peer", "h")) }
            } catch (e: Exception) { main.post { fail("join-failed", e.message ?: "could not connect") } }
        }
    }

    fun send(peer: String, text: String) { conns[peer]?.send(text) }

    fun close() {
        stopDiscover()
        reg?.let { try { nsd.unregisterService(it) } catch (e: Exception) {} }; reg = null
        try { server?.close() } catch (e: Exception) {}; server = null
        for (c in conns.values.toList()) c.drop("closed")
    }

    private fun localAddress(): String? = try {
        NetworkInterface.getNetworkInterfaces().toList().filter { it.isUp && !it.isLoopback }
            .flatMap { it.inetAddresses.toList() }.firstOrNull { it is Inet4Address && it.isSiteLocalAddress }?.hostAddress
    } catch (e: Exception) { null }

    companion object { const val TYPE = "_bellmourn._tcp."; const val MAX_GUESTS = 1 } // two players first; 3-4 after it is proven
}
