package com.bledinkstudios.bellmourn

import android.os.Handler
import android.os.Looper
import com.google.android.libraries.ads.mobile.sdk.MobileAds
import com.google.android.libraries.ads.mobile.sdk.common.AdLoadCallback
import com.google.android.libraries.ads.mobile.sdk.common.AdRequest
import com.google.android.libraries.ads.mobile.sdk.common.FullScreenContentError
import com.google.android.libraries.ads.mobile.sdk.common.LoadAdError
import com.google.android.libraries.ads.mobile.sdk.common.RequestConfiguration
import com.google.android.libraries.ads.mobile.sdk.initialization.InitializationConfig
import com.google.android.libraries.ads.mobile.sdk.interstitial.InterstitialAd
import com.google.android.libraries.ads.mobile.sdk.interstitial.InterstitialAdEventCallback
import com.google.android.libraries.ads.mobile.sdk.rewarded.RewardedAd
import com.google.android.libraries.ads.mobile.sdk.rewarded.RewardedAdEventCallback
import org.json.JSONObject
import java.util.concurrent.Executors

/**
 * Rewarded and interstitial ads with the Google Mobile Ads Next-Gen SDK. One ad of each kind is kept loaded; a failed
 * load is retried with a growing delay (offline: quietly, until the network is back). Nothing loads before consent
 * allows it. The game decides when to show (js/platform/ads.js); every show carries the game's token, echoed in the
 * events (showed, reward, dismissed, failed), so a reward is paid once and only for the ad it belongs to.
 * The SDK's callbacks may come on any thread: everything is handed to the main thread.
 */
class AdsManager(private val activity: MainActivity, private val bridge: NativeBridge, private val consent: ConsentManager) {
    private val main = Handler(Looper.getMainLooper())
    private var started = false
    private var rewarded: RewardedAd? = null
    private var interstitial: InterstitialAd? = null
    private val state = mutableMapOf(REWARDED to "none", INTERSTITIAL to "none")
    private val failures = mutableMapOf(REWARDED to 0, INTERSTITIAL to 0)
    private var lastError: String? = null

    /** Start the SDK once consent allows ads (called by the consent flow; safe to call again). */
    fun start() {
        if (started || !consent.canRequestAds()) return
        started = true
        val req = RequestConfiguration.Builder()
            .setMaxAdContentRating(RequestConfiguration.MaxAdContentRating.MAX_AD_CONTENT_RATING_T)
            .setCoarseLocationCollectionEnabled(false)
        val testIds = BuildConfig.TEST_DEVICE_IDS.split(',').map { it.trim() }.filter { it.isNotEmpty() }
        if (testIds.isNotEmpty()) req.setTestDeviceIds(testIds)
        val config = InitializationConfig.Builder(BuildConfig.ADMOB_APP_ID).setRequestConfiguration(req.build()).build()
        // the SDK asks to be initialised off the main thread
        Executors.newSingleThreadExecutor().execute {
            MobileAds.initialize(activity.applicationContext, config) { main.post { emitState(REWARDED); load(REWARDED); load(INTERSTITIAL) } }
        }
    }

    fun status(): JSONObject = JSONObject()
        .put("state", JSONObject().put(REWARDED, state[REWARDED]).put(INTERSTITIAL, state[INTERSTITIAL]))
        .put("canRequest", consent.canRequestAds())
        .put("started", started)
        .put("testMode", BuildConfig.USE_TEST_ADS)
        .put("lastError", lastError ?: JSONObject.NULL)

