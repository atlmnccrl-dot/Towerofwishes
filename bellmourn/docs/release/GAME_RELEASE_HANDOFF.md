# GAME_RELEASE_HANDOFF: Bellmourn (Bledink Studios)

Prepared 30 November 2026, updated 3 December 2026 for version 1.1.0 (co-op Phase One), from the repository as committed on branch `claude/loving-faraday-bpstaz`
(GitHub `atlmnccrl-dot/towerofwishes`, folder `bellmourn/`). Restore point before this work: git tag
`restore/pre-monetization`.

Legend used throughout: **DONE + TESTED** (verified here), **DONE, UNTESTED ON DEVICE** (built and checked, but
no Android phone or emulator was available: this environment has no KVM), **NEEDS YOU** (a value or decision only
you can supply), **UNKNOWN / VERIFY** (not verifiable from here: check before you declare it).

---

## A. Game overview and gameplay mechanics

**Bellmourn** is a single-player, offline, isometric pixel-art action roguelite (three.js, rendered at a low pixel
resolution and scaled up). Landscape only. Touch, keyboard and gamepad controls.

- **Story:** the great bell of the city fell silent; the hushed dead walk. You are a Warden climbing from the
  city's gate to the throne of the god of the toll. Six acts, cutscenes with spoken-line boxes (text, no voice),
  three endings (Dawn, Silence, the New Song) and New Game+.
- **Runs:** each run starts at the Gallows Gate and follows a branching **route map** (areas, shrines, events,
  merchants, trials, bosses). Death ends the run; permanent progress (mastery, unlocks, challenges, codex) stays.
- **Wardens:** 7 playable characters (3 at the start, 4 freed during runs), each with its own weapon type, attack
  combo, dash attack, two abilities and an ultimate: Carmine (sword), Vesper (crossbow), Bram (hammer), Sister Ash
  (lamp staff), Kestrel (twin knives), Hollis (anchor and chain), Mother Wren (choir staff).
- **Combat:** real-time, with combos, a dash with perfect-dodge windows, abilities fired on attack (or manually),
  ultimates, healing tonics, elements and status effects (burn, chill/freeze, poison, shock, bleed, holy, void).
- **Boons:** 87 boons in 7 Resonances, offered three at a time after fights (rarities, tiers, duo and crown boons).
- **Progression:** warden mastery levels with class traits, 35 weapons, armour tiers that change the outfit,
  14 relics, 14 Echoes (boss powers worn between runs), 50 challenges, a codex, 20 Tolls (difficulty levels after
  the first ending).
- **Content:** 25 named areas across 6 acts; 23 bosses, each with a filmed entrance out of its own arena.
- **The Haven:** a rest stop between districts (a shrine to heal, upgrades).
- **New in this release:** the wardrobe (16 earnable colours, 7 premium Regalia), the shop, optional rewarded ads,
  a rare interstitial between runs, privacy options, restore purchases, developer tools (internal build only).

## B. Current game completion status

| Area | Status |
|---|---|
| Six acts, 25 areas, 23 bosses, 3 endings, NG+, Tolls | DONE (playable end to end by the test autoplayer) |
| 7 wardens, 87 boons, weapons, relics, Echoes, 50 challenges | DONE |
| Wardrobe: 16 free challenge colours + 7 premium Regalia | DONE + TESTED in the browser |
| Shop, purchases, entitlements, restore, refunds | DONE (JS tested with a simulated store); native Play Billing DONE, UNTESTED ON DEVICE |
| Rewarded ads (revive, boon reroll, double mastery) and interstitial | DONE (JS tested with a simulated ad provider); native AdMob DONE, UNTESTED ON DEVICE |
| Consent (UMP) and Privacy Options | DONE, UNTESTED ON DEVICE |
| Android app (AAB) | BUILT and signed with your upload key; UNTESTED ON DEVICE |
| Premium wardens, story expansion | NOT BUILT (planned, see L) |

## C. Technical architecture and dependencies

**Game (JavaScript, runs in a WebView):** `bellmourn/index.html`, `bellmourn/js/**`, `bellmourn/vendor/` (three.js
r170, MIT licence, bundled; no CDN). No network use by the game code. Saves in WebView `localStorage`.

**Platform layer (new, JavaScript):** `js/platform/`
- `bridge.js`: message bridge to the native app (`window.BMNative.post` / `window.__bmRecv`).
- `ads.js`: ad state, rewarded show with single-use tokens, audio mute/suspend while an ad is up, the interstitial check.
- `policy.js`: pure frequency rules (tested).
- `store.js`: owned products, localised prices, buy, restore, pending/refund handling, offline cache.
- `catalog.js`: product ids, what each grants, bundle overlap rules (tested).
- `config.js`: ad placement and frequency settings (central, editable).
- `index.js`: wiring, developer overrides, and a simulated provider used ONLY on `localhost` with `?dev=1`.

