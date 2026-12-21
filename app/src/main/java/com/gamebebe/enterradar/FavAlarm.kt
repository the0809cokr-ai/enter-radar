package com.gamebebe.enterradar

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.Worker
import androidx.work.WorkerParameters
import org.json.JSONArray
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Locale
import java.util.TimeZone
import java.util.concurrent.TimeUnit

/**
 * v1.2.13: 찜한 작품 로컬 알림.
 *
 *  - 찜 목록(일정이 있는 작품만)은 웹 화면(AndroidNotify.syncFavorites)이 넘겨 준 JSON 을
 *    SharedPreferences 에 그대로 보관한다. 서버로 보내는 정보는 없다.
 *  - WorkManager 주기 작업(24시간)이 매일 오전 8:30(KST) 무렵 깨어나, 오늘(D-Day) 또는
 *    내일(D-1) 출시·방영·마감인 찜 작품이 있으면 알림을 하나 띄운다.
 *  - 알림 권한(POST_NOTIFICATIONS, Android 13+)은 사용자가 일정이 있는 작품을 처음 찜할 때
 *    화면 쪽에서 자연스럽게 요청한다. 거절해도 찜 기능은 그대로 동작한다.
 */
object FavAlarm {
    const val PREFS = "fav_notify_store"
    const val KEY_FAVS = "favorites_json"
    const val CHANNEL_ID = "fav_dday"
    const val WORK_NAME = "fav_daily_dday_check"

    private const val REMIND_HOUR = 8
    private const val REMIND_MINUTE = 30
    private const val NOTIFY_ID = 8301

    private val KST: TimeZone = TimeZone.getTimeZone("Asia/Seoul")

