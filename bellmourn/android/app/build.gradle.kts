// Bellmourn for Android: a native shell (WebView) around the game in ../.. (index.html, js/, vendor/), with Google's
// Mobile Ads SDK (rewarded and interstitial ads), the User Messaging Platform (consent) and Play Billing.
import java.util.Properties

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

fun props(name: String): Properties = Properties().apply { val f = rootProject.file(name); if (f.exists()) f.inputStream().use { load(it) } }
val money = props("monetization.properties")
val keys = props("keystore.properties")
fun m(key: String) = (money.getProperty(key) ?: "").trim()
fun q(s: String) = "\"" + s.replace("\\", "\\\\").replace("\"", "\\\"") + "\""

// Google's official test IDs (https://developers.google.com/admob/android/test-ads): used until real ones are set
val testAppId = "ca-app-pub-3940256099942544~3347511713"
val testRewarded = "ca-app-pub-3940256099942544/5224354917"
val testInterstitial = "ca-app-pub-3940256099942544/1033173712"
val liveAds = m("admob.app.id").isNotEmpty() && m("admob.rewarded.id").isNotEmpty() && m("admob.interstitial.id").isNotEmpty()

android {
    namespace = "com.bledinkstudios.bellmourn"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.bledinkstudios.bellmourn"
        minSdk = 24          // Google Mobile Ads Next-Gen SDK needs 24 (Android 7.0)
        targetSdk = 36       // Android 16: Google Play's requirement for new apps from 31 August 2026
        versionCode = (project.findProperty("VERSION_CODE") as String).toInt()
        versionName = project.findProperty("VERSION_NAME") as String
        manifestPlaceholders["admobAppId"] = if (liveAds) m("admob.app.id") else testAppId
        buildConfigField("String", "ADMOB_APP_ID", q(if (liveAds) m("admob.app.id") else testAppId))
        buildConfigField("String", "REWARDED_ID", q(if (liveAds) m("admob.rewarded.id") else testRewarded))
        buildConfigField("String", "INTERSTITIAL_ID", q(if (liveAds) m("admob.interstitial.id") else testInterstitial))
        buildConfigField("boolean", "USE_TEST_ADS", (!liveAds).toString())
        buildConfigField("String", "TEST_DEVICE_IDS", q(m("admob.test.device.ids")))
        buildConfigField("String", "UMP_DEBUG_GEOGRAPHY", q(m("ump.debug.geography").ifEmpty { "DISABLED" }))
        buildConfigField("String", "UMP_TEST_DEVICE", q(m("ump.test.device.hashed.id")))
        buildConfigField("String", "PLAY_LICENSE_KEY", q(m("play.license.key")))
        ndk { abiFilters += listOf("arm64-v8a", "armeabi-v7a", "x86_64") }
    }

    // internal: the build for Google Play internal testing (developer tools on). production: the public build.
    flavorDimensions += "channel"
    productFlavors {
        create("internal") { dimension = "channel"; versionNameSuffix = "-internal"; buildConfigField("boolean", "DEV_TOOLS", "true") }
        create("production") { dimension = "channel"; buildConfigField("boolean", "DEV_TOOLS", "false") }
    }

    signingConfigs {
        create("upload") {
            val path = keys.getProperty("storeFile") ?: System.getenv("BELLMOURN_KEYSTORE")
            if (path != null && file(path).exists()) {
                storeFile = file(path)
                storePassword = keys.getProperty("storePassword") ?: System.getenv("BELLMOURN_KEYSTORE_PASSWORD")
                keyAlias = keys.getProperty("keyAlias") ?: System.getenv("BELLMOURN_KEY_ALIAS") ?: "bellmourn-upload"
                keyPassword = keys.getProperty("keyPassword") ?: System.getenv("BELLMOURN_KEY_PASSWORD")
            }
        }
    }
    buildTypes {
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            val up = signingConfigs.getByName("upload"); if (up.storeFile != null) signingConfig = up
        }
        debug { applicationIdSuffix = ".debug"; versionNameSuffix = "-debug" }
    }
    buildFeatures { buildConfig = true }
    compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
    sourceSets["main"].assets.srcDir(layout.buildDirectory.dir("generated/gameAssets"))
    packaging { resources { excludes += listOf("META-INF/*.kotlin_module", "META-INF/AL2.0", "META-INF/LGPL2.1") } }
}

kotlin { compilerOptions { jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17) } }

// the game itself, copied in at build time from the folder above (only what the game loads: no tools, tests or docs)
val syncGame by tasks.registering(Sync::class) {
    from(rootProject.file("..")) { include("index.html", "js/**", "vendor/**") }
    into(layout.buildDirectory.dir("generated/gameAssets/game"))
}
tasks.named("preBuild") { dependsOn(syncGame) }
if (!liveAds) logger.warn("Bellmourn: AdMob IDs are not set in monetization.properties: this build shows Google TEST ads only.")

dependencies {
    implementation("androidx.core:core-ktx:1.17.0")
    implementation("androidx.activity:activity-ktx:1.13.0")
    implementation("androidx.core:core-splashscreen:1.2.0")
    implementation("androidx.webkit:webkit:1.18.0")
    implementation("com.google.android.libraries.ads.mobile.sdk:ads-mobile-sdk:1.7.0")
    implementation("com.google.android.ump:user-messaging-platform:4.0.0")
    implementation("com.android.billingclient:billing-ktx:9.1.0")
    testImplementation("junit:junit:4.13.2") // NotifyPolicyTest: the notification rules on the plain JVM
}
