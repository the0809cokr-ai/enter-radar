# 핫작 v1.3.0(versionCode 22) 정식 출시 전 체크리스트 — 2027-01-03 비공개 테스트 종료 대비

- 작성: 2027-01-01 새벽 (출시 QA·v64 전수 점검 작업) · 기준 `work/enter-radar-app` main **`b986f21`** (v65)
- 패키지 `com.gamebebe.enterradar` · Play 앱 ID `4973851397919435951` · 서명 키 `~/.keystore/oneulmwobwa-release.jks`(alias `oneulmwobwa`) — 바꾸지 않음
- 현재 게시본: `v1.2.17` (versionCode 21) → `docs/data.json`의 `latest_app_version_code`도 **21 유지**
- 출시본: `v1.3.0` (versionCode 22) — `app/build.gradle.kts` 25~26행에 이미 반영
- 원격 데이터: **v65** (2027-01-01 02:56, 93건 — 게임 22·드라마 12·영화 9·애니 29·뮤직 21) · raw.githubusercontent 200 · GitHub Pages 200 · **로컬과 Pages SHA 일치**(`7f2219176a3a…`)

> ⚠️ **가장 중요한 것 하나: `builds/hotjak-1.3.0.aab`·`.apk`(2026-12-23 20:34 빌드, 커밋 `3303297`)는 낡았다.** v62 이전 화면(마감 시각 자동 종료·쿠폰 원탭 복사·카드 비율 축소·외부 CTA 축소 없음)과 v31 데이터가 들어 있어 **그대로 올리면 안 된다.** 출시 당일 최신 main으로 재빌드·서명한다(§3).

---

## 1. v62~v64 UI/JS 변경이 실제 APK 빌드 소스에 들어 있는지 (전부 확인 ✅)

`app/src/main/assets/index.html`은 `tools/build_content.py`가 `ITEMS`·`POSTERS`·`PICKS`를 다시 심는 대상이고, 아래 기능 코드는 손대지 않고 남아 있다. v65 빌드 뒤에도 그대로다.

| 항목 | 소스 위치 (`app/src/main/assets/index.html`) | 상태 |
| --- | --- | --- |
| `isPastEndTime()` — eventEnd 당일 마감 시각 지나면 지난 일정 | 4187행 정의 · 4203행 `ddayOf()`에서 `toEnd === 0 && isPastEndTime(item.eventEndTime)` → `past` | ✅ |
| `storyLabelOf()` — 상세 창 라벨 분기(행사·보상 / 보상·조건 / 대회·일정 …) | 4557행 · 4608행 `storyLabelEl.textContent = storyLabelOf(item)` | ✅ |
| 쿠폰·교환 코드 **원탭 복사 버튼** | 1143행 `<div id="mCoupons">` · 4617~4636행 버튼 생성·`copyCouponCode()` · 4762행 복사 · CSS 904~925행 `.coupon-codes/.coupon-code` | ✅ (`couponCodes` 4건: nikke_new_year·black_desert·gfl2_2nd_coupon·lostark_showcase) |
| 홈 카드 비율 축소 | 473~474행 `.card-cover { aspect-ratio: 16 / 7.5 }` (v62 주석) | ✅ |
| 외부(블로그) CTA 축소 | 869~882행 `.modal-cta.btn-primary` 테두리형 보조 버튼 | ✅ |
| 오늘의 픽 = 날짜 기준 자동 선정 + 원격 picks 문구 합성 | 5231행 `computeDailyPicks()` · 5287행 `buildDailyPicks()` · `syncData()` 5648행 | ✅ |
| 지난 일정 분리 노출 | 4508~4516행 `active` / `grid-sep`("지난 일정") / `past` · CSS 833행 | ✅ |
| 6탭·뮤직 칩·`팝업` 필터·v1 아이콘·Pretendard 모던 UI | v1.3.0 소스 그대로 | ✅ |

- 내장 `ITEMS` 임베드는 v65 `docs/data.json`과 같은 93건·같은 id(빌드 산출물 일치, `build_content.py` 재실행 시 diff 0 확인).
- `tools/check_page.py` → 오류 0 · `tools/build_content.py` → `images: 93장 검사 통과(중복 0)`.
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
| 동기화 | `tools/build_content.py`(VERSION 65·UPDATED_AT 2027-01-01T02:56) → `docs/data.json`·`app/src/main/assets/index.html`·`mini-apps/enter-radar/index.html` 생성 · commit `b986f21` push · raw 200 · Pages 200 · SHA 일치 |

