# 오늘뭐봐

게임·영화·드라마 소식을 한 화면에서 골라 보는 안드로이드 앱입니다. 앱 안의 화면은 로컬 웹
에셋(`app/src/main/assets/`)으로 그려지고, 광고는 AdMob 배너로 붙어 있습니다.

## v1.2.14에서 달라진 것

- **새 버전 자동 업데이트 안내 → Play 스토어 직행**: 앱을 켤 때 원격 `docs/data.json` 의
  `latest_app_version_code` 와 설치된 앱의 `versionCode`(`AndroidNotify.getVersionCode()`, `BuildConfig.VERSION_CODE`)를
  비교해 **더 새 버전이 있으면** 골드 테마 안내 창(`새 버전(vX.X.X)이 나왔어요`)을 띄웁니다.
  `지금 업데이트` → `AndroidNotify.openPlayStore()` 로 Play 스토어의 오늘뭐봐 상세 화면(`market://details?id=com.gamebebe.enterradar`,
  스토어 앱이 없으면 `https://play.google.com/store/apps/details?id=com.gamebebe.enterradar`)을 엽니다.
  `나중에` · 바깥을 누름 · 뒤로 가기는 해당 버전을 **오늘 하루**만 닫습니다(다음 날 다시 안내).
- **뒤로 가기 연동**: 안내 창이 떠 있는 동안 뒤로 가기는 앱을 끝내지 않고 안내 창만 닫습니다(`AndroidNotify.setUpdatePromptOpen`).
- **웹·브리지가 없는 환경에서는 표시하지 않음**: `AndroidNotify` 가 없으면 아무 동작도 하지 않습니다.
- 원격 `docs/data.json` v15에 `latest_app_version_code` · `latest_app_version_name` · `latest_app_update_note` 를 추가했습니다.
  **값은 Play 스토어에 실제 게시 완료된 버전만 적습니다**(2026-12-20 현재 `17` / `1.2.13`). 앱 내장 목록도 v15와 동기화했습니다.

## APK 받기

빌드된 릴리스 APK(v1.2.14, 릴리스 키 서명)를 저장소에 함께 두었습니다. 폰 브라우저에서 아래 주소를 열면 바로
내려받아 설치할 수 있습니다(로그인 필요 없음).

```
https://raw.githubusercontent.com/the0809cokr-ai/enter-radar/main/builds/oneulmwobwa-1.2.14.apk
```

## v1.2.13에서 달라진 것

- **찜한 작품 일정 알림 (로컬 알림, 서버 없음)**: 일정이 있는 작품을 찜(❤️)하면 기기 안에만 저장되고,
  WorkManager 주기 작업(24시간)이 매일 오전 8:30(KST) 무렵 깨어나 **오늘(D-Day)·내일(D-1) 출시·방영·마감인 찜 작품**을
  알림으로 알려 줍니다. 알림을 누르면 앱이 바로 열립니다.
- **알림 권한(Android 13+)은 찜할 때 자연스럽게**: 일정이 있는 작품을 처음 찜할 때 `POST_NOTIFICATIONS` 권한을 묻습니다.
  거절해도 찜 기능은 그대로 동작하고, 나중에 시스템 설정에서 허용하면 다음 8:30부터 알림을 받습니다.
- **별도 알림 권한 없이 동작**: 정확한 알람(`SCHEDULE_EXACT_ALARM`) 대신 WorkManager 일일 작업 + 알림 채널(`fav_dday`)을 써서
  Play Console 정책 부담을 만들지 않습니다. 찜 목록은 기기 안 SharedPreferences 에만 있고 서버로 보내지 않습니다.
- 앱 내장 콘텐츠를 원격 `docs/data.json` v14와 동기화했습니다(`docs/data.json` 자체는 그대로).

## v1.2.7에서 달라진 것

