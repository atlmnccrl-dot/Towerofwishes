package com.bledinkstudios.bellmourn

import android.content.Intent
import android.net.Uri
import android.os.Handler
import android.os.Looper
import android.view.HapticFeedbackConstants
import android.webkit.JavascriptInterface
import android.webkit.WebView
import org.json.JSONArray
import org.json.JSONObject

/**
 * The bridge between the game (JavaScript in the WebView: js/platform/bridge.js) and the native SDKs.
 * JS -> native: window.BMNative.post(json {id, cmd, args}) and window.BMNative.info().
 * native -> JS: window.__bmRecv(json) with replies {id, ok, data | error} and events {event, data}.
 * Only the game's own page (served from the app's assets) may use it: every request checks the page's origin.
 */
class NativeBridge(private val activity: MainActivity, private val web: WebView) {
    private val main = Handler(Looper.getMainLooper())
    lateinit var ads: AdsManager
    lateinit var consent: ConsentManager
    lateinit var billing: BillingManager
    lateinit var net: NetManager
    lateinit var notify: Notifier

    @JavascriptInterface
    fun info(): String = JSONObject()
        .put("platform", "android")
        .put("package", activity.packageName)
        .put("versionName", BuildConfig.VERSION_NAME)
        .put("versionCode", BuildConfig.VERSION_CODE)
        .put("flavor", BuildConfig.FLAVOR)
        .put("dev", BuildConfig.DEV_TOOLS)
        .put("ads", JSONObject().put("testMode", BuildConfig.USE_TEST_ADS).put("sdk", "Google Mobile Ads Next-Gen 1.7.0"))
        .put("billing", JSONObject().put("library", "Play Billing 9.1.0").put("verifies", BuildConfig.PLAY_LICENSE_KEY.isNotBlank()))
        .put("net", JSONObject().put("lan", true))
        .toString()

    /** Co-op: a message to a connected peer (called many times a second, so not through post()). */
    @JavascriptInterface
    fun netSend(peer: String, text: String) { if (::net.isInitialized) net.send(peer, text) }

    @JavascriptInterface
    fun post(json: String) {
        main.post {
            if (!MainActivity.isGameUrl(web.url)) return@post // not the game's own page: refuse
            val msg = try { JSONObject(json) } catch (e: Exception) { return@post }
            val id = msg.optString("id")
            val args = msg.optJSONObject("args") ?: JSONObject()
            try { dispatch(id, msg.optString("cmd"), args) } catch (e: Exception) { fail(id, "native-error", e.message ?: e.javaClass.simpleName) }
        }
    }

    private fun dispatch(id: String, cmd: String, a: JSONObject) {
        when (cmd) {
            "ads.status" -> ok(id, ads.status())
            "ads.load" -> { ads.load(a.optString("kind")); ok(id) }
            "ads.show" -> ads.show(a.optString("kind"), a.optString("token"), { ok(id) }, { code -> fail(id, code, code) })
            "consent.status" -> ok(id, consent.status())
            "consent.privacyForm" -> consent.showPrivacyOptions { ok(id, consent.status()) }
            "consent.reset" -> { if (BuildConfig.DEV_TOOLS) consent.reset(); ok(id, consent.status()) }
            "billing.products" -> billing.products(toList(a.optJSONArray("ids")), { d -> ok(id, d) }, { code, m -> fail(id, code, m) })
            "billing.restore" -> billing.restore({ d -> ok(id, d) }, { code, m -> fail(id, code, m) })
            "billing.buy" -> billing.buy(a.optString("id"), { ok(id, JSONObject().put("status", "launched")) }, { code, m -> fail(id, code, m) })
            "net.host" -> net.host(a.optString("name", "WARDEN"), { d -> ok(id, d) }, { code, m -> fail(id, code, m) })
            "net.discover" -> net.discover({ ok(id) }, { code, m -> fail(id, code, m) })
            "net.stopDiscover" -> { net.stopDiscover(); ok(id) }
            "net.join" -> net.join(a.optString("host"), a.optInt("port"), { ok(id) }, { code, m -> fail(id, code, m) })
            "net.close" -> { net.close(); ok(id) }
            // local notifications (Notifier): the game's list of predictable alerts, its settings and the permission
            "notify.status" -> ok(id, notify.status())
            "notify.plan" -> { notify.setPlan(a.optJSONArray("alerts")); ok(id) }
            "notify.settings" -> { notify.update(a); ok(id, notify.status()) }
            "notify.request" -> activity.requestNotifications { ok(id, notify.status()) }
            "notify.openSettings" -> { activity.openNotificationSettings(); ok(id) }
            "notify.debug" -> ok(id, notify.debug(a))
            "app.openUrl" -> { val u = a.optString("url"); if (u.startsWith("https://")) activity.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(u))); ok(id) }
            "app.minimize" -> { activity.moveTaskToBack(true); ok(id) }
            // a short buzz on a heavy blow (the game's HAPTICS setting); the phone's own haptics setting still rules
            "app.haptic" -> { web.performHapticFeedback(if (a.optString("kind") == "heavy") HapticFeedbackConstants.LONG_PRESS else HapticFeedbackConstants.VIRTUAL_KEY); ok(id) }
            else -> fail(id, "unknown-command", cmd)
        }
    }

    private fun toList(arr: JSONArray?): List<String> = (0 until (arr?.length() ?: 0)).map { arr!!.getString(it) }

    fun ok(id: String, data: JSONObject = JSONObject()) = send(JSONObject().put("id", id).put("ok", true).put("data", data))
    fun fail(id: String, code: String, message: String) = send(JSONObject().put("id", id).put("ok", false).put("error", JSONObject().put("code", code).put("message", message)))
    fun emit(event: String, data: JSONObject) = send(JSONObject().put("event", event).put("data", data))

    private fun send(msg: JSONObject) {
        val js = "window.__bmRecv&&window.__bmRecv(" + JSONObject.quote(msg.toString()) + ")"
        if (Looper.myLooper() == Looper.getMainLooper()) web.evaluateJavascript(js, null) else main.post { web.evaluateJavascript(js, null) }
    }
}
