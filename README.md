# 엔터레이더 (Enter Radar)

게임·영화·드라마 소식을 한 화면에서 골라 보는 안드로이드 앱입니다. 앱 안의 화면은 로컬 웹
에셋(`app/src/main/assets/`)으로 그려지고, 광고는 AdMob 배너(테스트 ID)로 붙어 있습니다.

## APK 받기

빌드된 테스트 APK를 저장소에 함께 두었습니다. 폰 브라우저에서 아래 주소를 열면 바로
내려받아 설치할 수 있습니다(로그인 필요 없음).

```
https://raw.githubusercontent.com/the0809cokr-ai/enter-radar/main/builds/enter-radar-1.0.0-debug.apk
```

## 구조

```
app/                      안드로이드 앱 (Kotlin, AGP 8.5.2, compileSdk 34)
  src/main/assets/        앱 화면(HTML/CSS/JS) + 작품 이미지
  src/main/java/...       WebView 를 띄우는 MainActivity
docs/data.json            앱이 읽는 목록 데이터(JSON)
.github/workflows/        푸시할 때마다 APK/AAB 를 만드는 GitHub Actions
```

## 빌드

`main` 브랜치에 푸시하면 GitHub Actions 가 자동으로 빌드합니다.

- APK: `gradle assembleDebug`
- AAB: `gradle bundleRelease`

빌드 결과는 저장소의 **Actions** 탭 → 실행 → Artifacts 의 `enter-radar-builds`
(zip) 안에 들어 있습니다.

## 목록 데이터

`docs/data.json` 은 앱이 보여 줄 작품 목록의 원본 데이터입니다. 지금 빌드된 앱은 화면
에셋(`app/src/main/assets/index.html`)에 목록을 함께 담아 오프라인에서도 뜨고, 이 JSON
을 앱이 직접 받아 오는 연동은 다음 단계로 남겨 두었습니다. raw 주소는 아래와 같습니다.

```
https://raw.githubusercontent.com/the0809cokr-ai/enter-radar/main/docs/data.json
```

## 광고

`AndroidManifest.xml` 과 `activity_main.xml` 의 AdMob ID 는 구글 공식 **테스트 ID** 입니다.
출시 전에 본인 AdMob ID 로 바꿔 주세요.

## 개인정보

이 앱은 로그인도, 개인정보 수집도 하지 않습니다. 화면에서 고른 작품·찜 목록은 기기
안에만 저장되고 서버로 보내지 않습니다.