- **뒤로 가기가 상세 창을 100% 닫습니다(앱 안 꺼짐)**: `targetSdk 36`에서는 예전 `override fun onBackPressed()`가
  호출되지 않고 시스템이 앱을 바로 종료합니다(삼성 갤럭시·Android 14~16에서 발생). 이것을
  `OnBackPressedDispatcher`의 `OnBackPressedCallback`으로 바꿨습니다. 상세 바텀시트가 열려 있는 동안만 콜백을 켜 두고,
  뒤로 가기 버튼·제스처가 들어오면 상세 창(과 하단 배너)만 닫습니다. 상세가 닫혀 있을 때는 평소처럼 앱이 종료됩니다.

## v1.2.6에서 달라진 것

- **하단 배너에 × 접기 버튼**: 배너 오른쪽 위에 광고와 겹치지 않는 24dp 상단 바를 두고 그 안에 `×` 버튼을 넣었습니다.
  누르면 배너 묶음이 그 자리에서 바로 접히고, 목록으로 돌아갔다가 **다른 작품의 상세를 새로 열면 다시 나타납니다**.
  광고를 가리지 않도록 버튼은 광고 픽셀 바깥(위쪽 바)에만 두었습니다(AdMob 정책).

## v1.2.5에서 달라진 것

- **하단 광고 배너는 작품 상세에서만**: 첫 화면·목록에서는 배너 자리를 아예 비워 두고(`View.GONE`),
  카드를 눌러 상세 바텀시트를 열었을 때만 배너가 올라옵니다. 시트를 닫거나 뒤로 가기로 목록에 돌아오면 다시 숨습니다.
  화면 쪽은 `window.AndroidAds.setDetailAdVisible(true/false)` JS 브리지로 앱에 알리고, 광고 요청은
  배너가 처음 보일 때 한 번만 보냅니다(숨은 0dp 상태로 요청하면 광고가 붙지 않기 때문).
- **뒤로 가기**: 상세가 열려 있으면 뒤로 가기가 앱을 닫지 않고 그 시트를 먼저 닫습니다.

## v1.2.4에서 달라진 것

- **플랫폼/태그 빠른 필터**: `전체 · 🎬 넷플릭스·OTT · 🖥️ 스팀·PC · 📱 모바일·콘솔 · 🎟️ 극장·팝업` 칩으로
  한 번에 좁혀 볼 수 있어요. 카테고리 탭·서브 필터·검색어와 동시에 걸리고, `docs/data.json`의 `platform` 배열을 씁니다.
- **일정 캘린더에 추가**: 상세 화면의 `📅 캘린더에 추가`는 안드로이드 `Intent.ACTION_INSERT`로 폰 캘린더의
  '새 일정' 화면에 제목·날짜·장소·메모를 채워 열고(권한 불필요), 캘린더 앱이 없으면 구글 캘린더 새 일정 URL로 넘어갑니다.
  (v1.2.12부터 쓰지 않던 `.ics 저장` 버튼과 관련 코드는 정리했습니다.)
- **UI 다듬기**: 카드 여백·그림자·타이포, 카테고리/D-day 배지(오늘·마감은 점 표시와 붉은 테두리로 강조),
  찜 버튼 눌림 애니메이션, 상세 바텀시트 손잡이·올라오는 애니메이션. 상세 정보 행은 긴 문장이 넘치지 않게 줄바꿈됩니다.
- **D-day 규칙**: 기간 일정이라도 시작일이 오늘이면 `오늘`로 표시하고, 상세에는 `오늘 시작 · 12/18~12/27`처럼 기간을 함께 보여 줍니다.

## v1.2.3에서 달라진 것

- **실시간 검색**: 제목·줄거리·배우·OTT·키워드(예: 김우빈, 넷플릭스, 스팀)를 치는 대로 걸러요.
  카테고리 탭·서브 필터와 같이 동작하고, 결과 편수·검색어 지우기·빈 결과 안내(추천 키워드)가 붙었습니다.
- **D-day 배지**: 일정 카드 왼쪽 아래에 `오늘`·`내일`·`이번 주 · D-3`·`D-12`·`진행 중`·`지난 일정`이 뜨고,
  지난 일정은 목록 아래 `🗂️ 지난 일정`으로 모입니다. `📅 이번 주 일정` 필터는 오늘부터 7일 안에 일정이 있는 항목만 보여 줍니다.
