# 핫작 v1.3.0(versionCode 22) 정식 출시 전 체크리스트 — 2027-01-03 비공개 테스트 종료 대비

> ✅ **2027-01-02 확정: `핫작` v1.3.0 출시 앱 아이콘은 `downloads/brand/gamebebe-hotjak-logo.png` (3번 블랙+유리 프리즘 플레이) 사용** — 1024×1024 PNG. 같은 로고로 게임베베 블로그 프로필(512×512 `gamebebe-hotjak-logo-512.png`)·아이콘(64×64 PNG)·파비콘(`gamebebe-hotjak-favicon.ico`)까지 교체 완료. 출시 빌드의 런처 아이콘(mipmap)은 이 원본에서 생성한다(`work/enter-radar-app/icon-preview-512.png`는 이제 이 유리 프리즘 아이콘의 512×512 미리보기이며, 구 v1 아이콘 시트는 `tools/icon-preview-sheet.png`에 남아 있다).

> ✅ **2027-01-02 21:00 KST 빌드 완료: `핫작 v1.3.0`(versionCode 22) 출시용 AAB·APK를 최신 main(`2d2592e`, 콘텐츠 v77 100건) 기준으로 재빌드·릴리스 키 서명까지 마쳤다.** → `builds/hotjak-1.3.0.aab` · `builds/hotjak-1.3.0.apk` (2026-12-23 낡은 빌드본은 교체됨, §0). 남은 일은 Play Console `프로덕션 액세스` 신청·업로드뿐이다(§3).

- 작성: 2027-01-01 새벽 (출시 QA·v64 전수 점검 작업) · **최종 갱신: 2027-01-02 21:00 KST** · 기준 `work/enter-radar-app` main **`2d2592e`** (v77)
- 패키지 `com.gamebebe.enterradar` · Play 앱 ID `4973851397919435951` · 서명 키 `~/.keystore/oneulmwobwa-release.jks`(alias `oneulmwobwa`) — 바꾸지 않음
- 현재 게시본: `v1.2.17` (versionCode 21) → `docs/data.json`의 `latest_app_version_code`도 **21 유지**
- 출시본: `v1.3.0` (versionCode 22) — `app/build.gradle.kts` 25~26행에 이미 반영
- 원격 데이터: **v77** (2027-01-02 20:55, 100건 — 게임 24·드라마 13·영화 9·애니 31·뮤직 23) · 로컬 `docs/data.json` = `app/src/main/assets/index.html` 임베드 = 빌드 산출물 내장값 SHA 일치

---

## 0. 출시 빌드 산출물 (2027-01-02 20:25~20:29 KST)

| 항목 | `builds/hotjak-1.3.0.aab` (Play 업로드용) | `builds/hotjak-1.3.0.apk` (universal 테스트/직접 설치용) |
| --- | --- | --- |
| 크기 | 12,731,732 bytes (12.14 MiB) | 12,354,799 bytes (11.78 MiB) |
| SHA-256 | `b48c674306f04ad0bdf7aa81c0d7d235149e6f4fa775a3e24dcf33bf71a5357f` | `1585a054d9e7de0577ce1c6cc303ebcbb24f83a4dd7fb411c2d8fbfeb016aa2c` |
| 서명 | jarsigner(SHA256withRSA·SHA-256, alias `oneulmwobwa`) · META-INF/ONEULMWO.RSA·SF·MANIFEST.MF | bundletool universal APK + 릴리스 키 서명 · apksigner v2·v3 검증 통과 |
| 인증서 SHA-256 | `02:8C:F4:B0:39:A0:12:F5:44:12:F0:B5:5D:45:08:66:4F:EF:8E:0D:21:86:85:F3:9B:20:E4:0E:D6:C6:39:CC` (기존 릴리스 키와 동일) | 동일 |

