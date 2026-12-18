package com.bledinkstudios.bellmourn

import android.Manifest
import android.annotation.SuppressLint
import android.content.Intent
import android.content.pm.PackageManager
import android.provider.Settings
import android.graphics.Color
import android.os.Build
import android.os.Bundle
import android.view.View
import android.view.WindowManager
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.activity.ComponentActivity
import androidx.activity.OnBackPressedCallback
import androidx.core.content.ContextCompat
import androidx.core.splashscreen.SplashScreen.Companion.installSplashScreen
import androidx.core.view.ViewCompat
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat
import androidx.webkit.WebViewAssetLoader
import org.json.JSONObject

/**
 * The game's window: a full-screen, landscape WebView that plays the game from the app's own assets (copied in at
 * build time from the game's folder), served over the secure https://appassets.androidplatform.net origin so the
 * game's ES modules, WebGL and storage behave as on the web. Nothing is loaded from the internet.
 * Lifecycle: going to the background pauses a fight and saves (the game hears "pause"); coming back re-checks the
 * store (a refund elsewhere) and the ads. Back goes to the game (it closes menus); at the title it leaves the app.
 */
class MainActivity : ComponentActivity() {
    private lateinit var web: WebView
    private lateinit var bridge: NativeBridge
    private lateinit var consent: ConsentManager
    private lateinit var ads: AdsManager
    private lateinit var billing: BillingManager
    private lateinit var net: NetManager
    private lateinit var notifier: Notifier
    private var ready = false
    private var pendingOpen: String? = null // a tapped notification's screen, handed to the game once it has loaded