    /** 알림 채널을 만든다(Android 8+). 이미 있으면 그대로 둔다. */
    fun ensureChannel(context: Context) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val nm = context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
            if (nm.getNotificationChannel(CHANNEL_ID) == null) {
                val channel = NotificationChannel(
                    CHANNEL_ID,
                    "찜한 작품 일정 알림",
                    NotificationManager.IMPORTANCE_DEFAULT
                ).apply {
                    description = "찜한 작품이 나오는 전날(D-1)과 당일(D-Day) 오전 8시 30분에 알려드려요."
                }
                nm.createNotificationChannel(channel)
            }
        }
    }

    /** 웹 화면이 넘겨 준 찜 목록 JSON 을 기기에 저장한다. */
    fun saveFavorites(context: Context, json: String) {
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .edit()
            .putString(KEY_FAVS, json)
            .apply()
    }

    fun loadFavorites(context: Context): JSONArray {
        val raw = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .getString(KEY_FAVS, "[]") ?: "[]"
        return try {
            JSONArray(raw)
        } catch (e: Exception) {
            JSONArray()
        }
    }

    /**
     * 매일 08:30(KST) 주기 작업을 예약한다.
     * 이미 예약돼 있으면 KEEP 이라 원래의 다음 실행 시각을 그대로 둔다.
     */
    fun schedule(context: Context) {
        try {
            val now = Calendar.getInstance(KST)
            val next = (now.clone() as Calendar).apply {
                set(Calendar.HOUR_OF_DAY, REMIND_HOUR)
                set(Calendar.MINUTE, REMIND_MINUTE)
                set(Calendar.SECOND, 0)
                set(Calendar.MILLISECOND, 0)
                if (!after(now)) add(Calendar.DAY_OF_YEAR, 1)
            }
            val delayMs = next.timeInMillis - now.timeInMillis
            val request = PeriodicWorkRequestBuilder<FavDdayWorker>(24, TimeUnit.HOURS)
                .setInitialDelay(delayMs, TimeUnit.MILLISECONDS)
                .build()
            WorkManager.getInstance(context)
                .enqueueUniquePeriodicWork(WORK_NAME, ExistingPeriodicWorkPolicy.KEEP, request)
        } catch (e: Exception) {
            // WorkManager 를 쓸 수 없는 환경이어도 앱은 정상 동작해야 한다
        }
    }

    /** 알림을 지금 띄울 수 있는지(권한 + 시스템 알림 켜짐). */
    fun canNotify(context: Context): Boolean {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU &&
            ContextCompat.checkSelfPermission(context, Manifest.permission.POST_NOTIFICATIONS) !=
            PackageManager.PERMISSION_GRANTED
        ) {
            return false
        }
        return NotificationManagerCompat.from(context).areNotificationsEnabled()
    }

    private fun dayString(calendar: Calendar): String =
        SimpleDateFormat("yyyy-MM-dd", Locale.US).apply { timeZone = KST }.format(calendar.time)

    /** v1.2.16: "에픽 무료 — 그레이브야드 키퍼, …" 처럼 앞부분이 짧은 수식어면 뒤의 작품 이름을 붙여 알림 문구가 무엇인지 알 수 있게 한다. */
    private fun shortTitle(title: String): String {
        val parts = title.split(" — ")
        val head = parts[0].trim()
        val tail = if (parts.size > 1) parts[1].split(",")[0].trim() else ""
        if (tail.isNotEmpty() && (head == "에픽 무료" || head == "무료" || head == "신작")) return "$head $tail"
        return head
    }

    /**
     * 오늘·내일 기준으로 알림 문구를 만들고, 해당 찜 작품이 있으면 알림을 띄운다.
     * 없으면 아무 것도 하지 않고, 어제 남은 알림만 정리한다.
     */
    fun notifyDday(context: Context) {
        ensureChannel(context)
        if (!canNotify(context)) return

        val favs = loadFavorites(context)
        val todayCal = Calendar.getInstance(KST)
        val tomorrowCal = (todayCal.clone() as Calendar).apply { add(Calendar.DAY_OF_YEAR, 1) }
        val today = dayString(todayCal)
        val tomorrow = dayString(tomorrowCal)

        val todayLines = ArrayList<String>()
        val tomorrowLines = ArrayList<String>()

        for (i in 0 until favs.length()) {
            val o = favs.optJSONObject(i) ?: continue
            val title = shortTitle(o.optString("title", ""))
            if (title.isEmpty()) continue
            val start = o.optString("eventDate", "").trim()
            val end = o.optString("eventEnd", "").trim()
            val label = o.optString("eventLabel", "").trim().let { if (it.startsWith("—")) "" else it }
            val suffix = if (label.isNotEmpty()) " — $label" else ""

            when {
                start == today -> todayLines.add("오늘 · $title$suffix")
                start == tomorrow -> tomorrowLines.add("내일 · $title$suffix")
                end == today -> todayLines.add("오늘 마감 · $title$suffix")
                end == tomorrow -> tomorrowLines.add("내일 마감 · $title$suffix")
            }
        }

        val lines = todayLines + tomorrowLines
        val nm = NotificationManagerCompat.from(context)
        if (lines.isEmpty()) {
            // 어제 알림이 남아 있으면 치운다
            nm.cancel(NOTIFY_ID)
            return
        }

        val first = lines[0]
        val summary = if (lines.size == 1) first else "$first 외 ${lines.size - 1}건"
        val big = lines.joinToString("\n") { "• $it" }

        val intent = Intent(context, MainActivity::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_NEW_TASK or
                Intent.FLAG_ACTIVITY_CLEAR_TOP or
                Intent.FLAG_ACTIVITY_SINGLE_TOP
        }
        val pendingIntent = PendingIntent.getActivity(
            context,
            0,
            intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )

        val notification = NotificationCompat.Builder(context, CHANNEL_ID)
            .setSmallIcon(R.drawable.ic_stat_fav)
            .setColor(0xFFE9B949.toInt())
            .setContentTitle("찜한 작품 일정 알림")
            .setContentText(summary)
            .setStyle(NotificationCompat.BigTextStyle().bigText(big))
            .setPriority(NotificationCompat.PRIORITY_DEFAULT)
            .setAutoCancel(true)
            .setContentIntent(pendingIntent)
            .build()

        try {
            nm.notify(NOTIFY_ID, notification)
        } catch (e: SecurityException) {
            // 권한이 그 사이에 꺼진 경우 — 다음 날 다시 시도한다
        }
    }
}

/** WorkManager 주기 작업(매일 08:30 KST). */
class FavDdayWorker(
    appContext: Context,
    params: WorkerParameters
) : Worker(appContext, params) {
    override fun doWork(): Result {
        return try {
            FavAlarm.notifyDday(applicationContext)
            Result.success()
        } catch (e: Exception) {
            Result.success()
        }
    }
}