**Android shell (new, Kotlin):** `bellmourn/android/`
- `MainActivity.kt`: full-screen landscape WebView; the game is served from the APK's assets at
  `https://appassets.androidplatform.net/assets/game/` (WebViewAssetLoader); splash screen; immersive mode; camera
  cutout handed to the game's safe-area variables; back button; pause/resume events.
- `NativeBridge.kt`: the JS interface (origin-checked: only the game's own page may call it).
- `AdsManager.kt`: Google Mobile Ads Next-Gen SDK: initialise after consent, preload one rewarded + one
  interstitial, retry with backoff, show, callbacks echoed with the game's token.
- `ConsentManager.kt`: UMP consent update and form on launch, privacy options form, debug geography for testing.
- `BillingManager.kt`: Play Billing 9.1: product details, purchase flow, pending purchases, signature check,
  acknowledgement, restore (queryPurchases), consumables supported (none sold).
- `Security.kt`: RSA signature check of purchases with the Play licensing key.

| Dependency | Version | Purpose |
|---|---|---|
| com.google.android.libraries.ads.mobile.sdk:ads-mobile-sdk (Google Mobile Ads **Next-Gen** SDK) | 1.7.0 | Rewarded + interstitial ads (Google's preferred Android SDK since July 2026) |
| com.google.android.ump:user-messaging-platform | 4.0.0 | Consent (GDPR/UK/US states) |
| com.android.billingclient:billing-ktx (Play Billing Library) | 9.1.0 | In-app purchases (v9 is supported for new apps until 31 Aug 2028) |
| androidx.webkit:webkit | 1.18.0 | WebViewAssetLoader |
| androidx.core:core-splashscreen | 1.2.0 | Launch screen |
| androidx.core:core-ktx / androidx.activity:activity-ktx | 1.17.0 / 1.13.0 | Insets, back handling |
| Android Gradle Plugin / Kotlin / Gradle | 8.13.2 / 2.3.21 / 8.14.3 | Build (JDK 17+; built with JDK 21) |

No analytics SDK, no crash reporting SDK, no Firebase, no accounts, no backend.

## D. Android package and build information

| Item | Value |
|---|---|
| Application name | Bellmourn |
| Package name (applicationId) | `com.bledinkstudios.bellmourn` **NEEDS YOU: confirm it.** It can never change after the first upload. |
| Version name / code | **1.1.0** (internal build shows `1.1.0-internal`) / **2** (`android/gradle.properties`). versionCode 1 was the first delivered bundle; always upload a higher code. |
| compileSdk / targetSdk | 36 / 36 (Android 16: Google Play's requirement for new apps from 31 Aug 2026) |
| minSdk | 24 (Android 7.0), the ads SDK's minimum |
| Architectures | No native code of its own: one bundle runs on arm64-v8a, armeabi-v7a, x86_64 (64-bit compliant) |
| Orientation | `sensorLandscape`; Android 16 large-screen orientation opt-out property set |
| Flavours | `internal` (developer tools ON) and `production` (developer tools OFF) |
| Signing | Upload key `bellmourn-upload` (RSA 4096, valid to 2054), SHA-256 `FE:C6:DE:1F:74:87:61:E2:AA:EA:3B:86:73:8C:B9:C3:1A:68:91:35:8B:7F:B7:FA:C1:26:74:F3:46:D8:41:0C`. Use **Play App Signing** (Google holds the app signing key). The keystore and its password were delivered to you separately and are NOT in the repository. |
| Icon | Adaptive icon (foreground, background, monochrome) rendered from the game's pixel bell |
| Splash | Android 12+ splash API (night background, the bell) until the game's first page has loaded |
| Save persistence | WebView localStorage at a fixed origin; included in Android Auto Backup / device transfer |
| Permissions | See G |
| Samsung S26 Ultra | Expected compatible (Android 16, arm64, landscape, camera cutout handled). UNTESTED ON DEVICE. |

## E. Google Play store listing information

- **Title:** Bellmourn
- **Category:** Game > Action (alternative: Role Playing). **Tags (suggested):** Roguelike, Action, Pixel art,
  Dark fantasy, Single player, Offline.
- **Short description (73/80):** `Ring the bell. Bring the dawn. A dark pixel action roguelite in six acts.`
- **Full description (draft, ~1,600 characters):**

> The great bell of Bellmourn has fallen silent, and the city's dead do not rest. Take up a Warden's weapon and
> climb from the Gallows Gate to the throne of the god who rings the toll.
>
> BELLMOURN is a dark, hand-tuned pixel-art action roguelite. Every run takes a new road across the city and beyond:
> choose your route, fight through the districts, rest at the Haven, and face the bosses who keep the bell silent.
>
> - Seven Wardens to master, each with their own weapon, combo, abilities and ultimate: a sword, a crossbow, a
>   foundry hammer, a lamp staff, twin knives, an anchor on a chain and a choir staff.
> - 87 boons across seven Resonances (fire, frost, blight, storm, blood, dawn and silence) that combine into duo
>   and crown boons. No two runs play the same.
> - Six acts, 25 areas and 23 bosses, each with a cinematic entrance.
> - A story told in scenes, three endings, New Game+ and 20 Tolls of rising difficulty.
> - Mastery, class traits, weapons, armour you can see, Echoes of fallen bosses, 50 challenges and a codex.
> - A wardrobe of colours earned by challenges, and optional Regalia.
> - Plays fully offline. Touch, keyboard and controller.
>
> Optional ads: watch one to rise again after a fall, for one more boon reroll, or to double a run's mastery.
> A short ad may appear between runs (rarely; never during play). "Silence the Criers" removes it for good.
> Every purchase is cosmetic or removes ads: nothing sold makes you stronger.

- **Initial release notes:** `First internal test: the full game, the wardrobe and shop, optional rewarded ads
  (test ads), privacy options and restore purchases.`
- **Assets (delivered as Bellmourn-Store-Assets.zip; generated by the game, no outside artwork):**
  - App icon 512×512: `store/play-icon-512.png` (source: `bellmourn/tools/android/icons.js`)
  - Feature graphic 1024×500: `feature-graphic-1024x500.png` (the title scene, no menu)
  - Phone screenshots 1920×1080 (touch layout): title, Lantern Row fight, Frostmarch, the Marsh, a boon offer,
    warden select with the wardrobe.
  - **Missing:** tablet screenshots (optional), a promo video (optional), 7-inch/10-inch screenshots if you want
    tablet featuring.
- **Privacy policy:** draft at `bellmourn/docs/release/PRIVACY_POLICY.md`. **NEEDS YOU:** host it publicly, add the
  URL to Play Console, and set `PRIVACY_URL` in `bellmourn/js/game/game.js` (the Settings entry appears when set).
- **Support / developer info NEEDS YOU:** developer name (Bledink Studios), contact email (required), website
  (strongly recommended: AdMob needs it for `app-ads.txt`).

## F. Google Play policy and content rating information

| Question | Answer |
|---|---|
| Contains ads | **Yes** (Google AdMob) |
| In-app purchases | **Yes** (Google Play Billing; one-time, non-consumable) |
| Accounts / sign-in | No. No authentication providers. |
| Users communicate with each other | No |
| Online multiplayer | **Local co-op only** (two players on the same Wi-Fi or hotspot, a direct connection between the two phones; no internet, no server, no accounts, no chat). |
| User-generated content | No |
| Internet required | No for play; yes for ads and purchases |
| Randomised paid rewards (loot boxes) | **No.** Nothing random is sold. (Boons are random but free and in-run only.) |
| Gambling or simulated gambling | No |
| Violence | Yes: real-time fantasy combat against undead, monsters and supernatural humanoid figures; stylised pixel blood (splashes and pools). No dismemberment. **Estimate:** IARC Teen / PEGI 12 (the questionnaire decides). |
| Blood | Yes (stylised, pixel) |
| Fear / horror themes | Dark gothic themes, skeletons and the dead |
| Sexual content / nudity | None |
| Language | None |
| Drugs / alcohol / tobacco | None (healing "tonics" are potions) |
| Target audience **NEEDS YOU** | Recommended: 13+ (13–15, 16–17, 18+). Do NOT include under-13 unless you accept the Families policy (Families-certified ads only, stricter rules). |
| Reviewer access | None needed (no login). The production build has no developer tools. |
| Unresolved concerns | See P (privacy URL, Data safety answers, device testing). The ad SDK merges `READ_BASIC_PHONE_STATE`, `FOREGROUND_SERVICE` and `WAKE_LOCK` (G): normal permissions, but be ready to explain them. |

## G. Data Safety and privacy information

**The game's own code collects nothing and sends nothing anywhere.** All network use comes from the Google SDKs.

**Permissions (merged manifest, verified from the build):**

| Permission | From | Why |
|---|---|---|
| `INTERNET` | app | Ads and purchases (the game itself plays offline) |
| `ACCESS_NETWORK_STATE` | app / ads SDK | Ads: know whether a network is available |
| `com.google.android.gms.permission.AD_ID` | app / ads SDK | Read the advertising ID for ads |
| `com.android.vending.BILLING` | Play Billing | In-app purchases |
| `ACCESS_WIFI_STATE`, `CHANGE_WIFI_MULTICAST_STATE` | app (co-op) | Local co-op: read this phone's Wi-Fi address and let network service discovery (mDNS) through. Normal permissions, no prompt. |
| `READ_BASIC_PHONE_STATE` | ads SDK (Next-Gen) | Declared by Google's ads SDK (basic, non-identifying phone state); not a runtime permission |
| `WAKE_LOCK`, `FOREGROUND_SERVICE` | AndroidX WorkManager (used by the ads SDK) | Background work scheduling by the SDK; the app itself starts no foreground service. No `FOREGROUND_SERVICE_<TYPE>` permission is declared. |
| `…DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION` | AndroidX core | Internal, app-private |

No location, camera, microphone, contacts, storage or notification permissions.

**Draft Data safety answers. UNKNOWN / VERIFY each against Google's current disclosures** ("Google Mobile Ads SDK:
data disclosure" and the UMP and Play Billing pages on developers.google.com, which could not be fetched from this
environment):

| Data type | Collected | Shared | By | Purpose | Optional? |
|---|---|---|---|---|---|
| Device or other IDs (advertising ID, app set ID) | Yes | Yes (Google) | Mobile Ads SDK, UMP | Advertising, analytics, fraud prevention | Users can reset/delete the ad ID; consent where required |
| Approximate location (from IP) | Yes | Yes (Google) | Mobile Ads SDK | Advertising, fraud prevention | Same |
| App activity: app interactions | Yes | Yes (Google) | Mobile Ads SDK | Advertising, analytics | Same |
| App info and performance: crash logs, diagnostics | Yes | Yes (Google) | Mobile Ads SDK | Analytics, fraud prevention | — |
| Financial info: purchase history | VERIFY (commonly declared as collected, not shared, for Play Billing apps) | No | Play Billing | App functionality (unlocks) | Only when buying |

- Encrypted in transit: **Yes** (the SDKs use HTTPS).
- Deletion: no account exists; game data is deleted by uninstalling. Google-held ad data is managed in the user's
  Google account. You may answer "users can request deletion" only if you provide a contact for it.
- Data is not sold by us. No data collection is required to play.
- Coarse location collection by the ads SDK is explicitly **disabled** in code (`setCoarseLocationCollectionEnabled(false)`);
  IP-based approximate location by Google may still apply (verify).
- Max ad content rating is set to **T** (teen) in code.

## H. AdMob implementation and configuration

- SDK: Google Mobile Ads **Next-Gen** SDK 1.7.0 (`AdsManager.kt`), initialised on a background thread only after
  UMP says ads may be requested; request configuration: max content rating T, coarse location off, your test
  device IDs.
- **Configuration file:** `bellmourn/android/monetization.properties` (central, documented, no secrets):
  `admob.app.id`, `admob.rewarded.id`, `admob.interstitial.id`, `admob.test.device.ids`, `ump.debug.geography`,
  `ump.test.device.hashed.id`, `play.license.key`.
- **Test vs production:** while any of the three AdMob IDs is empty, the build uses Google's official test IDs
  (app `ca-app-pub-3940256099942544~3347511713`, rewarded `ca-app-pub-3940256099942544/5224354917`,
  interstitial `ca-app-pub-3940256099942544/1033173712`) and prints a warning. **The delivered AABs use the test IDs.**
  The developer tools show `TEST ADS` / `LIVE ADS`.
- Loading/caching: one rewarded and one interstitial kept loaded; after a show the next is loaded; failures retry
  after 15 s, 30 s, 60 s … up to 5 minutes. Offline: everything fails quietly; the game is unaffected and offers
  are hidden (buttons say "AD LOADING…" while a load is in flight).
- Rewards: each show carries a one-time token; a reward counts only if the SDK reports the reward for that token and
  the ad then closes; repeated or stale events are ignored; a reward is granted exactly once by the game.
- Audio: the game's WebAudio is muted and suspended while an ad is up and restored after; the game loop holds still.
- Consent: UMP form at launch where required; Settings > PRIVACY OPTIONS appears when UMP says it is required.

## I. Advertisement placement, frequency and rewards

All settings in `bellmourn/js/platform/config.js`.

| Placement | Type | When it is offered | Reward | Cap |
|---|---|---|---|---|
| Revive | Rewarded (optional) | On the "YOU FELL" screen: RISE AGAIN (WATCH AN AD) / END THE RUN | Rise where you fell at 50% health, 2.5 s of invulnerability, nearby foes pushed back | Once per run; never in the tutorial duel |
| Boon reroll | Rewarded (optional) | On a boon offer when no rerolls are left (REROLL · AD) | One more reroll | Once per offer |
| Double mastery | Rewarded (optional) | On the run summary (DOUBLE MASTERY · AD) | The run's whole mastery XP again | Once per summary |
| Between runs | Interstitial | Only after a finished run's summary, before the title loads | — | Max one per **8** finished runs, **15 min** cooldown, not in the first **5 min** after launch, not before **5** runs in total, never in the tutorial; never during play, combat, cinematics or dialogue. Disabled by Remove Ads. |

No banner ads. No ads at launch. Rewarded ads stay available with Remove Ads (disclosed in its description).

## J. Complete in-app purchase catalog, product IDs and suggested prices

All are **one-time, non-consumable ("permanent")** products. Prices are suggestions; Play converts them per country.
The ids are permanent: create them exactly as written.

| Product ID | Name in game | USD | Includes | Overlaps | Content status |
|---|---|---|---|---|---|
| `remove_ads` | Silence the Criers | 2.99 | Removes the between-runs interstitial forever (rewarded ads stay optional) | In `bellmourn_supporter` | Ready |
| `regalia_carmine` | Carmine: The Mourning Bell | 0.99 | Carmine's Regalia: black and gold, ember glow, gold aura and trail | In both bundles | Ready |
| `regalia_vesper` | Vesper: Moonlit | 0.99 | Vesper's Regalia: midnight blue and silver, pale blue glow | In both bundles | Ready |
| `regalia_bram` | Bram: Foundry-Fire | 0.99 | Bram's Regalia: molten plates, fire aura and trail | In both bundles | Ready |
| `regalia_ash` | Sister Ash: The Last Lamp | 0.99 | Sister Ash's Regalia: white and gold, golden lamp light | In both bundles | Ready |
| `regalia_kestrel` | Kestrel: Gaol-Breaker | 0.99 | Kestrel's Regalia: violet cloak, ghost-violet blades and trail | In both bundles | Ready |
| `regalia_hollis` | Hollis: The Drowned Choir | 0.99 | Hollis's Regalia: abyss teal, glowing eyes and barnacles | In both bundles | Ready |
| `regalia_wren` | Mother Wren: Hollow Hymn | 0.99 | Mother Wren's Regalia: crimson choir robes, red orb and trail | In both bundles | Ready |
| `regalia_odran` | Odran: Sackcloth and Ember | 0.99 | Odran's Regalia: ash sackcloth, ember censer, eyes and trail | In both bundles | **New: create in Play Console** |
| `regalia_isolde` | Isolde: Midnight Office | 0.99 | Isolde's Regalia: midnight blue robes, silver bell and trail | In both bundles | **New: create in Play Console** |
| `regalia_collection` | The Full Wardrobe | 3.99 | All nine Regalia | Contains all `regalia_*` | Ready |
| `bellmourn_supporter` | Keeper of the Bell | 5.99 | Remove ads + all nine Regalia | Contains everything above | Ready |

Unlocking/use: a bought Regalia is worn at once and can be chosen any time on the warden select screen (the swatch
strip) or in the shop (WEAR IT). Free colours (16) are earned by challenges and shown in the same strip.
Overlaps: entitlements are the union of everything owned; a product whose every part is already owned shows OWNED and
cannot be bought again; a bundle stays buyable when part of it is owned and says "YOU OWN n OF 9" (Play cannot
discount it automatically). Nothing is pay-to-win: Regalia are cosmetic only (verified: looks never touch stats).

## K. Purchase implementation and entitlement behaviour

- Products and localised prices come from Google Play (`queryProductDetailsAsync`). A price in a script the pixel
  font cannot draw falls back to "USD 0.99"-style text.
- Purchase flow: `launchBillingFlow` with the product's one-time offer token. Results:
  PURCHASED → signature check (if the licensing key is set) → granted → acknowledged (retried on every launch until
  done, well inside Google's 3-day limit); PENDING → shown as PENDING, nothing granted until it completes;
  USER_CANCELED → nothing; ITEM_ALREADY_OWNED → restore runs; errors are shown with their code.
- Verification: client-side RSA signature check with the Play licensing key (`play.license.key`). **While that key is
  empty, purchases are accepted unchecked and flagged "unverified" in the developer tools.** Server-side verification
  (Play Developer API) is recommended later; there is no backend today.
- Restore: on every launch and every return to the app, the game asks Google Play for all purchases and replaces
  its list: reinstalling or a new device restores everything on the same Google account; Settings > RESTORE
  PURCHASES and the shop's RESTORE do the same on demand.
- Refunds / revocations: a refunded or revoked purchase disappears from Google Play's list; at the next sync it is no
  longer owned and a Regalia being worn falls back to the warden's own look. (Voided-purchase notifications need a
  backend; not implemented.)
- Duplicates: entitlements are a set (no double grants); a product cannot be bought twice; a buy in progress cannot
  be started again.
- Saves: existing saves are untouched (the wardrobe choice is a new field in the existing save; old saves load as
  before). Ownership is cached separately (`bellmourn.store.v1`) for offline play.
- Apple later: the shop, catalog, entitlements and ad rules are platform-neutral JS; an iOS shell needs only to
  answer the same bridge commands (`billing.products`, `billing.buy`, `billing.restore`, `ads.*`, `consent.*`)
  with StoreKit 2 and the iOS ads/UMP SDKs. Product ids can be reused in App Store Connect.
- **Never simulated in a real build:** simulated purchases exist only on `localhost?dev=1` (web) and as a clearly
  labelled developer overlay in the internal build; the production flavour has no developer tools at all.

## L. Premium content completed and future DLC

| Content | Status |
|---|---|
| 7 Regalia (premium looks with aura, rising motes, own weapon trail) | **Fully implemented** (in the shop) |
| Remove ads | **Fully implemented** |
| 2 bundles | **Fully implemented** |
| 16 free challenge colours (previously promised by challenges but never implemented) | **Fully implemented** (free) |
| All of the above | **Ready for Play Console configuration** (create the 10 ids in J) |
| Five premium Wardens ($0.99 each, collection $2.99): each a new weapon type, combo, two abilities, an ultimate, a look and animations | **Requires development** (not in the shop; no ids created). Estimated per warden: kit + abilities + ult in the simulation, rig/weapon model, balance and tests. |
| Story expansion (an extra act with new areas, foes, bosses, scenes) at ~$4.99 | **Future expansion** (not started) |

## M. Exact configuration values and IDs still needed from you

1. **Package name** confirmation (`com.bledinkstudios.bellmourn`), set in `android/app/build.gradle.kts`.
2. **AdMob app ID**, **rewarded ad unit ID**, **interstitial ad unit ID** → `android/monetization.properties`.
3. **Your test device ID(s)** for AdMob (from logcat) → `admob.test.device.ids`.
4. **Play licensing public key** (Play Console > Monetize with Play > Monetization setup) → `play.license.key`.
5. **Privacy policy URL** → Play Console and `PRIVACY_URL` in `js/game/game.js`.
6. **Support email** and **website** (and `app-ads.txt` on that website for AdMob).
7. **Target audience** and the content rating questionnaire answers (F).
8. **Data safety** answers after checking Google's current SDK disclosures (G).
9. **Final prices** per product (J).
10. Keep the **upload keystore and password** safe (delivered separately). If lost, request an upload key reset in
    Play Console.

## N. Android build instructions and AAB location

Delivered files (latest): `Bellmourn-1.1.0-internal-vc2.aab` (upload this one), `Bellmourn-1.1.0-production-vc2.aab`
(the public variant, same versionCode: upload only one of them; bump the code for the other), and
`Bellmourn-1.1.0-internal.apk` (signed release APK for sideloading with `adb install`; two phones with this APK can
play co-op without Play). `jarsigner` warns that the upload certificate is self-signed and untimestamped: normal for
an upload key. Earlier: 1.0.0 / versionCode 1.

Build it yourself (Linux, macOS or Windows; JDK 17+ and the Android SDK with platform 36):

```sh
cd bellmourn/android
cp keystore.properties.example keystore.properties   # then point it at your upload key and fill the passwords
# edit monetization.properties (AdMob IDs, licensing key) when you have them
# raise VERSION_CODE in gradle.properties for every new upload
./gradlew :app:bundleInternalRelease      # -> app/build/outputs/bundle/internalRelease/app-internal-release.aab
./gradlew :app:bundleProductionRelease    # -> app/build/outputs/bundle/productionRelease/app-production-release.aab
./gradlew :app:assembleInternalDebug      # a debug APK (package ...bellmourn.debug) for quick installs
```

The build copies the game (`index.html`, `js/`, `vendor/`) into the app's assets automatically.

## O. Testing results and known issues

**Tested here (passing):** platform rules and catalog (123 checks: product ids valid, bundles/overlaps, refunds,
every challenge colour has a look, interstitial caps, rewarded caps); run rules (114,349 checks); boons; simulation
invariants; class traits; 158 game modules load; all 29 cutscenes play; every menu screen on a phone-sized touch
layout and a PC layout with real taps, clicks and keys (screens test, including the new boon reroll button);
browser walk-through in simulated mode: shop, buying a Regalia, wearing it, the wardrobe strip, developer tools,
the revive ad (rose at 50% health, offered once), the ad reroll (rerolled, offered once), the double mastery
(120 → 240 XP, once), the interstitial rule; the full-run flow test (a whole run from the title through select, the tutorial duel, the route map, shrines, merchant, death, the summary and back to the title: all checks pass, no console errors);
Android: debug, internal-release and production-release builds compile; merged manifest and permissions inspected;
AAB contains all 163 game files; signature verified with the upload key.

**Not tested (no device or emulator here):** the game running inside the Android WebView; real AdMob test ads;
the UMP form; Play Billing purchases; performance and touch feel on the Samsung S26 Ultra; cutout/safe-area insets;
back-button behaviour; lifecycle (pause/resume); backup/restore.

**Known issues / risks:**
- First on-device run may reveal WebView-specific problems (fix and re-upload with versionCode 2).
- Purchases are unverified until the licensing key is set; no server-side verification.
- Store screenshots were captured from the game in a browser with the touch layout, not from a phone.
- The ad SDK adds `READ_BASIC_PHONE_STATE`, `FOREGROUND_SERVICE`, `WAKE_LOCK`.
- The web version (claude.ai artifact) is unchanged for players: no shop, no ads there (free colours appear).

## P. Remaining release blockers

For **internal testing**: none in the code. You need a Play Console app, an internal testing release with the
internal AAB, and yourself as tester (see the summary below). Purchases need the 10 products created in Play Console.

For **public release**:
1. On-device testing (S26 Ultra and a few other devices) and fixes.
2. Real AdMob IDs (and AdMob app linked to the Play listing), consent messages configured in AdMob (GDPR and US
   states), `app-ads.txt` on your website.
3. Play licensing key set (purchase signature checks).
4. Hosted privacy policy URL (Play Console + in game).
5. Data safety form, content rating questionnaire, target audience, ads declaration completed.
6. Store listing text and images reviewed by you.
7. Production AAB with a higher versionCode than the last internal upload.
8. Optional but recommended: server-side purchase verification.

## Q. All completed code changes and relevant file locations

New:
- `bellmourn/js/platform/{bridge,ads,policy,store,catalog,config,index}.js`: ads, store, consent, developer layer.
- `bellmourn/js/game/looks.js`: the wardrobe (free colours, Regalia).
- `bellmourn/js/ui/store.js`: the shop screen. `bellmourn/js/ui/dev.js`: developer tools.
- `bellmourn/test/platform-test.mjs`: the new rules' tests.
- `bellmourn/android/**`: the Android app (Gradle project, Kotlin sources, manifest, icons, monetization settings).
- `bellmourn/tools/android/icons.js`: renders the launcher and store icons.
- `bellmourn/docs/release/GAME_RELEASE_HANDOFF.md` (this file), `PRIVACY_POLICY.md` (draft).

Changed:
- `js/game/game.js`: looks in hero stats; title SHOP and DEVELOPER entries; settings RESTORE PURCHASES, PRIVACY
  OPTIONS, PRIVACY POLICY; revive offer at death; ad reroll on boon offers; double mastery and the interstitial at
  the end of a run; shop and developer screens; camera for the shop.
- `js/actors/view.js`: the worn look, the Regalia aura, motes and trail.
- `js/ui/select.js`: the wardrobe swatch strip (tap, up/down). `js/ui/boonpick.js`: REROLL · AD.
  `js/ui/summary.js`: DOUBLE MASTERY · AD. `js/ui/index.js`: the new screens.
- `js/engine/ui.js`: currency glyphs ($ € £ ¥ ₹ ₩), underscore, `fontHas`.
- `js/main.js`: platform start-up; the loop holds still during an ad.
- `test/no-assets.mjs`: the Android folder is allowed.

---

## What to do in Google Play Console and AdMob before you can install and test from Google Play

**Google Play Console** (play.google.com/console):
1. Create the app: name *Bellmourn*, Game, Free, accept the declarations.
2. Testing > Internal testing > Create new release. Accept **Play App Signing**. Upload
   `Bellmourn-1.0.0-internal-vc1.aab`, add the release notes, Save, Review, **Roll out**.
3. Internal testing > Testers: create an email list with your Google account; save; copy the **opt-in link**.
4. On the S26 Ultra (signed in with that account): open the opt-in link, accept, then install Bellmourn from Play.
5. Monetize with Play > Products > **In-app products**: create the 10 product ids in J with prices, then **Activate**
   each. (This is possible once a build with the billing permission has been uploaded, which step 2 does.)
6. Settings > **License testing**: add your Google account so your purchases are test purchases (no charge).
7. Monetize with Play > Monetization setup: copy the **licensing key** into `monetization.properties` for the next build.
8. Dashboard: complete whatever "App content" items Play Console marks as required for testing (privacy policy, ads
   declaration, content rating, target audience, Data safety).

**AdMob** (admob.google.com), when you are ready to move from test ads to your own:
1. Add the app (Android; link it to the Play listing once it exists).
2. Create two ad units: **Rewarded** and **Interstitial**.
3. Privacy & messaging: create the **GDPR** (European regulations) and **US state regulations** messages for the app
   (this is what the consent form shows).
4. Add your phone as a **test device**; put the three IDs and your test device ID into `monetization.properties`;
   raise `VERSION_CODE`; rebuild; upload.
5. Publish `app-ads.txt` on your developer website.

Until step 4, the delivered build shows only Google's test ads, which is the correct setup for internal testing.


---

## R. Co-op (version 1.1.0, Phase One of the co-op expansion)

**What it is:** two players, each on their own phone, each playing their own Warden at full strength (their own
movement, attacks, dash, abilities, ultimate, tonics), together in one expedition: **The Lantern Watch**
(Lantern Row: its fights and Mother Tallow). PROPOSAL names.

**How to play:** title > CO-OP > one phone HOST A GAME, the other JOIN A GAME (both on the same Wi-Fi, or the guest on
the host's mobile hotspot). The guest taps the host's game in the list, picks a warden with the arrows, taps READY;
the host taps BEGIN.

**Architecture (implemented):**
- The host's phone runs the one real game (the existing fixed-step simulation, encounters, boss, rewards); the guest
  sends its controls (30/s, presses never lost) and shows the host's world from snapshots (20/s, deltas of every
  entity, projectiles, hazards, zones and events; positions eased between snapshots). Host-authoritative, so the
  two phones cannot drift apart. (`js/net/session.js`, `js/net/codec.js`)
- Transport on Android: the host opens a TCP server and announces it with Network Service Discovery
  (`_bellmourn._tcp`); the guest discovers and connects directly. No server, no internet, no account.
  (`android/.../NetManager.kt`, `js/net/transport.js`). The web build has no co-op (browsers cannot open local
  network connections); developer builds can test co-op between two tabs of one browser.
- Simulation: `world.spawnPartner` (a whole warden driven by network input), foes and bosses choose between both
  wardens with no preference (the existing target logic), projectiles, hazards and melee hit both.
- **Down, not out:** a warden who falls while the other stands is DOWN; standing beside them for 2.5 s raises them at
  40% health. Two raises per area (shared). When both are down the expedition ends. A soft tether keeps the wardens
  within 14 m; the camera frames both.
- Rewards: each player earns mastery for their own warden on their own phone. The single-player run is never
  touched (co-op runs are never saved over it).
- Leaving: either player can leave from the pause menu; if the guest leaves, the host plays on alone; if the host
  leaves, the guest returns to the title.

**Tested:** simulation (33 checks: two wardens vs a pack and the Gaoler, both deal damage and are hunted, the fall,
the raise, raises spent, both falling ends it, the tether, presses used once, single player unchanged, snapshots
mirror the world within 1.5 m and stay small); two browser pages over the developer channel: lobby, start, guest
controls its own warden in the host's world (positions match within a few centimetres), down and raise, the end,
each side's summary, the guest's mastery saved, the single-player run untouched, no errors; the whole single-player
run test still passes.

**Not tested:** two physical phones (NSD discovery, Wi-Fi and hotspot behaviour, latency feel); the Android
transport has only been compiled.

**Not yet built (later phases, see the co-op brief):** boons and events in co-op (boon screens would stop both
players; they are skipped), reconnection after a dropped connection, client-side prediction for the guest's own
warden (on Wi-Fi it should feel close, untested), 3-4 players, a co-op campaign beyond one area, co-op boss
mechanics, adaptive enemies, persistent rivals, destructible scenery. Some delayed boss attacks still aim at the
host's warden (they choose their target when they land, after the targeting swap).

**Privacy note:** co-op sends gameplay state and the chosen warden directly between the two phones on the local
network. Nothing goes to Bledink Studios or any server. Whether Play's Data safety form counts this as "sharing" is
UNKNOWN / VERIFY.