    // the notification permission (Android 13+), asked only when the game asks for it (after the player said yes)
    private var permissionDone: ((Boolean) -> Unit)? = null
    // (the plain request: the activity-result API trips over the old androidx.fragment another library brings in)
    @Deprecated("ComponentActivity still delivers it; see the note above")
    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<String>, grantResults: IntArray) {
        @Suppress("DEPRECATION") super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == REQ_NOTIFY) { permissionDone?.invoke(grantResults.firstOrNull() == PackageManager.PERMISSION_GRANTED); permissionDone = null }
    }

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        val splash = installSplashScreen()
        super.onCreate(savedInstanceState)
        splash.setKeepOnScreenCondition { !ready }
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) window.attributes.layoutInDisplayCutoutMode =
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS else WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
        WindowCompat.setDecorFitsSystemWindows(window, false)
        immersive()

        WebView.setWebContentsDebuggingEnabled(BuildConfig.DEBUG || BuildConfig.DEV_TOOLS) // chrome://inspect in developer builds only
        web = WebView(this)
        web.setBackgroundColor(Color.rgb(6, 8, 12))
        web.overScrollMode = View.OVER_SCROLL_NEVER
        web.isVerticalScrollBarEnabled = false; web.isHorizontalScrollBarEnabled = false
        with(web.settings) {
            javaScriptEnabled = true
            domStorageEnabled = true                 // the game's save (localStorage)
            mediaPlaybackRequiresUserGesture = false // the game's synthesised sound starts with the first touch anyway
            allowFileAccess = false; allowContentAccess = false
            setSupportZoom(false); builtInZoomControls = false; displayZoomControls = false
            cacheMode = WebSettings.LOAD_DEFAULT
            setSupportMultipleWindows(false)
        }
        val loader = WebViewAssetLoader.Builder().addPathHandler("/assets/", WebViewAssetLoader.AssetsPathHandler(this)).build()
        web.webViewClient = object : WebViewClient() {
            override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse? = loader.shouldInterceptRequest(request.url)
            override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                if (isGameUrl(request.url.toString())) return false
                if (request.url.scheme == "https") startActivity(Intent(Intent.ACTION_VIEW, request.url)) // a link out (the privacy policy): the browser
                return true
            }
            override fun onPageFinished(view: WebView, url: String) { ready = true; pushInsets(); handOpen() }
        }
        bridge = NativeBridge(this, web)
        web.addJavascriptInterface(bridge, "BMNative")
        consent = ConsentManager(this, bridge)
        ads = AdsManager(this, bridge, consent)
        billing = BillingManager(this, bridge)
        bridge.ads = ads; bridge.consent = consent; bridge.billing = billing
        net = NetManager(this, bridge) { js -> web.evaluateJavascript(js, null) }; bridge.net = net
        notifier = Notifier(this); bridge.notify = notifier
        takeOpen(intent)
        setContentView(web)
        ViewCompat.setOnApplyWindowInsetsListener(web) { _, insets -> lastInsets = insets; pushInsets(); insets }
        web.loadUrl(GAME_URL)

        // consent first (the form, where the law asks for it), then ads; billing connects at once
        consent.gather { ads.start() }
        billing.connect()
        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() { bridge.emit("app", JSONObject().put("type", "back")) }
        })
    }

    private var lastInsets: WindowInsetsCompat? = null
    /** The camera cutout and rounded corners, handed to the game as its safe-area variables (CSS px). */
    private fun pushInsets() {
        val i = lastInsets?.getInsets(WindowInsetsCompat.Type.displayCutout() or WindowInsetsCompat.Type.systemGestures()) ?: return
        val cut = lastInsets?.getInsets(WindowInsetsCompat.Type.displayCutout()) ?: i
        val d = resources.displayMetrics.density
        val l = cut.left / d; val r = cut.right / d; val b = cut.bottom / d
        web.evaluateJavascript("(function(s){s.setProperty('--sal','${l}px');s.setProperty('--sar','${r}px');s.setProperty('--sab','${b}px');window.dispatchEvent(new Event('resize'));})(document.documentElement.style)", null)
    }

    private fun immersive() {
        val c = WindowInsetsControllerCompat(window, window.decorView)
        c.hide(WindowInsetsCompat.Type.systemBars())
        c.systemBarsBehavior = WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) { super.onWindowFocusChanged(hasFocus); if (hasFocus) immersive() }

    // the game on screen: no alerts while it is; leaving it sets the next one (Notifier)
    override fun onStart() { super.onStart(); notifier.appStarted() }
    override fun onStop() { notifier.appStopped(); super.onStop() }

    override fun onNewIntent(intent: Intent) { super.onNewIntent(intent); setIntent(intent); takeOpen(intent); if (ready) handOpen() }
    private fun takeOpen(i: Intent?) { if (i == null) return; val o = i.getStringExtra(Notifier.EXTRA_OPEN); if (!o.isNullOrEmpty()) { pendingOpen = o; i.removeExtra(Notifier.EXTRA_OPEN) } }
    /** A tapped alert: the game decides whether that screen is still there (otherwise it simply opens as usual). */
    private fun handOpen() { val o = pendingOpen ?: return; pendingOpen = null; bridge.emit("notify", JSONObject().put("type", "open").put("open", o)) }

    fun requestNotifications(done: () -> Unit) {
        if (Build.VERSION.SDK_INT < 33 || ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED) { notifier.asked = true; done(); return }
        permissionDone = { notifier.asked = true; done() }
        requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), REQ_NOTIFY)
    }
    /** The phone's own notification settings for the game (when they were refused or switched off there). */
    fun openNotificationSettings() {
        val i = if (Build.VERSION.SDK_INT >= 26) Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, packageName)
            else Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, android.net.Uri.parse("package:$packageName"))
        try { startActivity(i) } catch (e: Exception) { /* no settings screen on this device */ }
    }

    override fun onPause() {
        bridge.emit("app", JSONObject().put("type", "pause"))
        web.onPause()
        super.onPause()
    }

    override fun onResume() {
        super.onResume()
        web.onResume()
        if (ready) bridge.emit("app", JSONObject().put("type", "resume"))
    }

    override fun onDestroy() {
        billing.end()
        net.close()
        web.removeJavascriptInterface("BMNative")
        web.destroy()
        super.onDestroy()
    }

    companion object {
        private const val REQ_NOTIFY = 41
        const val ORIGIN = "https://appassets.androidplatform.net/"
        const val GAME_URL = ORIGIN + "assets/game/index.html"
        fun isGameUrl(url: String?) = url != null && url.startsWith(ORIGIN + "assets/game/")
    }
}
