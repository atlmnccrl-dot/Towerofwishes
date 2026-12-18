package com.bledinkstudios.bellmourn

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.util.Calendar
import java.util.TimeZone

class NotifyPolicyTest {
    private val H = NotifyPolicy.HOUR
    private val zone = TimeZone.getTimeZone("GMT+02:00") // a fixed offset: the tests do not depend on the machine's zone
    private val mod: (Long) -> Int = { t -> Calendar.getInstance(zone).apply { timeInMillis = t }.let { it.get(Calendar.HOUR_OF_DAY) * 60 + it.get(Calendar.MINUTE) } }
    /** 2026-12-18 at hh:mm local */
    private fun at(hh: Int, mm: Int = 0, day: Int = 18): Long = Calendar.getInstance(zone).apply { clear(); set(2026, Calendar.DECEMBER, day, hh, mm, 0) }.timeInMillis
    private val on = NotifySettings(master = true)
    private fun tolling(day: Int, prio: Int = 2) = Alert("tolling:$day", "play", prio, at(0, 0, day), at(0, 0, day + 1), "The Tolling", "x", "daily")
    private fun run(from: Long, until: Long = from + 7 * 24 * H) = Alert("run:1", "play", 1, from, until, "Bellmourn", "x", "run")

    @Test fun offUntilTheMasterSwitch() {
        assertNull(NotifyPolicy.next(at(10), listOf(tolling(18)), NotifySettings(), NotifyHistory(), mod))
    }

    @Test fun readyNowOutsideQuietHoursGoesNow() {
        val p = NotifyPolicy.next(at(10), listOf(tolling(18)), on, NotifyHistory(), mod)!!
        assertEquals(at(10), p.at)
    }

    @Test fun quietHoursDeferToNineInTheMorning() {
        val p = NotifyPolicy.next(at(22), listOf(tolling(19)), on, NotifyHistory(), mod)!!
        assertEquals(at(9, 0, 19), p.at) // the day's Tolling is cast at midnight, told at nine
    }

    @Test fun deferredPastItsTruthIsDropped() {
        // today's Tolling, asked for at 22:00: quiet until 09:00 tomorrow, by which time it is yesterday's: nothing
        assertNull(NotifyPolicy.next(at(22), listOf(tolling(18)), on, NotifyHistory(), mod))
    }

    @Test fun twelveHourCooldownAcrossEverything() {
        val h = NotifyHistory(fired = listOf(at(9)), keys = listOf("tolling:18"))
        val p = NotifyPolicy.next(at(10), listOf(run(at(10))), on, h, mod)!!
        // 21:00 is the first moment the cooldown allows, but that is quiet: the next morning
        assertEquals(at(9, 0, 19), p.at)
    }

    @Test fun usefulAlertsMayComeAfterEightHoursNeverSooner() {
        val reward = Alert("r", "progress", 3, at(10), at(23), "t", "b", "x")
        val h = NotifyHistory(fired = listOf(at(9)))
        assertEquals(at(17), NotifyPolicy.next(at(10), listOf(reward), on, h, mod)!!.at)
        assertTrue(NotifyPolicy.gapFor("progress", on) >= 8 * H)
    }

    @Test fun twoPerRollingDayAtMost() {
        val h = NotifyHistory(fired = listOf(at(9), at(17)), keys = listOf("a", "b"))
        val reward = Alert("r", "progress", 3, at(17), at(12, 0, 20), "t", "b", "x")
        val p = NotifyPolicy.next(at(18), listOf(reward), on, h, mod)!!
        assertTrue("not before 24 hours after the first of the two", p.at >= at(9, 0, 19))
    }

    @Test fun competingAlertsSendOnlyTheMostUseful() {
        val p = NotifyPolicy.next(at(10), listOf(run(at(10)), tolling(18)), on, NotifyHistory(), mod)!!
        assertEquals("tolling:18", p.alert.key)
        // and once it went out, the other waits the whole cooldown (into quiet hours, so the next morning)
        val h = NotifyPolicy.record(NotifyHistory(), p.alert, p.at)
        val q = NotifyPolicy.next(at(10, 1), listOf(run(at(10)), tolling(18)), on, h, mod)!!
        assertEquals("run:1", q.alert.key); assertEquals(at(9, 0, 19), q.at)
    }