- **빌드 소스**: main `2d2592e` — v1.3.0 코드 + 새 아이콘 + 임베드 콘텐츠 v77(100건). `app/src/main/assets/index.html` SHA-256 `3647c3580563464a2861e92706a5c4fc1335515fa319a4eb0e6e929225f0e788` (AAB·APK 내장값과 바이트 일치), `docs/data.json` SHA-256 `803b7828cdc8c6f77112cd4870937b28e0a93176d577a14c35defeb177ca4c73`.
- **빌드 방법(재현용)**: 로컬에 Gradle·Android SDK가 없어 기존과 같이 GitHub Actions에서 빌드한 unsigned AAB를 받아 로컬에서 릴리스 키로 서명했다.
  1. `main`에 `app/**` 변경을 푸시 → workflow `Build Android App (APK & AAB)` 실행(run `53290699053`, 2027-01-02 20:25:42~20:28:26 KST, success) → 아티팩트 `enter-radar-builds`(unsigned `bundle/release/app-release.aab` + debug APK) 다운로드: `gh run download 53290699053 -R the0809cokr-ai/enter-radar -n enter-radar-builds -D tmp-aab-v130`
  2. 서명(JDK 17 `~/.local/jdk-17.0.21.1+2`):
     `jarsigner -keystore ~/.keystore/oneulmwobwa-release.jks -storepass:file ~/.keystore/pass.txt -keypass:file ~/.keystore/pass.txt -sigalg SHA256withRSA -digestalg SHA-256 -signedjar tmp-aab-v130/hotjak-1.3.0-signed.aab tmp-aab-v130/bundle/release/app-release.aab oneulmwobwa` → `builds/hotjak-1.3.0.aab`로 복사
  3. APK 변환: `PATH=$JAVA_HOME/bin:$PATH tools/aab_to_apk.sh builds/hotjak-1.3.0.aab builds/hotjak-1.3.0.apk`
- **산출물 검증**:
  - `aapt2 dump badging builds/hotjak-1.3.0.apk` → `package: name='com.gamebebe.enterradar' versionCode='22' versionName='1.3.0'`, `application-label:'핫작'`, minSdk 24·targetSdk 36, `android:icon="@mipmap/ic_launcher"`·`roundIcon="@mipmap/ic_launcher_round"`
  - `bundletool dump manifest` → versionCode 22·versionName 1.3.0·package com.gamebebe.enterradar
  - AAB·APK의 `mipmap-*/ic_launcher*.png` 15장을 새 소스 아이콘과 픽셀 비교 → 차이 0 (round만 aapt 알파 전처리로 가장자리 미세 차이)
  - `apksigner verify --print-certs` → v2·v3 서명 확인, 릴리스 키 SHA-256 동일
  - `tools/check_page.py app/src/main/assets/index.html` → HTML/JS 검증 통과 · `tools/build_content.py` → `images: 100장 검사 통과(중복 0)`

### 아이콘 교체 기록 (유리 프리즘 플레이)