## 3. 출시 당일(2027-01-03~04) 절차

1. **비공개 테스트 종료·`프로덕션 액세스 신청` 활성화 확인** (Play Console → 대시보드). 12명 이상 참여 조건은 12-21 충족.
2. **최신 main으로 AAB 재빌드** (`v1.3.0`·versionCode 22)
   - `work/enter-radar-app`에서 `git pull` → `gradle bundleRelease` (서명 설정: `keystore.properties` 또는 `tools/sign_release.sh`·`tools/aab_to_apk.sh` 절차는 `docs/RELEASE_SIGNING.md`·`docs/apk-build-and-release.md`).
   - 빌드 뒤 `builds/hotjak-1.3.0.aab`·`.apk` 교체(같은 경로). **빌드 전 `python3 tools/check_page.py`와 `python3 tools/build_content.py`로 임베드 최신 확인.**
3. **Play Console 업로드** → 앱 이름을 `오늘뭐봐` → **`핫작`**으로 변경, 스토어 문구·그래픽·스크린샷(2026-12-27 모던 UI 캡처본) 확인 → 검토 제출.
4. **게시 확인 뒤** `tools/build_content.py`에서 `LATEST_APP_VERSION_CODE = 22`·`LATEST_APP_VERSION_NAME = "1.3.0"`·`LATEST_APP_UPDATE_NOTE`를 새 버전 문구로 바꾸고 → `python3 tools/build_content.py` → commit/push → raw·Pages 200과 SHA 일치 확인. (지금은 21·1.2.17 그대로 둔다.)
5. `docs/RELEASE_SIGNING.md` 3행 `현재 버전 1.2.17 (versionCode 21)`도 1.3.0/22로 갱신.
6. `docs/index.html`의 APK 내려받기 링크(`builds/hotjak-1.3.0.apk`)가 새 빌드로 바뀌었는지 확인.

## 4. 출시 전 남은 확인·손볼 것

- **실기기 WebView 미검증**: v62~v65 JS(마감 시각 종료·쿠폰 원탭 복사·픽 자동 선정)를 새 AAB 설치 후 실제 폰에서 ① 오늘의 픽 1순위 ② 상세 쿠폰 복사 ③ 12/31 지난 일정이 픽에 안 뜨는지 확인.
- **아이콘 스퀴클 실기기 확인**(v1 아이콘) — 12-22 시안 검증만 있고 실기기 미확인.
- ✅ `docs/privacy.html` 머리 시행일(181행 2026-12-16)과 하단(369행 2026-12-23)이 다름 → **v67(2027-01-01 21:48)에서 수정 완료**: 머리도 2026-12-23으로 통일, "핫작는"→"핫작은"·"(이하 “앱”)를"→"을"·`#top` 앵커 추가, 권한 안내를 실제 권한대로 `INTERNET`+`POST_NOTIFICATIONS`(찜 알림)로 정정.
- 스토어 스크린샷 6장은 2026-12-27(v47) 캡처본이라 데이터 수치는 조금 낡았지만 UI는 동일. 여유 있으면 재캡처.
- 12/31까지 끝난 항목 8건(`black_desert`·`gfl2_2nd_coupon`·`pubg_christmas_dinner`·`playinthebox_pokemon`·`disney_dinto_yeouido`·`lovelive_15th_seongsu`·`ganadi_post_yeouido`·`maple_winter`)과 지난 기사성 항목(결승 결과·종영 드라마 등)은 **삭제하지 않고 "지난 일정" 섹션에만** 남겨 두었다(블로그 링크가 살아 있는 자료). 필요하면 출시 직전 v66에서 삭제 가능.
- AdMob 앱 심사는 스토어에 앱이 연결된 뒤 진행된다(스토어 등록 후 확인).

## 5. 자동 검증 명령 (다시 돌릴 때)

```
cd /workspace/work/enter-radar-app
python3 tools/build_content.py            # data.json·index.html·미니앱 생성 + 썸네일 중복 검사
python3 tools/check_page.py               # HTML/JS 구문검사 (오류 0)
python3 /workspace/work/qa-v64-0101/audit_text.py    # 93건 상대날짜·별점·겹침·어미 점검
python3 /workspace/work/qa-v64-0101/audit_picks.py   # 1/1·1/2·1/3·1/5·1/6 오늘의 픽 시뮬레이션
```
