package com.bledinkstudios.bellmourn

import android.Manifest
import android.app.AlarmManager
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import org.json.JSONArray
import org.json.JSONObject
import java.util.Calendar

/**
 * Local notifications: the alerts the game can predict on the phone (js/game/reminders.js), sent by the rules in
 * NotifyPolicy. Nothing here uses the network or a server: an alert that would need live data is not sent at all.
 *
 * - The game hands its list of alerts over whenever it changes (notify.plan); nothing is scheduled while the game
 *   is open. When the game leaves the screen, the one next alert is set as an alarm (AlarmManager, inexact: no
 *   exact-alarm permission). When the alarm goes, the rules are asked again with the time it really is (settings,
 *   quiet hours, the clock, whether it is still true) before anything is shown; then the next one is set.
 * - Opening the game cancels the alarm and clears our alert from the shade (it has done its job), and lets
 *   reminders start again after two went unanswered.
 * - A tap opens the game on the screen the alert names (MainActivity hands it to the game, which checks it is
 *   still there; otherwise the game opens as usual).
 * - Restarts, clock and time-zone changes and app updates set the alarm again (NotifyReceiver).
 * State lives in the app's own SharedPreferences (never synced anywhere).
 */
class Notifier(context: Context) {
    private val ctx = context.applicationContext
    private val prefs = ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

    companion object {
        const val PREFS = "bm.notify"
        const val CH_PLAY = "reminders"
        const val CH_PROGRESS = "progress"
        const val ACTION_FIRE = "com.bledinkstudios.bellmourn.NOTIFY_FIRE"
        const val EXTRA_OPEN = "bm.notify.open"
        const val EXTRA_KEY = "bm.notify.key"
        const val NOTIF_ID = 7101
        private const val SLACK = 60_000L // an alarm a minute early or late still counts as on time
        /** The game is on screen (MainActivity onStart..onStop): never alert then. */
        @Volatile var foreground = false
        fun minuteOfDay(t: Long): Int = Calendar.getInstance().apply { timeInMillis = t }.let { it.get(Calendar.HOUR_OF_DAY) * 60 + it.get(Calendar.MINUTE) }
    }

    // ---- stored state
    var settings: NotifySettings
        get() = prefs.getString("settings", null)?.let { s -> try { JSONObject(s).let { j ->
            NotifySettings(j.optBoolean("master", false), j.optBoolean("progress", true), j.optBoolean("play", true),
                j.optInt("quietFrom", 21 * 60), j.optInt("quietTo", 9 * 60), if (BuildConfig.DEV_TOOLS) j.optDouble("scale", 1.0) else 1.0) } } catch (e: Exception) { null } } ?: NotifySettings()
        set(v) { prefs.edit().putString("settings", JSONObject().put("master", v.master).put("progress", v.progress).put("play", v.play)
            .put("quietFrom", v.quietFrom).put("quietTo", v.quietTo).put("scale", v.scale).toString()).apply() }

    var history: NotifyHistory
        get() = prefs.getString("history", null)?.let { s -> try { JSONObject(s).let { j ->
            NotifyHistory(longs(j.optJSONArray("fired")), strings(j.optJSONArray("keys")), j.optInt("playUnanswered"), j.optLong("lastSeen")) } } catch (e: Exception) { null } } ?: NotifyHistory()
        set(v) { prefs.edit().putString("history", JSONObject().put("fired", JSONArray(v.fired)).put("keys", JSONArray(v.keys)).put("playUnanswered", v.playUnanswered).put("lastSeen", v.lastSeen).toString()).apply() }

    var alerts: List<Alert>
        get() = prefs.getString("alerts", null)?.let { s -> try { alertsFrom(JSONArray(s)) } catch (e: Exception) { null } } ?: emptyList()
        set(v) { prefs.edit().putString("alerts", JSONArray(v.map { a -> JSONObject().put("key", a.key).put("cat", a.cat).put("priority", a.priority)
            .put("from", a.from).put("until", a.until).put("title", a.title).put("body", a.body).put("open", a.open) }).toString()).apply() }

    /** Whether the player has been asked by the system yet (Android 13+: a denial is final unless they change it in Settings). */
    var asked: Boolean
        get() = prefs.getBoolean("asked", false)
        set(v) { prefs.edit().putBoolean("asked", v).apply() }