- 원본 `downloads/brand/gamebebe-hotjak-logo.png`(1024×1024, 배경 #0E101A·아트 587×590px)을 저장소 `tools/app-icon-source-prism.png`로도 보관하고, **`tools/make_icon_prism.py`** 로 전 해상도를 생성했다. (`tools/make_icon.py`는 구 v1.1.x 「오늘뭐봐?」 아이콘 기록용으로만 남김.)
- `mipmap-{mdpi,hdpi,xhdpi,xxhdpi,xxxhdpi}/ic_launcher.png` — 48dp, 아트 78%(37.4dp), 배경 #0E101A 꽉 채운 불투명(원본 배경 그라데이션을 반사 패딩으로 이어 붙여 이음매 없음)
- `mipmap-*/ic_launcher_round.png` — 같은 그림에 원형 알파 마스크(아트 최대 반지름 20.9dp < 24dp)
- `mipmap-*/ic_launcher_foreground.png` — 어댑티브 108dp 캔버스, 아트 56dp(가운데 보이는 72dp의 78%, 최대 반지름 31.3dp < 안전 원 33dp)
- `values/colors.xml` → `ic_launcher_background` **#0E101A** (기존 #4F46E5), `mipmap-anydpi-v26/ic_launcher(_round).xml` 구조는 그대로
- 미리보기: **`tools/icon-preview-prism.png`** (밝은/어두운 배경·스퀴클·원형·48dp 실크기) · `downloads/hotjak-launch/icon-prism-preview.png` · Play 스토어 512×512 `icon-preview-512.png`(저장소 루트, .gitignore 대상)

### 구 이름 `오늘뭐봐` 잔존 정리

- 앱 소스(`app/src/**`: `index.html`·`strings.xml`·`AndroidManifest.xml`·`MainActivity.kt`) → `오늘뭐봐` **0건**(v1.3.0 리브랜딩 때 이미 `핫작`으로 통일, 이번에 재확인). `strings.xml app_name=핫작`, Manifest는 `@string/app_name` 참조.
- 미니앱 `/workspace/mini-apps/enter-radar/index.html`(저장소 밖) → 남아 있던 5곳(title·brand-title·`prompt:` 링크·foot-brand·기본 커버 SVG 문구)을 `핫작`으로 치환, title은 `핫작 — 게임·드라마·애니·영화·뮤직`. `tools/build_content.py` 재실행 후에도 유지·JS 검증 통과 확인.
- **패키지명(`com.gamebebe.enterradar`)·keystore·서명 설정은 건드리지 않았다.**

---

## 1. v62~v64 UI/JS 변경이 실제 APK 빌드 소스에 들어 있는지 (전부 확인 ✅)

`app/src/main/assets/index.html`은 `tools/build_content.py`가 `ITEMS`·`POSTERS`·`PICKS`를 다시 심는 대상이고, 아래 기능 코드는 손대지 않고 남아 있다. v77 빌드(2027-01-02)에서도 그대로다.

| 항목 | 소스 위치 (`app/src/main/assets/index.html`) | 상태 |
| --- | --- | --- |
| `isPastEndTime()` — eventEnd 당일 마감 시각 지나면 지난 일정 | 4187행 정의 · 4203행 `ddayOf()`에서 `toEnd === 0 && isPastEndTime(item.eventEndTime)` → `past` | ✅ |
| `storyLabelOf()` — 상세 창 라벨 분기(행사·보상 / 보상·조건 / 대회·일정 …) | 4557행 · 4608행 `storyLabelEl.textContent = storyLabelOf(item)` | ✅ |
| 쿠폰·교환 코드 **원탭 복사 버튼** | 1143행 `<div id="mCoupons">` · 4617~4636행 버튼 생성·`copyCouponCode()` · 4762행 복사 · CSS 904~925행 `.coupon-codes/.coupon-code` | ✅ (`couponCodes` 4건: nikke_new_year·black_desert·gfl2_2nd_coupon·lostark_showcase) |
| 홈 카드 비율 축소 | 473~474행 `.card-cover { aspect-ratio: 16 / 7.5 }` (v62 주석) | ✅ |
| 외부(블로그) CTA 축소 | 869~882행 `.modal-cta.btn-primary` 테두리형 보조 버튼 | ✅ |
| 오늘의 픽 = 날짜 기준 자동 선정 + 원격 picks 문구 합성 | 5231행 `computeDailyPicks()` · 5287행 `buildDailyPicks()` · `syncData()` 5648행 | ✅ |
| 지난 일정 분리 노출 | 4508~4516행 `active` / `grid-sep`("지난 일정") / `past` · CSS 833행 | ✅ |
| 6탭·뮤직 칩·`팝업` 필터·**유리 프리즘 아이콘**·Pretendard 모던 UI | v1.3.0 소스 + 2027-01-02 아이콘 교체 | ✅ |

- 내장 `ITEMS` 임베드는 v77 `docs/data.json`과 같은 **100건**·같은 id(빌드 산출물 내장 `assets/index.html` SHA 일치).
- `tools/check_page.py` → 오류 0 · `tools/build_content.py` → `images: 100장 검사 통과(중복 0)`.
- `app/src/main/java/com/gamebebe/enterradar/` = `MainActivity.kt`·`FavAlarm.kt` 존재(AndroidNotify·찜 알림 브리지).

## 2. 2027-01-01 전수 점검 결과 (v64 → **v65** 배포 완료, `b986f21`)

| 점검 | 결과 |
| --- | --- |
| `eventEnd <= 2026-12-31` 또는 `eventEndTime` 지난 항목이 `computeDailyPicks()`에 섞이나 | **0건** — 12/31까지 끝난 13건은 모두 `state=past`로 제외(2027-01-01·01-02·01-03·01-05·01-06 시뮬레이션). `buildDailyPicks()`(원격 picks 합성)에도 없음 |
| 홈 목록 노출 | 활성 카드 뒤 **"지난 일정" 구분선 아래로만** 배치(섞임 없음). 12/31까지 끝난 8건은 `eventOpen:false` |
| `story`·`desc` 상대 날짜(`오늘·내일·어제·이번 주`) | **0건** |
| `rating`/별점(★·☆·별점) | **0건** (kratea의 `★10` 표기 → `10단계`로 정리) |
| `story`↔`desc` 8자 이상 겹침 | v62 게이트(8-gram 4개 이상) **0건**. 엄격한 최장 공통 부분문자열 기준 13건 → **9건 손질 후 4건** 남음(고유명사: `흑백요리사 시즌3`·`프리미엄 의상 상자`·`MyGO!!!!!`·`MASQUERADE`) |
| 어미 3연속(`~요/죠`·`~습니다`·`~랍니다`) | **0건** |
| 그 밖에 고친 것 | 오늘의 픽 큐레이션 `아이유 "D-4 정규 6집 · 1/4 발매"` → `"1/4 오후 6시 발매 · 정규 6집"`(1/3 출시일에도 D-4로 굳어 있던 문제) · 12/31 만료 팝업 픽 3건 삭제(picks 7→4) · `eventEndTime` 3건 추가(`genshin_73 18:59`·`epic_free 03:00`·`lol_season3_end 23:59`) · `lol_season3_end` 제목·meta의 `D-9` 제거(블로그 /66 제목과 일치) |
| 동기화 | `tools/build_content.py`(VERSION 65·UPDATED_AT 2027-01-01T02:56) → `docs/data.json`·`app/src/main/assets/index.html`·`mini-apps/enter-radar/index.html` 생성 · commit `b986f21` push · raw 200 · Pages 200 · SHA 일치. 이후 v66~v77은 같은 방식으로 매일 갱신(현재 100건) |

## 3. 출시 당일(2027-01-03~04) 절차

1. **비공개 테스트 종료·`프로덕션 액세스 신청` 활성화 확인** (Play Console → 대시보드). 12명 이상 참여 조건은 12-21 충족.
2. **출시 업로드**: 준비된 `builds/hotjak-1.3.0.aab`(§0, `2d2592e`·v77 빌드·릴리스 키 서명)를 그대로 올린다. 그 사이 main 콘텐츠가 더 바뀌었으면 §0의 절차로 다시 빌드한다(빌드 전 `python3 tools/check_page.py app/src/main/assets/index.html`와 `python3 tools/build_content.py`로 임베드 최신 확인).
3. **Play Console 업로드** → 앱 이름을 `오늘뭐봐` → **`핫작`**으로 변경, 스토어 문구·그래픽·스크린샷(2026-12-27 모던 UI 캡처본) 확인 → 검토 제출. 스토어 등록용 512×512 아이콘이 필요하면 `icon-preview-512.png`(유리 프리즘)를 쓴다.
4. **게시 확인 뒤** `tools/build_content.py`에서 `LATEST_APP_VERSION_CODE = 22`·`LATEST_APP_VERSION_NAME = "1.3.0"`·`LATEST_APP_UPDATE_NOTE`를 새 버전 문구로 바꾸고 → `python3 tools/build_content.py` → commit/push → raw·Pages 200과 SHA 일치 확인. (지금은 21·1.2.17 그대로 둔다.)
5. `docs/RELEASE_SIGNING.md` 3행 `현재 버전 1.2.17 (versionCode 21)`도 1.3.0/22로 갱신.
6. `docs/index.html`의 APK 내려받기 링크(`builds/hotjak-1.3.0.apk`)가 새 빌드로 바뀌었는지 확인 — 2027-01-02 새 빌드로 교체·푸시 완료(문구도 "새 유리 프리즘 플레이 아이콘"으로 수정).

## 4. 출시 전 남은 확인·손볼 것

- **실기기 WebView 미검증**: v62~v77 JS(마감 시각 종료·쿠폰 원탭 복사·픽 자동 선정)를 새 AAB(v1.3.0) 설치 후 실제 폰에서 ① 오늘의 픽 1순위 ② 상세 쿠폰 복사 ③ 12/31 지난 일정이 픽에 안 뜨는지 확인.
- **유리 프리즘 아이콘 실기기 확인**: 홈 화면 스퀴클·원형 마스크에서 여백·가독성 확인(어댑티브 아트 최대 반지름 31.3dp < 안전 원 33dp, 레거시 20.9dp < 24dp — 마스크 밖 잘림 없음 계산상 확인. `tools/icon-preview-prism.png`로 시뮬레이션은 완료).
- ✅ `docs/privacy.html` 머리 시행일(181행 2026-12-16)과 하단(369행 2026-12-23)이 다름 → **v67(2027-01-01 21:48)에서 수정 완료**: 머리도 2026-12-23으로 통일, "핫작는"→"핫작은"·"(이하 “앱”)를"→"을"·`#top` 앵커 추가, 권한 안내를 실제 권한대로 `INTERNET`+`POST_NOTIFICATIONS`(찜 알림)로 정정.
- 스토어 스크린샷 6장은 2026-12-27(v47) 캡처본이라 데이터 수치는 조금 낡았지만 UI는 동일. 여유 있으면 재캡처.
- 12/31까지 끝난 항목 8건(`black_desert`·`gfl2_2nd_coupon`·`pubg_christmas_dinner`·`playinthebox_pokemon`·`disney_dinto_yeouido`·`lovelive_15th_seongsu`·`ganadi_post_yeouido`·`maple_winter`)과 지난 기사성 항목(결승 결과·종영 드라마 등)은 **삭제하지 않고 "지난 일정" 섹션에만** 남겨 두었다(블로그 링크가 살아 있는 자료). 필요하면 출시 직전에 삭제 가능.
- AdMob 앱 심사는 스토어에 앱이 연결된 뒤 진행된다(스토어 등록 후 확인).

## 5. 자동 검증 명령 (다시 돌릴 때)

```
cd /workspace/work/enter-radar-app
python3 tools/make_icon_prism.py          # 아이콘 15장 + colors.xml + 미리보기 시트 재생성
python3 tools/build_content.py            # data.json·index.html·미니앱 생성 + 썸네일 중복 검사
python3 tools/check_page.py app/src/main/assets/index.html   # HTML/JS 구문검사 (오류 0)
python3 /workspace/work/qa-v64-0101/audit_text.py    # 93건(당시) 상대날짜·별점·겹침·어미 점검
python3 /workspace/work/qa-v64-0101/audit_picks.py   # 1/1·1/2·1/3·1/5·1/6 오늘의 픽 시뮬레이션
sha256sum builds/hotjak-1.3.0.aab builds/hotjak-1.3.0.apk
~/.local/android-14/aapt2 dump badging builds/hotjak-1.3.0.apk | head -3
~/.local/android-14/apksigner verify --print-certs builds/hotjak-1.3.0.apk
```