- **공유하기**: 카드 상세에서 `📤 공유하기`를 누르면 Android `Intent.ACTION_SEND`로 카톡·문자에
  제목·날짜·장소·한 줄 소개·링크가 바로 들어갑니다(웹에서는 Web Share/복사로 대체).
- 일정은 `docs/data.json`의 `eventDate`(다음 일정) · `eventEnd`(기간 끝) · `eventLabel`(일정 이름)로 관리합니다.
  `eventOpen: true`는 개봉·공개처럼 날짜가 지나도 계속되는 항목이라 `지난 일정`으로 밀지 않습니다.

## 구조

```
app/                      안드로이드 앱 (Kotlin, AGP 8.5.2, compileSdk 36)
  src/main/assets/        앱 화면(HTML/CSS/JS) + 작품 이미지
  src/main/java/...       WebView 를 띄우는 MainActivity (+ 공유 JS 브리지)
docs/data.json            앱이 읽는 목록 데이터(JSON)
.github/workflows/        푸시할 때마다 APK/AAB 를 만드는 GitHub Actions
```

## 빌드

`main` 브랜치에 푸시하면 GitHub Actions 가 자동으로 빌드합니다.

- APK: `gradle assembleDebug` (배포용 APK는 AAB에서 만든다 — `tools/aab_to_apk.sh`)
- AAB: `gradle bundleRelease`

빌드 결과는 저장소의 **Actions** 탭 → 실행 → Artifacts 의 `enter-radar-builds`
(zip) 안에 들어 있습니다.

## 목록 데이터

`docs/data.json` 은 앱이 보여 줄 작품 목록의 원본 데이터입니다. 앱은 켜질 때마다 이 파일을
새로 받아(`?t=현재시각` 으로 캐시 회피) 목록을 갱신하고, 화면에 담긴 이미지·포스터는 id 가
같은 항목에 그대로 붙입니다. 새 항목이 생겨도 기본 커버로 바로 뜹니다. 네트워크가 없으면
화면 에셋(`app/src/main/assets/index.html`)에 함께 담긴 목록으로 그대로 동작합니다.

상세 화면 아래 버튼 `게임베베에서 자세히 보기 →` 는 항목의 `blogUrl`(없으면 게임베베 홈)을
외부 브라우저로 엽니다. 그래서 JSON 의 `blogUrl` 만 바꿔 푸시하면 앱은 새 글을 가리킵니다.

```
https://raw.githubusercontent.com/the0809cokr-ai/enter-radar/main/docs/data.json
```

## 광고

`AndroidManifest.xml`(앱 ID `ca-app-pub-3744242950439338~4768849472`)과
`activity_main.xml`(배너 단위 `ca-app-pub-3744242950439338/7910677279`)에 실제 AdMob ID가 들어 있습니다.
배너는 `adContainer`(광고 + × 닫기 버튼) 안에 들어 있고, 상세를 열 때만 펴집니다(v1.2.6).
뒤로 가기는 `OnBackPressedCallback`으로 받아(v1.2.7) 상세가 열려 있을 때 그 창만 닫습니다.
서명 키와 릴리스 절차는 [docs/RELEASE_SIGNING.md](docs/RELEASE_SIGNING.md)를 보세요.

## 개인정보

이 앱은 로그인도, 개인정보 수집도 하지 않습니다. 화면에서 고른 작품·찜 목록은 기기
안에만 저장되고 서버로 보내지 않습니다.

플레이스토어·AdMob 심사에 제출하는 개인정보처리방침은 아래 주소에서 볼 수 있습니다
(GitHub Pages, `docs/` 폴더, `main` 브랜치).

```
https://the0809cokr-ai.github.io/enter-radar/privacy.html
```

## 문서 페이지

`docs/index.html` 은 GitHub Pages 첫 화면이고, `docs/privacy.html` 은 개인정보처리방침입니다.
`docs/data.json` 은 앱이 읽는 목록 데이터라 함께 같은 폴더에 있습니다.
