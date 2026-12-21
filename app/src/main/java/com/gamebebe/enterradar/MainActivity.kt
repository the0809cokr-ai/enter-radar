package com.gamebebe.enterradar

import android.Manifest
import android.annotation.SuppressLint
import android.content.ActivityNotFoundException
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.CalendarContract
import android.view.View
import android.webkit.JavascriptInterface
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.ImageButton
import android.widget.LinearLayout
import androidx.activity.OnBackPressedCallback
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.ContextCompat
import com.google.android.gms.ads.AdRequest
import com.google.android.gms.ads.AdView
import com.google.android.gms.ads.MobileAds

class MainActivity : AppCompatActivity() {

    private lateinit var webView: WebView
    // v1.2.6: 광고 배너와 × 닫기 버튼을 함께 담는 컨테이너. 접었다 펴는 단위가 이 컨테이너 하나다.
    private lateinit var adContainer: LinearLayout
    private lateinit var adView: AdView
    private lateinit var adCloseBtn: ImageButton
    // 하단 배너를 한 번이라도 요청했는지. 처음 상세를 열 때 크기가 잡힌 뒤에 요청한다.
    private var adRequested = false
    // v1.2.7: 상세 바텀시트가 열려 있는지. 뒤로 가기 콜백의 켜고 끄기를 이 값으로 맞춘다.
    private var isDetailOpen = false
    // v1.2.14: 새 버전 업데이트 안내 창이 열려 있는지. 열려 있으면 뒤로 가기가 앱을 끝내지 않고 그 창만 닫는다.
    private var isUpdatePromptOpen = false
    private lateinit var detailBackCallback: OnBackPressedCallback

    // v1.2.13: Android 13+ 알림 권한 요청 창. 허용하든 거절하든 찜 기능은 그대로 동작한다.
    private val notifPermissionLauncher = registerForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { _granted -> }

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        // v1.2.13: 찜한 작품 알림 채널을 만들고 매일 08:30(KST) 주기 작업을 예약해 둔다.
        //          (이미 예약돼 있으면 WorkManager KEEP 정책으로 기존 일정을 유지한다.)
        FavAlarm.ensureChannel(this)
        FavAlarm.schedule(this)

        MobileAds.initialize(this) {}
        adContainer = findViewById(R.id.adContainer)
        adView = findViewById(R.id.adView)
        adCloseBtn = findViewById(R.id.adCloseBtn)
        // v1.2.5:  배너는 목록 화면에서 숨겨 두고, 작품 상세를 열 때만 보여 준다.
        //          (광고 요청도 그때 처음 보낸다 — 숨은 0dp 상태로 요청하면 광고가 붙지 않는다.)
        // v1.2.6:  배너와 × 버튼을 함께 담은 adContainer 를 접는 단위로 쓴다.
        adContainer.visibility = View.GONE
        adView.visibility = View.GONE
        // × 를 누르면 광고 묶음이 즉시 접힌다. 다른 작품의 상세를 새로 열면 다시 나타난다.
        adCloseBtn.setOnClickListener {
            adContainer.visibility = View.GONE
        }

        // v1.2.7: 뒤로 가기를 OnBackPressedDispatcher 로 받는다.
        //         targetSdk 36 에서는 override fun onBackPressed() 가 불리지 않고 시스템이 앱을 바로 끈다.
        //         상세가 열려 있는 동안에만 콜백을 켜 두어, 뒤로 가기 버튼·제스처가 100% 상세만 닫는다.
        detailBackCallback = object : OnBackPressedCallback(false) {
            override fun handleOnBackPressed() {
                // v1.2.14: 업데이트 안내 창이 떠 있으면 뒤로 가기는 그 창만 '나중에'로 닫는다(앱 종료 방지)
                if (isUpdatePromptOpen) {
                    isUpdatePromptOpen = false
                    isEnabled = isDetailOpen
                    webView.evaluateJavascript("if(typeof closeUpdatePrompt==='function')closeUpdatePrompt();", null)
                    return
                }
                isDetailOpen = false
                isEnabled = false
                adContainer.visibility = View.GONE
                adView.visibility = View.GONE
                webView.evaluateJavascript("if(typeof closeModal==='function')closeModal();", null)
            }
        }
        onBackPressedDispatcher.addCallback(this, detailBackCallback)

        webView = findViewById(R.id.webView)
        webView.settings.javaScriptEnabled = true
        webView.settings.domStorageEnabled = true
        // 카드 상세의 '공유하기' 버튼이 안드로이드 공유 시트(카톡·문자)를 열 수 있게 한다
        webView.addJavascriptInterface(ShareBridge(), "AndroidShare")
        // 상세 화면의 '캘린더에 추가' 버튼
        webView.addJavascriptInterface(CalendarBridge(), "AndroidCalendar")
        // 상세 바텀시트를 열고 닫을 때 하단 배너를 보이거나 숨긴다
        webView.addJavascriptInterface(AdsBridge(), "AndroidAds")
        // v1.2.13: 찜 목록 동기화와 알림 권한 요청
        webView.addJavascriptInterface(NotifyBridge(), "AndroidNotify")