    fun load(kind: String) {
        if (!started) { start(); return }
        if (state[kind] == "ready" || state[kind] == "loading" || state[kind] == "showing") return
        val unit = if (kind == REWARDED) BuildConfig.REWARDED_ID else if (kind == INTERSTITIAL) BuildConfig.INTERSTITIAL_ID else return
        state[kind] = "loading"; emitState(kind)
        val request = AdRequest.Builder(unit).build()
        if (kind == REWARDED) RewardedAd.load(request, object : AdLoadCallback<RewardedAd> {
            override fun onAdLoaded(ad: RewardedAd) { main.post { rewarded = ad; loaded(kind) } }
            override fun onAdFailedToLoad(adError: LoadAdError) { main.post { failed(kind, adError.code.name, adError.message) } }
        }) else InterstitialAd.load(request, object : AdLoadCallback<InterstitialAd> {
            override fun onAdLoaded(ad: InterstitialAd) { main.post { interstitial = ad; loaded(kind) } }
            override fun onAdFailedToLoad(adError: LoadAdError) { main.post { failed(kind, adError.code.name, adError.message) } }
        })
    }

    private fun loaded(kind: String) { state[kind] = "ready"; failures[kind] = 0; emitState(kind) }

    private fun failed(kind: String, code: String, message: String) {
        state[kind] = "none"; lastError = "$kind $code $message"
        bridge.emit("ads", JSONObject().put("kind", kind).put("state", "none").put("error", JSONObject().put("code", code).put("message", message)))
        // try again later: 15 s, 30 s, 60 s ... up to 5 minutes
        val n = (failures[kind] ?: 0) + 1; failures[kind] = n
        main.postDelayed({ load(kind) }, minOf(300_000L, 15_000L shl minOf(n - 1, 5)))
    }

    /** Show a loaded ad. accepted(): the show has begun; refused(code): nothing could be shown. */
    fun show(kind: String, token: String, accepted: () -> Unit, refused: (String) -> Unit) {
        when (kind) {
            REWARDED -> {
                val ad = rewarded ?: run { load(kind); refused("not-ready"); return }
                rewarded = null; state[kind] = "showing"; emitState(kind)
                ad.adEventCallback = object : RewardedAdEventCallback {
                    override fun onAdShowedFullScreenContent() { main.post { event("showed", token) } }
                    override fun onAdDismissedFullScreenContent() { main.post { state[kind] = "none"; event("dismissed", token); load(kind) } }
                    override fun onAdFailedToShowFullScreenContent(fullScreenContentError: FullScreenContentError) { main.post { state[kind] = "none"; event("failed", token, fullScreenContentError.message); load(kind) } }
                }
                ad.setImmersiveMode(true)
                accepted()
                ad.show(activity) { reward -> main.post { bridge.emit("ad", JSONObject().put("type", "reward").put("token", token).put("amount", reward.amount).put("rewardType", reward.type)) } }
            }
            INTERSTITIAL -> {
                val ad = interstitial ?: run { load(kind); refused("not-ready"); return }
                interstitial = null; state[kind] = "showing"; emitState(kind)
                ad.adEventCallback = object : InterstitialAdEventCallback {
                    override fun onAdShowedFullScreenContent() { main.post { event("showed", token) } }
                    override fun onAdDismissedFullScreenContent() { main.post { state[kind] = "none"; event("dismissed", token); load(kind) } }
                    override fun onAdFailedToShowFullScreenContent(fullScreenContentError: FullScreenContentError) { main.post { state[kind] = "none"; event("failed", token, fullScreenContentError.message); load(kind) } }
                }
                ad.setImmersiveMode(true)
                accepted()
                ad.show(activity)
            }
            else -> refused("unknown-kind")
        }
    }

    private fun event(type: String, token: String, error: String? = null) {
        val d = JSONObject().put("type", type).put("token", token); if (error != null) d.put("error", JSONObject().put("code", "show-failed").put("message", error))
        bridge.emit("ad", d)
    }
    private fun emitState(kind: String) = bridge.emit("ads", JSONObject().put("kind", kind).put("state", state[kind]).put("canRequest", consent.canRequestAds()).put("testMode", BuildConfig.USE_TEST_ADS))

    companion object { const val REWARDED = "rewarded"; const val INTERSTITIAL = "interstitial" }
}
