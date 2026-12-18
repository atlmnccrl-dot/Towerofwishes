# Notifications (Android, local only)

## What the game really has (audit, December 2026)

| Mechanic | In the game? | Alert? |
|---|---|---|
| Lives / energy / stamina | No | — |
| Offline earnings | No | — |
| Timed upgrades or builds | No (the Bell Tower upgrades are disabled, and were never timed) | — |
| Claimable timed rewards | No: challenges and unlocks are granted the moment they are earned, in play | — |
| **The Tolling** (daily.js): a new seed, route and curse at local midnight; a streak of days in a row | Yes | **Yes**: play reminder, priority 2 |
| **A run left mid-way** (CONTINUE RUN) | Yes | **Yes**: play reminder, priority 1 (the lesser one) |
| Boss Rush, expeditions, challenges, codex | Yes, but nothing in them changes with time | No |
| Store purchases (pending payments), co-op sessions | Yes, but they depend on Google Play or another player | No. A pending purchase that completes later would need **push** (server work): optional, not built |

There is nothing for the progress-and-rewards category. The manager supports it (an 8-hour gap at least), but its
switch stays hidden until the game has an alert for it.

## How it works

- `js/game/reminders.js` (pure) lists the alerts the phone can predict, each with the window in which it is true:
  the Tolling for each of the next three days not yet played (only after the player has finished a Tolling run),
  and the saved run. The game hands the list to the app whenever it changes (`notify.plan`).
- `android/.../NotifyPolicy.kt` (pure Kotlin) holds the rules:
  - one cooldown across all alerts: 12 h, or at least 8 h for a progress alert;
  - two at most in any rolling 24 h;
  - quiet hours 21:00–09:00 local; an alert pushed past them is sent only if it is still true;
  - a reminder waits 12 h after the game was last on screen;
  - reminders stop after two unanswered, and start again when the player opens the game;
  - never the same alert twice;
  - when several alerts are ready, only the most useful one is sent;
  - missed alerts never bunch up.
- `android/.../Notifier.kt` + `NotifyReceiver`:
  - Nothing is scheduled while the game is open. Leaving the game sets one inexact alarm (no exact-alarm permission).
  - When the alarm goes, the rules are asked again before anything is shown.
  - Opening the game cancels the alarm and clears the alert from the shade.
  - Restarts, clock changes, time-zone changes and app updates set the alarm again.
- Permission is asked in context, on the summary of a Tolling run ("REMIND ME TOMORROW" / "NO").
  - It is never asked at launch.
  - The offer shows at most twice, and never again once answered.
  - A refusal is final; the settings switch then opens Android's own notification settings instead of asking again.
- SETTINGS has two switches: NOTIFICATIONS (the master) and PLAY REMINDERS. Turning one off cancels its pending
  alert and its alert in the shade.
- A tap opens the game:
  - on THE TOLLING item;
  - on CONTINUE RUN if a run is still saved;
  - otherwise on the title as usual.
  - Nothing starts by itself.

Copy (PROPOSAL, for the author):
- "The Tolling — A new descent is cast for today. Its curse: The Hungry Dark. Your streak: 3 days." (the curse and
  the streak are the day's real ones)
- "Bellmourn — Your run waits where you left it: Act II, Beyond The Walls."

## Tested here

- `NotifyPolicyTest.kt`: 16 JVM tests of the rules (`./gradlew testInternalDebugUnitTest`).
- `test/reminders-test.mjs`: 25 checks of what is planned.
- `test/notify-browser.js`: 29 checks of the game flow against a stand-in bridge.
- The debug APK builds, and lint finds no errors.

## Still needs a real phone (not tested)

Use an internal build. Its DEVELOPER menu has a NOTIFY page with these tools:
- FAST: 12 h becomes 12 s
- QUIET NOW: quiet hours for the next 2 minutes
- ALERT IN 15 S
- TWO AT ONCE
- STALE ALERT
- RESET HISTORY
- REAL PLAN
- OFFER AGAIN

1. Leave the app and lock the screen with FAST on and ALERT IN 15 S set: the alert arrives (inexact, so within a
   few minutes under Doze).
2. Tap it: the game opens on THE TOLLING.
3. Deny the permission (Android 13+): no alert, and the switch opens Android's settings.
4. Turn PLAY REMINDERS off: no alert.
5. Turn QUIET NOW on, then set ALERT IN 15 S: nothing until the quiet window ends. With STALE ALERT: nothing at all.
6. TWO AT ONCE: only the "better" one; the lesser one comes one (fast) cooldown later.
7. Restart the phone with an alarm pending: it is set again.
8. Test both the real 21:00/09:00 quiet window and a time-zone change.
