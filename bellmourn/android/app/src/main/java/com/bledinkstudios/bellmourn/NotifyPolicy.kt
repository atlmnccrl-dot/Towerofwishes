package com.bledinkstudios.bellmourn

/**
 * The notification rules, with no Android in them so they run in plain JVM unit tests (app/src/test).
 *
 * The game (js/game/reminders.js) hands the app a short list of alerts it can predict on the device: each one with
 * the window in which it is still true (from..until). These rules pick the one alert, if any, that may go out next:
 *  - one cooldown across every kind of alert: 12 hours after the last one; 8 hours for a progress/reward alert
 *    (the only kind allowed to come sooner), never less;
 *  - at most two in any rolling 24 hours;
 *  - none in quiet hours (21:00-09:00 local by default); an alert pushed past them goes out only if it is still
 *    true then (until), otherwise it is dropped;
 *  - a play reminder waits 12 hours after the game was last on screen (the player knows what is there); any other
 *    alert waits at least 10 minutes (an ad or a quick switch to another app is not leaving);
 *  - play reminders stop after two that went unanswered, until the player comes back (Notifier resets the count);
 *  - an alert that already went out never goes out again (by key);
 *  - several alerts ready at about the same time: only the most useful (highest priority) goes; the rest wait their
 *    turn behind the cooldown, and are dropped if they stop being true meanwhile. Missed alerts never bunch up: at
 *    most one goes out per wake, and the cooldown counts from it.
 */
data class Alert(
    val key: String, val cat: String, val priority: Int, val from: Long, val until: Long,
    val title: String, val body: String, val open: String,
)

data class NotifySettings(
    val master: Boolean = false,   // off until the player says yes, in the game, after playing the thing it is about
    val progress: Boolean = true,
    val play: Boolean = true,
    val quietFrom: Int = 21 * 60,  // minutes after local midnight
    val quietTo: Int = 9 * 60,
    val scale: Double = 1.0,       // developer builds only: shrinks every duration (hours -> seconds) to test on a phone
)

data class NotifyHistory(
    val fired: List<Long> = emptyList(),   // when alerts went out (the last few)
    val keys: List<String> = emptyList(),  // which alerts went out (the last few): never the same one twice
    val playUnanswered: Int = 0,           // play reminders sent since the player last opened the game
    val lastSeen: Long = 0L,               // when the game was last on screen
)

data class Pick(val at: Long, val alert: Alert)

object NotifyPolicy {
    const val MINUTE = 60_000L
    const val HOUR = 60 * MINUTE
    const val GAP = 12 * HOUR
    const val USEFUL_GAP = 8 * HOUR
    const val WINDOW = 24 * HOUR
    const val LEFT_GRACE = 10 * MINUTE
    const val CAP = 2
    const val MAX_UNANSWERED = 2
    const val PROGRESS = "progress"
    const val PLAY = "play"

    fun gapFor(cat: String, s: NotifySettings): Long = scaled(if (cat == PROGRESS) USEFUL_GAP else GAP, s)
    private fun scaled(ms: Long, s: NotifySettings): Long = maxOf(1000L, (ms * s.scale).toLong())

    fun enabled(cat: String, s: NotifySettings): Boolean = s.master && when (cat) { PROGRESS -> s.progress; PLAY -> s.play; else -> false }

    fun inQuiet(minuteOfDay: Int, s: NotifySettings): Boolean = when {
        s.quietFrom == s.quietTo -> false
        s.quietFrom > s.quietTo -> minuteOfDay >= s.quietFrom || minuteOfDay < s.quietTo // across midnight
        else -> minuteOfDay >= s.quietFrom && minuteOfDay < s.quietTo
    }

    /** The first moment at or after t that is outside quiet hours (minute steps; a day at most). */
    fun leaveQuiet(t: Long, s: NotifySettings, minuteOfDay: (Long) -> Int): Long {
        var x = t; var n = 0
        while (inQuiet(minuteOfDay(x), s) && n++ < 24 * 60) x = x - Math.floorMod(x, MINUTE) + MINUTE
        return x
    }

    /** The earliest moment the cooldown and the daily cap allow anything of this category. */
    fun openAt(now: Long, cat: String, s: NotifySettings, h: NotifyHistory): Long {
        val fired = h.fired.sorted()
        var t = now
        if (h.lastSeen > 0) t = maxOf(t, h.lastSeen + if (cat == PLAY) scaled(GAP, s) else scaled(LEFT_GRACE, s))
        if (fired.isNotEmpty()) t = maxOf(t, fired.last() + gapFor(cat, s))
        if (fired.size >= CAP) t = maxOf(t, fired[fired.size - CAP] + scaled(WINDOW, s))
        return t
    }

    fun eligible(a: Alert, s: NotifySettings, h: NotifyHistory): Boolean =
        enabled(a.cat, s) && a.key !in h.keys && a.until > a.from &&
            !(a.cat == PLAY && h.playUnanswered >= MAX_UNANSWERED)

    /** The next alert to send and when, or null when nothing may or should go out. */
    fun next(now: Long, alerts: List<Alert>, s: NotifySettings, h: NotifyHistory, minuteOfDay: (Long) -> Int): Pick? {
        if (!s.master) return null
        val picks = alerts.filter { eligible(it, s, h) }.mapNotNull { a ->
            val t = leaveQuiet(maxOf(openAt(now, a.cat, s, h), a.from), s, minuteOfDay)
            if (t < a.until) Pick(t, a) else null // no longer true by the time it could go out: dropped
        }
        if (picks.isEmpty()) return null
        val first = picks.minOf { it.at }
        // whatever is ready within one cooldown of the first: sending a lesser one now would hold the better one back
        val horizon = first + gapFor(picks.filter { it.at == first }.maxByOrNull { it.alert.priority }!!.alert.cat, s)
        return picks.filter { it.at < horizon }.sortedWith(compareByDescending<Pick> { it.alert.priority }.thenBy { it.at }).first()
    }

    /** What the history becomes once an alert goes out at t. */
    fun record(h: NotifyHistory, a: Alert, t: Long): NotifyHistory = h.copy(
        fired = (h.fired + t).sorted().takeLast(8),
        keys = (h.keys + a.key).takeLast(32),
        playUnanswered = if (a.cat == PLAY) h.playUnanswered + 1 else h.playUnanswered,
    )

    /** The game is (or was until now) on screen: reminders may start again, and wait their time from now. */
    fun returned(h: NotifyHistory, now: Long): NotifyHistory = h.copy(playUnanswered = 0, lastSeen = now)
}