    // ---- the game's side (NativeBridge)
    fun permitted(): Boolean = NotificationManagerCompat.from(ctx).areNotificationsEnabled() &&
        (Build.VERSION.SDK_INT < 33 || ContextCompat.checkSelfPermission(ctx, Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED)

    /** granted | default (never asked) | denied (asked, refused, or switched off in the phone's settings) */
    fun permission(): String = when { permitted() -> "granted"; !asked && Build.VERSION.SDK_INT >= 33 -> "default"; else -> "denied" }

    fun status(): JSONObject {
        val s = settings; val h = history; val next = if (foreground) null else pick(System.currentTimeMillis())
        return JSONObject().put("permission", permission()).put("sdk", Build.VERSION.SDK_INT)
            .put("settings", JSONObject().put("master", s.master).put("progress", s.progress).put("play", s.play).put("quietFrom", s.quietFrom).put("quietTo", s.quietTo).put("fast", s.scale < 1.0))
            .put("history", JSONObject().put("fired", JSONArray(h.fired)).put("playUnanswered", h.playUnanswered))
            .put("scheduled", prefs.getLong("scheduledAt", 0L)).put("scheduledKey", prefs.getString("scheduledKey", ""))
            .put("next", next?.let { JSONObject().put("at", it.at).put("key", it.alert.key) } ?: JSONObject.NULL)
    }

    fun setPlan(arr: JSONArray?) { alerts = alertsFrom(arr ?: JSONArray()); if (!foreground) reschedule() }

    /** Settings from the game's menu. A category switched off takes its pending alert, and its alert in the shade, with it. */
    fun update(j: JSONObject) {
        val s = settings
        settings = s.copy(master = j.optBoolean("master", s.master), progress = j.optBoolean("progress", s.progress), play = j.optBoolean("play", s.play))
        val now = settings; val shown = prefs.getString("shownCat", "") ?: ""
        if (shown.isNotEmpty() && !NotifyPolicy.enabled(shown, now)) NotificationManagerCompat.from(ctx).cancel(NOTIF_ID)
        if (!foreground) reschedule() else cancelAlarm()
    }

    // ---- the app's life
    fun appStarted() {
        foreground = true; cancelAlarm()
        NotificationManagerCompat.from(ctx).cancel(NOTIF_ID); prefs.edit().remove("shownCat").apply()
        history = NotifyPolicy.returned(history, System.currentTimeMillis())
    }
    fun appStopped() { foreground = false; history = NotifyPolicy.returned(history, System.currentTimeMillis()); reschedule() }

    // ---- scheduling
    fun pick(now: Long): Pick? = NotifyPolicy.next(now, alerts, settings, history, ::minuteOfDay)

    fun reschedule() {
        cancelAlarm()
        if (foreground || !permitted()) return
        val p = pick(System.currentTimeMillis()) ?: return
        val am = ctx.getSystemService(AlarmManager::class.java) ?: return
        am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, p.at, alarmIntent())
        prefs.edit().putLong("scheduledAt", p.at).putString("scheduledKey", p.alert.key).apply()
    }

    private fun cancelAlarm() {
        ctx.getSystemService(AlarmManager::class.java)?.cancel(alarmIntent())
        prefs.edit().remove("scheduledAt").remove("scheduledKey").apply()
    }

    /** The alarm went: ask the rules again, now, and show the alert only if it still stands. */
    fun onAlarm() {
        if (foreground) return // the game is open: it sets the next one when it leaves
        val now = System.currentTimeMillis()
        val p = pick(now)
        if (p == null || !permitted()) { cancelAlarm(); return }
        if (p.at > now + SLACK) { reschedule(); return } // moved (quiet hours, settings, a new plan): set it again
        show(p.alert)
        history = NotifyPolicy.record(history, p.alert, now)
        reschedule()
    }