        webView.webViewClient = object : WebViewClient() {
            override fun shouldOverrideUrlLoading(view: WebView?, request: WebResourceRequest?): Boolean {
                val url = request?.url?.toString() ?: return false
                // v1.2.15: 개인정보처리방침(GitHub Pages) 링크도 외부 브라우저로 연다.
                // WebView 안에서 열리면 돌아올 방법이 없어 뒤로 가기로 앱이 종료됐다.
                if (url.startsWith("https://gamebebe.tistory.com") ||
                    url.startsWith("https://calendar.google.com") ||
                    url.startsWith("https://the0809cokr-ai.github.io/enter-radar/")
                ) {
                    startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
                    return true
                }
                // 웹 주소가 아니면(prompt: 등) 오류 화면을 띄우지 않고 그대로 둔다
                return !(url.startsWith("http://") || url.startsWith("https://"))
            }
        }

        // 로컬 에셋 UI 로드 (외부 data.json과 자동 동기화)
        webView.loadUrl("file:///android_asset/index.html")
    }

    /**
     * v1.2.13: 페이지의 window.AndroidNotify.* — 찜한 작품 알림 통로.
     *  - syncFavorites(json)     : 찜한 작품(일정이 있는 것) 목록 JSON 을 기기에 저장.
     *  - requestPermission()     : Android 13+ POST_NOTIFICATIONS 런타임 권한 요청(이미 허용이면 아무 일 없음).
     *  - permissionGranted()     : 지금 알림을 띄울 수 있는지(권한 + 시스템 알림 켜짐)를 돌려준다.
     * v1.2.14: 새 버전 자동 업데이트 안내 통로.
     *  - getVersionCode()        : 설치된 앱의 versionCode.
     *  - openPlayStore()         : Play 스토어의 오늘뭐봐 상세 화면으로 이동(없으면 웹 주소로 폴백).
     *  - setUpdatePromptOpen(b)  : 업데이트 안내 창이 열려 있는지 알려 준다(뒤로 가기 처리용).
     */
    inner class NotifyBridge {
        @JavascriptInterface
        fun syncFavorites(json: String) {
            try {
                FavAlarm.saveFavorites(applicationContext, json)
            } catch (e: Exception) {
                // 저장 실패해도 앱은 그대로 동작한다
            }
            FavAlarm.schedule(applicationContext)
        }

        @JavascriptInterface
        fun requestPermission() {
            runOnUiThread {
                FavAlarm.ensureChannel(this@MainActivity)
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU &&
                    ContextCompat.checkSelfPermission(
                        this@MainActivity,
                        Manifest.permission.POST_NOTIFICATIONS
                    ) != PackageManager.PERMISSION_GRANTED
                ) {
                    try {
                        notifPermissionLauncher.launch(Manifest.permission.POST_NOTIFICATIONS)
                    } catch (e: Exception) {
                        // 요청 창을 띄울 수 없어도 찜은 그대로 유지된다
                    }
                }
            }
        }

        @JavascriptInterface
        fun permissionGranted(): Boolean = FavAlarm.canNotify(this@MainActivity)

        @JavascriptInterface
        fun getVersionCode(): Int = try {
            BuildConfig.VERSION_CODE
        } catch (e: Exception) {
            0
        }

        @JavascriptInterface
        fun openPlayStore() {
            runOnUiThread {
                val pkg = "com.gamebebe.enterradar"
                try {
                    startActivity(Intent(Intent.ACTION_VIEW, Uri.parse("market://details?id=$pkg")))
                } catch (e: ActivityNotFoundException) {
                    // Play 스토어 앱이 없는 기기 → 브라우저로 플레이 스토어 웹 페이지를 연다
                    try {
                        startActivity(
                            Intent(
                                Intent.ACTION_VIEW,
                                Uri.parse("https://play.google.com/store/apps/details?id=$pkg")
                            )
                        )
                    } catch (e2: Exception) {
                        // 열 수 있는 스토어·브라우저가 없으면 아무 것도 하지 않는다
                    }
                } catch (e: Exception) {
                    // 예기치 못한 오류에도 앱은 그대로 동작한다
                }
            }
        }

        @JavascriptInterface
        fun setUpdatePromptOpen(open: Boolean) {
            runOnUiThread {
                isUpdatePromptOpen = open
                detailBackCallback.isEnabled = open || isDetailOpen
            }
        }
    }

    /**
     * 페이지의 window.AndroidAds.setDetailAdVisible(true/false) — 하단 배너 표시 제어.
     *  - true  : 상세 바텀시트를 열 때. × 로 접어 둔 상태여도 다시 펴고, 처음이면 광고를 요청한다.
     *  - false : 시트를 닫거나 뒤로 가기로 목록에 돌아왔을 때.
     */
    inner class AdsBridge {
        @JavascriptInterface
        fun setDetailAdVisible(visible: Boolean) {
            runOnUiThread {
                // v1.2.7: 상세가 열리고 닫히는 지점에서 뒤로 가기 콜백을 함께 켜고 끈다.
                isDetailOpen = visible
                detailBackCallback.isEnabled = visible || isUpdatePromptOpen
                if (visible) {
                    // 크기가 잡힌 뒤에 보여 주고, 첫 요청은 이때 보낸다
                    adContainer.visibility = View.VISIBLE
                    adView.visibility = View.VISIBLE
                    if (!adRequested) {
                        adRequested = true
                        adView.loadAd(AdRequest.Builder().build())
                    }
                } else {
                    adContainer.visibility = View.GONE
                    adView.visibility = View.GONE
                }
            }
        }
    }

    /** 페이지의 window.AndroidShare.shareText(제목, 본문) → Intent.ACTION_SEND */
    inner class ShareBridge {
        @JavascriptInterface
        fun shareText(subject: String, body: String) {
            runOnUiThread {
                val send = Intent(Intent.ACTION_SEND).apply {
                    type = "text/plain"
                    putExtra(Intent.EXTRA_SUBJECT, subject)
                    putExtra(Intent.EXTRA_TEXT, body)
                }
                startActivity(Intent.createChooser(send, "일정 공유"))
            }
        }
    }

    /**
     * 페이지의 window.AndroidCalendar.* — 일정을 폰 캘린더에 넣는 통로.
     *  - addEvent(...)  : 캘린더 앱 '새 일정' 화면에 제목·날짜·장소를 채워 연다(권한 불필요).
     *  - openUrl(url)   : 구글 캘린더 웹 등 외부 주소를 기본 브라우저로 연다.
     */
    inner class CalendarBridge {
        @JavascriptInterface
        fun addEvent(
            title: String,
            details: String,
            location: String,
            startMs: Long,
            endMs: Long,
            allDay: Boolean
        ): Boolean {
            runOnUiThread {
                val insert = Intent(Intent.ACTION_INSERT).apply {
                    data = CalendarContract.Events.CONTENT_URI
                    putExtra(CalendarContract.Events.TITLE, title)
                    putExtra(CalendarContract.Events.DESCRIPTION, details)
                    putExtra(CalendarContract.Events.EVENT_LOCATION, location)
                    putExtra(CalendarContract.EXTRA_EVENT_BEGIN_TIME, startMs)
                    putExtra(CalendarContract.EXTRA_EVENT_END_TIME, endMs)
                    putExtra(CalendarContract.EXTRA_EVENT_ALL_DAY, allDay)
                }
                try {
                    startActivity(insert)
                } catch (e: Exception) {
                    // 캘린더 앱이 없으면 구글 캘린더 웹의 새 일정 화면으로 보낸다
                    openUrlNow(fallbackGoogleUrl(title, details, location, startMs, endMs))
                }
            }
            // 캘린더 앱 호출은 위 UI 스레드에서 처리하고, 페이지에는 '열었다'로 답한다
            return true
        }

        @JavascriptInterface
        fun openUrl(url: String): Boolean {
            if (!url.startsWith("http://") && !url.startsWith("https://")) return false
            runOnUiThread { openUrlNow(url) }
            return true
        }

        private fun fallbackGoogleUrl(
            title: String,
            details: String,
            location: String,
            startMs: Long,
            endMs: Long
        ): String {
            fun ymd(ms: Long): String {
                val d = java.util.Calendar.getInstance(java.util.TimeZone.getTimeZone("UTC"))
                d.timeInMillis = ms
                return String.format(
                    "%04d%02d%02d",
                    d.get(java.util.Calendar.YEAR),
                    d.get(java.util.Calendar.MONTH) + 1,
                    d.get(java.util.Calendar.DAY_OF_MONTH)
                )
            }
            return "https://calendar.google.com/calendar/render?action=TEMPLATE" +
                "&text=" + Uri.encode(title) +
                "&dates=" + ymd(startMs) + "/" + ymd(endMs) +
                "&details=" + Uri.encode(details) +
                "&location=" + Uri.encode(location)
        }

        private fun openUrlNow(url: String) {
            try {
                startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
            } catch (e: Exception) {
                // 열 수 있는 브라우저가 없으면 아무 것도 하지 않는다
            }
        }
    }
}