    @Test fun aLesserAlertDoesNotJumpAheadOfABetterOneDueSoon() {
        // the run reminder could go at 10:00, the Tolling only at 14:00 (say); the Tolling wins the slot
        val t = Alert("tolling:x", "play", 2, at(14), at(0, 0, 19), "t", "b", "daily")
        assertEquals("tolling:x", NotifyPolicy.next(at(10), listOf(run(at(10)), t), on, NotifyHistory(), mod)!!.alert.key)
    }

    @Test fun neverTheSameAlertTwice() {
        val h = NotifyHistory(keys = listOf("tolling:18"))
        assertNull(NotifyPolicy.next(at(10), listOf(tolling(18)), on, h, mod))
    }

    @Test fun remindersStopAfterTwoUnansweredAndResumeOnReturn() {
        var h = NotifyHistory()
        h = NotifyPolicy.record(h, tolling(18), at(9)); h = NotifyPolicy.record(h, tolling(19), at(9, 0, 19))
        assertNull(NotifyPolicy.next(at(10, 0, 20), listOf(tolling(20)), on, h, mod))
        // a progress alert is not a reminder: it still goes
        val reward = Alert("r", "progress", 3, at(10, 0, 20), at(20, 0, 20), "t", "b", "x")
        assertNotNull(NotifyPolicy.next(at(10, 0, 20), listOf(reward), on, h, mod))
        h = NotifyPolicy.returned(h, at(22, 0, 19))
        assertNotNull(NotifyPolicy.next(at(10, 0, 20), listOf(tolling(20)), on, h, mod))
    }

    @Test fun aReminderWaitsTwelveHoursAfterThePlayerLeftTheGame() {
        val h = NotifyPolicy.returned(NotifyHistory(), at(10)) // closed the game at 10:00, today's Tolling unplayed
        assertNull(NotifyPolicy.next(at(10), listOf(tolling(18)), on, h, mod)) // 22:00 is quiet, then it is tomorrow
        assertEquals(at(9, 0, 19), NotifyPolicy.next(at(10), listOf(tolling(19)), on, h, mod)!!.at)
        // anything else only waits out a short grace (an ad, a quick switch to another app)
        val reward = Alert("r", "progress", 3, at(10), at(20), "t", "b", "x")
        assertEquals(at(10) + NotifyPolicy.LEFT_GRACE, NotifyPolicy.next(at(10), listOf(reward), on, h, mod)!!.at)
    }

    @Test fun aCategoryTurnedOffSendsNothingOfIt() {
        assertNull(NotifyPolicy.next(at(10), listOf(tolling(18)), on.copy(play = false), NotifyHistory(), mod))
    }

    @Test fun missedAlertsDoNotBunchUp() {
        // the phone was off for two days: three Tollings are listed, one goes, and the next waits a full cooldown
        val list = listOf(tolling(18), tolling(19), tolling(20))
        val p = NotifyPolicy.next(at(11, 0, 20), list, on, NotifyHistory(), mod)!!
        assertEquals("tolling:20", p.alert.key) // the stale ones are dropped, not sent late
        val h = NotifyPolicy.record(NotifyHistory(), p.alert, p.at)
        assertNull(NotifyPolicy.next(at(11, 1, 20), list, on, h, mod))
    }

    @Test fun quietHoursCanBeOffOrDaytime() {
        assertTrue(!NotifyPolicy.inQuiet(23 * 60, on.copy(quietFrom = 0, quietTo = 0)))
        assertTrue(NotifyPolicy.inQuiet(13 * 60, on.copy(quietFrom = 12 * 60, quietTo = 14 * 60)))
        assertTrue(NotifyPolicy.inQuiet(8 * 60 + 59, on)); assertTrue(!NotifyPolicy.inQuiet(9 * 60, on)); assertTrue(NotifyPolicy.inQuiet(21 * 60, on))
    }

    @Test fun theDebugScaleShrinksTimersButKeepsTheirShape() {
        val fast = on.copy(scale = 1.0 / 3600, quietFrom = 0, quietTo = 0) // 12 h -> 12 s
        val h = NotifyHistory(fired = listOf(at(10)))
        val p = NotifyPolicy.next(at(10), listOf(run(at(10))), fast, h, mod)!!
        assertEquals(at(10) + 12_000, p.at)
    }
}