    private fun show(a: Alert) {
        val nm = ctx.getSystemService(NotificationManager::class.java)
        val channel = if (a.cat == NotifyPolicy.PROGRESS) CH_PROGRESS else CH_PLAY
        if (Build.VERSION.SDK_INT >= 26 && nm != null && nm.getNotificationChannel(channel) == null) {
            val name = if (channel == CH_PROGRESS) "Progress and rewards" else "Play reminders" // PROPOSAL
            nm.createNotificationChannel(NotificationChannel(channel, name, NotificationManager.IMPORTANCE_DEFAULT).apply {
                description = if (channel == CH_PROGRESS) "When something in the game is ready for you." else "The day's Tolling, or a run you left, when there is one." // PROPOSAL
            })
        }
        val open = Intent(ctx, MainActivity::class.java).putExtra(EXTRA_OPEN, a.open).putExtra(EXTRA_KEY, a.key)
            .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP)
        val tap = PendingIntent.getActivity(ctx, 1, open, PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        val n = NotificationCompat.Builder(ctx, channel)
            .setSmallIcon(R.drawable.ic_stat_bell).setColor(0xFFD9A441.toInt())
            .setContentTitle(a.title).setContentText(a.body).setStyle(NotificationCompat.BigTextStyle().bigText(a.body))
            .setContentIntent(tap).setAutoCancel(true).setOnlyAlertOnce(true)
            .setCategory(NotificationCompat.CATEGORY_REMINDER).setPriority(NotificationCompat.PRIORITY_DEFAULT)
            .setTimeoutAfter(maxOf(60_000L, a.until - System.currentTimeMillis())) // gone from the shade once it is no longer true
            .build()
        try { NotificationManagerCompat.from(ctx).notify(NOTIF_ID, n); prefs.edit().putString("shownCat", a.cat).apply() } catch (e: SecurityException) { /* permission withdrawn meanwhile */ }
    }

    private fun alarmIntent(): PendingIntent = PendingIntent.getBroadcast(ctx, 2,
        Intent(ctx, NotifyReceiver::class.java).setAction(ACTION_FIRE), PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)

    // ---- developer builds only (the DEVELOPER menu): short timers and staged cases to test on a phone
    fun debug(j: JSONObject): JSONObject {
        if (!BuildConfig.DEV_TOOLS) return JSONObject().put("ok", false)
        val s = settings
        if (j.has("fast")) settings = s.copy(scale = if (j.optBoolean("fast")) 1.0 / 3600 else 1.0) // 12 hours -> 12 seconds
        if (j.has("quietNow")) { val m = minuteOfDay(System.currentTimeMillis()); settings = settings.copy(quietFrom = if (j.optBoolean("quietNow")) m else 21 * 60, quietTo = if (j.optBoolean("quietNow")) (m + 2) % 1440 else 9 * 60) }
        if (j.optBoolean("reset")) { history = NotifyHistory(); prefs.edit().remove("asked").apply() }
        j.optJSONArray("test")?.let { arr -> // alerts relative to now: {key, cat, priority, in (s), for (s), title, body, open}
            val now = System.currentTimeMillis()
            alerts = (0 until arr.length()).map { i -> arr.getJSONObject(i).let { o ->
                Alert("dev:" + o.optString("key") + ":" + now, o.optString("cat", "play"), o.optInt("priority", 1), now + o.optLong("in") * 1000, now + (o.optLong("in") + o.optLong("for", 600)) * 1000,
                    o.optString("title", "Bellmourn (test)"), o.optString("body", "A test alert."), o.optString("open", "")) } }
        }
        return status()
    }

    private fun alertsFrom(arr: JSONArray): List<Alert> = (0 until arr.length()).mapNotNull { i -> arr.optJSONObject(i)?.let { o ->
        val cat = o.optString("cat"); val key = o.optString("key")
        if (key.isEmpty() || cat !in setOf(NotifyPolicy.PLAY, NotifyPolicy.PROGRESS)) null
        else Alert(key.take(80), cat, o.optInt("priority"), o.optLong("from"), o.optLong("until"), o.optString("title").take(60), o.optString("body").take(200), o.optString("open").take(24))
    } }.take(12)
    private fun longs(a: JSONArray?) = (0 until (a?.length() ?: 0)).map { a!!.getLong(it) }
    private fun strings(a: JSONArray?) = (0 until (a?.length() ?: 0)).map { a!!.getString(it) }
}

/** The alarm, and the moments an alarm is lost or wrong: a restart, the clock or time zone changed, an app update. */
class NotifyReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        val n = Notifier(context)
        when (intent.action) {
            Notifier.ACTION_FIRE -> n.onAlarm()
            else -> if (!Notifier.foreground) n.reschedule()
        }
    }
}
