# 엔터레이더 release 빌드용 ProGuard/R8 규칙
# AdMob(Google Mobile Ads) 권장 유지 규칙
-keep class com.google.android.gms.ads.** { *; }
-dontwarn com.google.android.gms.ads.**

# WebView에서 JavaScript 인터페이스를 쓰지 않으므로 추가 규칙 없음
