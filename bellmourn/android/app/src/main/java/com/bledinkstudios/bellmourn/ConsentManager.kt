package com.bledinkstudios.bellmourn

import com.google.android.ump.ConsentDebugSettings
import com.google.android.ump.ConsentInformation
import com.google.android.ump.ConsentRequestParameters
import com.google.android.ump.UserMessagingPlatform
import org.json.JSONObject

/**
 * Consent with Google's User Messaging Platform: on every launch the consent status is refreshed and, where the law
 * asks for it (the EEA, the UK, Switzerland, regulated US states), the consent form is shown before any ad is
 * requested. Ads start only when canRequestAds() is true. The privacy options form is offered from Settings when
 * UMP says it is required.
 */
class ConsentManager(private val activity: MainActivity, private val bridge: NativeBridge) {
    private val info: ConsentInformation = UserMessagingPlatform.getConsentInformation(activity)
    private var asked = false

    fun gather(onReady: () -> Unit) {
        val params = ConsentRequestParameters.Builder().setAdMobAppId(BuildConfig.ADMOB_APP_ID)
        if (BuildConfig.DEV_TOOLS) debugSettings()?.let { params.setConsentDebugSettings(it) }
        info.requestConsentInfoUpdate(activity, params.build(), {
            UserMessagingPlatform.loadAndShowConsentFormIfRequired(activity) { err ->
                report(err?.message)
                if (info.canRequestAds()) onReady()
            }
        }, { err ->
            report(err.message)
            if (info.canRequestAds()) onReady() // offline: the consent given in an earlier session still stands
        })
        // consent from an earlier session lets ads start right away, while the update runs
        if (info.canRequestAds() && !asked) { asked = true; onReady() }
    }

    private fun debugSettings(): ConsentDebugSettings? {
        val geo = when (BuildConfig.UMP_DEBUG_GEOGRAPHY) {
            "EEA" -> ConsentDebugSettings.DebugGeography.DEBUG_GEOGRAPHY_EEA
            "NOT_EEA" -> ConsentDebugSettings.DebugGeography.DEBUG_GEOGRAPHY_OTHER
            "REGULATED_US_STATE" -> ConsentDebugSettings.DebugGeography.DEBUG_GEOGRAPHY_REGULATED_US_STATE
            else -> return null
        }
        val b = ConsentDebugSettings.Builder(activity).setDebugGeography(geo)
        if (BuildConfig.UMP_TEST_DEVICE.isNotBlank()) b.addTestDeviceHashedId(BuildConfig.UMP_TEST_DEVICE)
        return b.build()
    }

    fun canRequestAds() = info.canRequestAds()
    fun privacyRequired() = info.privacyOptionsRequirementStatus == ConsentInformation.PrivacyOptionsRequirementStatus.REQUIRED

    fun status(): JSONObject = JSONObject()
        .put("canRequestAds", info.canRequestAds())
        .put("privacyRequired", privacyRequired())
        .put("status", when (info.consentStatus) { ConsentInformation.ConsentStatus.REQUIRED -> "required"; ConsentInformation.ConsentStatus.NOT_REQUIRED -> "not-required"; ConsentInformation.ConsentStatus.OBTAINED -> "obtained"; else -> "unknown" })

    fun showPrivacyOptions(done: () -> Unit) {
        UserMessagingPlatform.showPrivacyOptionsForm(activity) { err -> report(err?.message); done() }
    }

    fun reset() { info.reset() }

    private fun report(error: String?) {
        val s = status(); if (error != null) s.put("error", error)
        bridge.emit("consent", s)
    }
}
