# 엔터레이더 release 빌드용 ProGuard/R8 규칙
# AdMob(Google Mobile Ads) 권장 유지 규칙
-keep class com.google.android.gms.ads.** { *; }
-dontwarn com.google.android.gms.ads.**

# WebView 페이지가 window.AndroidShare.shareText(...) 로 부르는 메서드가
# R8에서 이름이 바뀌거나 지워지지 않게 유지한다(공유하기 버튼).
-keepclassmembers class * {
    @android.webkit.JavascriptInterface <methods>;
}
