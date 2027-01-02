# -*- coding: utf-8 -*-
"""
핫작 콘텐츠 원본.

이 파일 하나가 세 곳의 원본이다.
  - docs/data.json                      (앱이 켜질 때 받아 가는 원격 목록)
  - app/src/main/assets/index.html      (앱에 박혀 있는 오프라인 목록 + 포스터 SVG)
  - mini-apps/enter-radar/index.html    (미니앱 판)

실행:  python3 tools/build_content.py
"""
import datetime
import io
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOG = "https://gamebebe.tistory.com/"
UPDATED_AT = "2027-01-02T10:10:00+09:00"
VERSION = 73

# v73 (2027-01-02 10:10): 1/2 10:00 공개 블로그 /82 「롤 시즌 시작일 2027년 1월 — 랭크 질주, 27.1 패치 1월 6일」을 항목 id lol_season_2027_start(items[0] 최신순 · game)로 즉시 추가(97→98건). 2026 시즌 3 종료 2027-01-06 23:59 · 27.1 패치 1월 6일(태평양)~한국 1월 7일 새벽 예상 · 2027 시즌 1 '랭크 질주' 배치 1판 뒤 모두 아이언 4(MMR 유지)·마스터 이상 용맹의 방패 없이 +20/−20 · 영원한 토큰 15승 임무 3개·최대 45승(명예 3레벨 이상, 영원한 상점 변형 스킨 23종) · 27.1 도벽 복귀·경계 관통 아이템·생명꽃 왕관·무덤의 재앙·LoL 클래식 종료. 새 썸네일 docs/images/lol_season_2027_start.jpg(800×450 JPEG · /82 자체 제작 오리지널 대표 이미지, 캐릭터·로고·글자 0) · EVENTS(2027-01-07 27.1 패치·랭크 질주 시작)·KEYWORDS·PLATFORMS(pc)·BLOG_LINK(/82) 추가. 기존 lol_season3_end(/66)는 종료·보상 카드로 그대로 유지(제목·일정 충돌 없음 — 종료 1/6 23:59 vs 새 시즌 시작 1/7). 오늘의 픽·앱 버전(21·1.2.17) 유지 — APK/AAB 빌드 없음.
# v72 (2027-01-02 02:39): 선민님 지적("다른것들봤더니 그냥 주저리주저리"·"잼있냐 저글이?"·"다 새로 쓰는한이 있어도 싹다 고쳐")으로 주저리 나열형·밋밋 카드 27건 54필드를 0부터 새로 씀 — ① jan_2027_movies 완전 재작성: 10개 제목 줄줄이 나열 대신 내가 진짜 보고 싶은 네 편(와일드우드·정가네·쥬만지: 오픈 월드·약사의 혼잣말)을 친구에게 신나게 얘기하는 톤, 나머지 날짜는 한 줄씩 짧게 정리하고 팩트는 전부 보존. ② 다수 작품 묶음 카드 2건(jan_2027_games·netflix_jan_2027)도 '내가 고른 것·솔직한 기대' 톤으로 전면 재작성. ③ 음악 탭 22건 전부(스키즈 콘서트·아이유·요네즈 켄시 내한·멜론 TOP100 1~10위·제로베이스원·Harugatomori·후지이 카제·비/눈/드라이브 6곡)를 '주변에 들려주는' 톤으로 다시 씀 — '공식 뮤직비디오는 ~에 올라와 있어요' 식 상투 문장 제거. ④ sll_winter·mh_outlanders_s1 = '세트 흐름을 짚어 보면 이래요'·'한꺼번에 쏟아진' 나열형 문장 정리. ⑤ 금지 어미(데요·반말·랍니다·음슴체·고요/잖아요/거든요) 0, 상대 날짜 0, 숫자·영문 토큰·따옴표 고유명사 팩트 54필드 전수 보존(스크립트 검증). id·날짜·링크·이미지·picks·meta·keywords 그대로, 앱 버전(21·1.2.17) 유지 — APK/AAB 빌드 없음.
# v71 (2027-01-02 02:25): 1/1 공개 블로그 4편을 핫작 카드에 즉시 추가(93→97건) — /89 스트레이 키즈 RUN IT SEOUL SPECIAL(skz_run_it_seoul·music·1/2 17:00 고척 2일차·쿠팡플레이 생중계), /81 아따맘마 NEXT 제11화(attamamma_next·anime·1/1 18:00 유튜브 무료·매월 첫째 금요일·다음 편 2/5), /88 넷플릭스 더 트윈(the_twin_drama·drama·1/1 6부작 전편·제이미 도넌 1인 2역), /80 2027년 1월 출시 게임(jan_2027_games·game·1/15 무한대 무료·1/28 메트로이드 래버너스·언틸 던 2)을 ITEMS 맨 앞(최신 발행순)에 넣고 EVENTS·KEYWORDS·BLOG_LINK 추가, docs/images/ 4장은 블로그 /80·/88·/81·/89 오리지널 대표 이미지를 800×450 JPEG로 최적화해 docs/images/<id>.jpg로 반영. sacred_jewel 은 /90(1/2 12:30 공개 예정)이 아직 403이라 blogUrl 교체하지 않고 BLOG_LINK 주석에 12:30 이후 교체 메모만 남김. 앱 버전(21·1.2.17) 유지 — APK/AAB 빌드 없음.
# v70 (2027-01-02 01:05): 93건 중 v69에서 그대로 남았던 81건 story·desc를 진짜 새 문장으로 전면 재리라이트 — 카드 도입을 대화체 훅(반응·질문)으로 바꾸고 옆 사람에게 요약하듯 다시 씀(「국제시장 2」·「PAYDAY 3」 OK 샘플 톤). v68→v70 story 유사도 0.85+ 0건(최대 0.845), desc도 0.88+ 0건. 금지 어미(데요·반말·랍니다·음슴체·고요/잖아요/거든요) 0, 상대 날짜 0, 숫자·영문 고유명사 팩트 81건 162필드 전수 보존, length·따옴표 짝 정상. v69에서 이미 바꾼 12건(gukjesijang2·epic_payday3·mh_outlanders_s1·black_desert·angry_birds_3·harry_potter_drama·pubg_christmas_dinner·gfl2_2nd_coupon·pokemon_metamong_jamsil·chiikawa_popup·music_top01_meomuru·gear_headset)은 그대로. id·날짜·링크·이미지·picks·meta·keywords 그대로, 앱 버전(21·1.2.17) 유지 — APK/AAB 빌드 없음.
# v69 (2027-01-02 00:15): 93건 story·desc 전면 손 리라이트 — 선민님이 OK한 「국제시장 2」 믹스 버전·「PAYDAY 3」 샘플 톤(이야기하듯 요약 + 짧은 명사형 끊기 + 생활 위트 1줄)으로 186개 필드를 전부 다시 씀. 금지 어미(데요·반말·랍니다·음슴체·고요/잖아요/거든요) 0, 상대 날짜 0, 숫자 팩트 전수 보존. id·날짜·링크·이미지·picks·meta·keywords 그대로, 앱 버전(21·1.2.17) 유지 — APK/AAB 빌드 없음.
# v68 (2027-01-01 22:45): 93건 복붙 어미·메타 중복 전수 제거 — ① 카드마다 「~예요 → ~죠 → ~합니다」 3문장 공식으로 찍히던 story·desc 끝어미를 93편 story와 desc 86편 손으로 다시 씀: story 마지막 문장이 ~합니다/입니다로 끝나는 카드 58→9, ~죠 87→36, 인접 카드가 같은 호흡이던 자리 정리(요·연결어미 위주, 니다는 field당 1~2문장만) ② meta 중복 20건 정리 — gukjesijang2(m3 감독/m4 제작·배급으로 분리)·drama_uiwon·drama_heoking·twisted_wonderland_anime·kusuriya_movie·sll_winter·sacred_jewel·gift_drama·your_ground·poe2·cyberpunk_nc·cross2·hope_movie·music_iu·music_zb1·music_rain_younha·music_top01·music_top05·music_top06·music_rain_paulkim ③ 오탈자 돌려되지→돌려받지 ④ FREEZE 금지 어미(는데요·반말·고요/잖아요/거든요·랍니다/답니다·음슴체·ㄹ+습니다·상대 날짜) 0건. 앱 버전(21·1.2.17) 유지 — APK/AAB 빌드 없음.
# v67 (2027-01-01 21:48): FREEZE 전수 검수 — 절대 금지 0건(∼는데요·반말·고요/잖아요/거든요·랍니다/답니다·음슴체 0), 1/1 저녁 기준 지난 일정·지난 표현 정리: ① 종료된 12/31·1/1 일정의 현재형 문장을 과거형으로(nikke_new_year·black_desert·pubg_christmas_dinner·playinthebox_pokemon·lovelive_15th_seongsu·ganadi_post_yeouido·chiikawa_clinic_yeouido) ② angry_birds_3 모순 해소 — 4구 키캡 상영회는 12/26~27 종료, 캐릭터 무대인사는 1/3까지 진행(제목·tier·story) ③ cookierun_lotteworld 최신화 — 1/1~3/1 신규 퍼레이드 '모험의 시작' 16:30·포토타임 12:30·15:30·17:00(3/1 연장)·AR 체험·부산 매직 윈터 아카데미, 크리스마스 공연은 종료 ④ signal_drama hook·badge·meta의 '후속작 방영 중' → '후속작은 12월 28일 종영' ⑤ 상대 연도 제거 — dune3 '내년 1월 초'→'2027년 1월 초', lostark_showcase '내년 여름'→'2027년 여름'·'열려'→'열렸으니', epic_free '올해 10회째'→'이번 10회째' ⑥ gwangju_pokemon_fossil 지난 휴관일(12/28) 정리 → 매주 월요일·1/1 휴관, wuwa_ajit_gangnam 1/1 시상식 '늦춰집니다'→'늦춰졌어요', music_zb1_fine_control '열립니다'→'열렸습니다' ⑦ 요/죠 3연속 4건 해소(epic_payday3·nikke_new_year·netflix_jan_2027·sll_winter desc/story) ⑧ 검수 중 '앵그리버드3'·'쿠키런'은 원문(dan/뉴시스 12/29)으로 확인. 앱 버전(21·1.2.17) 유지 — APK/AAB 빌드 없음.
# v66 (2027-01-01 10:52): 반말·오타·랍니다 즉시 수정 — ① epic_payday3 desc "확인해야 한다."→"확인해 보시는 게 좋아요.", "확인할 수 있다."→"확인할 수 있어요." ② sll_winter desc "준우승 교톰사고 몫은 1,000만 원이다."→"…1,000만 원이에요."(교톰사고는 김민교 팀의 실제 팀명으로 확인됨) ③ nikke_new_year story "수월하답니다."→"수월해요." ④ harry_potter_drama desc "2월 8일(월)이랍니다."→"2월 8일(월)입니다." ⑤ jan_2027_movies desc "두 판)이랍니다."→"두 판)입니다." ⑥ netflix_jan_2027 story "확인하시길 바랍니다."→"확인해 주세요." 앱 버전(21·1.2.17) 유지 — APK/AAB 빌드 없음.
# v65 (2027-01-01 02:56): 출시 전 전수 점검 ① 오늘의 픽 큐레이션에서 상대 카운트다운 제거 — 아이유 tag "D-4 정규 6집 · 1/4 발매"→"1/4 오후 6시 발매 · 정규 6집"(1/3 출시일에도 D-4로 굳어 있던 버그), 12/31 만료 팝업 3건(플레이인더박스·가나디·러브라이브) picks에서 삭제 ② eventEndTime 3건 추가 — genshin_73 "18:59"(7.3 전반 기원 1/5 18:59 마감), epic_free "03:00"(스팀 겨울세일 1/5 03:00 마감), lol_season3_end "23:59" ③ lol_season3_end 제목·meta1Val의 "D-9" 제거(블로그 /66 제목과 동일하게) ④ kratea ★ 표기 → 10단계 ⑤ story↔desc 8자 겹침 정리 9건(epic_payday3·harry_potter_drama·stranger_things_seongsu·lotteria_pokemon_train·gbc_cafe_hapjeong·sll_winter·angry_birds_3·lostark_showcase·kratea). 앱 버전(21·1.2.17) 유지 — APK/AAB 빌드 없음.
# v64 (2027-01-01 01:10): 에픽 홀리데이 세일 15일차(마지막 주간) 무료 게임 PAYDAY 3(페이데이 3, 2027-01-01 01:00~2027-01-08 01:00 KST) —
#   종료된 14일차 epic_another_crab(어나더 크랩스 트레저) 완전 삭제(items·EVENTS·KEYWORDS·PLATFORMS·COMPANY·BLOG_LINK, docs/images/epic_another_crab.jpg 제거),
#   항목 id epic_payday3을 ITEMS[0] 맨 앞에 추가(새 썸네일 docs/images/epic_payday3.jpg 800×450 JPEG · 글자·로고·캐릭터 없는 오리지널 밤 금고 하이스트 일러스트), svg·POSTERS "payday3" 신설.
#   Starbreeze Entertainment · 2023-09-21 출시 · 1~4인 협동 하이스트 FPS · 에픽 정가 32,300원 → 0원(스팀 정가 30,400원·지금 -50% 15,200원·역대 최저 9,120원),
#   스팀 47% 복합적(52,146개)·한국어 32% 대체로 부정적(1,201개)·메타크리틱 66점(유저 3.5) · 한국어 화면·자막 공식 지원(음성 미지원) · eventEnd 2027-01-08 · eventEndTime 01:00.
#   PICKS 첫 항목을 에픽 무료 페이데이 3로 교체, EVENTS·KEYWORDS·PLATFORMS·COMPANY·BLOG_LINK 갱신. 앱 버전(21·1.2.17) 유지 — APK/AAB 빌드 없음.
# v63 (2026-12-31 12:05): ① nikke_new_year 최신화 — 12/31 11:00~18:00 점검, 점검 후 FAIRY TALE'S END·레이드 러시·챔피언 아레나 시즌 5, 1/1 00:00~1/22 04:59 도로시 : 갓데스·스노우 화이트 : 헤비암즈 재모집, 신년 스텝업(4단계 31회) · 선택 확정 9종 · BONUS RECRUIT 1,400Pt, 최대 115회 모집, 교환 코드 5종 1/27까지. ② black_desert 최신화 — 12/31 23:59 마감 쿠폰 9종(LIGHTUPNIGHT2026·AWAKENINGAGENT·LOSTCHAPTER·BEYONDTHEVEIL·TOMORROWUNFOLDS·WHISPERSWITHIN·FACEWHATREMAINS·THEBALLISCOMING·FINALCOUNTDOWN), eventEndTime 23:59, 남은 쿠폰(26PlayersChoice·RADIANTADVENTURE 등) 안내. ③ 두 항목을 ITEMS 맨 앞으로 이동(오늘 기준 활성 최신순), EVENTS·KEYWORDS·COUPON_CODES 갱신. 앱 버전(21·1.2.17) 유지 — APK/AAB 빌드 없음.
# v62 (2026-12-31 05:10): 93건 전수 점검 — ① story(상단 박스: 어떤 작품·한 줄 판단·위트) ↔ desc(하단 본문: 보상·조건·주의점·일정) 역할 분리, 중복 0 ② 스펙 나열식·설명서 말투 제거(사람 말투·연결어미) ③ 상대 날짜 0 ④ gfl2_2nd_coupon·disney_dinto_yeouido 등 마감 지난 항목 정리 + eventEndTime(18:59·11:00) 도입 ⑤ 카테고리별 라벨(보상·조건 한눈에 / 행사·입장 안내 / 곡·공연 포인트 …) ⑥ 근거 없는 rating 별점 데이터 전부 제거 ⑦ couponCodes 필드(소녀전선2·니케·검은사막·로스트아크) — 앱 상세 원탭 복사 버튼용.
# v61 (2026-12-31 04:35): 에픽 홀리데이 세일 14일차 무료 게임 Another Crab's Treasure(어나더 크랩스 트레저, 12/31 01:00~2027-01-01 01:00 KST) —
#   종료된 13일차 epic_survivalists(더 서바이벌리스트) 완전 삭제(items·EVENTS·KEYWORDS·PLATFORMS·COMPANY·BLOG_LINK, 이미지 파일 제거),
#   항목 id epic_another_crab을 ITEMS[0] 맨 앞에 추가(새 썸네일 docs/images/epic_another_crab.jpg 800×450 JPEG · 글자·로고·UI 없는 오리지널 수중 산호초 왕국 일러스트), svg·POSTERS "anothercrab" 신설.
#   Aggro Crab · 2024-04-26 출시 · 수중 소울라이크('게크소울') · 에픽 32,000원 → 0원(스팀 역대 최저 12,800원·-60%),
#   스팀 93% 매우 긍정적(17,270개)·메타크리틱 78점 · 한국어 화면·자막 공식 지원(음성 미지원) · 다음 무료 '미스터리 게임 16'(2027-01-01 01:00~01-08 01:00 주간 마무리).
#   odinq_prereg 상대 날짜 정리 — tier·badges·title·hook·story의 '오늘'을 절대 날짜(12월 29일 / 12/29)로 교체.
#   앱 버전(latest_app_version_code 21·1.2.17) 유지 — APK/AAB 빌드·업로드 없음.
# v59 (2026-12-30 11:25): 오늘 11:06 공개한 오전 게임 글 /78 「소녀전선2 2주년 쿠폰 18종 — 12월 30일 18시 59분 마감」을 항목 id gfl2_2nd_coupon(items[0] 최상단 · 새 썸네일 docs/images/gfl2_2nd_coupon.jpg = 12/30 오전 대표 이미지 800×450 JPEG 복사)로 즉시 반영.
#   maple_winter 경고 수정 — eventEnd "2026-12-17" · eventOpen False로 내려 오늘의 픽에서 완전히 제외(앱에 설치된 v1.2.17 내장값의 eventEnd 2026-12-30이 원격 eventEnd "" 때문에 되살아나 "오늘 겨울 업데이트" 100점 1순위로 뜨던 버그).
#   epic_survivalists eventEnd "2026-12-30"(오늘 밤 1시 마감 → 오늘 마감 100점), 12/30 기준 computeDailyPicks 최상위: 디즈니×딘토 팝업(100·오늘 마감·toStart -6) → 에픽 무료 더 서바이벌리스트(100) → 소녀전선2 2주년 쿠폰(100) → 천사의 알(96) → 1월 개봉 영화(74) → 아이유(53). 앱 버전(21·1.2.17) 유지 — APK/AAB 빌드 없음.
# v58 (2026-12-30 01:05): 에픽 홀리데이 세일 13일차 무료 게임 The Survivalists(더 서바이벌리스트, 12/30 01:00~12/31 01:00 KST) —
#   종료된 12일차 epic_alien_isolation(에이리언: 아이솔레이션) 삭제(items·EVENTS·KEYWORDS·PLATFORMS·COMPANY·BLOG_LINK·IMAGE_QUERY, 이미지 파일 제거),
#   항목 id epic_survivalists를 ITEMS[0] 맨 앞에 추가(새 썸네일 docs/images/epic_survivalists.jpg 800×450 JPEG · 글자·로고·UI 없는 오리지널 시네마틱 무인도 야영지 일러스트), svg·POSTERS "survivalists" 신설.
#   한국 스토어 정상 무료·한국어 화면·자막 공식 지원, 에픽 정가 26,000원(해외 $24.99) → 0원, 스팀 76% 긍정적(8,181개)·메타크리틱 69점,
#   Team17, 2020-10-09 출시, 최대 4인 온라인 협동, 원숭이 길들이기·무인도 생존 샌드박스. 다음 무료 '미스터리 게임 15'(12/31 01:00).
#   오늘의 픽 12.30 기준 갱신(1 에픽 무료 더 서바이벌리스트 → 2 오딘Q 사전예약 → 3 디즈니 × 딘토 팝업(오늘 마감) → 4 플레이인더박스 포켓몬·가챠 팝업 → 5 아이유 정규 6집 → 6 기묘한 이야기 10주년 팝업).
#   maple_winter EVENTS 정정(쇼케이스 선물 마감 12/30이 아니라 '겨울 업데이트' 자체는 진행 중 → 2026-12-17 ~ 종료일 없음 · eventOpen True) —
#   12/30 기준 computeDailyPicks 1순위 disney_dinto_yeouido(오늘 마감 100) → 2순위 epic_survivalists(오늘 시작 96) → 3순위 angels_egg(96) 확인.
#   앱 버전(latest_app_version_code 21·1.2.17) 유지 — APK/AAB 빌드·업로드 없음.
# v57 (2026-12-29 18:25): 오늘 17:13 공개된 오후 글 /77 「2027년 1월 개봉 영화 — 1일 뽀로로, 6일 와일드우드·13일 쥬만지」를 항목 id jan_2027_movies(movie · 2027-01-01~01-27 · 1/1 뽀로로·1/6 5편·1/13 6편·1/20 약사의 혼잣말·1/21 브레드이발소·1/27 광야시대)로 ITEMS[2](오딘Q 아래·4파트 앞)에 추가.
#   새 썸네일 docs/images/jan_2027_movies.jpg = downloads/gamebebe-dec29-31/2026-12-29-pm-movie-jan2027-800.jpg(800×450 JPEG, /77 대표 이미지 복사). blogUrl=BLOG+77, 이벤트 2027-01-01~01-27(1월 개봉 영화·eventOpen), 정보 기준 KOBIS·KMDb 2026-12-28.
#   오늘의 픽·앱 버전(21·1.2.17) 유지 — APK/AAB 빌드 없음.
# v56 (2026-12-29 17:30): 오늘 오후 14시 공개된 4파트 글 4편(/69 의원님이 보우하사 · /70 국제시장2 · /71 아이유 컴백 · /72 요네즈 켄시 내한)을 ITEMS 앞쪽(에픽 무료·오딘Q 아래 ITEMS[2~5])에 반영.
#   기존 항목 3개(drama_uiwon·music_iu_unknown_person·music_yonezu_tour_seoul)는 글 링크로 blogUrl 연결(/69·/71·/72)하고 최신 원고 내용으로 문구·메타 갱신하며 앞쪽으로 이동,
#   누락된 /70 국제시장2를 새 항목 id gukjesijang2(movie · 2027-01-27 개봉 · 이성민·강하늘 · 윤제균 · 전편 1,426만)로 추가 + 새 썸네일 docs/images/gukjesijang2.jpg 800×450 JPEG(downloads/gamebebe-4part/drama2-hero.png 변환) + 예고편 4bGeW5ellD4(oEmbed CJ ENM Movie 확인).
#   오늘의 픽: 아이유 픽 링크를 /71로 갱신, computeDailyPicks 실행 결과 1순위 에픽 무료 에이리언: 아이솔레이션 유지(픽 6개·순서 변동 없음). 기간 종료된 에픽·지난 팝업 0건(정리 대상 없음). 앱 버전(21·1.2.17) 유지 — APK/AAB 빌드 없음.
# v55 (2026-12-29 10:05): 고퀄리티 썸네일 4장(gwangju_pokemon_fossil·lol_season3_end·netflix_jan_2027·epic_alien_isolation) 교체 반영·imageUrl ?v=3 캐시 갱신,
#   12/29 01:00 종료된 에픽 11일차 epic_monument3(모뉴먼트 밸리 3) 삭제(items·EVENTS·KEYWORDS·PLATFORMS·COMPANY·BLOG_LINK) — computeDailyPicks 1순위 오류(모뉴먼트 밸리 3 잔류) 해소,
#   12/29 10시 발행 블로그 /68「오딘Q 사전예약 오늘 29일 11시 — 보상 6종·1월 26일 출시」를 항목 id odinq_prereg로 ITEMS[1](에픽 무료 에이리언 아래·넷플릭스 위)에 추가(새 썸네일 docs/images/odinq_prereg.jpg 800×450 JPEG).
#   12.29 기준 오늘의 픽 6개 갱신(1 에픽 무료 에이리언: 아이솔레이션 → 2 오딘Q 사전예약 → 3 디즈니 × 딘토 팝업 → 4 플레이인더박스 포켓몬·가챠 팝업 → 5 아이유 정규 6집 → 6 기묘한 이야기 10주년 팝업), 종료된 SLL 결과 픽 제거. 앱 버전(latest_app_version_code 21·1.2.17) 유지 — APK/AAB 빌드·업로드 없음.
# v54 (2026-12-29 01:10): 에픽 홀리데이 세일 12일차 무료 게임 Alien: Isolation(에이리언: 아이솔레이션, 12/29 01:00~12/30 01:00 KST) —
#   항목 id epic_alien_isolation을 ITEMS[0] 맨 앞에 추가(새 썸네일 docs/images/epic_alien_isolation.jpg · 글자·로고·정면 얼굴 없는 오리지널 일러스트), 기존 epic_monument3는 아래에 유지.
#   한국 스토어 정상 무료·한국어 공식 미지원(영어 등 9개 언어·유저 한글패치), 에픽 정가 43,000원(해외 $39.99) → 0원, 스팀 93% 매우 긍정적·메타크리틱 81점,
#   Creative Assembly / SEGA, 2014, 우주 정거장 잠입 서바이벌 호러. 다음 무료 '미스터리 게임 14'(12/30 01:00).
#   오늘의 픽 12.29 TUE 기준 1 니케 신년 방송 쿠폰 5종 → 2 SOOP SLL 윈터 결승 결과 → 3 에픽 무료 에이리언: 아이솔레이션 → 4 광주 포켓몬 화석 박물관 → 5 앵그리버드 3 → 6 해리 포터 드라마.
#   앱 버전(latest_app_version_code 21·1.2.17) 유지 — APK/AAB 빌드·업로드 없음.
# v53 (2026-12-28 17:15): 오늘 오후 발행 블로그 /67 「넷플릭스 1월 신작 — 5일 흑백요리사3, 14일 삼체2·19일 애니」를 항목 id netflix_jan_2027로 ITEMS[0] 맨 앞(애니 탭)에 즉시 반영,
#   어제 누락된 /65 「광주 포켓몬 화석 박물관 예매」를 항목 id gwangju_pokemon_fossil(items[2], 애니 탭·popup)로 정식 추가(국립광주과학관 2026-12-19~2027-08-31 · 매일 10시 3주 뒤 오픈 · 12/28 휴관 · 성인 15,000원 · 90분 회차).
#   캐릭터 연상 소지가 있던 썸네일 4장(pokemon_metamong_myeongdong·shinchan_bakery_jamsil·rilakkuma_haikyuu_hongdae·chiikawa_clinic_yeouido)을 캐릭터·얼굴·로고·글자·생물체가 전혀 없는 순수 오리지널 일러스트로 교체(+ imageUrl ?v=2),
#   새 썸네일 docs/images/netflix_jan_2027.jpg(post67 hero 800×450)·docs/images/gwangju_pokemon_fossil.jpg(오리지널 화석 전시실 일러스트 800×450). 오늘의 픽·앱 버전(21·1.2.17) 그대로 — APK/AAB 빌드 없음.
# v52 (2026-12-28 15:00): lol_season3_end 썸네일 저작권 안전 교체 — 라이엇 26.24 패치 노트 공식 '승리의 리븐' 일러스트를 제거하고,
#   캐릭터·로고·글자·UI·모방 화풍이 전혀 없는 순수 오리지널 16:9 일러스트(인디고·골드 톤의 추상 e스포츠 우승 크리스탈 트로피·크리스탈 검·문양 없는 깃발이 놓인 고대 아레나)로 교체.
#   docs/images/lol_season3_end.jpg 800×450 JPEG 덮어씀, imageUrl ?v=2 캐시 갱신. 콘텐츠·오늘의 픽·앱 버전(21·1.2.17) 그대로 — APK/AAB 빌드 없음.
# v51 (2026-12-28 14:55): 오늘 오전 10:38 발행한 블로그 /66 「롤 시즌 종료일 2027년 1월 6일 — 승리의 리븐 15승·명예 3레벨」을 앱 게임탭에 즉시 반영 —
#   항목 id lol_season3_end items[0](최신순 1번), 새 썸네일 docs/images/lol_season3_end.jpg(800×450, 라이엇 26.24 패치 노트 공식 '승리의 리븐' 일러스트 1920×1080에서 변환 — mon2-am-hero.png는 sll_winter.jpg와 같은 그림이라 중복 검사에 걸려 교체),
#   2026 시즌 3 종료 2027-01-06 23:59 KST(D-9)·승리의 리븐 랭크 15승(솔로·2인+자유 랭크 합산·티어 무관)+명예 3레벨 이상·최종 티어 크로마·영원석 2 캡슐,
#   2027 시즌 1은 27.1 패치와 함께 랭크 질주 시작·표시 랭크 아이언 IV 초기화(한국 서버 27.1 점검 시각은 12/28 기준 미공개). 오늘의 픽은 그대로 유지.
#   앱 버전(latest_app_version_code 21·1.2.17) 유지 — APK/AAB 빌드·업로드 없음.
# v50 (2026-12-28 01:10): 에픽 홀리데이 세일 11일차 무료 게임 Monument Valley 3(모뉴먼트 밸리 3, 12/28 01:00~12/29 01:00 KST) — 항목 id epic_unbeatable→epic_monument3(새 썸네일 docs/images/epic_monument3.jpg), ITEMS[0] 최상단,
#   한국 스토어 정상 무료·한국어 인터페이스·자막 지원(음성 없음), 에픽 정가 15,300원(스팀 정가 16,100원·겨울세일 35% 10,460원) → 0원, 스팀 93% 매우 긍정적(2,288개), ustwo games, 착시 건축 퍼즐·시리즈 첫 배 직접 조종·플레이 2~4시간,
#   오늘의 픽 12.28 MON 기준 1 니케 신년 방송 쿠폰 5종 → 2 SOOP SLL 윈터 결승 결과 → 3 에픽 무료 모뉴먼트 밸리 3 → 4 광주 포켓몬 화석 박물관 → 5 앵그리버드 3 → 6 해리 포터 드라마.
#   앱 버전(latest_app_version_code 21·1.2.17) 유지 — APK/AAB 빌드·업로드 없음.
# v49 (2026-12-27 23:00): SLL 윈터 결승 확정 — 낙구리방범대 3:1 교톰사고 역전 우승(12/27 18:00 잠실 DN 콜로세움 · 우승 2,000만 원·준우승 1,000만 원),
#   sll_winter 완료 상태로 갱신 · 20:30 마감된 용산 산리오 물음표 상점(sanrio_question_shop) 지난 일정 정리 규칙대로 삭제(items·EVENTS·KEYWORDS·PLATFORMS·COMPANY·BLOG_LINK),
#   오늘의 픽 12.27 SUN 밤 기준 1 니케 신년 방송 쿠폰 5종 → 2 SOOP SLL 윈터 결승 결과 → 3 에픽 무료 UNBEATABLE → 4 광주 포켓몬 화석 박물관 → 5 앵그리버드 3 → 6 해리 포터 드라마.
#   앱 버전(latest_app_version_code 21·1.2.17) 유지 — APK/AAB 빌드·업로드 없음.
# v48 (2026-12-27 20:35): 니케 새해 특별 방송(12/27 19:00) 확정 결과 반영 — nikke_new_year 갱신
#   교환 코드 5종(DOROTHY2027GIFT·MATIS2027GIFT·EDEN2027GIFT·COUNTERS2027GIFT·GODDESS2027GIFT, 2027-01-27 23:59까지)·신규 필그림 SSR 도로시 : 갓데스(1/1 00:00~1/22 04:59 픽업, 지원형·수냉·버스트 II·SMG)·
#   스토리 이벤트 FAIRY TALE'S END(12/31 점검 후~1/21 04:59)·총 115회 이상 모집 기회·한정 코스튬 「승리의 여신」(1/1~1/22)·애장품 4종(티아·D·리터·율하)·콜라보 이벤트 퀘스트 예고,
#   오늘의 픽 12.27 SUN 저녁 기준 1 니케 신년 방송 쿠폰 5종·도로시 갓데스 픽업 → 2 SOOP SLL 윈터 결승(진행 중) → 3 산리오 물음표 상점 → 4 에픽 무료 UNBEATABLE → 5 앵그리버드 3 → 6 해리 포터 드라마.
#   앱 버전(latest_app_version_code 21·1.2.17) 유지 — APK/AAB 빌드·업로드 없음.
# v47 (2026-12-27 14:45): 주간 점검 C·D — 종료 4건 삭제(silver_palace·gta6_tga·demon_slayer_2026·jump_festa), 시제 어긋난 7건 문구를 12/27 기준으로 정리
#   (twisted_wonderland_anime 1화 공개 중·2화 12/30, neverness_1_6 1.6 적용 중, pubg_christmas_dinner 12/31 11시 마감·핫타임 종료, wuwa_40 4.0 적용 중,
#   hsr_48 4.8 적용 중, sacred_jewel·gift_drama 오늘(12/27) 8회 방영), music_top01~10 차트 기준일(2026-12-23 20:00) 명시, PICKS 산리오 배지 이모지 제거.
#   앱 버전(latest_app_version_code 21·1.2.17)은 유지 — 빌드·스토어 업로드 없음. 모던 UI(v1.3.0)는 index.html에 반영.
# v46 (2026-12-27 01:20): 에픽 홀리데이 세일 10일차 무료 게임 UNBEATABLE(12/27 01:00~12/28 01:00 KST) — 항목 id epic_deathloop→epic_unbeatable(새 썸네일 docs/images/epic_unbeatable.jpg), ITEMS[0] 최상단,
#   한국 스토어 정상 무료·한국어 미지원(영어·일본어·중국어 간체), 스팀 정가 29,800원(겨울세일 40% 17,880원)·에픽 100% 0원, 스팀 전체 93% 매우 긍정적(8,070개)·최근 30일 98%(624개), D-CELL GAMES 개발·Playstack 배급, 2025-12-09 출시,
#   음악이 불법인 세상의 2버튼(위·아래) 리듬 어드벤처(스토리 6~8시간 + 아케이드 무제한), 오늘의 픽 12.27 SUN 기준 6개(산리오 물음표 상점 → 에픽 무료 UNBEATABLE → SOOP SLL 윈터 결승 → 승리의 여신: 니케 → 앵그리버드 3 → 해리 포터 드라마)
# v45 (2026-12-26 17:36): 주말 나들이·마감 유입용 오늘의 픽 순서 조정 — 산리오 물음표 상점(/63)을 2번 자리(앵그리버드 3 /59 바로 옆)로 이동, 배지 `🎀 내일 12/27 20:30 마감`으로 마감 임박 강조. 1 앵그리버드 3 → 2 산리오 물음표 상점 → 3 에픽 무료 데스루프 → 4 해리 포터 드라마 → 5 SOOP SLL 윈터 결승 → 6 승리의 여신: 니케. (항목·이미지 변경 없음)
# v44 (2026-12-26 17:35): 용산 산리오 물음표 상점 팝업(/63 공개 발행 17:19) 추가 — 항목 id sanrio_question_shop items[0](새 썸네일 docs/images/sanrio_question_shop.jpg, popup=True), 12/27 20:30 마감·머리띠 선착순 1,000명·금·토·일 사전예약+현장 대기·3만 원 메시지 카드·5만 원 캔뱃지, 오늘의 픽 배그 콘솔 핫타임(종료) → 산리오 물음표 상점 교체
# v43 (2026-12-26 10:52): 승리의 여신: 니케 새해 특별 방송 「방주에서 전하는 새해 소식」(12/27 18:30 카운트다운 · 19:00 본방송, 공식 유튜브) — 항목 id nikke_new_year items[0] 추가(새 썸네일 docs/images/nikke_new_year.jpg, /62 글), FULL BURST 3차 12/26 05:00~28일 04:59·겨울 이벤트 12/31 04:59 마감·레이드 러시 12/31~1/27, 오늘의 픽 점프페스타(오늘 10시 다시보기) → 니케 새해 특별 방송 교체
# v42 (2026-12-26 01:20): 에픽 홀리데이 세일 9일차 무료 게임 데스루프(DEATHLOOP, 12/26 01:00~12/27 01:00 KST) — 항목 id epic_sea_of_stars→epic_deathloop(새 썸네일 docs/images/epic_deathloop.jpg), ITEMS[0] 최상단,
#   한국 스토어 정상 무료·한국어 자막(텍스트) 지원, 메타크리틱 88·오픈크리틱 88(91% 추천), 스팀 정가 67,000원·에픽 $59.99, 아르케인 리옹 개발·베데스다 유통,
#   오늘의 픽 12/26 SAT 기준 6개(앵그리버드 3 키캡 상영회·무대인사 1번 → 에픽 데스루프 → 해리 포터 드라마 → SOOP SLL 윈터 결승 → 배그 크리스마스 디너 → 점프페스타 2027),
#   배그 핫타임 문구 12/26(콘솔 08:00~14:00 · PC는 새벽 2시까지) 기준으로 정리
# v41 (2026-12-25 22:50): 주말(12/26~27) 유입 최적화 — 해리 포터 드라마 `매주 월 10시 공개 · 한국어 더빙 · 12세` 반영,
#   앵그리버드 3 카드 대표 배지·부제를 `12/26~27 키캡 상영회·무대인사`로 정돈(ITEMS 순서는 해리 포터 [0] 유지),
#   SLL 결승 12/27 18시·점프페스타 전체 다시보기 12/26 10시·크로스 2·천천히 강렬하게 파트3·가족계획2·너의 그라운드·짱구(계속 상영) 이벤트 상태 최신화,
#   오늘의 픽 12/26~27 주말 기준 6개(앵그리버드 3 → 해리 포터 드라마 → SOOP SLL 윈터 결승 → 에픽 씨 오브 스타즈 → 배그 크리스마스 디너 → 점프페스타 2027)
# v40 (2026-12-25 17:40): HBO 오리지널 '해리 포터와 마법사의 돌' 1·2화 쿠팡플레이 공개(/61, 12/25 17:00) 추가 — items[0](최신순).
#   8부작 · 1화 The Boy Who Lived 62분 · 2화 The Sorting Hat 66분 · 한국어 자막 · 와우 회원 전용 안내 · 해외 3화 1/4 10:00 / 국내 3화 이후 미공지
#   + 썸네일 docs/images/harry_potter_drama.jpg(글자 0, 800×450, 히어로 이미지에서 변환) + 오늘의 픽 12/25 저녁 기준(해리 포터 → 배그 핫타임 → 몬스터헌터 → 크로스 2 → 천천히 강렬하게 파트3 → 에픽 씨 오브 스타즈)

# v39 (2026-12-25 10:45): 배그 20시 핫타임 유입 강조 — pubg_christmas_dinner tier `🔥 오늘 20시 핫타임 · 300 G코인` · badges `오늘 20시 핫타임`(hot)/`300 G코인 + 밀수품 쿠폰 100장`(free),
#   제목·훅·핫타임 안내를 오늘(12/25) 저녁 8시 기준으로 갱신(PC 20:00~26일 02:00 · 로비 입장 + 누적 60분 생존 · 콘솔 26일 08:00~14:00)
#   + 천천히 강렬하게(tantara) badges `오늘 17시 파트3`(hot)/`16~22화 완결`(cat) · tier `🔥 오늘 17시 파트3 완결`
#   + 오늘의 픽 12/25 낮~저녁 기준 6개: 몬스터헌터 시즌 1 → 배그 핫타임 → 크로스 2 → 에픽 씨 오브 스타즈 → 천천히 강렬하게 파트3 → 앵그리버드 3
# v38 (2026-12-25 10:45): 몬스터헌터 아웃랜더스 시즌 1 '작일의 하늘, 창광의 밤'(/60, 12/25 05:00 개막~2/18) 추가 — items[0](최신순).
#   용암 호수(다섯 번째 지역)·메인 스토리 7·8장·융정화 · 유미아(차지액스·용, 12/25~1/22)·비트라나(랜스·얼음, 1/22~2/18)
#   · 진오우거 특별 사냥 12/25 12:00~1/7 · 빛을 굴복시킨 루가 에알다 1/1~2/18 · 테오 테스카토르 1/29~2/14 · 베로다 무료 영입 12/25~1/22
#   + 썸네일 docs/images/mh_outlanders_s1.jpg(글자 0, 800×450, 히어로 이미지에서 변환) + 오늘의 픽 12/25 오전 기준 갱신(시즌 1 개막 추가)
# v37 (2026-12-25 01:20): 에픽 8일차 무료 게임 씨 오브 스타즈: 선셋 에디션(Sea of Stars: Sunset Edition, 12/25 01:00~12/26 01:00 KST) — 항목 id epic_fortune_seller→epic_sea_of_stars(새 썸네일 docs/images/epic_sea_of_stars.jpg),
#   한국 스토어 정상 무료·한국어 지원(음성 없음)·12세이용가, 메타크리틱 87·스팀 12,400여 개 80%대 후반 매우 긍정적(한국어 232개 67% 복합적), 스팀 정가 37,500원 → 겨울세일 50% 18,750원, DLC 8시간+ 포함. 오늘의 픽 12/25 기준, 에픽 항목을 items[0]으로 배치
# v36 (2026-12-24 17:25): 애니메이션 영화 '앵그리버드 3: 버드 아일랜드를 지켜라!'(/59, 12/24 개봉) 추가 — items[0](최신순).
#   97분·전체관람가 · 롯데시네마 4구 키캡 상영회 12/26~27(10개 지점 1회차·성인 15,000원) · 레드·실버 코스튬 무대인사 12/26~1/3 수도권 15개 지점 · CGV 서프라이즈 쿠폰 12/24 기준 5,500명 소진
#   + 썸네일 docs/images/angry_birds_3.jpg(글자 0, 800×450, 히어로 이미지 크롭) + 오늘의 픽 12/24 오후 기준 갱신(앵그리버드 3 개봉 추가)
# v35 (2026-12-24 10:40): 배그 '크리스마스 디너!' 이벤트(/58, 12/24 11:00~12/31 11:00) 추가 — items[0](최신순).
#   에란겔 일일 미션 5개 → 룰렛 최대 5,000 G-Coin(7일)·누적 30회 가을 카모 코트, 핫타임 12/25 20:00~26일 02:00 300 G-Coin+밀수품 쿠폰 100장
#   + 썸네일 docs/images/pubg_christmas_dinner.jpg(글자 0, 800×450) + 오늘의 픽 12/24 기준 갱신(배그 크리스마스 디너·크로스 2 추가, 지난 '오늘' 표시 정리)
# v34 (2026-12-24 05:40): 목록 최신순 — 빌드 시 날짜 자동 정렬(order_items) 제거, ITEMS에 적은 순서 그대로(최신 발행·갱신 순) 노출.
#   맨 위 epic_fortune_seller → sll_winter → 트위스티드 원더랜드 → 이환 1.6 → 포켓몬·애니 팝업(12/23 신규 25건) → 드라마·뮤직(v31) → 두번째 시그널 외(v30) → 크라테야 → 나머지
#   + 글자·카드형 썸네일 20장 전수 교체(뮤직 17 · 혹하는 로맨스 · 이환 1.6 · 트위스티드 원더랜드 — 글자 0 풀블리드 800×450) + imageUrl ?v=2 캐시 갱신
# v33 (2026-12-24 01:05): 에픽 7일차 무료 게임 포춘 셀러(Fortune Seller, 12/24 01:00~12/25 01:00 KST) — 항목 id epic_sandrock→epic_fortune_seller(새 썸네일 docs/images/epic_fortune_seller.jpg), 한국 스토어 정상 무료·한국어 지원(음성 없음), 스팀 85% 매우 긍정적(82개)·겨울세일 30% 5,460원. 오늘의 픽 12/24 기준, 에픽 항목을 items[0]으로 배치
# v32 (2026-12-23 22:50): SLL 윈터 4강 2경기 결과 — 낙구리방범대 3:1 불밧따연타(3세트 스맵 22:42 대회 최단시간) → 결승 교톰사고 vs 낙구리방범대(12/27 18:00), 맨 위 고정
# v31 (2026-12-23 20:45): 「핫작」 정식 출시 빌드 — 뮤직 탭 신설(인기곡 TOP10 10곡 · 최신곡·컴백 5 · 비 오는 날 4 · 눈 오는 날 3 · 드라이브·야간 5 = 21곡)
#   + 오늘(12/23) 전 분야 최신: 트위스티드 원더랜드 1화 디즈니+ 17:00 공개, 이환 1.6 업데이트(니샤·일로이),
#     의원님이 보우하사 1/16·혹하는 로맨스 1/25 첫 방송, 극장판 약사의 혼잣말 1/20 국내 개봉 확정(+요네즈 켄시 OST),
#     어벤져스: 둠스데이 누적 311만·듄: 파트 3 누적 65만 (12/22 KOBIS)
#   + 뮤직 항목 전용 필드 chips(뮤직 하위 칩)·listenUrl(공식 음원 페이지 — 앱 내 재생 없음) 추가
# v30 (2026-12-23 12:05): 앱 상세 모달 소제목 분기(행사·입장 안내 / 대회·일정 안내 / 게임·패치 핵심 / 곡·공연 포인트)
#   + 상대 날짜·오표기 정리 — 두번째 시그널 마지막회 12/28로 갱신, 러브 액츄얼리·천사의 알 개봉 후 계속(진행 중), "오늘/어제" 문구 제거
# v29: 팝업·전시·콜라보 카페 22건 추가 + 제목 맨 앞 [지역] 표기 + `팝업` 모아보기 필터(popup=true)
#   포켓몬(롯데리아 열차 키링·퍼니즘 해피 메타몽 잠실/명동·청계천 트리 빌리지·플레이인더박스 성수),
#   짱구(잠실 베이커리 카페·성수 체험전), 명조 띵조 아지트 강남, 이환·하이큐!! 애니메이트 페어,
#   리락쿠마×하이큐!! 홍대, 걸즈 밴드 크라이·뱅드림 MyGO!!!!! 합정·부산 카페, 에일리언 스테이지 홍대·부산,
#   치이카와 클리닉 여의도, 러브라이브! 15주년 성수, 디즈니 스타라이트 빌리지 성수, 가나디 우체국 여의도,
#   기묘한 이야기 10주년 성수, 진격의 거인展 FINAL 부산, 쿠키런 롯데월드 잠실, 디즈니×딘토 여의도
#   기존 스파이패밀리 팝업·주술회전 전시회 제목에도 [지역]을 붙였다.
# v28: 에픽 6일차 무료 게임 던전 크롤러(Dungeon Clawler, 12/23 01:00~12/24 01:00 KST) — 한국 스토어 정상 무료·한국어 지원, 스팀 88% 매우 긍정적·겨울세일 9,750원
# v27: SLL 윈터 4강 1경기 결과 — 교톰사고 3:2 팀운고트 정글(5세트 미드 김민교 빅토르) → 교톰사고 결승 진출, 4강 2경기 12/23 18:00 낙구리방범대 vs 불밧따연타
# v26: 데모닉 마작 한국어판 보강 — 스팀은 한국어 미지원, 스토브(STOVE)에 '황천마작'(스토브 한글화·15세 이용가·16,650원)으로 정식 출시 확인
# v25: 에픽 5일차 무료 게임 데모닉 마작(Demonic Mahjong, 12/22 01:00~12/23 01:00 KST) — 한국 스토어 지역 차단(출시 절차 확인 중), 스팀 95% 압도적으로 긍정적·겨울세일 25% 13,870원
# v24: black_desert 카드 썸네일이 kratea.jpg와 같은 그림으로 중복돼 있던 문제 수정 — 새 오리지널 일러스트(붉은 달 아래 혼령낫 든 사신)로 교체, imageUrl에 ?v=2 캐시 갱신
# v23: 천천히 강렬하게 /48 공개 발행(12/21 17:11) → tantara 블로그 링크를 12월 총정리 허브에서 /48로 연결 · POSTERS를 플랫 인디고로 정리
# v22: v1.2.17(21) 게시 확인 — latest_app_version_code 21 / "1.2.17" 반영 (자동 업데이트 안내 문구 갱신)
# v21: v1.2.16(20) 게시 확인 — latest_app_version_code 20 / "1.2.16" 반영 (자동 업데이트 안내 문구 갱신)

# v20: v1.2.15(19) 게시 확인 — latest_app_version_code 19 / "1.2.15" 반영 (자동 업데이트 안내 문구 갱신)
# v19: 마비노기 모바일 '적염의 군주: 크라테야'(12/21 06:00 입문·어려움 개방, /47) 추가 · 오늘의 픽 갱신 · 목록을 빌드 시점 기준
#      오늘 시작 → 마감 임박 → 최신 이슈 순으로 자동 정렬(order_items: 앱 render()가 ITEMS 순서 그대로 그리기 때문)
# v18: 에픽 4일차 무료 게임 그레이브야드 키퍼(Graveyard Keeper, 12/21 01:00~12/22 01:00 KST) — 한국 스토어 정상 수령·한국어 지원·공식 예고편, 다음 무료 '미스터리 게임 6'
# v17: SLL WINTER 8강 최종전 결과(불밧따연타·팀운고트 정글 2:0 승) → 4강 4팀 확정, 4강 12/22~23 · 결승 12/27
# 최신 앱 버전(v22, v1.2.17 게시 확인): 화이트+일렉트릭 인디고 플랫 디자인 전면 개편·그라데이션 제거
# - Play 스토어 Alpha 트랙에 '게시 완료'된 버전만 적는다. 아직 '검토 중'인 버전을 적으면
#   사용자가 스토어에 가도 [업데이트] 버튼이 없어 헛걸음한다.
# - 2026-12-21 14:11 Play Console 확인: 21 (1.2.17) '선택한 테스터에게 제공됩니다' (게시일 12/21 오후 2:11, 13:38 제출).
LATEST_APP_VERSION_CODE = 21
LATEST_APP_VERSION_NAME = "1.2.17"
LATEST_APP_UPDATE_NOTE = "화이트+일렉트릭 인디고 플랫 디자인 전면 개편 · 그라데이션 제거"

# 카드 썸네일 이미지: docs/images/<id>.jpg (800x450 JPEG)
IMG_BASE = "https://the0809cokr-ai.github.io/enter-radar/images/"
# 썸네일을 나중에 교체한 항목은 웹뷰·이미지 캐시를 피하려고 쿼리를 붙인다.
IMAGE_QUERY = {k: "?v=3" for k in (
    "gwangju_pokemon_fossil", "lol_season3_end", "netflix_jan_2027",
)}
IMAGE_QUERY.update({k: "?v=2" for k in (
    "black_desert", "drama_heoking", "music_drive_bol4", "music_rain_paulkim", "music_rain_younha",
    "music_snow_exo", "music_snow_iu", "music_snow_jungseunghwan", "music_top01_meomuru",
    "music_top02_bestie", "music_top03_illit", "music_top04_a2o", "music_top05_rescene_with",
    "music_top06_rescene_loveattack", "music_top07_choiyuree", "music_top08_soyeon",
    "music_top09_loveisblind", "music_top10_rescene_insideout", "music_yonezu_harugatomori",
    "neverness_1_6", "twisted_wonderland_anime",
    "pokemon_metamong_myeongdong", "shinchan_bakery_jamsil", "rilakkuma_haikyuu_hongdae", "chiikawa_clinic_yeouido",
)})


# ─────────────────────────── 포스터 SVG ───────────────────────────
def art(kind, a):
    """포스터 오른쪽(배지·평점과 겹치지 않는 중앙 오른쪽)에 놓는 그림."""
    shapes = {
        "scythe": (
            f'<g transform="translate(612,206) rotate(-14)">'
            f'<path d="M-86 132 L14 -104" stroke="{a}" stroke-width="14" stroke-linecap="round" fill="none"/>'
            f'<path d="M14 -104 q96 6 122 84 q-88 -36 -146 -22 z" fill="{a}" opacity="0.9"/>'
            f'<circle cx="14" cy="-104" r="12" fill="#fff" opacity="0.85"/></g>'
        ),
        "controller": (
            f'<g transform="translate(612,206)">'
            f'<rect x="-146" y="-64" width="292" height="128" rx="64" fill="none" stroke="{a}" stroke-width="12"/>'
            f'<circle cx="-72" cy="0" r="24" fill="{a}"/>'
            f'<circle cx="76" cy="-26" r="13" fill="{a}"/><circle cx="106" cy="8" r="13" fill="{a}"/>'
            f'<rect x="-94" y="-11" width="44" height="22" rx="6" fill="{a}"/></g>'
        ),
        "trophy": (
            f'<g transform="translate(612,202)">'
            f'<path d="M-70 -70 h140 v40 a70 70 0 0 1 -140 0 z" fill="none" stroke="{a}" stroke-width="12"/>'
            f'<path d="M-70 -54 h-34 a34 34 0 0 0 34 44 M70 -54 h34 a34 34 0 0 1 -34 44" fill="none" stroke="{a}" stroke-width="10"/>'
            f'<rect x="-8" y="40" width="16" height="44" fill="{a}"/>'
            f'<rect x="-52" y="84" width="104" height="16" rx="8" fill="{a}"/></g>'
        ),
        "jewel": (
            f'<g transform="translate(612,206)">'
            f'<path d="M0 -96 L92 -20 L0 118 L-92 -20 Z" fill="none" stroke="{a}" stroke-width="12"/>'
            f'<path d="M0 -96 L0 118 M-92 -20 L92 -20 M-46 -58 L46 -58" stroke="{a}" stroke-width="6" opacity="0.6"/></g>'
        ),
        "signal": (
            f'<g transform="translate(612,206)">'
            f'<circle r="132" fill="none" stroke="{a}" stroke-width="3" opacity="0.2"/>'
            f'<circle r="90" fill="none" stroke="{a}" stroke-width="4" opacity="0.4"/>'
            f'<circle r="48" fill="none" stroke="{a}" stroke-width="6" opacity="0.75"/>'
            f'<rect x="-18" y="-66" width="36" height="86" rx="8" fill="{a}"/>'
            f'<rect x="-6" y="-108" width="12" height="46" rx="4" fill="{a}"/>'
            f'<path d="M-30 34 l-14 40 M30 34 l14 40" stroke="{a}" stroke-width="8" stroke-linecap="round"/></g>'
        ),
        "mic": (
            f'<g transform="translate(612,200)">'
            f'<rect x="-34" y="-96" width="68" height="150" rx="34" fill="none" stroke="{a}" stroke-width="12"/>'
            f'<path d="M56 -80 l70 40 M56 -40 l70 40" stroke="{a}" stroke-width="8" stroke-linecap="round" opacity="0.7"/>'
            f'<path d="M0 56 v46 M-40 102 h80" stroke="{a}" stroke-width="10" stroke-linecap="round"/></g>'
        ),
        "baseball": (
            f'<g transform="translate(612,206)">'
            f'<circle r="96" fill="none" stroke="{a}" stroke-width="12"/>'
            f'<path d="M-58 -76 q34 38 0 76 q-34 38 0 76" fill="none" stroke="{a}" stroke-width="8" opacity="0.75"/>'
            f'<path d="M58 -76 q-34 38 0 76 q34 38 0 76" fill="none" stroke="{a}" stroke-width="8" opacity="0.75"/></g>'
        ),
        "mask": (
            f'<g transform="translate(612,206)">'
            f'<path d="M-86 -70 q86 -34 172 0 q-6 106 -86 152 q-80 -46 -86 -152 z" fill="none" stroke="{a}" stroke-width="12"/>'
            f'<path d="M-52 -18 l44 26 M52 -18 l-44 26" stroke="{a}" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="M-26 68 q26 14 52 0" fill="none" stroke="{a}" stroke-width="8" stroke-linecap="round"/></g>'
        ),
        "dunes": (
            f'<g>'
            f'<circle cx="628" cy="140" r="66" fill="{a}" opacity="0.9"/>'
            f'<path d="M380 330 q120 -86 250 -6 q110 62 170 10 L800 450 L380 450 Z" fill="{a}" opacity="0.18"/>'
            f'<path d="M330 380 q150 -96 300 0 q80 46 170 -6 L800 450 L330 450 Z" fill="{a}" opacity="0.3"/></g>'
        ),
        "cross": (
            f'<g transform="translate(612,206)">'
            f'<rect x="-118" y="-22" width="236" height="44" rx="12" fill="{a}" transform="rotate(24)"/>'
            f'<rect x="-118" y="-22" width="236" height="44" rx="12" fill="{a}" transform="rotate(-24)"/>'
            f'<circle r="22" fill="#0B0A1F"/></g>'
        ),
        "forest": (
            f'<g transform="translate(612,196)">'
            f'<path d="M-110 110 L-56 -10 L-2 110 Z" fill="{a}" opacity="0.55"/>'
            f'<path d="M-30 110 L38 -70 L106 110 Z" fill="{a}" opacity="0.8"/>'
            f'<circle cx="104" cy="-70" r="26" fill="{a}" opacity="0.6"/></g>'
        ),
        "bottle": (
            f'<g transform="translate(612,200)">'
            f'<rect x="-44" y="-30" width="88" height="140" rx="16" fill="none" stroke="{a}" stroke-width="12"/>'
            f'<rect x="-18" y="-86" width="36" height="60" rx="8" fill="none" stroke="{a}" stroke-width="10"/>'
            f'<path d="M-74 44 h148" stroke="{a}" stroke-width="6" opacity="0.5"/>'
            f'<circle cx="0" cy="66" r="16" fill="{a}"/></g>'
        ),
        "city": (
            f'<g transform="translate(612,206)">'
            f'<rect x="-130" y="-30" width="52" height="150" fill="{a}" opacity="0.55"/>'
            f'<rect x="-56" y="-90" width="56" height="210" fill="{a}" opacity="0.8"/>'
            f'<rect x="22" y="-50" width="48" height="170" fill="{a}" opacity="0.6"/>'
            f'<rect x="88" y="-110" width="44" height="230" fill="{a}" opacity="0.4"/>'
            f'<path d="M-26 -90 v-40 M-26 -130 h40" stroke="{a}" stroke-width="6" opacity="0.9"/></g>'
        ),
        "star": (
            f'<g transform="translate(612,200)">'
            f'<path d="M0 -104 l30 70 l76 6 l-58 50 l18 74 l-66 -42 l-66 42 l18 -74 l-58 -50 l76 -6 z" fill="{a}" opacity="0.9"/></g>'
        ),
        "screen": (
            f'<g transform="translate(612,200)">'
            f'<rect x="-140" y="-86" width="280" height="158" rx="14" fill="none" stroke="{a}" stroke-width="12"/>'
            f'<path d="M-56 -34 l88 50 l-88 50 z" fill="{a}" opacity="0.85"/>'
            f'<path d="M-40 96 h80" stroke="{a}" stroke-width="10" stroke-linecap="round"/></g>'
        ),
        "gift": (
            f'<g transform="translate(612,204)">'
            f'<rect x="-90" y="-24" width="180" height="116" rx="10" fill="none" stroke="{a}" stroke-width="12"/>'
            f'<rect x="-104" y="-62" width="208" height="40" rx="8" fill="none" stroke="{a}" stroke-width="12"/>'
            f'<path d="M0 -62 v154 M-46 -62 q-40 -8 -34 -40 q34 -6 34 40 M46 -62 q40 -8 34 -40 q-34 -6 -34 40" fill="none" stroke="{a}" stroke-width="10"/></g>'
        ),
        "book": (
            f'<g transform="translate(612,204)">'
            f'<path d="M-120 -70 q60 -26 120 0 q60 -26 120 0 v140 q-60 -26 -120 0 q-60 -26 -120 0 z" fill="none" stroke="{a}" stroke-width="12"/>'
            f'<path d="M0 -70 v140" stroke="{a}" stroke-width="8" opacity="0.7"/></g>'
        ),
        "dice": (
            f'<g transform="translate(612,204)">'
            f'<rect x="-86" y="-86" width="172" height="172" rx="26" fill="none" stroke="{a}" stroke-width="12" transform="rotate(-10)"/>'
            f'<circle cx="-46" cy="-46" r="12" fill="{a}"/><circle cx="46" cy="46" r="12" fill="{a}"/>'
            f'<circle cx="0" cy="0" r="12" fill="{a}"/></g>'
        ),
        "anchor": (
            f'<g transform="translate(612,206)">'
            f'<circle cx="0" cy="-74" r="22" fill="none" stroke="{a}" stroke-width="12"/>'
            f'<path d="M0 -52 v158 M-42 106 q42 34 84 0" fill="none" stroke="{a}" stroke-width="12"/>'
            f'<path d="M-58 -18 h116" stroke="{a}" stroke-width="12" stroke-linecap="round"/></g>'
        ),
        "heart": (
            f'<g transform="translate(612,200)">'
            f'<path d="M0 88 C-104 20 -128 -44 -80 -84 C-44 -112 -8 -80 0 -48 C8 -80 44 -112 80 -84 C128 -44 104 20 0 88 Z" fill="{a}" opacity="0.92"/>'
            f'<path d="M-52 -44 q8 -28 34 -30" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity="0.55"/></g>'
        ),
        "egg": (
            f'<g transform="translate(612,198)">'
            f'<circle r="138" fill="{a}" opacity="0.10"/>'
            f'<ellipse cx="0" cy="0" rx="86" ry="112" fill="none" stroke="{a}" stroke-width="12"/>'
            f'<path d="M-32 -30 l26 26 l-24 28 l28 26" fill="none" stroke="{a}" stroke-width="7" opacity="0.75"/>'
            f'<circle cx="-24" cy="-58" r="18" fill="{a}" opacity="0.35"/></g>'
        ),
        "snowflake": (
            f'<g transform="translate(612,206)" stroke="{a}" stroke-linecap="round" fill="none">'
            f'<path d="M0 -112 V112 M-97 -56 L97 56 M-97 56 L97 -56" stroke-width="10"/>'
            f'<path d="M-30 -84 L0 -54 L30 -84 M-30 84 L0 54 L30 84 M-82 -22 L-48 -28 M82 22 L48 28 M-82 22 L-48 28 M82 -22 L48 -28" stroke-width="7" opacity="0.8"/></g>'
        ),
        "wrench": (
            f'<g transform="translate(612,206) rotate(-18)">'
            f'<path d="M-28 96 L96 -28" stroke="{a}" stroke-width="26" stroke-linecap="round"/>'
            f'<path d="M78 -46 a44 44 0 1 0 46 -46 l-22 22 l-24 -24 z" fill="{a}"/>'
            f'<path d="M-102 -104 a44 44 0 1 1 46 46 l-22 -22 l-24 24 z" fill="{a}" opacity="0.75"/></g>'
        ),
        "plate": (
            f'<g transform="translate(612,206)">'
            f'<ellipse cx="0" cy="86" rx="150" ry="24" fill="none" stroke="{a}" stroke-width="10"/>'
            f'<path d="M-104 74 a104 76 0 0 1 208 0 z" fill="{a}" opacity="0.92"/>'
            f'<circle cx="0" cy="-14" r="16" fill="{a}"/>'
            f'<path d="M-128 56 a140 96 0 0 1 54 -78" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity="0.35"/></g>'
        ),
        "clone": (
            f'<g transform="translate(612,206)">'
            f'<circle r="136" fill="{a}" opacity="0.10"/>'
            f'<circle cx="0" cy="-56" r="46" fill="none" stroke="{a}" stroke-width="10"/>'
            f'<circle cx="-56" cy="44" r="46" fill="none" stroke="{a}" stroke-width="10" opacity="0.85"/>'
            f'<circle cx="56" cy="44" r="46" fill="none" stroke="{a}" stroke-width="10" opacity="0.85"/>'
            f'<circle cx="0" cy="10" r="13" fill="{a}"/>'
            f'<path d="M0 -10 L0 -56 M-30 22 L-56 44 M30 22 L56 44" stroke="{a}" stroke-width="6" opacity="0.6"/></g>'
        ),
        "tombstone": (
            f'<g transform="translate(612,206)">'
            f'<path d="M-78 118 v-118 a78 78 0 0 1 156 0 v118 z" fill="none" stroke="{a}" stroke-width="12"/>'
            f'<path d="M0 -52 v92 M-34 -18 h68" stroke="{a}" stroke-width="12" stroke-linecap="round"/>'
            f'<path d="M-132 118 h264" stroke="{a}" stroke-width="10" stroke-linecap="round" opacity="0.7"/>'
            f'<circle cx="-102" cy="86" r="14" fill="{a}" opacity="0.5"/></g>'
        ),
        "claw": (
            f'<g transform="translate(612,206)">'
            f'<rect x="-112" y="-140" width="224" height="256" rx="18" fill="none" stroke="{a}" stroke-width="12"/>'
            f'<path d="M-88 -104 H88" stroke="{a}" stroke-width="8" opacity="0.7"/>'
            f'<path d="M0 -104 V-62" stroke="{a}" stroke-width="8"/>'
            f'<path d="M0 -62 Q-46 -50 -40 -6 Q-36 14 -16 10" fill="none" stroke="{a}" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="M0 -62 Q46 -50 40 -6 Q36 14 16 10" fill="none" stroke="{a}" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="M0 8 L22 38 L0 66 L-22 38 Z" fill="{a}" opacity="0.85"/></g>'
        ),
        "nikke2027": (
            f'<g transform="translate(612,206)">'
            f'<circle r="124" fill="none" stroke="{a}" stroke-width="10" opacity="0.35"/>'
            f'<path d="M0 -116 L24 -24 L116 0 L24 24 L0 116 L-24 24 L-116 0 L-24 -24 Z" fill="{a}" opacity="0.9"/>'
            f'<circle r="26" fill="#0F172A" opacity="0.55"/>'
            f'<path d="M-150 -70 v36 M-168 -52 h36 M132 78 v30 M117 93 h30" stroke="{a}" stroke-width="6" stroke-linecap="round" opacity="0.6"/></g>'
        ),
        "deathloop": (
            f'<g transform="translate(612,206)">'
            f'<circle r="124" fill="none" stroke="{a}" stroke-width="10" opacity="0.35"/>'
            f'<path d="M-122 6 a122 122 0 0 1 244 0 z" fill="{a}" opacity="0.22"/>'
            f'<path d="M-88 -58 a104 104 0 1 1 -30 96" fill="none" stroke="{a}" stroke-width="14" stroke-linecap="round"/>'
            f'<path d="M-128 -30 l18 52 l46 -28 z" fill="{a}"/>'
            f'<path d="M0 -22 v48 M0 26 l-20 -16 M0 26 l20 -16" stroke="{a}" stroke-width="9" stroke-linecap="round"/></g>'
        ),
        "unbeatable": (
            f'<g transform="translate(612,206)">'
            f'<circle r="124" fill="none" stroke="{a}" stroke-width="10" opacity="0.35"/>'
            f'<path d="M-112 8 H-74 L-52 -46 L-24 52 L4 -34 L28 22 L48 8 H112" fill="none" stroke="{a}" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M26 -70 L52 -100 L78 -70" fill="none" stroke="{a}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M26 74 L52 104 L78 74" fill="none" stroke="{a}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="-70" cy="-82" r="15" fill="{a}"/><path d="M-55 -82 V-124 L-20 -112 V-64" fill="none" stroke="{a}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="-34" cy="-64" r="15" fill="{a}"/></g>'
        ),
        "monument3": (
            f'<g transform="translate(612,206)">'
            f'<circle r="124" fill="none" stroke="{a}" stroke-width="10" opacity="0.35"/>'
            f'<path d="M-92 74 H-28 V20 H28 V-34 H92" fill="none" stroke="{a}" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M-70 74 V48 H-40" fill="none" stroke="{a}" stroke-width="7" opacity="0.6"/>'
            f'<path d="M28 -68 a34 34 0 1 0 34 34 a26 26 0 1 1 -34 -34 z" fill="{a}" opacity="0.9"/>'
            f'<path d="M-110 100 Q0 120 110 100" fill="none" stroke="{a}" stroke-width="8" opacity="0.5"/></g>'
        ),
        "alienisolation": (
            f'<g transform="translate(612,206)">'
            f'<circle r="124" fill="none" stroke="{a}" stroke-width="10" opacity="0.35"/>'
            f'<rect x="-130" y="-84" width="260" height="168" rx="20" fill="none" stroke="{a}" stroke-width="10"/>'
            f'<path d="M-130 -24 H130 M-130 44 H130" stroke="{a}" stroke-width="6" opacity="0.45"/>'
            f'<path d="M-64 84 q-54 -22 -46 -92 q4 -34 34 -28" fill="none" stroke="{a}" stroke-width="9" stroke-linecap="round"/>'
            f'<path d="M52 -84 v100 q0 26 -22 34" fill="none" stroke="{a}" stroke-width="10" stroke-linecap="round"/>'
            f'<circle cx="52" cy="-92" r="14" fill="{a}"/>'
            f'<path d="M74 -56 L132 4 L74 44 Z" fill="{a}" opacity="0.22"/></g>'
        ),
        "payday3": (
            f'<g transform="translate(612,206)">'
            f'<circle r="124" fill="none" stroke="{a}" stroke-width="10" opacity="0.35"/>'
            f'<circle r="84" fill="{a}" opacity="0.14"/>'
            f'<circle r="84" fill="none" stroke="{a}" stroke-width="9"/>'
            f'<circle r="22" fill="{a}"/>'
            f'<path d="M0 -84 V-22 M0 22 V84 M-84 0 H-22 M22 0 H84 M-59 -59 L-22 -22 M59 59 L22 22 M-59 59 L-22 22 M59 -59 L22 -22" stroke="{a}" stroke-width="8" stroke-linecap="round" opacity="0.75"/>'
            f'<path d="M-118 96 h52 l10 26 h-72 z" fill="{a}" opacity="0.9"/>'
            f'<path d="M-104 70 h40 l9 24 h-58 z" fill="{a}" opacity="0.65"/></g>'
        ),
        "outlanders": (
            f'<g transform="translate(612,206)">'
            f'<circle r="132" fill="{a}" opacity="0.10"/>'
            f'<path d="M-130 92 L-40 -22 L-4 30 L40 -52 L132 92 Z" fill="none" stroke="{a}" stroke-width="11" stroke-linejoin="round"/>'
            f'<path d="M-40 -22 L-26 4 L-14 -10 L-2 18 L9 -2 L20 24" fill="none" stroke="{a}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<ellipse cx="0" cy="104" rx="112" ry="14" fill="{a}" opacity="0.35"/>'
            f'<circle cx="80" cy="-86" r="17" fill="{a}" opacity="0.9"/></g>'
        ),
        "giftdrop": (
            f'<g transform="translate(612,206)">'
            f'<path d="M-110 -58 A110 110 0 0 1 110 -58 Z" fill="none" stroke="{a}" stroke-width="12"/>'
            f'<path d="M-56 -114 Q0 -134 56 -114" fill="none" stroke="{a}" stroke-width="7" opacity="0.6"/>'
            f'<path d="M0 -116 V-26 M-56 -104 L0 -26 M56 -104 L0 -26" stroke="{a}" stroke-width="5" opacity="0.5"/>'
            f'<rect x="-46" y="-22" width="92" height="80" rx="10" fill="none" stroke="{a}" stroke-width="12"/>'
            f'<path d="M-46 4 H46 M0 -22 V58" stroke="{a}" stroke-width="8" opacity="0.8"/></g>'
        ),
        "film": (
            f'<g transform="translate(612,206)">'
            f'<rect x="-130" y="-80" width="260" height="160" rx="16" fill="none" stroke="{a}" stroke-width="12"/>'
            f'<path d="M-98 -50 v100 M98 -50 v100" stroke="{a}" stroke-width="5" opacity="0.45"/>'
            f'<path d="M-34 -34 l72 34 l-72 34 z" fill="{a}" opacity="0.9"/>'
            f'<circle cx="-98" cy="-30" r="7" fill="{a}"/><circle cx="-98" cy="0" r="7" fill="{a}"/><circle cx="-98" cy="30" r="7" fill="{a}"/>'
            f'<circle cx="98" cy="-30" r="7" fill="{a}"/><circle cx="98" cy="0" r="7" fill="{a}"/><circle cx="98" cy="30" r="7" fill="{a}"/></g>'
        ),
        "blade": (
            f'<g transform="translate(612,206)">'
            f'<circle r="136" fill="{a}" opacity="0.10"/>'
            f'<path d="M0 -126 L26 -64 L20 64 L0 104 L-20 64 L-26 -64 Z" fill="none" stroke="{a}" stroke-width="10"/>'
            f'<path d="M-64 46 Q0 84 64 46" fill="none" stroke="{a}" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="M0 104 V138 M-30 138 H30" stroke="{a}" stroke-width="10" stroke-linecap="round"/>'
            f'<circle cx="0" cy="-92" r="10" fill="{a}"/></g>'
        ),
    }
    return shapes.get(kind, "")


def poster(key, bg1, bg2, accent, kind, label, sub):
    gid = "pg_" + key
    return (
        f'<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg">'
        f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{bg1}"/><stop offset="100%" stop-color="{bg2}"/>'
        f'</linearGradient></defs>'
        f'<rect width="800" height="450" fill="url(#{gid})"/>'
        f'<circle cx="668" cy="112" r="158" fill="{accent}" opacity="0.12"/>'
        f'<circle cx="150" cy="392" r="128" fill="{accent}" opacity="0.09"/>'
        f'{art(kind, accent)}'
        f'<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">{label}</text>'
        f'<text x="66" y="336" fill="{accent}" font-size="19" font-weight="700" font-family="sans-serif">{sub}</text>'
        f'</svg>'
    )


POSTERS = {
    "harrypotter": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#1B1436"/>'
        '<circle cx="668" cy="112" r="158" fill="#A5B4FC" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#A5B4FC" opacity="0.09"/>'
        '<g transform="translate(612,206)">'
        '<circle cx="-72" cy="6" r="58" fill="none" stroke="#A5B4FC" stroke-width="10"/><circle cx="72" cy="6" r="58" fill="none" stroke="#A5B4FC" stroke-width="10"/>'
        '<path d="M-14 6 q14 -18 28 0" fill="none" stroke="#A5B4FC" stroke-width="10" stroke-linecap="round"/>'
        '<path d="M8 -150 L-30 -78 L6 -74 L-18 -12 L42 -96 L4 -92 L34 -150 Z" fill="#A5B4FC" opacity="0.9"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">해리 포터와 마법사의 돌</text>'
        '<text x="66" y="336" fill="#A5B4FC" font-size="19" font-weight="700" font-family="sans-serif">12/25 17:00 · 쿠팡플레이 1·2화</text></svg>'
    ),
    "angrybirds": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#141138"/>'
        '<circle cx="668" cy="112" r="158" fill="#A5B4FC" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#A5B4FC" opacity="0.09"/>'
        '<g transform="translate(612,206)">'
        '<ellipse cx="0" cy="54" rx="112" ry="42" fill="none" stroke="#C7D2FE" stroke-width="10"/>'
        '<ellipse cx="0" cy="34" rx="82" ry="32" fill="none" stroke="#C7D2FE" stroke-width="9"/>'
        '<ellipse cx="-34" cy="18" rx="26" ry="32" fill="#C7D2FE" opacity="0.9"/><ellipse cx="16" cy="12" rx="26" ry="32" fill="#C7D2FE" opacity="0.75"/>'
        '<path d="M-96 -88 q54 -34 106 -8 q-56 8 -106 8 z" fill="#A5B4FC" opacity="0.9"/>'
        '<path d="M-96 -88 q52 10 106 -8" fill="none" stroke="#141138" stroke-width="5"/>'
        '<path d="M86 -110 q30 -18 62 -8 q-30 16 -62 8 z" fill="#818CF8" opacity="0.85"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">앵그리버드 3</text>'
        '<text x="66" y="336" fill="#A5B4FC" font-size="19" font-weight="700" font-family="sans-serif">12/24 개봉 · 97분 전체관람가</text></svg>'
    ),
    # v23: 구 주황/금색 그라데이션 → 플랫 인디고(#4F46E5·#6366F1·#C7D2FE·#EEF2FF·#0F172A) 계열.
    #      v1.2.17(21) 앱 index.html의 POSTER_SVG와 같은 색·같은 마크업(그라데이션 0).
    "ott_hot": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#1E1B4B"/>'
        '<circle cx="620" cy="140" r="140" fill="#6366F1" opacity="0.25"/><circle cx="200" cy="340" r="110" fill="#38BDF8" opacity="0.2"/>'
        '<rect x="80" y="150" width="260" height="170" rx="18" fill="none" stroke="#fff" stroke-opacity="0.3" stroke-width="4"/>'
        '<polygon points="195,205 195,265 245,235" fill="#fff" opacity="0.9"/>'
        '<text x="380" y="232" fill="#fff" font-size="52" font-weight="900" font-family="sans-serif">TOP 10</text>'
        '<text x="382" y="272" fill="#FBCFE8" font-size="22" font-weight="600" font-family="sans-serif">WEEKLY OTT CHART</text></svg>'
    ),
    "goblin": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#0B132B"/>'
        '<circle cx="600" cy="120" r="65" fill="#C7D2FE" opacity="0.85"/><circle cx="140" cy="90" r="3" fill="#fff" opacity="0.8"/>'
        '<circle cx="260" cy="150" r="2.5" fill="#fff" opacity="0.7"/><circle cx="420" cy="80" r="3.5" fill="#fff" opacity="0.9"/>'
        '<circle cx="710" cy="210" r="2.5" fill="#fff" opacity="0.7"/><circle cx="330" cy="250" r="2" fill="#fff" opacity="0.6"/>'
        '<path d="M0 390 Q250 350 500 385 T800 375 L800 450 L0 450 Z" fill="#0F172A"/>'
        '<path d="M370 175 L430 175 L410 385 L390 385 Z" fill="#6366F1" opacity="0.75"/>'
        '<text x="64" y="336" fill="#F8FAFC" font-size="40" font-weight="800" font-family="sans-serif">찬란한 겨울 명작</text></svg>'
    ),
    "signal": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#090D16"/>'
        '<circle cx="400" cy="225" r="160" fill="none" stroke="#6366F1" stroke-opacity="0.22" stroke-width="3"/>'
        '<circle cx="400" cy="225" r="110" fill="none" stroke="#6366F1" stroke-opacity="0.4" stroke-width="3"/>'
        '<circle cx="400" cy="225" r="60" fill="none" stroke="#6366F1" stroke-opacity="0.7" stroke-width="4"/>'
        '<rect x="372" y="155" width="56" height="125" rx="10" fill="#6366F1" opacity="0.9"/>'
        '<rect x="394" y="105" width="12" height="55" rx="4" fill="#6366F1"/>'
        '<text x="64" y="404" fill="#818CF8" font-size="26" font-weight="800" font-family="monospace">11:23 PM · SIGNAL</text></svg>'
    ),
    "chiikawa": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#EEF2FF"/>'
        '<circle cx="170" cy="110" r="85" fill="#A5B4FC" opacity="0.45"/><circle cx="640" cy="340" r="110" fill="#C7D2FE" opacity="0.4"/>'
        '<circle cx="400" cy="216" r="105" fill="#fff" stroke="#818CF8" stroke-width="8"/>'
        '<circle cx="325" cy="131" r="32" fill="#fff" stroke="#818CF8" stroke-width="8"/>'
        '<circle cx="475" cy="131" r="32" fill="#fff" stroke="#818CF8" stroke-width="8"/><circle cx="368" cy="208" r="9" fill="#3F3F46"/>'
        '<circle cx="432" cy="208" r="9" fill="#3F3F46"/><ellipse cx="350" cy="231" rx="14" ry="8" fill="#A5B4FC"/>'
        '<ellipse cx="450" cy="231" rx="14" ry="8" fill="#A5B4FC"/>'
        '<text x="248" y="348" fill="#4F46E5" font-size="26" font-weight="900" font-family="sans-serif">POP-UP &amp; HAPPY MEAL</text></svg>'
    ),
    "interstellar": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#030712"/>'
        '<ellipse cx="400" cy="225" rx="280" ry="38" fill="none" stroke="#6366F1" stroke-width="14" opacity="0.85"/>'
        '<ellipse cx="400" cy="225" rx="220" ry="26" fill="none" stroke="#C7D2FE" stroke-width="6" opacity="0.9"/>'
        '<circle cx="400" cy="225" r="92" fill="#000" stroke="#818CF8" stroke-width="5"/><circle cx="130" cy="90" r="2.5" fill="#fff"/>'
        '<circle cx="670" cy="120" r="2" fill="#fff"/><circle cx="210" cy="360" r="2" fill="#fff"/><circle cx="630" cy="350" r="3" fill="#fff"/>'
        '<text x="48" y="428" fill="#C7D2FE" font-size="22" font-weight="700" font-family="sans-serif">SPACE SCI-FI MASTERPIECE</text></svg>'
    ),
    "palworld": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#064E3B"/>'
        '<circle cx="560" cy="220" r="120" fill="#34D399" opacity="0.25"/>'
        '<path d="M0 320 L180 210 L350 310 L540 170 L800 320 L800 450 L0 450 Z" fill="#065F46"/>'
        '<rect x="65" y="196" width="210" height="58" rx="12" fill="#10B981"/>'
        '<text x="92" y="234" fill="#fff" font-size="28" font-weight="900" font-family="sans-serif">FREE WEEKEND</text>'
        '<text x="68" y="300" fill="#D1FAE5" font-size="44" font-weight="900" font-family="sans-serif">STEAM -30%</text></svg>'
    ),
    "cinema": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#0B0A1F"/>'
        '<circle cx="690" cy="80" r="130" fill="#6366F1" opacity="0.14"/><circle cx="110" cy="380" r="120" fill="#4F46E5" opacity="0.16"/>'
        '<g transform="rotate(-8 400 225)"><rect x="230" y="130" width="360" height="190" rx="16" fill="#EEF2FF"/>'
        '<rect x="252" y="152" width="316" height="146" rx="8" fill="none" stroke="#0B0A1F" stroke-opacity="0.35" stroke-width="3" stroke-dasharray="10 8"/>'
        '<circle cx="230" cy="225" r="22" fill="#0B0A1F"/><circle cx="590" cy="225" r="22" fill="#0B0A1F"/>'
        '<text x="284" y="230" fill="#0B0A1F" font-size="40" font-weight="900" font-family="sans-serif">CGV 특전</text>'
        '<text x="284" y="266" fill="#4F46E5" font-size="19" font-weight="700" font-family="sans-serif">TICKET PERK 5 STEPS</text></g>'
        '<text x="48" y="428" fill="#EEF2FF" font-size="20" font-weight="800" font-family="sans-serif">MOVIE PERK GUIDE</text></svg>'
    ),
    "headset": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#0B1220"/>'
        '<circle cx="400" cy="238" r="158" fill="#818CF8" opacity="0.10"/>'
        '<path d="M290 250 A 110 110 0 0 1 510 250" fill="none" stroke="#818CF8" stroke-width="18" stroke-linecap="round"/>'
        '<rect x="256" y="234" width="62" height="108" rx="26" fill="#818CF8"/><rect x="482" y="234" width="62" height="108" rx="26" fill="#818CF8"/>'
        '<circle cx="287" cy="288" r="10" fill="#0B1220"/><circle cx="513" cy="288" r="10" fill="#0B1220"/>'
        '<text x="48" y="400" fill="#818CF8" font-size="25" font-weight="800" font-family="sans-serif">FROM 69,000 KRW</text>'
        '<text x="48" y="428" fill="#CBD5E1" font-size="19" font-weight="600" font-family="sans-serif">WIRELESS · 배터리 120시간</text></svg>'
    ),
    "blackdesert": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#0B0B10"/>'
        '<circle cx="668" cy="112" r="158" fill="#818CF8" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#818CF8" opacity="0.09"/>'
        '<g transform="translate(612,206) rotate(-14)"><path d="M-86 132 L14 -104" stroke="#818CF8" stroke-width="14" stroke-linecap="round" fill="none"/>'
        '<path d="M14 -104 q96 6 122 84 q-88 -36 -146 -22 z" fill="#818CF8" opacity="0.9"/><circle cx="14" cy="-104" r="12" fill="#fff" opacity="0.85"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">검은사막</text>'
        '<text x="66" y="336" fill="#818CF8" font-size="19" font-weight="700" font-family="sans-serif">각성 에이전트 · 업데이트 완료</text></svg>'
    ),
    "sllwinter": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#0A1024"/>'
        '<circle cx="668" cy="112" r="158" fill="#60A5FA" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#60A5FA" opacity="0.09"/>'
        '<g transform="translate(612,202)"><path d="M-70 -70 h140 v40 a70 70 0 0 1 -140 0 z" fill="none" stroke="#60A5FA" stroke-width="12"/>'
        '<path d="M-70 -54 h-34 a34 34 0 0 0 34 44 M70 -54 h34 a34 34 0 0 1 -34 44" fill="none" stroke="#60A5FA" stroke-width="10"/>'
        '<rect x="-8" y="40" width="16" height="44" fill="#60A5FA"/><rect x="-52" y="84" width="104" height="16" rx="8" fill="#60A5FA"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">SLL WINTER</text>'
        '<text x="66" y="336" fill="#60A5FA" font-size="19" font-weight="700" font-family="sans-serif">4강 12/22~23 · 결승 12/27</text></svg>'
    ),
    "tga": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#140B2E"/>'
        '<circle cx="668" cy="112" r="158" fill="#818CF8" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#818CF8" opacity="0.09"/>'
        '<g transform="translate(612,204)"><rect x="-90" y="-24" width="180" height="116" rx="10" fill="none" stroke="#818CF8" stroke-width="12"/>'
        '<rect x="-104" y="-62" width="208" height="40" rx="8" fill="none" stroke="#818CF8" stroke-width="12"/>'
        '<path d="M0 -62 v154 M-46 -62 q-40 -8 -34 -40 q34 -6 34 40 M46 -62 q40 -8 34 -40 q-34 -6 -34 40" fill="none" stroke="#818CF8" stroke-width="10"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">GTA 6</text>'
        '<text x="66" y="336" fill="#818CF8" font-size="19" font-weight="700" font-family="sans-serif">TGA 2026 · 8관왕</text></svg>'
    ),
    "epic": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#04121A"/>'
        '<circle cx="668" cy="112" r="158" fill="#6366F1" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#6366F1" opacity="0.09"/>'
        '<g transform="translate(612,206)"><circle cx="0" cy="-74" r="22" fill="none" stroke="#6366F1" stroke-width="12"/>'
        '<path d="M0 -52 v158 M-42 106 q42 34 84 0" fill="none" stroke="#6366F1" stroke-width="12"/>'
        '<path d="M-58 -18 h116" stroke="#6366F1" stroke-width="12" stroke-linecap="round"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">스팀 겨울세일</text>'
        '<text x="66" y="336" fill="#6366F1" font-size="19" font-weight="700" font-family="sans-serif">12/18 03:00 · 18일간</text></svg>'
    ),
    "sandrock": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#1E1B4B"/>'
        '<circle cx="668" cy="112" r="158" fill="#C7D2FE" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#C7D2FE" opacity="0.09"/>'
        '<g transform="translate(612,206) rotate(-18)"><path d="M-28 96 L96 -28" stroke="#C7D2FE" stroke-width="26" stroke-linecap="round"/>'
        '<path d="M78 -46 a44 44 0 1 0 46 -46 l-22 22 l-24 -24 z" fill="#C7D2FE"/>'
        '<path d="M-102 -104 a44 44 0 1 1 46 46 l-22 -22 l-24 24 z" fill="#C7D2FE" opacity="0.75"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">샌드락</text>'
        '<text x="66" y="336" fill="#C7D2FE" font-size="19" font-weight="700" font-family="sans-serif">에픽 무료 · 24시간</text></svg>'
    ),
    "plateup": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#1E1B4B"/>'
        '<circle cx="668" cy="112" r="158" fill="#C7D2FE" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#C7D2FE" opacity="0.09"/>'
        '<g transform="translate(612,206)"><ellipse cx="0" cy="86" rx="150" ry="24" fill="none" stroke="#C7D2FE" stroke-width="10"/>'
        '<path d="M-104 74 a104 76 0 0 1 208 0 z" fill="#C7D2FE" opacity="0.92"/><circle cx="0" cy="-14" r="16" fill="#C7D2FE"/>'
        '<path d="M-128 56 a140 96 0 0 1 54 -78" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity="0.35"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">플레이트업!</text>'
        '<text x="66" y="336" fill="#C7D2FE" font-size="19" font-weight="700" font-family="sans-serif">에픽 무료 · 24시간</text></svg>'
    ),
    "resist": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#140A1F"/>'
        '<circle cx="668" cy="112" r="158" fill="#F9A8D4" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#F9A8D4" opacity="0.09"/>'
        '<g transform="translate(612,206)"><circle r="136" fill="#F9A8D4" opacity="0.10"/>'
        '<circle cx="0" cy="-56" r="46" fill="none" stroke="#F9A8D4" stroke-width="10"/>'
        '<circle cx="-56" cy="44" r="46" fill="none" stroke="#F9A8D4" stroke-width="10" opacity="0.85"/>'
        '<circle cx="56" cy="44" r="46" fill="none" stroke="#F9A8D4" stroke-width="10" opacity="0.85"/><circle cx="0" cy="10" r="13" fill="#F9A8D4"/>'
        '<path d="M0 -10 L0 -56 M-30 22 L-56 44 M30 22 L56 44" stroke="#F9A8D4" stroke-width="6" opacity="0.6"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">1000xRESIST</text>'
        '<text x="66" y="336" fill="#F9A8D4" font-size="19" font-weight="700" font-family="sans-serif">에픽 무료 · 24시간 · 한국 잠김</text></svg>'
    ),
    "graveyard": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#0E1A12"/>'
        '<circle cx="668" cy="112" r="158" fill="#D8E8B0" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#D8E8B0" opacity="0.09"/>'
        '<g transform="translate(612,206)"><path d="M-78 118 v-118 a78 78 0 0 1 156 0 v118 z" fill="none" stroke="#D8E8B0" stroke-width="12"/>'
        '<path d="M0 -52 v92 M-34 -18 h68" stroke="#D8E8B0" stroke-width="12" stroke-linecap="round"/>'
        '<path d="M-132 118 h264" stroke="#D8E8B0" stroke-width="10" stroke-linecap="round" opacity="0.7"/>'
        '<circle cx="-102" cy="86" r="14" fill="#D8E8B0" opacity="0.5"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">그레이브야드 키퍼</text>'
        '<text x="66" y="336" fill="#D8E8B0" font-size="19" font-weight="700" font-family="sans-serif">에픽 무료 · 24시간 · 한국어</text></svg>'
    ),
    "claw": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#12102B"/>'
        '<circle cx="668" cy="112" r="158" fill="#A5B4FC" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#A5B4FC" opacity="0.09"/>'
        '<g transform="translate(612,206)"><rect x="-112" y="-140" width="224" height="256" rx="18" fill="none" stroke="#A5B4FC" stroke-width="12"/>'
        '<path d="M-88 -104 H88" stroke="#A5B4FC" stroke-width="8" opacity="0.7"/>'
        '<path d="M0 -104 V-62" stroke="#A5B4FC" stroke-width="8"/>'
        '<path d="M0 -62 Q-46 -50 -40 -6 Q-36 14 -16 10" fill="none" stroke="#A5B4FC" stroke-width="10" stroke-linecap="round"/>'
        '<path d="M0 -62 Q46 -50 40 -6 Q36 14 16 10" fill="none" stroke="#A5B4FC" stroke-width="10" stroke-linecap="round"/>'
        '<path d="M0 8 L22 38 L0 66 L-22 38 Z" fill="#A5B4FC" opacity="0.85"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">던전 크롤러</text>'
        '<text x="66" y="336" fill="#A5B4FC" font-size="19" font-weight="700" font-family="sans-serif">에픽 무료 · 24시간 · 한국어</text></svg>'
    ),
    "nikke2027": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#171338"/>'
        '<circle cx="668" cy="112" r="158" fill="#A5B4FC" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#A5B4FC" opacity="0.09"/>'
        '<g transform="translate(612,206)">'
        '<circle r="124" fill="none" stroke="#A5B4FC" stroke-width="10" opacity="0.35"/>'
        '<path d="M0 -116 L24 -24 L116 0 L24 24 L0 116 L-24 24 L-116 0 L-24 -24 Z" fill="#A5B4FC" opacity="0.9"/>'
        '<circle r="26" fill="#0F172A" opacity="0.55"/>'
        '<path d="M-150 -70 v36 M-168 -52 h36 M132 78 v30 M117 93 h30" stroke="#A5B4FC" stroke-width="6" stroke-linecap="round" opacity="0.6"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">니케 새해 특별 방송</text>'
        '<text x="66" y="336" fill="#A5B4FC" font-size="19" font-weight="700" font-family="sans-serif">12/27 18:30 카운트다운 · 19:00 본방송</text></svg>'
    ),
    "deathloop": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#1A1026"/>'
        '<circle cx="668" cy="112" r="158" fill="#FDBA74" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#FDBA74" opacity="0.09"/>'
        '<g transform="translate(612,206)">'
        '<circle r="124" fill="none" stroke="#FDBA74" stroke-width="10" opacity="0.35"/>'
        '<path d="M-122 6 a122 122 0 0 1 244 0 z" fill="#FDBA74" opacity="0.22"/>'
        '<path d="M-88 -58 a104 104 0 1 1 -30 96" fill="none" stroke="#FDBA74" stroke-width="14" stroke-linecap="round"/>'
        '<path d="M-128 -30 l18 52 l46 -28 z" fill="#FDBA74"/>'
        '<path d="M0 -22 v48 M0 26 l-20 -16 M0 26 l20 -16" stroke="#FDBA74" stroke-width="9" stroke-linecap="round"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">데스루프</text>'
        '<text x="66" y="336" fill="#FDBA74" font-size="19" font-weight="700" font-family="sans-serif">에픽 무료 · 24시간 · 한국어 자막</text></svg>'
    ),
    "unbeatable": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#151235"/>'
        '<circle cx="668" cy="112" r="158" fill="#C4B5FD" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#C4B5FD" opacity="0.09"/>'
        '<g transform="translate(612,206)">'
        '<circle r="124" fill="none" stroke="#C4B5FD" stroke-width="10" opacity="0.35"/>'
        '<path d="M-112 8 H-74 L-52 -46 L-24 52 L4 -34 L28 22 L48 8 H112" fill="none" stroke="#C4B5FD" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>'
        '<path d="M26 -70 L52 -100 L78 -70" fill="none" stroke="#C4B5FD" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>'
        '<path d="M26 74 L52 104 L78 74" fill="none" stroke="#C4B5FD" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="-70" cy="-82" r="15" fill="#C4B5FD"/><path d="M-55 -82 V-124 L-20 -112 V-64" fill="none" stroke="#C4B5FD" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="-34" cy="-64" r="15" fill="#C4B5FD"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">언비터블</text>'
        '<text x="66" y="336" fill="#C4B5FD" font-size="19" font-weight="700" font-family="sans-serif">에픽 무료 · 24시간 · 한국어 미지원</text></svg>'
    ),
    "monument3": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#161338"/>'
        '<circle cx="668" cy="112" r="158" fill="#A5B4FC" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#A5B4FC" opacity="0.09"/>'
        '<g transform="translate(612,206)">'
        '<circle r="124" fill="none" stroke="#A5B4FC" stroke-width="10" opacity="0.35"/>'
        '<path d="M-92 74 H-28 V20 H28 V-34 H92" fill="none" stroke="#A5B4FC" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>'
        '<path d="M-70 74 V48 H-40" fill="none" stroke="#A5B4FC" stroke-width="7" opacity="0.6"/>'
        '<path d="M28 -68 a34 34 0 1 0 34 34 a26 26 0 1 1 -34 -34 z" fill="#A5B4FC" opacity="0.9"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">모뉴먼트 밸리 3</text>'
        '<text x="66" y="336" fill="#A5B4FC" font-size="19" font-weight="700" font-family="sans-serif">에픽 무료 · 24시간 · 한국어 자막</text></svg>'
    ),
    "alienisolation": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#161338"/>'
        '<circle cx="668" cy="112" r="158" fill="#A5B4FC" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#A5B4FC" opacity="0.09"/>'
        '<g transform="translate(612,206)">'
        '<circle r="124" fill="none" stroke="#A5B4FC" stroke-width="10" opacity="0.35"/>'
        '<rect x="-130" y="-84" width="260" height="168" rx="20" fill="none" stroke="#A5B4FC" stroke-width="10"/>'
        '<path d="M-130 -24 H130 M-130 44 H130" stroke="#A5B4FC" stroke-width="6" opacity="0.45"/>'
        '<path d="M-64 84 q-54 -22 -46 -92 q4 -34 34 -28" fill="none" stroke="#A5B4FC" stroke-width="9" stroke-linecap="round"/>'
        '<path d="M52 -84 v100 q0 26 -22 34" fill="none" stroke="#A5B4FC" stroke-width="10" stroke-linecap="round"/>'
        '<circle cx="52" cy="-92" r="14" fill="#A5B4FC"/>'
        '<path d="M74 -56 L132 4 L74 44 Z" fill="#A5B4FC" opacity="0.22"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">에이리언: 아이솔레이션</text>'
        '<text x="66" y="336" fill="#A5B4FC" font-size="19" font-weight="700" font-family="sans-serif">에픽 무료 · 24시간 · 한국어 미지원</text></svg>'
    ),
    "payday3": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#161338"/>'
        '<circle cx="668" cy="112" r="158" fill="#A5B4FC" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#A5B4FC" opacity="0.09"/>'
        '<g transform="translate(612,206)">'
        '<circle r="124" fill="none" stroke="#A5B4FC" stroke-width="10" opacity="0.35"/>'
        '<circle r="84" fill="#A5B4FC" opacity="0.14"/>'
        '<circle r="84" fill="none" stroke="#A5B4FC" stroke-width="9"/>'
        '<circle r="22" fill="#A5B4FC"/>'
        '<path d="M0 -84 V-22 M0 22 V84 M-84 0 H-22 M22 0 H84 M-59 -59 L-22 -22 M59 59 L22 22 M-59 59 L-22 22 M59 -59 L22 -22" stroke="#A5B4FC" stroke-width="8" stroke-linecap="round" opacity="0.75"/>'
        '<path d="M-118 96 h52 l10 26 h-72 z" fill="#A5B4FC" opacity="0.9"/>'
        '<path d="M-104 70 h40 l9 24 h-58 z" fill="#A5B4FC" opacity="0.65"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">페이데이 3</text>'
        '<text x="66" y="336" fill="#A5B4FC" font-size="19" font-weight="700" font-family="sans-serif">에픽 무료 · 7일 · 한국어 지원</text></svg>'
    ),
    "mhoutlanders": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#1B1436"/>'
        '<circle cx="668" cy="112" r="158" fill="#A5B4FC" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#A5B4FC" opacity="0.09"/>'
        '<g transform="translate(612,206)">'
        '<circle r="132" fill="#A5B4FC" opacity="0.10"/>'
        '<path d="M-130 92 L-40 -22 L-4 30 L40 -52 L132 92 Z" fill="none" stroke="#A5B4FC" stroke-width="11" stroke-linejoin="round"/>'
        '<path d="M-40 -22 L-26 4 L-14 -10 L-2 18 L9 -2 L20 24" fill="none" stroke="#A5B4FC" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'
        '<ellipse cx="0" cy="104" rx="112" ry="14" fill="#A5B4FC" opacity="0.35"/>'
        '<circle cx="80" cy="-86" r="17" fill="#A5B4FC" opacity="0.9"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">몬스터헌터 아웃랜더스</text>'
        '<text x="66" y="336" fill="#A5B4FC" font-size="19" font-weight="700" font-family="sans-serif">시즌 1 개막 · 12/25 05:00</text></svg>'
    ),
    "pubgxmas": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#161236"/>'
        '<circle cx="668" cy="112" r="158" fill="#A5B4FC" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#A5B4FC" opacity="0.09"/>'
        '<g transform="translate(612,206)">'
        '<path d="M-110 -58 A110 110 0 0 1 110 -58 Z" fill="none" stroke="#A5B4FC" stroke-width="12"/>'
        '<path d="M-56 -114 Q0 -134 56 -114" fill="none" stroke="#A5B4FC" stroke-width="7" opacity="0.6"/>'
        '<path d="M0 -116 V-26 M-56 -104 L0 -26 M56 -104 L0 -26" stroke="#A5B4FC" stroke-width="5" opacity="0.5"/>'
        '<rect x="-46" y="-22" width="92" height="80" rx="10" fill="none" stroke="#A5B4FC" stroke-width="12"/>'
        '<path d="M-46 4 H46 M0 -22 V58" stroke="#A5B4FC" stroke-width="8" opacity="0.8"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">크리스마스 디너</text>'
        '<text x="66" y="336" fill="#A5B4FC" font-size="19" font-weight="700" font-family="sans-serif">12/24 11시~31일 · 룰렛 5,000 G코인</text></svg>'
    ),
    "gift_drama": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#0B132B"/>'
        '<circle cx="668" cy="112" r="158" fill="#C7D2FE" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#C7D2FE" opacity="0.09"/>'
        '<g transform="translate(612,206)"><circle r="96" fill="none" stroke="#C7D2FE" stroke-width="12"/>'
        '<path d="M-58 -76 q34 38 0 76 q-34 38 0 76" fill="none" stroke="#C7D2FE" stroke-width="8" opacity="0.75"/>'
        '<path d="M58 -76 q-34 38 0 76 q34 38 0 76" fill="none" stroke="#C7D2FE" stroke-width="8" opacity="0.75"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">기프트</text>'
        '<text x="66" y="336" fill="#C7D2FE" font-size="19" font-weight="700" font-family="sans-serif">tvN 토일 · 12부작</text></svg>'
    ),
    "sacred_jewel": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#1E1B4B"/>'
        '<circle cx="668" cy="112" r="158" fill="#A5B4FC" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#A5B4FC" opacity="0.09"/>'
        '<g transform="translate(612,206)"><path d="M0 -96 L92 -20 L0 118 L-92 -20 Z" fill="none" stroke="#A5B4FC" stroke-width="12"/>'
        '<path d="M0 -96 L0 118 M-92 -20 L92 -20 M-46 -58 L46 -58" stroke="#A5B4FC" stroke-width="6" opacity="0.6"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">신의 구슬</text>'
        '<text x="66" y="336" fill="#A5B4FC" font-size="19" font-weight="700" font-family="sans-serif">JTBC · 14부작</text></svg>'
    ),
    "second_signal": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#090D16"/>'
        '<circle cx="668" cy="112" r="158" fill="#6366F1" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#6366F1" opacity="0.09"/>'
        '<g transform="translate(612,206)"><circle r="132" fill="none" stroke="#6366F1" stroke-width="3" opacity="0.2"/>'
        '<circle r="90" fill="none" stroke="#6366F1" stroke-width="4" opacity="0.4"/>'
        '<circle r="48" fill="none" stroke="#6366F1" stroke-width="6" opacity="0.75"/><rect x="-18" y="-66" width="36" height="86" rx="8" fill="#6366F1"/>'
        '<rect x="-6" y="-108" width="12" height="46" rx="4" fill="#6366F1"/>'
        '<path d="M-30 34 l-14 40 M30 34 l14 40" stroke="#6366F1" stroke-width="8" stroke-linecap="round"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">두번째 시그널</text>'
        '<text x="66" y="336" fill="#6366F1" font-size="19" font-weight="700" font-family="sans-serif">tvN 월화 · 8부작</text></svg>'
    ),
    "tantara": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#1E1B4B"/>'
        '<circle cx="668" cy="112" r="158" fill="#FBCFE8" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#FBCFE8" opacity="0.09"/>'
        '<g transform="translate(612,200)"><rect x="-34" y="-96" width="68" height="150" rx="34" fill="none" stroke="#FBCFE8" stroke-width="12"/>'
        '<path d="M56 -80 l70 40 M56 -40 l70 40" stroke="#FBCFE8" stroke-width="8" stroke-linecap="round" opacity="0.7"/>'
        '<path d="M0 56 v46 M-40 102 h80" stroke="#FBCFE8" stroke-width="10" stroke-linecap="round"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">천천히 강렬하게</text>'
        '<text x="66" y="336" fill="#FBCFE8" font-size="19" font-weight="700" font-family="sans-serif">파트2 12/18 · 파트3 12/25</text></svg>'
    ),
    "family_plan": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#0F172A"/>'
        '<circle cx="668" cy="112" r="158" fill="#5EEAD4" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#5EEAD4" opacity="0.09"/>'
        '<g transform="translate(612,204)"><rect x="-90" y="-24" width="180" height="116" rx="10" fill="none" stroke="#5EEAD4" stroke-width="12"/>'
        '<rect x="-104" y="-62" width="208" height="40" rx="8" fill="none" stroke="#5EEAD4" stroke-width="12"/>'
        '<path d="M0 -62 v154 M-46 -62 q-40 -8 -34 -40 q34 -6 34 40 M46 -62 q40 -8 34 -40 q-34 -6 -34 40" fill="none" stroke="#5EEAD4" stroke-width="10"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">가족계획 2</text>'
        '<text x="66" y="336" fill="#5EEAD4" font-size="19" font-weight="700" font-family="sans-serif">쿠팡플레이 · 12/18</text></svg>'
    ),
    "your_ground": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#0B1220"/>'
        '<circle cx="668" cy="112" r="158" fill="#93C5FD" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#93C5FD" opacity="0.09"/>'
        '<g transform="translate(612,206)"><circle r="96" fill="none" stroke="#93C5FD" stroke-width="12"/>'
        '<path d="M-58 -76 q34 38 0 76 q-34 38 0 76" fill="none" stroke="#93C5FD" stroke-width="8" opacity="0.75"/>'
        '<path d="M58 -76 q-34 38 0 76 q34 38 0 76" fill="none" stroke="#93C5FD" stroke-width="8" opacity="0.75"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">너의 그라운드</text>'
        '<text x="66" y="336" fill="#93C5FD" font-size="19" font-weight="700" font-family="sans-serif">MBC 금토 · 12/25</text></svg>'
    ),
    "dune3": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#1E1B4B"/>'
        '<circle cx="668" cy="112" r="158" fill="#C7D2FE" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#C7D2FE" opacity="0.09"/><g>'
        '<circle cx="628" cy="140" r="66" fill="#C7D2FE" opacity="0.9"/>'
        '<path d="M380 330 q120 -86 250 -6 q110 62 170 10 L800 450 L380 450 Z" fill="#C7D2FE" opacity="0.18"/>'
        '<path d="M330 380 q150 -96 300 0 q80 46 170 -6 L800 450 L330 450 Z" fill="#C7D2FE" opacity="0.3"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">듄: 파트 3</text>'
        '<text x="66" y="336" fill="#C7D2FE" font-size="19" font-weight="700" font-family="sans-serif">12/16 개봉 · IMAX 3주 독점</text></svg>'
    ),
    "doomsday": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#0B0F19"/>'
        '<circle cx="668" cy="112" r="158" fill="#818CF8" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#818CF8" opacity="0.09"/>'
        '<g transform="translate(612,206)">'
        '<path d="M-86 -70 q86 -34 172 0 q-6 106 -86 152 q-80 -46 -86 -152 z" fill="none" stroke="#818CF8" stroke-width="12"/>'
        '<path d="M-52 -18 l44 26 M52 -18 l-44 26" stroke="#818CF8" stroke-width="10" stroke-linecap="round"/>'
        '<path d="M-26 68 q26 14 52 0" fill="none" stroke="#818CF8" stroke-width="8" stroke-linecap="round"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">둠스데이</text>'
        '<text x="66" y="336" fill="#818CF8" font-size="19" font-weight="700" font-family="sans-serif">12/16 개봉 · 인피니티 비전</text></svg>'
    ),
    "cross2": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#0B0A1F"/>'
        '<circle cx="668" cy="112" r="158" fill="#A5B4FC" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#A5B4FC" opacity="0.09"/>'
        '<g transform="translate(612,206)"><rect x="-118" y="-22" width="236" height="44" rx="12" fill="#A5B4FC" transform="rotate(24)"/>'
        '<rect x="-118" y="-22" width="236" height="44" rx="12" fill="#A5B4FC" transform="rotate(-24)"/><circle r="22" fill="#0B0A1F"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">크로스 2</text>'
        '<text x="66" y="336" fill="#A5B4FC" font-size="19" font-weight="700" font-family="sans-serif">넷플릭스 · 12/25</text></svg>'
    ),
    "hope": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#10130F"/>'
        '<circle cx="668" cy="112" r="158" fill="#C7D2FE" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#C7D2FE" opacity="0.09"/>'
        '<g transform="translate(612,196)"><path d="M-110 110 L-56 -10 L-2 110 Z" fill="#C7D2FE" opacity="0.55"/>'
        '<path d="M-30 110 L38 -70 L106 110 Z" fill="#C7D2FE" opacity="0.8"/><circle cx="104" cy="-70" r="26" fill="#C7D2FE" opacity="0.6"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">호프</text>'
        '<text x="66" y="336" fill="#C7D2FE" font-size="19" font-weight="700" font-family="sans-serif">나홍진 · 12/9 넷플릭스</text></svg>'
    ),
    "kusuriya": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#141A12"/>'
        '<circle cx="668" cy="112" r="158" fill="#D9F99D" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#D9F99D" opacity="0.09"/>'
        '<g transform="translate(612,200)"><rect x="-44" y="-30" width="88" height="140" rx="16" fill="none" stroke="#D9F99D" stroke-width="12"/>'
        '<rect x="-18" y="-86" width="36" height="60" rx="8" fill="none" stroke="#D9F99D" stroke-width="10"/>'
        '<path d="M-74 44 h148" stroke="#D9F99D" stroke-width="6" opacity="0.5"/><circle cx="0" cy="66" r="16" fill="#D9F99D"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">약사의 혼잣말</text>'
        '<text x="66" y="336" fill="#D9F99D" font-size="19" font-weight="700" font-family="sans-serif">극장판 · 국내 1월</text></svg>'
    ),
    "cyberpunk": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#0B0614"/>'
        '<circle cx="668" cy="112" r="158" fill="#22D3EE" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#22D3EE" opacity="0.09"/>'
        '<g transform="translate(612,206)"><rect x="-130" y="-30" width="52" height="150" fill="#22D3EE" opacity="0.55"/>'
        '<rect x="-56" y="-90" width="56" height="210" fill="#22D3EE" opacity="0.8"/>'
        '<rect x="22" y="-50" width="48" height="170" fill="#22D3EE" opacity="0.6"/>'
        '<rect x="88" y="-110" width="44" height="230" fill="#22D3EE" opacity="0.4"/>'
        '<path d="M-26 -90 v-40 M-26 -130 h40" stroke="#22D3EE" stroke-width="6" opacity="0.9"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">나이트 시티</text>'
        '<text x="66" y="336" fill="#22D3EE" font-size="19" font-weight="700" font-family="sans-serif">2027 · 8편 옴니버스</text></svg>'
    ),
    "changu": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#2A1B3D"/>'
        '<circle cx="668" cy="112" r="158" fill="#C7D2FE" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#C7D2FE" opacity="0.09"/>'
        '<g transform="translate(612,200)">'
        '<path d="M0 -104 l30 70 l76 6 l-58 50 l18 74 l-66 -42 l-66 42 l18 -74 l-58 -50 l76 -6 z" fill="#C7D2FE" opacity="0.9"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">짱구 극장판</text>'
        '<text x="66" y="336" fill="#C7D2FE" font-size="19" font-weight="700" font-family="sans-serif">12/3 개봉 · 100분</text></svg>'
    ),
    "genshin73": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#0D1B3E"/>'
        '<circle cx="668" cy="112" r="158" fill="#93C5FD" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#93C5FD" opacity="0.09"/>'
        '<g transform="translate(612,206)" stroke="#93C5FD" stroke-linecap="round" fill="none">'
        '<path d="M0 -112 V112 M-97 -56 L97 56 M-97 56 L97 -56" stroke-width="10"/>'
        '<path d="M-30 -84 L0 -54 L30 -84 M-30 84 L0 54 L30 84 M-82 -22 L-48 -28 M82 22 L48 28 M-82 22 L-48 28 M82 -22 L48 -28" stroke-width="7" opacity="0.8"/>'
        '</g><text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">원신 7.3</text>'
        '<text x="66" y="336" fill="#93C5FD" font-size="19" font-weight="700" font-family="sans-serif">12/16 업데이트 · 아나스타샤·다니카</text></svg>'
    ),
    "hsr48": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#1A0B2E"/>'
        '<circle cx="668" cy="112" r="158" fill="#F0ABFC" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#F0ABFC" opacity="0.09"/>'
        '<g transform="translate(612,206)"><rect x="-130" y="-80" width="260" height="160" rx="16" fill="none" stroke="#F0ABFC" stroke-width="12"/>'
        '<path d="M-98 -50 v100 M98 -50 v100" stroke="#F0ABFC" stroke-width="5" opacity="0.45"/>'
        '<path d="M-34 -34 l72 34 l-72 34 z" fill="#F0ABFC" opacity="0.9"/><circle cx="-98" cy="-30" r="7" fill="#F0ABFC"/>'
        '<circle cx="-98" cy="0" r="7" fill="#F0ABFC"/><circle cx="-98" cy="30" r="7" fill="#F0ABFC"/><circle cx="98" cy="-30" r="7" fill="#F0ABFC"/>'
        '<circle cx="98" cy="0" r="7" fill="#F0ABFC"/><circle cx="98" cy="30" r="7" fill="#F0ABFC"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">스타레일 4.8</text>'
        '<text x="66" y="336" fill="#F0ABFC" font-size="19" font-weight="700" font-family="sans-serif">12/23 업데이트 · ZZZ 콜라보</text></svg>'
    ),
    "wuwa40": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#1E1B4B"/>'
        '<circle cx="668" cy="112" r="158" fill="#C7D2FE" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#C7D2FE" opacity="0.09"/><g>'
        '<circle cx="628" cy="140" r="66" fill="#C7D2FE" opacity="0.9"/>'
        '<path d="M380 330 q120 -86 250 -6 q110 62 170 10 L800 450 L380 450 Z" fill="#C7D2FE" opacity="0.18"/>'
        '<path d="M330 380 q150 -96 300 0 q80 46 170 -6 L800 450 L330 450 Z" fill="#C7D2FE" opacity="0.3"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">명조 4.0</text>'
        '<text x="66" y="336" fill="#C7D2FE" font-size="19" font-weight="700" font-family="sans-serif">12/20 사전 다운로드 · 12/22 점검</text></svg>'
    ),
    "lostark": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#0B1220"/>'
        '<circle cx="668" cy="112" r="158" fill="#A5B4FC" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#A5B4FC" opacity="0.09"/>'
        '<g transform="translate(612,202)"><path d="M-70 -70 h140 v40 a70 70 0 0 1 -140 0 z" fill="none" stroke="#A5B4FC" stroke-width="12"/>'
        '<path d="M-70 -54 h-34 a34 34 0 0 0 34 44 M70 -54 h34 a34 34 0 0 1 -34 44" fill="none" stroke="#A5B4FC" stroke-width="10"/>'
        '<rect x="-8" y="40" width="16" height="44" fill="#A5B4FC"/><rect x="-52" y="84" width="104" height="16" rx="8" fill="#A5B4FC"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">로스트아크</text>'
        '<text x="66" y="336" fill="#A5B4FC" font-size="19" font-weight="700" font-family="sans-serif">12/19 16:40 · 신들의 전쟁</text></svg>'
    ),
    "maple": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#1E1B4B"/>'
        '<circle cx="668" cy="112" r="158" fill="#C7D2FE" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#C7D2FE" opacity="0.09"/>'
        '<g transform="translate(612,200)">'
        '<path d="M0 -104 l30 70 l76 6 l-58 50 l18 74 l-66 -42 l-66 42 l18 -74 l-58 -50 l76 -6 z" fill="#C7D2FE" opacity="0.9"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">메이플 겨울</text>'
        '<text x="66" y="336" fill="#C7D2FE" font-size="19" font-weight="700" font-family="sans-serif">12/17 · 최고 레벨 350</text></svg>'
    ),
    "loveactually": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#1E1B4B"/>'
        '<circle cx="668" cy="112" r="158" fill="#FECDD3" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#FECDD3" opacity="0.09"/>'
        '<g transform="translate(612,200)">'
        '<path d="M0 88 C-104 20 -128 -44 -80 -84 C-44 -112 -8 -80 0 -48 C8 -80 44 -112 80 -84 C128 -44 104 20 0 88 Z" fill="#FECDD3" opacity="0.92"/>'
        '<path d="M-52 -44 q8 -28 34 -30" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity="0.55"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">러브 액츄얼리</text>'
        '<text x="66" y="336" fill="#FECDD3" font-size="19" font-weight="700" font-family="sans-serif">12/23 재개봉 · 130분</text></svg>'
    ),
    "spyfamily": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#101820"/>'
        '<circle cx="668" cy="112" r="158" fill="#86EFAC" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#86EFAC" opacity="0.09"/>'
        '<g transform="translate(612,206)">'
        '<path d="M-86 -70 q86 -34 172 0 q-6 106 -86 152 q-80 -46 -86 -152 z" fill="none" stroke="#86EFAC" stroke-width="12"/>'
        '<path d="M-52 -18 l44 26 M52 -18 l-44 26" stroke="#86EFAC" stroke-width="10" stroke-linecap="round"/>'
        '<path d="M-26 68 q26 14 52 0" fill="none" stroke="#86EFAC" stroke-width="8" stroke-linecap="round"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">SPY×FAMILY</text>'
        '<text x="66" y="336" fill="#86EFAC" font-size="19" font-weight="700" font-family="sans-serif">12/16~1/6 · 합정·부산</text></svg>'
    ),
    "angelsegg": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#07131C"/>'
        '<circle cx="668" cy="112" r="158" fill="#A5F3FC" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#A5F3FC" opacity="0.09"/>'
        '<g transform="translate(612,198)"><circle r="138" fill="#A5F3FC" opacity="0.10"/>'
        '<ellipse cx="0" cy="0" rx="86" ry="112" fill="none" stroke="#A5F3FC" stroke-width="12"/>'
        '<path d="M-32 -30 l26 26 l-24 28 l28 26" fill="none" stroke="#A5F3FC" stroke-width="7" opacity="0.75"/>'
        '<circle cx="-24" cy="-58" r="18" fill="#A5F3FC" opacity="0.35"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">천사의 알 4K</text>'
        '<text x="66" y="336" fill="#A5F3FC" font-size="19" font-weight="700" font-family="sans-serif">12/30 개봉 · GV 12/23</text></svg>'
    ),
    "jumpfesta": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#1E1B4B"/>'
        '<circle cx="668" cy="112" r="158" fill="#A5B4FC" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#A5B4FC" opacity="0.09"/>'
        '<g transform="translate(612,202)"><path d="M-70 -70 h140 v40 a70 70 0 0 1 -140 0 z" fill="none" stroke="#A5B4FC" stroke-width="12"/>'
        '<path d="M-70 -54 h-34 a34 34 0 0 0 34 44 M70 -54 h34 a34 34 0 0 1 -34 44" fill="none" stroke="#A5B4FC" stroke-width="10"/>'
        '<rect x="-8" y="40" width="16" height="44" fill="#A5B4FC"/><rect x="-52" y="84" width="104" height="16" rx="8" fill="#A5B4FC"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">점프페스타 2027</text>'
        '<text x="66" y="336" fill="#A5B4FC" font-size="19" font-weight="700" font-family="sans-serif">12/19~20 · 무료 생중계</text></svg>'
    ),
    "jujutsu": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#120B1A"/>'
        '<circle cx="668" cy="112" r="158" fill="#D8B4FE" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#D8B4FE" opacity="0.09"/>'
        '<g transform="translate(612,204)">'
        '<path d="M-120 -70 q60 -26 120 0 q60 -26 120 0 v140 q-60 -26 -120 0 q-60 -26 -120 0 z" fill="none" stroke="#D8B4FE" stroke-width="12"/>'
        '<path d="M0 -70 v140" stroke="#D8B4FE" stroke-width="8" opacity="0.7"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">주술회전 전시회</text>'
        '<text x="66" y="336" fill="#D8B4FE" font-size="19" font-weight="700" font-family="sans-serif">홍대 덕스 · ~2027-02-28</text></svg>'
    ),
    "kratea": (
        '<svg viewBox="0 0 800 450" xmlns="http://www.w3.org/2000/svg"><rect width="800" height="450" fill="#1E1B4B"/>'
        '<circle cx="668" cy="112" r="158" fill="#818CF8" opacity="0.12"/><circle cx="150" cy="392" r="128" fill="#818CF8" opacity="0.09"/>'
        '<g transform="translate(612,206)"><circle r="136" fill="#818CF8" opacity="0.10"/>'
        '<path d="M0 -126 L26 -64 L20 64 L0 104 L-20 64 L-26 -64 Z" fill="none" stroke="#818CF8" stroke-width="10"/>'
        '<path d="M-64 46 Q0 84 64 46" fill="none" stroke="#818CF8" stroke-width="10" stroke-linecap="round"/>'
        '<path d="M0 104 V138 M-30 138 H30" stroke="#818CF8" stroke-width="10" stroke-linecap="round"/><circle cx="0" cy="-92" r="10" fill="#818CF8"/></g>'
        '<text x="64" y="298" fill="#FFFFFF" font-size="40" font-weight="900" font-family="sans-serif">크라테야</text>'
        '<text x="66" y="336" fill="#818CF8" font-size="19" font-weight="700" font-family="sans-serif">12/21 06:00 오픈 · 입문 85,500</text></svg>'
    )
}


# ─────────────────────────── 콘텐츠 ───────────────────────────
def item(**kw):
    base = {
        "cat": "game", "catLabel": "🎮 게임", "era": "new",
        "tier": "", "badges": [], "scheduleTag": "",
        "blogUrl": BLOG,
    }
    base.update(kw)
    return base


ITEMS = [
    item(
        id="lol_season_2027_start", cat="game", catLabel="🎮 게임", era="new",
        tier="🚀 1월 7일 새벽 27.1 패치 예상 · 배치 1판 뒤 아이언 4",
        badges=[{"text": "27.1 패치 1/6(태평양) · 한국 1/7 새벽 예상", "cls": "hot"}, {"text": "배치 1판 → 아이언 4 · 최대 45승", "cls": "free"}],
        title="롤 시즌 시작일 2027년 1월 — 랭크 질주, 27.1 패치 1월 6일",
        hook="2026 시즌 3는 2027-01-06 23:59 종료 · 27.1 패치 1월 6일(태평양 시간), 한국 서버는 1월 7일 새벽 예상 · 2027 시즌 1 '랭크 질주'는 배치 1판 뒤 모두 아이언 4(MMR 유지) · 소환사의 협곡 랭크 15승 임무 3개, 최대 45승 → 영원한 토큰 3개",
        place="PC (리그 오브 레전드 · 한국 서버)",
        scheduleTag="2027-01-06 23:59 시즌 3 종료 · 27.1 패치 1/6(태평양)~한국 1/7 새벽 예상 · 27.2 패치 1/26",
        meta1Label="시즌 3 종료",
        meta1Val="2027-01-06(수) 23:59 서버 시각 · 종료 직후 랭크 대기열은 랭크 질주 전까지 닫힘",
        meta2Label="27.1 패치·새 시즌",
        meta2Val="2027-01-06(수) 태평양 시간 · 한국 서버는 1월 7일 새벽 예상 · 2027 시즌 1 '랭크 질주' 오픈 · 27.2 패치는 1월 26일",
        meta3Label="랭크 질주 규칙",
        meta3Val="배치 1판 뒤 모두 아이언 4(MMR 유지) · 승리 시 추가 LP, 실력에 가까워지면 감소 · 마스터 이상은 용맹의 방패 없이 +20/−20",
        meta4Label="영원한 토큰",
        meta4Val="소환사의 협곡 랭크 15승 임무 3개 · 최대 45승 → 토큰 3개 · 영원한 상점에서 과거 승리의 스킨 23종 변형 스킨 1개당 토큰 1개 · 명예 3레벨 이상",
        story="\"배치 1판 만에 아이언 4?\" 농담이 아니라 2027 시즌 1 '랭크 질주' 규칙입니다. 2026 시즌 3가 1월 6일 밤 11시 59분에 닫히고, 27.1 패치는 1월 6일(태평양 시간)이라 한국 서버는 1월 7일 새벽쯤 적용될 전망이에요. 새 시즌은 배치 게임 딱 1판을 마치면 챌린저든 뭐든 다들 아이언 4에서 출발합니다. 표기 랭크만 초기화될 뿐 MMR은 그대로라, 아이언 방에서 만나는 상대도 만만치 않을 수 있어요.",
        desc="랭크 질주에서는 소환사의 협곡 랭크에서 15승을 채우는 임무가 연달아 3개 주어지고, 임무마다 영원한 토큰 1개, 최대 45승이면 3개까지 모여요. 토큰 1개로 영원한 상점에서 과거 승리의 스킨 23종의 변형 스킨을 하나씩 바꿀 수 있는데, 진척도는 명예 3레벨 이상이어야 쌓입니다. 조건을 채운 승리에는 추가 LP가 붙고 랭크가 실력에 가까워질수록 폭이 줄어들며, 마스터 이상은 용맹의 방패가 발동하지 않고 LP 획득·차감이 +20/−20 기준으로 돌아가요. 27.1에는 도벽 핵심 룬 복귀, 경계의 관통 아이템 전환, 몰락한 왕의 검 둔화 삭제·피해 상향, 생명꽃 왕관·무덤의 재앙 신규 아이템, LoL 클래식 대기열 종료도 함께 들어옵니다. 랭크 보상은 종료 시점 티어로 정해지니 1월 6일에 강등전을 몰아 치는 건 피하시고, 승리의 리븐은 랭크 15승과 명예 3레벨을 1월 6일 전에 채워야 받아요. 서버 이전 서비스는 27.1에서 랭크 보상이 지급된 뒤에 다시 열리고, 종료 직후 랭크 대기열은 랭크 질주가 열릴 때까지 닫힙니다. 랭크 질주가 열리는 정확한 시각과 한국 서버 27.1 적용·점검 시각은 2027년 1월 2일 기준 아직 공개되지 않았어요.",
        keywords="롤 시즌 시작일 롤 시즌1 시작일 2027 시즌 1 랭크 질주 Ranked Rush 27.1 패치 1월 6일 1월 7일 배치 1판 아이언 4 아이언 IV MMR 영원한 토큰 45승 15승 영원한 상점 승리의 스킨 변형 스킨 명예 3레벨 용맹의 방패 도벽 타이탄의 화신 LoL 클래식 리그오브레전드",
        blogUrl=BLOG + "82",
    ),
    item(
        id="skz_run_it_seoul", cat="music", catLabel="🎵 뮤직", era="new",
        tier="🔥 1/2 17:00 고척 2일차 · 쿠팡플레이 생중계",
        badges=[{"text": "1/2(토) 17:00 · 고척스카이돔", "cls": "hot"}, {"text": "SR 165,000·R 143,000·S 132,000원", "cls": "free"}],
        title="스트레이 키즈 콘서트 1월 2일 고척 — RUN IT SEOUL SPECIAL, 쿠팡플레이 생중계",
        hook="1월 1일 18:00·1월 2일 17:00 고척스카이돔 · SR석 165,000원·R석 143,000원·S석 132,000원 전석 지정석 · 1월 2일 회차는 쿠팡플레이 국내 독점 생중계",
        place="서울 고척스카이돔 (서울 구로구 경인로 430)",
        scheduleTag="2027-01-01(금) 18:00 · 2027-01-02(토) 17:00 · 고척스카이돔 · 2일차는 쿠팡플레이 생중계",
        chips=["latest"],
        meta1Label="공연",
        meta1Val="2027-01-01(금) 18:00 · 2027-01-02(토) 17:00 · 서울 고척스카이돔",
        meta2Label="가격",
        meta2Val="SR석 165,000원 · R석 143,000원 · S석 132,000원 (전석 지정석 · 회차당 1인 2매)",
        meta3Label="예매·입장",
        meta3Val="NOL(인터파크) · 모바일 티켓만 · 현장 판매 없음 · 만 7세 이상 · 입장은 시작 3시간 전부터",
        meta4Label="생중계",
        meta4Val="1월 2일 17:00 쿠팡플레이 국내 독점 (LIVE ONLY 48,000원·LIVE+리스트리밍 55,000원, 쿠팡 와우 회원만)",
        story="2027년 새해 첫날부터 고척돔이 터집니다! 스트레이 키즈 월드투어 'RUN IT' 서울 스페셜 공연이 1월 1일 오후 6시와 1월 2일 오후 5시 서울 고척스카이돔에서 열려요. 2026년 7~8월 KSPO DOME 5회를 전석 매진시키더니 도쿄·나고야·오사카·후쿠오카·홍콩·타이베이를 한 바퀴 돌고 결국 고척으로 돌아왔네요. 현장 표 못 구했다고 울 필요는 없습니다. 1월 2일 마지막 회차는 쿠팡플레이 국내 독점 생중계라 표가 없어도 볼 수 있죠. 티켓은 SR석 165,000원·R석 143,000원·S석 132,000원 세 등급 전석 지정석이고, SR석과 S석은 3만 3천 원 차이라 지갑이랑 시야 둘 다 따져 보고 고르시면 돼요.",
        desc="좌석은 SR석이 플로어 F1~F15와 1층·2층 일부, R석이 300번대, S석이 400번대입니다. 두 장을 같은 등급으로 사면 S석 264,000원, R석 286,000원, SR석 330,000원이라 SR석과 S석 차이가 66,000원까지 벌어지죠. 예매는 NOL(인터파크)에서 회차당 1인 2매까지 모바일 티켓으로만 발급되고 현장 판매는 없습니다. 입장은 공연 시작 3시간 전부터라 1월 1일은 오후 3시, 1월 2일은 오후 2시에 문을 열고 만 7세 이상만 들어갈 수 있어요. 1월 2일 오후 5시 회차는 쿠팡플레이가 국내 독점 생중계하고, LIVE ONLY 할인가 48,000원·LIVE+리스트리밍권 할인가 55,000원(리스트리밍 2월 20일 오전 11시)은 쿠팡 와우 멤버십 회원만 계정당 1매 살 수 있어요. 판매는 1월 2일 오후 6시에 끝나고, 해외 팬은 생중계를 Mnet Plus에서 보면 됩니다.",
        keywords="스트레이 키즈 Stray Kids 스키즈 RUN IT SEOUL SPECIAL 고척스카이돔 콘서트 1월 2일 쿠팡플레이 생중계 SR석 R석 S석 NOL 인터파크 월드투어",
        blogUrl=BLOG + "89",
    ),
    item(
        id="attamamma_next", cat="anime", catLabel="🎬 애니", era="new",
        tier="🎉 1월 1일 제11화 공개 · 유튜브 무료",
        badges=[{"text": "제11화 「초참배·모두의 소원」", "cls": "hot"}, {"text": "매월 첫째 금요일 18:00", "cls": "free"}],
        title="아따맘마 NEXT 제11화 — 1월 1일 저녁 6시 유튜브 무료, 다음 편은 2월 5일",
        hook="1월 1일 18:00 공식 유튜브 무료 공개 · 제11화 「초참배·모두의 소원」 · 매월 첫째 금요일 18:00 한 편씩(다음 편 2/5, 3/5) · 감독 키무라 타쿠",
        place="유튜브 '아따맘마' 공식 채널 (무료) · 일본은 ABEMA 동시",
        scheduleTag="제11화 2027-01-01(금) 18:00 공개 · 다음 편 2027-02-05(금) 18:00 · 매월 첫째 금요일",
        meta1Label="공개",
        meta1Val="제11화 2027-01-01(금) 18:00 · 다음 편 2027-02-05(금) 18:00 · 매월 첫째 금요일 18:00",
        meta2Label="보는 곳",
        meta2Val="유튜브 '아따맘마' 공식 채널 무료 · 일본은 ABEMA도 · 분량 10분 남짓",
        meta3Label="제작진",
        meta3Val="감독 키무라 타쿠(스튜디오 레몬) · 캐릭터 디자인 오타케 마사에 · 제작 신에이 동화",
        meta4Label="성우·주제가",
        meta4Val="와타나베 쿠미코·오리카사 후미코·사카구치 다이스케·오가타 켄이치 · 주제가 킨모쿠세이 「사라바」",
        story="\"새해 첫날 저녁 10분, 아따맘마가 돌아왔습니다!\" 아따맘마 NEXT 제11화 「초참배·모두의 소원」이 1월 1일 오후 6시 유튜브 공식 채널에서 무료로 공개됐어요. 일본어 원제는 「初詣・みんなの願い」이고 2024년 6월 약 8년 만에 돌아온 NEXT의 세 번째 묶음이죠. 제11화부터 TV 애니 '담배 고양이'를 만든 키무라 타쿠 감독이 연출을 맡았고 성우 네 명은 2002년 방송 때 목소리 그대로입니다. 밥 한 그릇 비우기 전에 끝나는 10분 남짓이라 부담 없이 한 편 얹어 두기 좋아요.",
        desc="제11화부터는 매주가 아니라 매월 첫째 금요일 오후 6시에 한 편씩 올라옵니다. 다음 편은 2월 5일, 그다음은 3월 5일이고 일본은 유튜브와 ABEMA에서 같은 시각에 열려요. 한국어 자막과 더빙은 2027년 1월 1일 기준 아직 발표가 없습니다. 새 에피소드는 신에이 동화 50주년 기념 프로젝트 가운데 하나로 연출은 스튜디오 레몬 소속 키무라 타쿠가 맡았고 캐릭터 디자인은 오타케 마사에가 맡았습니다. 주제가는 킨모쿠세이의 「사라바」를 오프닝과 엔딩에 함께 쓰고, 엄마 와타나베 쿠미코·미칸 오리카사 후미코·유즈히코 사카구치 다이스케·아빠 오가타 켄이치는 2002년 그대로예요. 12월 28일에는 첫 공식 라디오 '아따맘마 NEXT 라디오'도 결정됐어요. 진행은 오리카사 후미코가 맡고 2027년 1월 18일 월요일 밤 9시 FM니시도쿄(84.2MHz)에서 생방송으로 시작해 매주 월요일 9시부터 9시 반까지 이어집니다. 전국에서 브라우저나 무료 앱 'FM++'로 들을 수 있고 총 편수와 회차 구성은 아직 공개되지 않았습니다.",
        keywords="아따맘마 NEXT 아따맘마NEXT 제11화 초참배 모두의 소원 유튜브 무료 신에이동화 키무라 타쿠 킨모쿠세이 사라바 아따맘마 라디오 FM니시도쿄",
        blogUrl=BLOG + "81",
    ),
    item(
        id="the_twin_drama", cat="drama", catLabel="📺 드라마", era="new",
        tier="🔥 1월 1일 전편 공개 · 6부작",
        badges=[{"text": "1/1(금) 공개 · 6부작 전편", "cls": "hot"}, {"text": "제이미 도넌 1인 2역", "cls": "free"}],
        title="넷플릭스 더 트윈 — 1월 1일 6부작 전편 공개, 제이미 도넌 1인 2역",
        hook="노르웨이 드라마 '트윈' 리메이크 · 제이미 도넌이 쌍둥이 애덤·리 1인 2역 · 맥켄지 데이비스 · 6부작 리미티드 시리즈 · 공개 시각 미발표(한국 시간 17:00 전후 추정)",
        place="넷플릭스 (전 세계 · 6부작)",
        scheduleTag="2027-01-01(금) 공개 · 6부작 전편 동시 · 시각 미발표(한국 시간 17:00 전후 추정)",
        platform=["ott"],
        meta1Label="공개",
        meta1Val="2027-01-01(금) · 넷플릭스 · 6부작 전편 동시 공개 · 시각 미발표(한국 시간 17:00 전후 추정)",
        meta2Label="출연",
        meta2Val="제이미 도넌(애덤·리) · 맥켄지 데이비스(니콜라) · 이언 드 케스터커(마티) · 게리 루이스(키스)",
        meta3Label="연출·각본",
        meta3Val="제러미 러버링 연출 · 사라 돌라드·해나 제임슨·스카우트 크립스·캄 오데드라·조이 윌킨슨 각본",
        meta4Label="제작·원작",
        meta4Val="컴플리트 픽션 · 위이피(wiip) 제작 · 노르웨이 드라마 '트윈'(크리스토퍼 메트칼페) 리메이크 · 스코틀랜드 서해안 촬영",
        story="\"같은 얼굴, 전혀 다른 사람!\" 넷플릭스 6부작 영국 스릴러 '더 트윈(The Twin)'이 1월 1일 전 세계에 한꺼번에 올라왔습니다. 제이미 도넌이 일란성 쌍둥이 형제 애덤과 리를 1인 2역으로 연기하는 작품이죠. 사랑 없는 결혼에 숨이 막히던 니콜라(맥켄지 데이비스) 앞에 남편의 쌍둥이 형제 리가 나타나면서 삶이 뒤집히고, 일주일 동안 두 사람은 비밀과 거짓을 숨기려 애씁니다. 배경은 안개 낀 스코틀랜드 서해안 하일랜드와 멀 섬이라 화면 가득 답답함이 짙어요. 밝은 신년 분위기를 기대했다면 살짝 마음의 준비가 필요합니다.",
        desc="원작은 노르웨이 TV 시리즈 '트윈'이고 만든 사람은 크리스토퍼 메트칼페예요. 넷플릭스판은 제작 당시 제목을 'The Undertow'로 준비했다가 '더 트윈'으로 바꿨습니다. 연출은 제러미 러버링이 맡았고 각본은 사라 돌라드·해나 제임슨·스카우트 크립스·캄 오데드라·조이 윌킨슨 다섯 명이 썼으며, 촬영은 스코틀랜드 서해안 일대의 하일랜드와 멀 섬에서 진행됐습니다. 조연으로 이언 드 케스터커(마티)와 게리 루이스(키스)가 합류했어요. 넷플릭스 표기는 TV-MA이고 2027년 1월 1일 기준 국내 등급과 한국어 더빙 지원 여부는 국내 작품 페이지에 아직 표시가 없습니다. 6부작 리미티드 시리즈 완결형이라 후속 시즌 계획은 없어요. 공개 시각은 넷플릭스 공식 글에 따로 적혀 있지 않아서 태평양시간 자정에 올라오는 관행을 기준으로 한국 시간 1월 1일 오후 5시 전후라고 보면 됩니다.",
        keywords="넷플릭스 더 트윈 The Twin 제이미 도넌 맥켄지 데이비스 니콜라 애덤 리 1인 2역 6부작 노르웨이 트윈 리메이크 스코틀랜드",
        blogUrl=BLOG + "88",
    ),
    item(
        id="jan_2027_games", cat="game", catLabel="🎮 게임", era="new",
        tier="🎮 1/15 무한대 무료 · 1/28 대형 5편",
        badges=[{"text": "1/15 무한대(ANANTA) 무료", "cls": "hot"}, {"text": "1/28 메트로이드 래버너스·언틸 던 2", "cls": "free"}],
        title="2027년 1월 출시 게임 — 15일 무한대 무료, 28일 메트로이드 래버너스·언틸 던 2",
        hook="1/15 오전 11시 무한대(ANANTA) 무료 출시 · 같은 날 스트레인저 댄 헤븐 79,800원 · 1/28 메트로이드 래버너스·언틸 던 2·Fate/EXTRA Record·위치브룩·트로피코 7 · 스팀 겨울 세일은 1/5 새벽 3시까지",
        place="PC · PS5 · Switch 2 · Xbox · 모바일 (한국 시간 기준)",
        scheduleTag="1/15(금) 무한대·스트레인저 댄 헤븐 · 1/28(목) 메트로이드 래버너스·언틸 던 2·Fate/EXTRA Record·위치브룩·트로피코 7",
        platform=["pc", "mobile"],
        meta1Label="가장 붐비는 날",
        meta1Val="2027-01-15(금) · 2027-01-28(목)",
        meta2Label="1월 15일",
        meta2Val="무한대(ANANTA) 무료(F2P) 오전 11시 · 스트레인저 댄 헤븐 79,800원(디럭스 99,800원)",
        meta3Label="1월 28일",
        meta3Val="메트로이드 래버너스 79,800원(Switch 2 전용) · 언틸 던 2 58,800원(PS5 전용) · Fate/EXTRA Record 79,800원 · 위치브룩 가격 미정 · 트로피코 7 58,410원",
        meta4Label="정보 기준",
        meta4Val="스팀·플레이스테이션 스토어·한국닌텐도·H2 인터렉티브 공지 · 2027-01-01 확인",
        story="새해 첫 지출은 1월 15일과 28일에 몰립니다. 제가 제일 기다리는 건 2027년 1월 15일 오전 11시에 무료로 풀리는 무한대(ANANTA)예요. 도시를 무대로 한 오픈 월드 RPG에 모바일까지 된다니, 돈 한 푼 안 들이고 찍먹하기 딱 좋죠. 같은 날 스트레인저 댄 헤븐이 79,800원, 1월 28일에는 메트로이드 래버너스, 언틸 던 2, Fate/EXTRA Record, 위치브룩, 트로피코 7 다섯 편이 하루에 쏟아집니다. Switch 2 유저라면 메트로이드 래버너스, PS5 유저라면 언틸 던 2를 노려 보세요.",
        desc="두 날짜를 기준으로 제 취향대로 줄을 세워 봤습니다. 1월 15일 무한대는 넷이즈가 만든 도시 오픈 월드 RPG라 기본 무료(F2P)지만 확률형 아이템이 붙어요. 사전 등록은 전 세계 3,300만 명을 넘어서 3,000만 단계 보상까지 열렸습니다. 같은 날 스트레인저 댄 헤븐은 RGG 스튜디오가 1915~1965년 다섯 도시를 오가는 이야기로, 한국어 자막만 지원하고 Xbox 게임 패스 첫날부터 들어가요. 1월 28일 메트로이드 래버너스는 Switch 2 전용 다운로드 79,800원·패키지 88,000원이고, 1월 7일 밤 11시에 15분짜리 전용 다이렉트가 열립니다. 언틸 던 2는 PS5 전용 58,800원에 청소년이용불가라 만 18세 미만은 못 사고 패키지 초회판은 64,800원이에요. Fate/EXTRA Record는 2010년 PSP 리메이크로 PC·PS5·PS4·Switch 2·Switch에 나오고 일반판 79,800원·디지털 디럭스 109,800원, 음성 일본어·자막 한국어입니다. 위치브룩은 바닷가 마법 도시 생활 시뮬레이션으로 최대 4명이 함께하고, 트로피코 7은 1월 28일 한국어판이 PC·PS5·스위치 2로 나오며 스팀 예약가가 10% 깎인 58,410원이에요. 그 밖에 1월 8일 아르마투스, 14일 단간론파 2×2, 19일 타이탄 퀘스트 2 정식판, 26일 포르자 호라이즌 6 PS5판도 있으니 지갑 달력에 미리 표시해 두시면 좋습니다. 가격은 한국 상점 표기 기준이고 스팀 겨울 세일은 1월 5일 새벽 3시까지지만 신작은 세일 대상이 아니에요. 위치브룩 가격과 무한대 PC 사양·사전 다운로드 날짜는 2027년 1월 1일 기준 공식 발표가 없습니다.",
        keywords="2027년 1월 출시 게임 1월 출시 게임 2027 신작 무한대 ANANTA 스트레인저 댄 헤븐 메트로이드 래버너스 언틸 던 2 Fate EXTRA Record 위치브룩 트로피코 7 스팀 겨울세일 다이렉트",
        blogUrl=BLOG + "80",
    ),
    item(
        id="epic_payday3", cat="game", catLabel="🎮 게임", era="new",
        svg="payday3", tier="🎁 1주일 무료 · 한국어 화면·자막",
        badges=[{"text": "1/1 01:00 공개", "cls": "hot"}, {"text": "한국어 지원", "cls": "free"}],
        title="에픽 무료 — 페이데이 3, 1월 8일 새벽 1시까지 (32,300원→0원)",
        hook="1~4인 협동 하이스트 FPS · 2023-09-21 출시 · 32,300원 → 0원 · 스팀 47% 복합적 · 한국어 화면·자막",
        place="에픽게임즈 스토어 (PC · 윈도우 · 스팀)",
        scheduleTag="1/1 01:00 ~ 1/8 01:00 · 7일",
        platform=["pc"],
        meta1Label="무료 기간", meta1Val="2027-01-01 01:00 ~ 2027-01-08 01:00 (KST)",
        meta2Label="정가/평가", meta2Val="에픽 32,300원 → 0원 · 스팀 47% 복합적(52,146개) · 메타크리틱 66점",
        meta3Label="한국어", meta3Val="화면·자막 공식 지원 (음성 미지원)",
        meta4Label="개발·배급", meta4Val="Starbreeze Entertainment",
        story="1월 1일 새벽, 에픽게임즈 홀리데이 세일의 마지막 주간 무료가 열렸습니다. 주인공은 친구 1~4명이 은행과 금고를 터는 하이스트 FPS, 페이데이 3(PAYDAY 3)예요. 정가 32,300원짜리가 1월 8일 새벽 1시 전까지만 0원. \"오, 대작 공짜네!\" 하고 깔기 전에 분위기부터 짚어 보면, 2026년 12월 스킬 3.0 개편 이후 도전과제 해금이 번거롭고 매칭·튕김 버그가 지적돼 평점은 낮은 편입니다. 그래도 0원이면 친구와 한두 판 찍먹하기엔 충분해요.",
        desc="에픽게임즈 스토어 홀리데이 세일의 15일차이자 마지막 무료 게임입니다. 1월 1일 새벽 1시부터 1월 8일 새벽 1시까지 7일 동안 한국 에픽 스토어에서 정상 수령할 수 있습니다. 에픽 정가 32,300원이 0원으로 내려가는데, 스팀 정가 30,400원은 지금 50% 할인한 15,200원이고 역대 최저가도 9,120원이라 이번만큼은 0원이 제일 쌉니다. 다만 스팀 전체 평가는 52,146개 중 47%로 '복합적', 한국어 평가는 1,201개 중 32%로 '대체로 부정적'이고 메타크리틱도 66점(유저 3.5)에 그쳤어요. 한국어는 화면과 자막만 공식 지원되고 음성 더빙은 빠져 있으니, 받기 전에 스토어 지원 언어 표시를 한 번 더 확인해 보시는 게 좋습니다. 어차피 받아 두면 계정에 영구히 남고, 그 뒤에 열리는 주간 무료 게임은 1월 8일 이후 스토어 공지에서 확인할 수 있어요.",
        keywords="에픽 무료게임 페이데이 3 PAYDAY3 Payday 3 스타브리즈 Starbreeze 하이스트 FPS 1~4인 협동 은행 금고 한국어지원 미스터리게임16 홀리데이세일 에픽게임즈",
        blogUrl=BLOG + "41",
    ),
    item(
        id="nikke_new_year", cat="game", catLabel="🎮 게임", era="new",
        svg="nikke2027", tier="🛠 12/31 11:00~18:00 점검 · 1/1 00:00 픽업",
        badges=[{"text": "12/31 18:00 점검 후 스토리·레이드 러시", "cls": "hot"}, {"text": "1/1 00:00~1/22 04:59 픽업", "cls": "free"}],
        title="승리의 여신: 니케 신년 대형 업데이트 — 도로시 : 갓데스·스노우 화이트 1/1 0시 픽업",
        hook="12/31 11:00~18:00 점검 · 점검 후 FAIRY TALE'S END·레이드 러시 · 1/1 00:00 도로시 : 갓데스·스노우 화이트 : 헤비암즈 픽업 · 신년 이벤트 합산 최대 115회 모집 · 교환 코드 5종은 1/27까지",
        place="승리의 여신: 니케 (PC · 모바일) · 교환 코드 blablalink.com/cdk",
        scheduleTag="12/31 11:00~18:00 점검 · 1/1 00:00~1/22 04:59 픽업 · 12/31 점검 후~1/21 04:59 FAIRY TALE'S END · 12/31~1/28 04:59 레이드 러시 · 교환 코드 1/27 23:59",
        platform=["pc", "mobile"],
        meta1Label="점검", meta1Val="2026-12-31 11:00~18:00 (KST) · 종료 후 FAIRY TALE'S END·레이드 러시·챔피언 아레나 시즌 5 개방",
        meta2Label="신규 픽업", meta2Val="도로시 : 갓데스(필그림 SSR·지원형·수냉·버스트 II·SMG 그레이트풀 오즈) · 스노우 화이트 : 헤비암즈 재모집 · 2027-01-01 00:00~01-22 04:59",
        meta3Label="신년 모집", meta3Val="스텝업 4단계 31회(쥬얼 합 6,600개 → 2027 신년 SSR 니케 선택 상자) · 선택 확정 9종 · BONUS RECRUIT 최대 14회",
        meta4Label="교환 코드", meta4Val="DOROTHY2027GIFT·MATIS2027GIFT·EDEN2027GIFT·COUNTERS2027GIFT·GODDESS2027GIFT (5종) · 2027-01-27 23:59까지 · blablalink.com/cdk 또는 인게임 [공지]→[교환 코드]",
        story="\"최대 115회 뽑기 풀리는 신년 업데이트!\" 필그림 SSR 도로시 : 갓데스와 스노우 화이트 : 헤비암즈 재모집이 1월 1일 0시에 열렸어요. 12월 31일 오전 11시~오후 6시 점검이 끝나면서 신년 풀 보이스 스토리와 2026년 솔로 레이드 정산 '레이드 러시', 챔피언 아레나 시즌 5도 함께 개방됐고, 신년 이벤트를 다 합치면 모집 기회가 115회까지 열립니다. 쥬얼 챙겨 두셨어요? 교환 코드 5종은 1월 27일까지 여유 있으니 클라이언트 업데이트부터 눌러 두고 천천히 뽑아도 늦지 않아요.",
        desc="픽업은 두 갈래예요. 2027년 1월 1일 0시~1월 22일 오전 4시 59분에는 지원형·수냉·버스트 II에 SMG '그레이트풀 오즈'를 든 필그림 SSR 도로시 : 갓데스가 신규로 들어오고, 같은 기간 화력형·버스트 III·SR '세븐스 드워프 I+II'의 스노우 화이트 : 헤비암즈가 재모집에 나섭니다. 두 픽업 모두 SSR 4% 가운데 1% 확률이고, 골드 마일리지 200장이 모이면 마일리지 상점에서 확정으로 데려올 수 있어요. 신년 스텝업은 1단계 100쥬얼 1회, 2단계 1,500쥬얼, 3단계 2,000쥬얼, 4단계 3,000쥬얼로 각 10회씩 채우면 총 31회. 마지막 4단계를 마치면 2027 신년 SSR 니케 선택 상자를 주는데, 필그림·오버스펙·기간 한정은 여기서 빠집니다. 선택 확정 모집은 홍련·라푼젤·스노우 화이트·하란·이사벨·노아·모더니아·홍련 : 흑영·라피 : 레드 후드 이상 9종 가운데 하나를 10회 모집에서 확정으로 얻는 방식이고, BONUS RECRUIT는 교환 대상에 목단·마스트 : 로맨틱 메이드가 더해지면서 상한이 1,400Pt로 올랐어요. 일정은 FAIRY TALE'S END가 1월 21일 오전 4시 59분까지, STORY II가 1월 7일 5시에 열리고, 레이드 러시는 1월 28일, 교환 코드 5종은 1월 27일 23시 59분까지입니다.",
        keywords="승리의여신 니케 신년업데이트 도로시갓데스 도로시 갓데스 스노우화이트 헤비암즈 재모집 1월1일 픽업 12월31일 점검 FAIRYTALESEND 레이드러시 챔피언아레나 신년스텝업 선택확정모집 BONUSRECRUIT 115회 교환코드 DOROTHY2027GIFT MATIS2027GIFT EDEN2027GIFT COUNTERS2027GIFT GODDESS2027GIFT 시프트업 레벨인피니트",
        blogUrl=BLOG + "62",
    ),
    item(
        id="black_desert", cat="game", catLabel="🎮 게임", era="new",
        svg="blackdesert", tier="⏰ 12/31 23:59 마감 · 쿠폰 9종",
        badges=[{"text": "12/31 23:59 마감", "cls": "hot"}, {"text": "가방 8칸 확장권·의상 상자", "cls": "free"}],
        title="검은사막 연말 쿠폰 9종 — 12월 31일 23시 59분 마감 (FINALCOUNTDOWN·LOSTCHAPTER)",
        hook="12/31 23:59에 9종 동시 만료 · FINALCOUNTDOWN(가방 슬롯 8칸 확장권)·AWAKENINGAGENT(프리미엄 의상 상자)·LIGHTUPNIGHT2026(붉은 말 풍등 10개) 등 · ESC → 모험가 지원센터(F11) → 쿠폰 사용",
        place="PC · 콘솔 (검은사막) · 쿠폰 입력 ESC → 모험가 지원센터(F11)",
        scheduleTag="12/31 23:59 마감 9종 · 26PlayersChoice·RADIANTADVENTURE 등은 2027년 1~7월까지",
        meta1Label="마감", meta1Val="2026-12-31 23:59 (9종 공통) · 지나면 쿠폰 등록도, 웹 창고·편지 보관분도 불가",
        meta2Label="12/31 만료 9종", meta2Val="LIGHTUPNIGHT2026·AWAKENINGAGENT·LOSTCHAPTER·BEYONDTHEVEIL·TOMORROWUNFOLDS·WHISPERSWITHIN·FACEWHATREMAINS·THEBALLISCOMING·FINALCOUNTDOWN",
        meta3Label="입력 경로", meta3Val="게임 내 ESC → 모험가 지원센터(F11) → [쿠폰 사용] · 가문당 1회 · 보상은 편지(B)",
        meta4Label="개발·배급", meta4Val="펄어비스",
        story="12월 31일 밤 11시 59분, 검은사막이 연말 내내 풀어 둔 쿠폰 9종이 한꺼번에 닫혔습니다. 가방 8칸 확장권에 프리미엄 의상 상자까지 값어치가 쏠쏠한 물건이 섞여 있어 그냥 넘기기 아까운 구성이었는데, 놓치신 분들은 다음 기회를 기약해야죠. 다행히 2027년 7월까지 남은 코드도 적지 않으니 쿠폰함에 미처 못 넣은 게 없는지 한 번 훑어보세요. 3~7일짜리 버프는 가문당 한 번씩, 우편함에 넣어 두면 며칠은 한결 편합니다.",
        desc="2026-12-31 23:59에 만료된 9종은 LIGHTUPNIGHT2026(붉은 말 풍등 10개), AWAKENINGAGENT(감사한 마음의 프리미엄 의상 상자), LOSTCHAPTER(밸류 패키지 7일), BEYONDTHEVEIL(카마실브의 축복 7일), TOMORROWUNFOLDS(그믐달 비전서 7일), WHISPERSWITHIN(크론석의 축복 3일), FACEWHATREMAINS(희미한 어둠 포식의 기원 5개), THEBALLISCOMING(엘리언의 은총 10개), FINALCOUNTDOWN(가방 슬롯 8칸 확장권)예요. 아직 살아 있는 코드도 적지 않습니다. 26PlayersChoice(프리미엄 의상 상자·아이템 획득 증가 주문서 10개·플로린 비법서 10개)는 2027년 7월 21일 23시 59분까지고, RADIANTADVENTURE·26ULTIMATEHAMMER·26CALPHEONSCROLL도 2027년 7월 21일 정기점검 전까지라 서두르지 않아도 돼요. 12주년 코드 함께걸어온열두해감사합니다(크론석 5,000개 등)는 2027년 1월 31일, 26DREAMFERRICA·26FERRICAEMBLEM은 2027년 2월 3일 정기점검 전까지 남았습니다. 입력은 ESC → 모험가 지원센터(F11) → [쿠폰 사용]이고 가문당 1회, 10회 연속으로 틀리면 1시간 동안 막히며 보상은 편지(B)로 들어와요.",
        keywords="검은사막 쿠폰 검은사막 연말 쿠폰 12월 31일 마감 FINALCOUNTDOWN LOSTCHAPTER BEYONDTHEVEIL AWAKENINGAGENT LIGHTUPNIGHT2026 THEBALLISCOMING FACEWHATREMAINS WHISPERSWITHIN TOMORROWUNFOLDS 26PlayersChoice RADIANTADVENTURE 모험가지원센터 펄어비스",
        blogUrl=BLOG + "30",
    ),
    item(
        id="gfl2_2nd_coupon", cat="game", catLabel="🎮 게임", era="new",
        tier="🎁 12/30 18:59 마감 완료 · 교환 코드 18종",
        badges=[{"text": "12/30 18:59 마감 완료", "cls": "hot"}, {"text": "코드 18종 · 샤드 400", "cls": "free"}],
        title="소녀전선2 2주년 쿠폰 18종 — 12월 30일 18시 59분 마감",
        hook="2주년 교환 코드 18종 · 전부 12/30 18:59 마감 · 방송 코드 3종이면 샤드 400·골드·보고·도면 1만 · 로비 톱니바퀴 → 설정 → 교환 코드",
        place="소녀전선2: 망명 (모바일 · PC) · 하오플레이 서버",
        scheduleTag="교환 코드 마감 12/30 18:59 · 일리온 포위전·축하 선물도 같은 시각 · 재화 교환만 1/6 18:59",
        platform=["mobile", "pc"],
        meta1Label="마감", meta1Val="2026-12-30(수) 18:59 (코드 18종 공통)",
        meta2Label="코드 수", meta2Val="18종 (공식 X @EXILIUMKR 12/28 총정리)",
        meta3Label="입력 경로", meta3Val="로비 좌하단 톱니바퀴 → 설정 → 교환 코드 (계정당 1회)",
        meta4Label="대표 보상", meta4Val="방송 코드 3종 = 샤드 400 · 골드·전장 보고·해석 도면 각 1만",
        story="소녀전선2: 망명 2주년 교환 코드 18종이 12월 30일 18시 59분에 모두 문을 닫았습니다. 방송 코드 3종만 넣어도 샤드 400개가 들어오던 알짜 이벤트였는데, 아쉽게도 지금은 입력이 안 되죠. 그래도 이벤트 재화 교환은 1월 6일 18시 59분까지 열려 있으니 상점에 남은 게 없는지 확인해 볼 만해요.",
        desc="코드 18종은 공식 X(@EXILIUMKR)가 12월 28일 올린 총정리 기준이었는데, 방송 코드 3종(BBRSTP86ES·T8AKFT8KCY·3FW7K69JXR)을 다 넣으면 사르디스 골드·전장 보고·해석 도면 각 1만 개가 우편함에 쌓였어요. 나머지 15종은 골드·보고·도면 2,222개씩이 대부분이고 일부는 샤드 22~99개를 줬습니다. 입력은 로비 왼쪽 아래 톱니바퀴 → 설정 → 교환 코드에서 계정당 1회, 대소문자를 구분했어요. 일리온 포위전과 메이링의 축하 선물·축제의 시간도 같은 시각에 닫혔고, 한국 서버는 하오플레이입니다.",
        keywords="소녀전선2 소녀전선2 쿠폰 소녀전선2 2주년 쿠폰 소녀전선2 망명 교환 코드 리딤코드 2주년쿠폰 일리온 포위전 하오플레이 12월 30일 쿠폰 BBRSTP86ES",
        blogUrl=BLOG + "78",
    ),
    item(
        id="odinq_prereg", cat="game", catLabel="🎮 게임", era="new",
        tier="🎁 12월 29일 11시 사전예약 · 보상 6종",
        badges=[{"text": "12/29 11시 사전예약", "cls": "hot"}, {"text": "보상 6종 · 1/26 출시", "cls": "free"}],
        title="오딘Q 사전예약 12월 29일 11시 — 보상 6종·1월 26일 출시",
        hook="12월 29일 11시 한·일 동시 사전예약(대만 10시) · 2027-01-26 한·대·일 동시 출시 · 보상 6종 · 1/12 쇼케이스 · 1/14 캐릭터명 선점",
        place="모바일 · PC (오딘Q: 발키리스콜) · 공식 사전예약 페이지",
        scheduleTag="사전예약 12/29 11:00(대만 10:00) · 쇼케이스 1/12 · 캐릭터명 선점 1/14 · 정식 출시 2027-01-26",
        platform=["mobile", "pc"],
        meta1Label="사전예약·출시", meta1Val="사전예약 2026-12-29 11:00 (한·일) / 정식 출시 2027-01-26",
        meta2Label="주요 일정", meta2Val="1/12 쇼케이스 · 1/14 캐릭터명 선점",
        meta3Label="사전예약 보상", meta3Val="길들인 말·캐시 호각 선택 상자·골드 50만·강화석 2종·골드 던전 충전권",
        story="\"오딘 세계관, 쿼터뷰로 돌아온다?\" 라이온하트 스튜디오가 만들고 카카오게임즈가 서비스하는 신작 MMORPG '오딘Q'예요. '오딘: 발할라 라이징' 세계관을 잇는 언리얼 엔진 5 기반 쿼터뷰 전투가 앞세운 작품이죠. 사전예약은 12월 29일 오전 11시(대만 10시)에 열렸고, 정식 출시는 2027년 1월 26일 한·대·일 동시. 무료 예약이라 일단 걸어 두고, 가격과 PC 사양은 아직 발표 전이니 1월 12일 쇼케이스를 본 뒤에 갈지 말지 정해도 늦지 않아요.",
        desc="보상은 여섯 종류예요. 길들인 말 1개, 캐시 호각 선택 상자 1개, 골드 50만, 무기 강화석 5개, 방어구 강화석 20개, 골드 던전 충전권 3개까지 가입만 하면 우편으로 들어오니 챙겨 둬서 손해 볼 일은 없습니다. 참여는 카카오 계정당 1회만 가능하고, 카카오톡 연결을 끊거나 정보를 지우면 예약 기록도 사라지니 그 부분만 조심하세요. 일정은 1월 12일 미디어 쇼케이스 → 1월 14일 캐릭터명 선점 → 1월 26일 정식 출시. 가격·PC 사양·사전예약 마감일은 12월 29일 기준 아직 공개되지 않았어요.",
        keywords="오딘Q 오딘Q 사전예약 오딘Q: 발키리스콜 발키리스콜 오딘Q 출시일 오딘Q 보상 오딘Q 캐릭터명 선점 캐릭터명선점 카카오게임즈 라이온하트 라이온하트 스튜디오 라이온하트스튜디오 신작 MMORPG 사전예약 1월 26일",
        blogUrl=BLOG + "68",
    ),
    item(
        id="jan_2027_movies", cat="movie", catLabel="🍿 영화", era="new",
        tier="🔥 1/1 뽀로로 · 1/6·1/13 개봉 몰림",
        badges=[{"text": "1/1(금) 뽀로로 개봉", "cls": "hot"}, {"text": "1/6 5편 · 1/13 6편", "cls": "free"}],
        title="2027년 1월 개봉 영화 — 1일 뽀로로, 6일 와일드우드·13일 쥬만지",
        hook="1/1 뽀로로(79분·전체) · 1/6 와일드우드·우리는 외계인·그랑프리 등 5편 · 1/13 정가네·고딩형사·쥬만지 등 6편 · 1/20 약사의 혼잣말·블루 록 · 1/21 브레드이발소",
        place="전국 극장 (CGV·롯데시네마·메가박스)",
        scheduleTag="1/1 뽀로로 · 1/6 5편 · 1/13 6편 · 1/20 약사의 혼잣말·블루 록 · 1/21 브레드이발소 · 1/27 광야시대",
        platform=["theater"],
        meta1Label="첫 개봉", meta1Val="뽀로로 극장판 하늘도시 대모험 · 2027-01-01(금) · 79분 · 전체관람가",
        meta2Label="개봉 몰리는 날", meta2Val="1월 6일(수) 5편 · 1월 13일(수) 6편",
        meta3Label="1월 대표작", meta3Val="와일드우드(130분·12세)·우리는 외계인(117분·15세)·그랑프리(97분·전체) / 정가네(110분·12세)·고딩형사(106분·15세)·쥬만지: 오픈 월드(120분·12세)",
        story="1월 극장가에서 제가 진짜 보고 싶은 건 네 편이에요. 1월 6일 '와일드우드'는 '코렐라인'을 만든 라이카의 스톱모션 130분짜리라 예고편만 봐도 손끝이 아파 올 것 같아요. 같은 날 '우리는 외계인'과 '그랑프리'까지, 1월 6일과 13일에는 5~6편씩 개봉이 몰립니다. 1월 13일에는 류승룡·박해준이 형제로 나오는 '정가네'와 '쥬만지: 오픈 월드'가 개봉하고, 1월 20일에는 '약사의 혼잣말' 극장판이 기다려요. 새해 첫날 1월 1일은 극장판 뽀로로가 문을 엽니다. 12월 28일 기준 KOBIS·KMDb에 날짜가 잡힌 작품만 추렸으니, 배급사 일정 변경 가능성만 마음에 남겨 두세요.",
        desc="나머지 날짜는 한 줄씩만 적어 둡니다. 1월 1일(금) 극장판 뽀로로 '하늘도시 대모험' — 윤제완 감독, 78분 47초·전체관람가이고 콘서트를 마치고 돌아가던 일행이 AI 하늘도시 엘리시온에 불시착하면서 시작돼요. 1월 6일(수)에는 와일드우드·우리는 외계인·그랑프리 오브 유럽 등 5편이 나오고, 와일드우드는 라이카의 스톱모션 130분짜리 12세 관람가에 자막판과 더빙판 두 판으로 걸립니다. 1월 13일(수)에는 정가네·고딩형사·쥬만지: 오픈 월드 등 6편이 기다립니다. 정가네는 12월 2일 개봉 예정이었다가 1월 13일로 미뤄졌어요. 1월 20일 제로 A.D.·트로피·약사의 혼잣말, 1월 21일 극장판 브레드이발소, 1월 27일은 광야시대예요. 예매는 보통 개봉 주에 열립니다.",
        keywords="2027년1월개봉영화 1월개봉영화 2027년1월개봉예정영화 뽀로로극장판하늘도시대모험 와일드우드 우리는외계인 그랑프리오브유럽 정가네 고딩형사 쥬만지오픈월드 제로AD 트로피 약사의혼잣말망비의비보 블루록 극장판브레드이발소 광야시대 겨울방학영화",
    ),
    item(
        id="drama_uiwon", cat="drama", catLabel="📺 드라마", era="new",
        tier="🔥 1/16 첫 방송 · 김윤석×김선호",
        badges=[{"text": "1/16(토) 21:10 첫방", "cls": "hot"}, {"text": "16부작 · 티빙", "cls": "free"}],
        title="의원님이 보우하사 — 1월 16일 첫 방송, 김윤석·김선호 16부작",
        hook="귀신이 된 6선 의원과 그를 알아보는 유일한 9급 공무원 · tvN 토일 밤 9시 10분 · 김윤석 20년 만의 TV 드라마 복귀",
        place="tvN · 티빙",
        scheduleTag="2027-01-16(토) 21:10 첫 방송 · 토일 21:10~22:40 · 16부작(1회 90분)",
        platform=["ott"],
        meta1Label="첫 방송", meta1Val="2027-01-16(토) 밤 9시 10분 · 토일 21:10~22:40 · 16부작(1회 90분)",
        meta2Label="출연", meta2Val="김윤석(구영진) · 김선호(차재림) · 류경수 · 장영남 · 최광일 · 안은진·오정세 특별출연",
        meta3Label="연출·극본", meta3Val="박신우 연출('미지의 서울') · 권종관 극본('자백의 대가')",
        meta4Label="제작·공개", meta4Val="스튜디오드래곤 기획 · 영화사집 · tvN·티빙",
        story="\"김윤석이랑 김선호가 한 드라마에?\" 그것도 20년 만에 TV로 돌아온 김윤석의 복귀작이에요. 2008년 특검 조사 중 세상을 떠난 6선 의원 구영진이 1998년 귀신으로 깨어나고, 그를 알아보고 목소리까지 듣는 사람은 25살 9급 공무원 차재림 하나뿐이죠. 두 사람이 티격태격하며 쌓아 가는 케미가 MBC '있을 때 잘해' 이후 오랜만에 안방으로 돌아온 김윤석의 새 얼굴이자 가장 큰 볼거리입니다. tvN '기프트' 후속으로 편성됐으니, 묵직한 배우 조합을 좋아하시면 1월 16일 토요일 밤부터 챙겨 보세요.",
        desc="편성은 2027년 1월 16일(토) 밤 9시 10분 tvN 첫 방송, 토일 저녁 9시 10분에 1회 90분씩 16부작이라 3월 초까지 달려갑니다. 원작은 김현빈 작가의 동명 웹소설이고, 연출은 '미지의 서울'·'사이코지만 괜찮아'의 박신우 감독, 극본은 '자백의 대가'의 권종관 작가가 맡았어요. 김윤석·김선호에 류경수(노호열)·장영남·최광일이 합류하고 안은진(구승희)·오정세가 특별출연하며, tvN 방송 후 티빙에서도 볼 수 있어요. 12월 14일 아바타 포스터, 12월 21일 티저 영상까지 공개됐고 메인 예고편과 전체 라인업은 아직 나오지 않았습니다.",
        keywords="의원님이보우하사 김윤석 김선호 tvN 토일드라마 귀신 구영진 차재림 박신우 권종관 김현빈 류경수 장영남 최광일 안은진 오정세 16부작 1월16일",
    ),
    item(
        id="gukjesijang2", cat="movie", catLabel="🍿 영화", era="new",
        tier="🔥 1/27 개봉 · 이성민×강하늘",
        badges=[{"text": "1/27(수) 개봉", "cls": "hot"}, {"text": "전편 1,426만 관객", "cls": "free"}],
        title="국제시장2 — 1월 27일 개봉, 이성민·강하늘 부자, 티저 포스터",
        hook="부산 국제시장 새마을상회 진만(이성민)과 다른 삶을 택한 막내아들 세주(강하늘) · 윤제균 감독 13년 만의 귀환 · 설 연휴 아닌 1월 말",
        place="전국 극장 (CGV·롯데시네마·메가박스)",
        scheduleTag="2027-01-27(수) 개봉 · 등급·러닝타임 미공개 · 예매 미오픈",
        platform=["theater"],
        meta1Label="개봉일", meta1Val="2027-01-27(수) 전국 극장 · 설 연휴(2/6~9)가 아니라 1월 말",
        meta2Label="출연", meta2Val="이성민(진만) · 강하늘(세주) · 문소리 · 오달수 · 김금순 · 정성일 · 박진주 · 우지현",
        meta3Label="감독", meta3Val="윤제균 (전편 연출)",
        meta4Label="제작·배급", meta4Val="CJ ENM STUDIOS·JK FILM 제작 · CJ ENM 배급",
        story="2014년 전편이 무려 1,426만 명을 울렸던 영화죠. 윤제균 감독이 13년 만에 다시 국제시장 이야기를 꺼냈는데, 이번엔 주인공이 바뀌었습니다. 황정민 대신 이성민이 아버지 진만, 강하늘이 막내아들 세주예요. \"어, 황정민 안 나오면 연결 안 되는 거 아냐?\" 싶으실 텐데, 전편을 안 봤거나 가물가물해도 따라가는 데는 전혀 무리 없습니다. 배경은 여전히 부산 국제시장 새마을상회. 평생을 가게와 가족에 바친 아버지랑, 그 길 말고 내 삶을 살고 싶은 막내아들이 사사건건 부딪히다가 서로를 이해해 가는 이야기예요. 문소리, 오달수, 김금순에 정성일, 박진주, 우지현까지 합류해 웃음과 눈물을 골고루 챙길 느낌. 부모님이랑 같이 보러 가실 분들은 팝콘보다 휴지부터 챙겨 두시는 게 안전합니다 ㅎㅎ",
        desc="2027년 1월 27일(수) 전국 극장에서 개봉해요. CJ ENM이 12월 22일 개봉일을 확정하고 이성민·강하늘이 나란히 선 티저 포스터를 공개했는데, 당초 설 연휴 개봉을 예고했다가 2027년 설 연휴(2월 6~9일)를 앞두고 1월 말로 일정을 앞당겼습니다. 함께 나오는 배우는 문소리·오달수·김금순·정성일·박진주·우지현이고, 전편 주인공 황정민은 이번 캐스팅 명단에 없어요. 포스터 카피는 \"가장 평범한 가족의 가장 위대한 이야기\", 12월 9일 공개된 티저 예고편에서는 \"아부지는 그래 살아야 하는 줄 알았다\"는 진만과 \"내 평생 하라는 대로 안 했습니까\"라는 세주의 대사가 대비를 이뤘습니다. 관람 등급·러닝타임·상영 포맷·예매 오픈일은 12월 29일 기준 아직 공개되지 않았어요.",
        keywords="국제시장2 국제시장2개봉일 국제시장2출연진 윤제균 이성민 강하늘 문소리 오달수 김금순 정성일 박진주 우지현 진만 세주 국제시장 2027년1월영화 CJ ENM 1월27일",
    ),
    item(
        id="music_iu_unknown_person", cat="music", catLabel="🎵 뮤직", era="new",
        tier="🔥 1/4 18:00 정규 6집 컴백",
        badges=[{"text": "2027-01-04 18:00 발매", "cls": "hot"}, {"text": "12곡 전곡 단독 작사·무피처링", "cls": "free"}],
        title="아이유 — 정규 6집 'Unknown Person', 1월 4일 오후 6시 발매",
        hook="타이틀곡 'Good girl recipe'(2번 트랙) · 12곡 전곡 단독 작사·무피처링 · MV 1/7 0시 White Blackberry · 월드투어 1/16~17 방콕 시작",
        place="주요 음원사이트 · 공식 유튜브(이지금)",
        scheduleTag="2027-01-04(월) 18:00 음원 · 01-05(화) 실물 음반 · 예약 12/21~1/4",
        chips=["latest"],
        meta1Label="아티스트", meta1Val="아이유(IU) · EDAM",
        meta2Label="앨범", meta2Val="정규 6집 Unknown Person · 12곡(CD 13곡) · 타이틀 'Good girl recipe'",
        meta3Label="발매", meta3Val="음원 2027-01-04 18:00 · 실물 2027-01-05 · Main·White·Black 3종",
        meta4Label="공식 채널", meta4Val="이지금 [IU Official] 유튜브",
        story="아이유가 6년 만에 정규앨범으로 돌아옵니다. 2021년 정규 5집 'LILAC' 이후 첫 정규작이라 팬들 사이에선 벌써부터 술렁이는데, 정규 6집 'Unknown Person'이 1월 4일 오후 6시에 나와요. 12곡 전부를 아이유가 혼자 작사했고 피처링은 단 한 곡도 없어요. 6년을 기다린 팬이라면 타이틀곡 'Good girl recipe'부터 예약이 걸려 있겠지만, 이름값만 보고 들어오는 입문자라면 12곡이 꽤 짙게 다가올 수 있으니 타이틀부터 몸풀기로 가시길 권합니다.",
        desc="발매일이 좀 헷갈리니 제가 순서대로 짚어 둘게요. 2027년 1월 4일(월) 오후 6시에 음원이 먼저 풀리고, 실물 음반은 다음 날인 1월 5일(화)에 나옵니다. 타이틀곡은 2번 트랙 'Good girl recipe'이고 CD에는 'stranger (Demo ver.)'가 보너스 트랙으로 실려요. 음반은 Main·White·Black 3종으로 나뉘고, 예약 판매는 12월 21일 낮 12시부터 1월 4일까지였어요. 뮤직비디오는 1월 7일 0시 'White Blackberry'를 시작으로 1월 13일 0시 'B-movie', 1월 18일 오후 6시 '릴스 테니스'가 차례로 공개됩니다. 발매 다음인 1월 16~17일에는 태국 방콕에서 두 번째 월드투어 'A Known Person'의 막이 오르고, 서울 공연 일정은 12월 29일 기준 아직 발표 전이에요.",
        keywords="아이유 IU 정규6집 UnknownPerson Goodgirlrecipe 컴백 1월4일 이별로부터 WhiteBlackberry A Known Person 월드투어 방콕 무피처링",
    ),
    item(
        id="music_yonezu_tour_seoul", cat="music", catLabel="🎵 뮤직", era="new",
        tier="🔥 1/14·16·17 인천 3회",
        badges=[{"text": "1/14·16·17 인스파이어", "cls": "hot"}, {"text": "전 회차 매진 · 취소표만", "cls": "free"}],
        title="요네즈 켄시 내한 — 1월 14·16·17일 인천 인스파이어 아레나",
        hook="WORLD TOUR / GHOST 서울 3회 · 전석 매진 · 플로어 172,000원~S석 143,000원 · NOL 예매 · 15일(금) 공연 없음",
        place="인천 인스파이어 아레나 (NAVER ARENA at INSPIRE · 인천 영종구 공항문화로 127)",
        scheduleTag="2027-01-14(목) 19:30 · 01-16(토) 19:00 · 01-17(일) 19:00 · 15일 공연 없음",
        chips=["latest"],
        meta1Label="공연", meta1Val="2027-01-14·16·17 · 인천 인스파이어 아레나 (14일 19:30, 16·17일 19:00)",
        meta2Label="가격", meta2Val="플로어 172,000원 · P 165,000원 · R 154,000원 · S 143,000원",
        meta3Label="예매·관람", meta3Val="NOL 단독 · 1인 2매 · 전체 관람가 · 10/22 오픈 당일 전석 매진",
        meta4Label="공식 채널", meta4Val="REISSUE RECORDS 공식 · Kenshi Yonezu 유튜브 · 주최 라이브네이션코리아",
        story="요네즈 켄시가 인천에서 3회 공연을 엽니다. 타이베이(12월 26~27일)에 이어 두 번째 도시로 인천을 찾는 '2026-2027 WORLD TOUR / GHOST' 서울 공연이에요. 'Lemon', 'KICK BACK'에 새 OST '春が灯り'까지 한자리에서 들을 수 있으니, 영상으로만 보던 팬이라면 직접 가고 싶어질 셋리스트죠. 아쉽게도 세 회차 전부 매진이라 지금은 취소표가 풀리는 타이밍을 노리는 수밖에 없습니다. 저라면 공연 전날 밤과 당일 아침에 예매 페이지를 몇 번씩 새로고침해 볼 것 같네요.",
        desc="장소는 인천 인스파이어 아레나, 2027년 1월 14일(목)은 오후 7시 30분, 16일(토)과 17일(일)은 오후 7시에 시작해요. 15일 금요일 공연은 없습니다. 2026년 10월 22일 정오에 예매가 열리자마자 세 회차가 모두 매진됐고, 지금은 NOL 공식 예매 페이지에서 취소표만 노릴 수 있어요. 좌석은 플로어 172,000원, 지정석 P 165,000원·R 154,000원·S 143,000원 4등급이고 예매는 NOL에서만 1인 2매까지 가능합니다. 아시아·북미·유럽 11개 도시 15회 일정 가운데 서울이 3회를 차지했고, 셋리스트는 공연 당일 공개돼요.",
        keywords="요네즈켄시 내한 인스파이어아레나 GHOST 월드투어 1월14일 1월16일 1월17일 NOL 레몬 KICKBACK 라이브네이션코리아 취소표",
    ),
    item(
        id="netflix_jan_2027", cat="anime", catLabel="🎬 애니", era="new",
        tier="🔥 1/5 흑백요리사3 · 1/14 삼체2 · 1/19 애니 2편",
        badges=[{"text": "1/5 흑백요리사 시즌3", "cls": "hot"}, {"text": "1/14 삼체2 · 1/19 애니", "cls": "free"}],
        title="넷플릭스 1월 신작 — 5일 흑백요리사3, 14일 삼체2·19일 애니",
        hook="1/5 흑백요리사 시즌3(식당 40곳·셰프 160명) · 1/14 삼체 시즌2 6화 · 1/19 푸른 눈의 사무라이2 6화·사카모토 데이즈2 · 1/27 오징어 게임: 더 VIP 챌린지 8화",
        place="넷플릭스",
        scheduleTag="1/5 흑백요리사3 · 1/14 삼체2 · 1/19 푸른 눈2·사카모토2 · 1/27 오징어 게임 VIP 챌린지",
        platform=["ott"],
        meta1Label="1월 5일(화)", meta1Val="흑백요리사 시즌3 — 식당 40곳·셰프 160명, 4인 1팀 식당 대 식당 대결(국내 보도 기준)",
        meta2Label="1월 14일(목)", meta2Val="삼체 시즌2 — 6화(각 1시간) · 시즌1보다 두 편 적은 구성",
        meta3Label="1월 19일(화)", meta3Val="푸른 눈의 사무라이 시즌2(6화) · 사카모토 데이즈 시즌2(한국 0시 공개)",
        story="2027년 1월 넷플릭스는 제가 제일 기다리는 달이에요. 1월 5일 흑백요리사 시즌3, 이번엔 셰프 개인전이 아니라 식당 40곳·셰프 160명이 4인 1팀으로 붙는 팀전이라 구도부터 달라졌어요. 1월 최대 기대작은 1월 14일 삼체 시즌2, 시즌1보다 두 편 적은 6화라 주말 한 번이면 후딱 정주행할 수 있습니다. 1월 19일에는 푸른 눈의 사무라이 시즌2와 사카모토 데이즈 시즌2가 함께 올라오고, 1월 27일에는 오징어 게임: 더 VIP 챌린지가 기다려요. 2026년 12월 28일 기준 일정이라 날짜가 더해지면 이후 공지를 확인해 주세요.",
        desc="달력에 동그라미 쳐 둔 날부터 말씀드립니다. 1월 5일(화) 흑백요리사 시즌3, 같은 식당 셰프 4명이 한 팀이 돼 식당 대 식당으로 맞붙고 국내 보도 기준 식당 40곳·셰프 160명이 나옵니다. 1월 14일(목) 삼체 시즌2, 시즌1보다 두 편 적은 6화(각 1시간)이고 1월 19일(화)에는 에미상을 받은 푸른 눈의 사무라이 시즌2(1657년 런던, 미즈의 복수)와 사카모토 데이즈 시즌2(JCC 잠입 편)가 함께 올라와요. 사카모토는 일본 TV도쿄 방송과 같은 시각인 한국 시간 0시 공개입니다. 1월 9일(토)에는 원펀맨 시즌3 마지막 화가 있고, 1월 27일에는 유명인 8명이 VIP로 합류하는 오징어 게임: 더 VIP 챌린지 8화가 한꺼번에 공개돼요. 넷플릭스 오리지널은 보통 태평양 시간 자정(한국 오후 5시)에 열리고, 흑백요리사 시즌3의 회차별 공개 방식은 아직 공식 발표 전입니다.",
        keywords="넷플릭스 1월 신작 넷플릭스 신작 2027년 1월 넷플릭스 공개작 1월 공개 예정작 흑백요리사 시즌3 흑백요리사3 흑백요리사3 공개일 1월5일 삼체 시즌2 삼체2 삼체2 6화 1월14일 푸른 눈의 사무라이 시즌2 푸른 눈2 푸른눈2 1월19일 사카모토 데이즈 시즌2 사카모토2 사카모토 데이즈2 오징어 게임 더 VIP 챌린지 오징어게임 VIP 챌린지 8화 1월27일 원펀맨 시즌3 지니 앤 조지아 시즌4",
        blogUrl=BLOG + "67",
    ),
    item(
        id="lol_season3_end", cat="game", catLabel="🎮 게임", era="new",
        tier="⏳ 1월 6일 23:59 마감 · 승리의 리븐 15승",
        badges=[{"text": "1월 6일 마감", "cls": "hot"}, {"text": "승리의 리븐 15승", "cls": "free"}],
        title="롤 시즌 종료일 2027년 1월 6일 — 승리의 리븐 15승·명예 3레벨",
        hook="1월 6일 밤 11시 59분 마감 · 승리의 리븐 랭크 15승 + 명예 3레벨 필수 · 티어 제한 없음",
        place="PC (리그 오브 레전드 · 한국 서버)",
        scheduleTag="~ 2027.01.06 23:59 (KST)",
        platform=["pc"],
        meta1Label="시즌 3 종료", meta1Val="2027-01-06(수) 23:59 (한국 서버)",
        meta2Label="보상 조건", meta2Val="랭크 15승(솔로·2인 + 자유 랭크 합산, 티어 무관) + 시즌 종료 시점 명예 레벨 3 이상",
        meta3Label="지급 보상", meta3Val="승리의 리븐 + 최종 티어 크로마(브론즈~챌린저 9종) + 영원석 2 캡슐 · 27.1 패치 이후 순차 지급(1월 초 예정)",
        meta4Label="2027 시즌 1", meta4Val="27.1 패치와 함께 랭크 질주(Ranked Rush) 시작 · 표시 랭크 아이언 IV 초기화 · 숨은 MMR 유지",
        story="\"승리의 리븐 아직 안 받으셨다면?\" 리그 오브 레전드 2026 시즌 3이 2027년 1월 6일 밤 11시 59분(한국 서버)에 닫힙니다. 랭크 15승과 명예 3레벨만 채우면 티어와 상관없이 '승리의 리븐'을 받을 수 있어요. 승수는 솔로·2인 랭크와 자유 랭크를 합쳐 세고 일반·칼바람으로는 안 쌓이니, 클라이언트 랭크 화면에서 진행도부터 확인해 보세요. 아직 모자라다면 남은 며칠이 사실상 마감입니다.",
        desc="2027 시즌 1은 27.1 패치와 함께 랭크 질주(Ranked Rush)로 막을 열고, 표시 랭크는 아이언 IV로 초기화되지만 숨은 MMR은 그대로 유지됩니다. 시즌 3 승수는 시작일인 2026년 7월 29일부터 집계됐고, 마지막 패치는 26.24 패치였어요. 보상은 승리의 리븐, 최종 티어 크로마(브론즈~챌린저 9종), 영원석 2 캡슐이고 27.1 패치 이후 순차 지급(1월 초 예정)됩니다. 27.1 패치는 미국 태평양 시간 기준 1월 6일 예정이고, 한국 서버 점검 시각과 랭크 큐가 다시 열리는 시각은 12월 28일 기준 아직 공개되지 않았습니다.",
        keywords="롤 시즌 종료일 롤 시즌3 종료 2026 롤 시즌3 승리의 리븐 랭크 보상 15승 명예 3레벨 롤 랭크 초기화 2027 롤 시즌1 랭크 질주 리그오브레전드 26.24 패치 27.1 패치 승리 크로마 영원석",
        blogUrl=BLOG + "66",
    ),
    item(
        id="gwangju_pokemon_fossil", cat="anime", catLabel="🎬 애니", era="new",
        tier="🔥 8/31까지 · 매일 10시 3주 뒤 오픈", popup=True,
        badges=[{"text": "매일 10시 · 3주 뒤 오픈", "cls": "hot"}, {"text": "성인 15,000원 · 90분 회차", "cls": "free"}],
        title="광주 포켓몬 화석 박물관 — 매일 10시 3주 뒤 오픈, 8월 31일까지",
        hook="국립광주과학관 기획전시실 · 성인 15,000원·청소년·어린이 10,000원 · 12/19~2027-08-31 · 매주 월요일 휴관 · 1/1 휴관",
        place="국립광주과학관 기획전시실(1층) · 전남광주통합특별시 북구 첨단과기로 235",
        scheduleTag="2026-12-19 ~ 2027-08-31 · 09:30~18:00 · 하루 5회차(회차당 90분) · 월요일 휴관",
        platform=["theater"],
        meta1Label="기간", meta1Val="2026-12-19 ~ 2027-08-31 · 기획전시실(1층) · 매주 월요일 휴관 · 1/1 휴관",
        meta2Label="관람료", meta2Val="성인 15,000원 · 청소년·어린이 10,000원 · 유아 5,000원 (본관 자연사관 포함)",
        meta3Label="예매", meta3Val="매일 10:00 3주 뒤 관람분 오픈 · 1회 5매 · 휴대폰 인증 사전예약",
        story="\"포켓몬이 화석에서 깨어난다!\" 실제 고생물 화석 옆에 포켓몬이 나란히 서는 특별전이에요. 견고라스는 타르보사우루스, 암나이트는 암모나이트와 맞대어 보며 해양·육상·하늘 세 구역을 차례로 둘러보는 구성이고, 특별전 표 한 장으로 새 단장한 본관 자연사관까지 관람할 수 있습니다. 아이든 어른이든 시간 가는 줄 모르겠지만, 8월 31일까지 여유가 있어도 회차가 90분 단위로 끊겨 있으니 예약은 미리 잡아 두세요.",
        desc="관람료는 성인 15,000원·청소년·어린이 10,000원·유아 5,000원이고 본관 자연사관 관람이 포함됩니다. 전원 사전예약제로, 매일 오전 10시에 3주 뒤 관람분이 열리고 1회 5매까지 만 14세 이상만 예매할 수 있어요. 회원가입 없이 휴대폰 인증만 하면 되고, 매주 월요일과 1월 1일은 휴관입니다. 운영 시간은 09:30~18:00, 하루 5회차(09:30·11:00·13:30·15:00·16:30)에 회차당 90분씩 돌아갑니다. 장소는 국립광주과학관 기획전시실(1층)으로, 2026년 12월 19일부터 2027년 8월 31일까지 열리고 일본 국립과학박물관과 포켓몬컴퍼니가 함께 기획했어요. 체크인은 회차 시작 120분 전부터 되고, 온라인은 정가만 팔며 할인은 정문 유인 매표소 현장 발권에만 적용됩니다.",
        keywords="광주 포켓몬 화석 박물관 광주 포켓몬 국립광주과학관 포켓몬화석박물관 화석 박물관 특별전 광주 가볼만한곳 견고라스 타르보사우루스 암나이트 암모나이트 2027년 8월31일 사전예약 매일 10시",
        blogUrl=BLOG + "65",
    ),
    item(
        id="harry_potter_drama", cat="drama", catLabel="📺 드라마", era="new",
        svg="harrypotter", tier="📅 매주 월 10시 공개 · 한국어 더빙",
        badges=[{"text": "1·2화 공개 중", "cls": "hot"}, {"text": "매주 월 10시 · 더빙", "cls": "free"}],
        title="해리 포터 드라마 — 쿠팡플레이 1·2화 공개, 3화부터 매주 월 10시 (한국어 더빙)",
        hook="HBO 오리지널 8부작 · 1·2화 공개 중 · 3화 2027-01-04(월) 오전 10시부터 매주 월요일 10시 · 한국어 더빙 · 12세 이상",
        place="쿠팡플레이 (국내 독점 · HBO Max 한국 미서비스)",
        scheduleTag="1·2화 12/25(금) 17:00 공개 · 3화 2027-01-04(월) 오전 10:00부터 매주 월요일 오전 10시 · 8화(최종) 2/8 · 12/27(일) 새 회차 없음",
        platform=["ott"],
        meta1Label="공개", meta1Val="1·2화 12/25 17:00 공개 · 3화 2027-01-04(월) 오전 10:00부터 매주 월요일 오전 10시 · 8화(최종) 2/8",
        meta2Label="출연", meta2Val="도미닉 맥러플린 · 아라벨라 스탠턴 · 알래스테어 스타우트 · 존 리스고",
        meta3Label="제작", meta3Val="프란체스카 가디너 각본 · 마크 밀로드 연출 · 한스 짐머 음악",
        story="2001년 영화 개봉 25주년에 맞춰, 원작 1권 '해리 포터와 마법사의 돌'을 8부작으로 다시 옮겼습니다. HBO 오리지널이자 쿠팡플레이에서 보는 해리 포터 드라마예요. 12월 25일 오후 5시 1·2화가 먼저 풀렸고 3화부터 매주 월요일 오전 10시에 올라오는데, 영화와 비교하며 보는 재미가 쏠쏠하니 원작 팬이라면 1·2화부터 가볍게 시작해 보세요. 다만 극장판 배우에 익숙한 눈엔 새 얼굴이 조금 낯설 수 있습니다.",
        desc="시즌 1은 원작 1권을 다루고, 1화 'The Boy Who Lived'는 62분, 2화 'The Sorting Hat'은 66분짜리예요. 해리는 도미닉 맥러플린, 헤르미온느는 아라벨라 스탠턴, 론은 알래스테어 스타우트가 맡았고, 덤블도어 존 리스고·스네이프 파파 에시에두·해그리드 닉 프로스트가 합류했습니다. 국내에서는 쿠팡플레이 독점이고 HBO 오리지널은 와우 회원 전용으로 안내돼요. 3화는 2027년 1월 4일(월)부터 매주 월요일 같은 시각, 8화(최종화)는 2월 8일(월)에 올라오며, 국내 등급은 12세 이상 관람가에 한국어 더빙으로도 볼 수 있습니다. 12월 27일(일)은 새 회차가 없었어요.",
        keywords="해리포터 해리포터드라마 해리포터와마법사의돌 해리포터쿠팡플레이 쿠팡플레이 HBO해리포터 해리포터출연진 해리포터드라마공개일 도미닉맥러플린 해리포터자막 해리포터더빙 해리포터드라마일정 해리포터3화",
        blogUrl=BLOG + "61",
    ),
    item(
        id="mh_outlanders_s1", cat="game", catLabel="🎮 게임", era="new",
        svg="outlanders", tier="🌋 시즌 1 개막 · 12/25 05:00",
        badges=[{"text": "12/25 05:00 개막", "cls": "hot"}, {"text": "유미아 1/22까지", "cls": "free"}],
        title="몬스터헌터 아웃랜더스 시즌 1 — 12/25 오전 5시 개막, 유미아·용암 호수",
        hook="다섯 번째 지역 용암 호수 · 메인 스토리 7·8장 · 유미아(차지액스·용)·비트라나(랜스·얼음) · 진오우거 특별 사냥 12/25 12시~1/7",
        place="iOS · Android (몬스터헌터 아웃랜더스)",
        scheduleTag="12/25 05:00 개막 ~ 2027-02-18 · 진오우거 12/25 12:00 ~ 1/7",
        platform=["mobile"],
        meta1Label="시즌 1 기간", meta1Val="2026-12-25 05:00 ~ 2027-02-18 (전반 ~1/22 · 후반 ~2/18)",
        meta2Label="신규 지역", meta2Val="용암 호수 (다섯 번째 지역) · 메인 스토리 7·8장 · 융정화",
        meta3Label="신규 모험가", meta3Val="유미아 12/25~1/22 (차지액스·용) · 비트라나 1/22~2/18 (랜스·얼음)",
        story="복귀 생각이 슬슬 드는 분들이 몰릴 만한 업데이트예요. 아이솔레시아 섬의 다섯 번째 지역 '용암 호수'가 열렸고, 메인 스토리 7·8장에 융정화 기믹까지 붙었습니다. 신규 모험가 유미아(차지액스·용)·비트라나(랜스·얼음), 진오우거·루가 에알다·테오 테스카토르가 한꺼번에 들어온 시즌 1 '작일의 하늘, 창광의 밤'이에요. 다만 모르고 들어갔다가는 딜이 안 박혀서 허탈해지니, 기믹 설명 한 줄은 꼭 보고 시작하세요.",
        desc="2026년 12월 25일 오전 5시에 개막했고, 융광종을 포함해 몬스터 10종 이상이 새로 들어왔습니다. 시즌 한정 기믹 '융정화'는 부위를 파괴하면 그 부위가 결정으로 덮여 들어가는 피해가 줄어드는 현상이고, 유효한 공격을 맞히면 잠시 육질이 연해지는 '융정 억제'가 걸려요. 유미아는 용속성 돌격형 차지액스(네르기간테 모티브)로 12월 25일 오전 5시부터 2027년 1월 22일 오전 11시 59분까지 특별 모집 '무언의 문'에 나오고, 비트라나는 설산 출신 얼음속성 돌격형 랜스(크샬다오라 모티브)로 1월 22일부터 2월 18일까지 모집합니다. 연말연시 특별 사냥 '뇌광이 솟구치는 순간'(진오우거)은 12월 25일 낮 12시부터 2027년 1월 7일 23시 59분까지, '빛을 굴복시킨 루가 에알다' 토벌은 1월 1일부터 2월 18일까지, 테오 테스카토르 사냥은 1월 29일부터 2월 14일까지 열립니다. 12월 25일부터 1월 22일까지는 활활 화로 레벨업으로 신규 동반자 베로다를 무료로 영입할 수 있어요.",
        keywords="몬스터헌터 아웃랜더스 몬헌 아웃랜더스 시즌1 작일의 하늘 창광의 밤 용암 호수 유미아 비트라나 진오우거 루가 에알다 테오 테스카토르 베로다 융정화 융광종",
        blogUrl=BLOG + "60",
    ),
    item(
        id="angry_birds_3", cat="anime", catLabel="🎬 애니", era="new",
        svg="angrybirds", tier="🎟️ 키캡 상영회 12/26~27 · 무대인사 1/3까지",
        badges=[{"text": "12/26~27 키캡 상영회", "cls": "hot"}, {"text": "무대인사 12/26~1/3", "cls": "free"}],
        title="앵그리버드 3 — 12월 24일 개봉, 키캡 상영회 12/26~27·무대인사 1/3까지",
        hook="12/26~27 롯데시네마 4구 키캡 상영회(10개 지점 1회차) · 코스튬 무대인사 12/26 동탄·수지 → 1/3까지 · 12/24 개봉 · 97분 전체관람가",
        place="전국 극장 (롯데시네마·CGV·메가박스)",
        scheduleTag="12/24(목) 개봉 · 키캡 상영회 12/26~27 · 무대인사 12/26~1/3",
        platform=["theater"],
        meta1Label="국내 개봉", meta1Val="2026-12-24(목) · 97분 · 전체관람가 (CGV는 1시간 38분 표기)",
        meta2Label="4구 키캡 상영회", meta2Val="12/26~27 롯데시네마 10개 지점 1회차 · 성인 15,000원·청소년 12,000원(할인 불가)",
        meta3Label="코스튬 무대인사", meta3Val="12/26~1/3 레드·실버 · 수도권 15개 지점 (동탄·수지·인천·소풍·부천 등)",
        meta4Label="제작·배급", meta4Val="수입·배급 롯데엔터테인먼트 · 감독 존 라이스",
        story="버드 아일랜드를 구한 영웅 레드, 이번엔 삼남매 아빠입니다. 실버가 취직하면서 육아는 레드 몫이 됐고, 그 와중에 정체불명의 지진까지 몰아치죠. 소닉 까메오가 깜짝 등장하는 97분 전체관람가 애니라 연말에 아이 손잡고 가기 딱 좋아요. 다만 4구 키캡을 주던 스페셜 상영회는 26~27일 이틀로 끝났고, 캐릭터 무대인사는 1월 3일까지 이어지니 그 전에 가면 직접 볼 수 있습니다.",
        desc="12월 24일 국내 개봉했고, 연출은 1·2편을 맡았던 존 라이스입니다. 레드·실버 코스튬 무대인사는 12월 26일 CGV 동탄호수공원·CGV 동탄·롯데시네마 수지에서 출발해 1월 3일까지 수도권 15개 지점을 돕니다. '앵그리버드 4구 키캡' 스페셜 상영회는 12월 26~27일 롯데시네마 10개 지점(월드타워·김포공항·건대입구·노원·평촌·청량리·동래·수완·대전·대구광장)에서 지점별 1회차만 열렸어요. 관람료는 성인 15,000원·청소년 12,000원에 할인은 안 됐습니다.",
        keywords="앵그리버드3 앵그리버드더무비3 버드아일랜드를지켜라 애니메이션 크리스마스영화 롯데시네마특전 4구키캡 소닉까메오 무대인사",
        blogUrl=BLOG + "59",
    ),
    item(
        id="pubg_christmas_dinner", cat="game", catLabel="🎮 게임", era="new",
        svg="pubgxmas", tier="12/31 11시 마감 · 룰렛 최대 5,000 G코인",
        badges=[{"text": "~12/31 11:00 마감", "cls": "hot"}, {"text": "룰렛 최대 5,000 G코인", "cls": "free"}],
        title="배그 크리스마스 디너 — 12/31 11시까지, 룰렛 최대 5,000 G코인",
        hook="12/31 11시까지 · 일일 미션 5개 → 룰렛 최대 5,000 G-Coin · 누적 30회 가을 카모 코트 · 핫타임 보상(300 G-Coin·밀수품 쿠폰 100장)은 12/26 종료",
        place="PC · 콘솔 (배틀그라운드)",
        scheduleTag="12/24 11:00 ~ 12/31 11:00 · 일일 미션 매일 11:00 초기화 · 핫타임 12/26 종료",
        platform=["pc", "mobile"],
        meta1Label="이벤트 기간", meta1Val="2026-12-24 11:00 ~ 12-31 11:00 (PC·콘솔 동일 · 일일 미션 매일 11:00 초기화)",
        meta2Label="룰렛 보상", meta2Val="최대 5,000 G-Coin(7일) · 누적 10회 200 · 20회 300 G-Coin · 30회 가을 카모 코트",
        meta3Label="핫타임 보상 (종료)", meta3Val="콘솔 12/26 08:00~14:00 · PC 12/25 20:00~12/26 02:00 (종료) · 로비 입장 + 누적 60분 생존(동료 관전 포함) → 300 G-Coin(7일) + 밀수품 쿠폰 100장",
        meta4Label="개발·배급", meta4Val="크래프톤(KRAFTON) · PUBG: 배틀그라운드",
        story="에란겔에서 일일 미션 5개를 깨고 룰렛을 돌리는 연말 이벤트로, 최대 5천 G코인과 누적 30회 카모 코트를 노릴 수 있었습니다. 12월 31일 오전 11시에 닫혔고 핫타임 보상도 12월 26일에 이미 끝난 시점이라, 아쉽지만 다음 이벤트를 기다려야겠네요.",
        desc="이벤트 기간은 12월 24일 오전 11시부터 12월 31일 11시까지. 일일 미션은 에란겔 일반·경쟁전 1회 플레이(3분 이상 생존), 체력 100 회복, 킬·어시스트 2회, 칭찬 4회, 2명 이상 팀 매치 등이고 매일 11시에 초기화됐어요. 룰렛에서는 최대 5,000 G-Coin(7일)과 폴리머 10개가 나오며, 누적 10회 200·20회 300 G-Coin, 30회에는 가을 카모 코트를 확정으로 줬습니다. 핫타임은 PC 12월 25일 저녁 8시~26일 새벽 2시, 콘솔 12월 26일 오전 8시~오후 2시였고, 로비에 입장해 누적 60분 생존하면(듀오·스쿼드는 동료 관전 시간 포함) 300 G-Coin(7일)과 밀수품 쿠폰 100장을 받았어요. 다만 G-Coin 보상은 받은 뒤 7일 동안만 쓸 수 있었습니다.",
        keywords="배틀그라운드 배그 크리스마스 디너 크리스마스디너 배그이벤트 배그핫타임 G코인 밀수품쿠폰 가을카모코트 PUBG 룰렛",
        blogUrl=BLOG + "58",
    ),
    item(
        id="sll_winter", cat="game", catLabel="🎮 게임", era="new",
        svg="sllwinter", tier="🏆 결승 완료 · 낙구리방범대 3:1 우승",
        badges=[{"text": "낙구리방범대 3:1 우승", "cls": "hot"}, {"text": "우승 상금 2,000만 원", "cls": "free"}],
        title="SOOP SLL WINTER 결승 결과 — 낙구리방범대 3:1 역전 우승, 2,000만 원",
        hook="12/27 결승 낙구리방범대 3:1 교톰사고 (역전 우승) · 1세트 교톰사고 → 2·3·4세트 낙구리방범대 · 우승 상금 2,000만 원",
        place="SOOP SLL 공식 방송국",
        scheduleTag="결승 12/27(일) 잠실 DN 콜로세움 · 낙구리방범대 3:1 우승 · 우승 2,000만 원 · 준우승 1,000만 원",
        meta1Label="결승 결과", meta1Val="낙구리방범대 3 : 1 교톰사고 · 역전 우승 (12/27 잠실 DN 콜로세움)",
        meta2Label="우승·준우승 상금", meta2Val="우승 2,000만 원 · 준우승 1,000만 원",
        meta3Label="세트 결과", meta3Val="1세트 교톰사고(클리드 리 신·지우 칼리스타) · 2세트 낙구리(스맵 나피리 드래곤 스틸) · 3세트 낙구리(24분 59초·킬 16-8) · 4세트 낙구리(너구리 탑 베인·미르 갈리오 3인 도발)",
        story="1세트를 내주고 시작해서 솔직히 끝난 줄 알았어요. 그런데 12월 27일 잠실 DN 콜로세움에서 열린 SOOP SLL WINTER 결승에서 낙구리방범대가 2·3·4세트를 내리 쓸어 담으며 교톰사고를 3대1로 뒤집었습니다. 현장 300석이 1분 만에 매진되고 동시접속자 25만 명을 넘긴 판이라, 다시보기로 여운을 달래는 분도 많겠네요. 우승 상금 2,000만 원은 팀에 얼마나 고맙게 들어갔을지 모르겠습니다.",
        desc="세트별로는 이렇게 흘러갔어요. 2세트는 스맵의 나피리 드래곤 스틸이 터지며 1만 골드 이상 앞서 나갔고, 3세트는 너구리 케넨·스맵 신 짜오가 드래곤을 4개 독식하면서 24분 59초 만에 킬 16대8로 끝났습니다. 4세트는 너구리 탑 베인과 미르의 갈리오 3인 도발이 마무리였고, 준우승한 교톰사고는 1,000만 원을 챙겼어요.",
        keywords="롤 리그오브레전드 이스포츠 e스포츠 SOOP SLL 윈터 결승 결과 낙구리방범대 교톰사고 우승 스맵 너구리 미르 리퍼 엑스큐트 우승상금",
        blogUrl=BLOG + "23",
    ),
    item(
        id="twisted_wonderland_anime", cat="anime", catLabel="🎬 애니", era="new",
        tier="디즈니+ 2화 공개 · 매주 수요일 17:00",
        badges=[{"text": "2화 공개 · 매주 수요일 17:00", "cls": "hot"}, {"text": "3화 1/6(수) 17:00 · 전 8화", "cls": "free"}],
        title="트위스티드 원더랜드 애니 — 디즈니+ 2화 공개, 매주 수요일 17시",
        hook="디즈니+ 독점 · 12/30 2화 공개 · 매주 수요일 17:00 전 8화(최종 2/10) · 12세 이상",
        place="디즈니+ (독점)",
        scheduleTag="12/23(수) 1화 · 12/30(수) 2화 공개 · 매주 수요일 17:00 · 전 8화(최종 2/10)",
        platform=["ott"],
        meta1Label="공개", meta1Val="2026-12-23 17:00 1화 공개 · 매주 수요일 17:00 · 전 8화 (2화 12/30 17:00)",
        meta2Label="등급·최종화", meta2Val="12세 이상 · 최종화 2027-02-10 예정",
        meta3Label="원작·제작", meta3Val="토보소 야나 원안 · 코믹스 '디즈니 트위스티드 원더랜드' 기반",
        meta4Label="플랫폼", meta4Val="디즈니+ 독점",
        story="\"사바나클로 기숙사장 레오나, 속이 뭔데?\" 나이트 레이븐 칼리지에서 기숙사 대항 매지컬 시프트 대회를 앞두고 학생들이 잇따라 다치기 시작합니다. 유우와 그림, 에이스·듀스가 학원장의 의뢰로 사건을 쫓는 디즈니+ 독점 애니예요. 2화는 12월 30일 오후 5시에 이미 풀렸고, 전 8화라 2월 10일 최종화까지 매주 수요일 한 편씩 달려갑니다. 1화를 봤다면 바로 이어 보기 좋은 흐름이에요.",
        desc="1화 '추격 서스펜스'는 12월 23일(수) 오후 5시에 먼저 올라왔고, 이후 매주 수요일 오후 5시마다 전 8화를 한 편씩 독점 공개합니다. 최종화는 2027년 2월 10일 예정. 12세 이상 관람가이고 일부 섬광 장면 안내가 붙어요.",
        keywords="트위스티드원더랜드 트위스테 에피소드오브사바나클로 디즈니플러스 레오나킹스칼라 유우 그림 사바나클로",
    ),
    item(
        id="neverness_1_6", cat="game", catLabel="🎮 게임", era="new",
        tier="1.6 업데이트 적용 중 · 니샤·일로이 ~1/13 06:59",
        badges=[{"text": "1.6 업데이트 적용 중", "cls": "hot"}, {"text": "한정 보드 ~1/13 06:59", "cls": "free"}],
        title="이환 1.6 '인형의 아름다운 소원' — 12/23 업데이트, 신규 니샤·일로이 복각",
        hook="12/23 1.6 업데이트 적용 · 신규 한정 S급 니샤·일로이 복각 ~1/13 06:59 · 한정 보드 '다양체 이론'",
        place="PC · 모바일 (이환 NTE)",
        scheduleTag="1.6 업데이트 12/23(수) 적용 · 니샤·일로이 ~2027-01-13 06:59",
        platform=["pc", "mobile"],
        meta1Label="업데이트", meta1Val="2026-12-23 1.6 버전 오픈 (07:00~12:00 점검 완료)",
        meta2Label="신규 캐릭터", meta2Val="한정 S급 '니샤' · 한정 보드 '다양체 이론'(~2027-01-13 06:59) · '일로이' 복각",
        meta3Label="점검 보상", meta3Val="환석 300개 + 오류 복구 보상 300개 = 총 600개 (우편 지급)",
        meta4Label="개발·배급", meta4Val="호타 스튜디오(Hotta Studio)",
        story="\"1월 13일 6시 59분 전에 니샤 꼭 데려가세요!\" 축제 뒤에 숨은 이상 사건을 새 대원 니샤와 함께 파헤치는 1.6 버전 '인형의 아름다운 소원'이에요. 푸카 파라다이스의 카니발이 무대이고, 신규 한정 S급 니샤와 아크 'e8=Q#', 일로이 복각이 모두 1월 13일 6시 59분까지 문을 엽니다. 새 메인 스토리와 이상 순례도 같이 풀렸으니 주말에 몰아서 달려도 됩니다.",
        desc="1.6 업데이트는 12월 23일 오전 7시~낮 12시 점검을 거쳐 열렸어요. 점검 전에 캐릭터를 만들어 둔 감정사에게는 환석 300개에 오류 복구 보상 300개, 합쳐 600개를 우편으로 넣어 줬습니다. 새 메인 스토리 '뒤틀린 카니발의 밤'과 이상 순례 '이단심문관'도 같은 날 문을 열었습니다.",
        keywords="이환 NTE NevernessToEverness 니샤 일로이 인형의아름다운소원 다양체이론 푸카파라다이스 1.6",
    ),
    item(
        id="lotteria_pokemon_train", cat="anime", catLabel="🎬 애니", era="new",
        tier="🔥 12/23 판매 시작", popup=True,
        badges=[{"text": "12/23 판매 시작", "cls": "hot"}, {"text": "세트 9,900원", "cls": "free"}],
        title="[전국] 롯데리아 포켓몬 열차 키링 — 12/23 판매 시작, 세트 9,900원",
        hook="피카츄·두리쥐·얼루기·이브이 4종 랜덤 · 참여 매장 1,159곳 방문 구매만, 배달·픽업 불가",
        place="전국 롯데리아 참여 매장 1,159곳",
        scheduleTag="12/23(수) 판매 시작 · 재고 소진 시 종료 · 참여 매장 확인 필수",
        meta1Label="판매 기간", meta1Val="2026-12-23(수)부터 재고 소진 시까지",
        meta2Label="가격", meta2Val="버거 세트와 함께 9,900원 · 단품 15,000원 (세트 1개당 키링 1개)",
        meta3Label="구매 방법", meta3Val="매장 방문만 · 배달·픽업 불가 · 랜덤 4종 교환 불가",
        story="\"버거 세트에 얹으면 9,900원, 포켓몬 열차 키링!\" 피카츄·두리쥐·얼루기·이브이가 미니 열차를 타고 롯데리아에 등장했어요. 열차 안에 불이 들어오고, 여러 개를 이어 붙이면 나만의 포켓몬 열차가 완성되는 구조라 굿즈 수집가라면 눈이 번쩍 뜨입니다. 다만 4종 랜덤에 매장 방문 구매만 되니, 원하는 캐릭터를 골라 담는 재미는 없는 셈이죠.",
        desc="판매는 12월 23일(수)에 시작했고, 4종 가운데 하나가 랜덤으로 들어갑니다. 햄버거 세트와 함께 사면 9,900원, 키링만 사면 15,000원이고 할인은 세트 1개에 키링 1개까지. 참여 매장은 전국 1,159곳(경기 307·서울 167·인천 68·부산 63)이니, 롯데잇츠 공지 「롯데리아 포켓몬 열차 키링 운영점」이나 앱에서 우리 동네 매장부터 확인하고 가시길 권합니다. 배달·픽업·앱 선결제는 안 되고 재고가 떨어지면 끝이라, 랜덤 포장인 점까지 감안하면 원하는 캐릭터를 못 받을 수도 있어요.",
    ),
    item(
        id="shinchan_bakery_jamsil", cat="anime", catLabel="🎬 애니", era="new",
        tier="🔥 12/23 오픈", popup=True,
        badges=[{"text": "12/23~2/21", "cls": "hot"}, {"text": "겨울 한정 메뉴", "cls": "free"}],
        title="[잠실] 짱구 베이커리 카페 겨울 이벤트 — 12/23 오픈, 2/21까지",
        hook="겨울 한정 메뉴 주문 시 14일 챌린지 엽서 · 4만 원 이상 구매 시 멀티클리너",
        place="롯데백화점 잠실점 2층 키네틱그라운드 (팝퍼블 잠실점)",
        scheduleTag="12/23~2027-02-21 · 월~목 10:30~20:00 / 주말·공휴일 10:30~20:30",
        meta1Label="기간", meta1Val="2026-12-23 ~ 2027-02-21",
        meta2Label="운영 시간", meta2Val="월~목 10:30~20:00 · 주말·공휴일 10:30~20:30 · 라스트오더 19:30",
        meta3Label="특전", meta3Val="시즌 메뉴 주문 시 14일 챌린지 엽서 · 4만 원 이상 구매 시 멀티클리너",
        story="\"잠실 짱구 베이커리 카페, 겨울 신메뉴 나왔어요!\" 포모도로 파스타, 양송이 리조또, 감자 스프, 딸기 파르페까지 차려진 잠실 팝퍼블의 겨울 이벤트예요. 겨울 한정 메뉴를 주문하면 14일 챌린지 엽서를 주고, 4만 원 이상 사면 멀티클리너까지 따라옵니다. 2월 21일까지 여유가 있어도 특전은 소진되면 조기 종료될 수 있으니, 마음 정했으면 주말에 몰리기 전에 다녀오세요.",
        desc="기간은 12월 23일(수)부터 2027년 2월 21일까지, 장소는 롯데백화점 잠실점 2층 키네틱그라운드에 문을 연 팝퍼블 잠실점이에요. 겨울 시즌 메뉴를 주문하면 14일 챌린지 엽서, 4만 원 이상 사면 짱구와 친구들이 담긴 멀티클리너를 따라옵니다. 릴스 캡처 이벤트 참여 고객 가운데 매달 3명에게는 고양이 롤케이크를 주고, 딸기 파르페를 뺀 신메뉴는 캐릭터 픽이 랜덤이에요.",
    ),
    item(
        id="pokemon_metamong_myeongdong", cat="anime", catLabel="🎬 애니", era="new",
        tier="🔥 1/3까지 · 명동 본점", popup=True,
        badges=[{"text": "12/11~2027-01-03", "cls": "hot"}, {"text": "피카츄 포토존", "cls": "free"}],
        title="[명동] 퍼니즘 포켓몬: 해피 메타몽 — 1/3까지, 롯데백화점 본점 B1",
        hook="백화점 지하 1층 팝업 · 입장 무료, 예약 없이 · 피규어·굿즈와 피카츄 포토존",
        place="롯데백화점 본점 지하 1층 팝업스토어 (서울 중구 남대문로 81)",
        scheduleTag="12/11~2027-01-03 · 월~목 10:30~20:00 / 금~일 10:30~20:30",
        meta1Label="기간", meta1Val="2026-12-11 ~ 2027-01-03",
        meta2Label="운영 시간", meta2Val="월~목 10:30~20:00 · 금~일 10:30~20:30 (백화점 영업시간)",
        meta3Label="입장·가격", meta3Val="무료 입장 · 예약 없이 현장 구매 · 포토카드 이벤트",
        story="\"메타몽이 피규어로 변신했다!\" 명동 롯데백화점 본점 지하 1층에 메타몽 테마 팝업이 차려졌어요. 메타몽이 다른 포켓몬으로 변신한 피규어와 굿즈, 피카츄 포토존까지 한 번에 만날 수 있고, 잠실 서울스카이점과는 매장 구성이 달라 둘 다 가면 재미가 두 배입니다. 1월 3일까지라 시간은 남았지만 1월 초 주말은 붐빌 수 있으니, 예약 없이 바로 들어가는 만큼 평일 오전을 노려 보세요.",
        desc="명동 롯데백화점 본점 지하 1층 팝업스토어에서 2027년 1월 3일까지 열려요. 지하철 2호선 을지로입구역 7번 출구에서 걸어서 1분이고 입장료는 무료입니다. 예약 없이 백화점 영업시간(월~목 10:30~20:00, 금~일 10:30~20:30) 안에 들어가면 되고, 포토카드 이벤트도 준비돼 있어요. 잠실 서울스카이 매장은 2월 28일까지라 두 매장의 끝나는 날이 서로 다르죠.",
    ),
    item(
        id="pokemon_tree_village", cat="anime", catLabel="🎬 애니", era="new",
        tier="🎄 1/31까지 · 야간 점등", popup=True,
        badges=[{"text": "매일 18~23시 점등", "cls": "hot"}, {"text": "무료 야외 전시", "cls": "free"}],
        title="[청계천] 포켓몬 트리 빌리지 — 1/31까지, 매일 18~23시 점등",
        hook="15m 대형 트리와 300여 마리 포켓몬 · 무료 야외 전시, 저녁에만 불이 켜져요",
        place="서울 청계천 장통교 일대 (을지로입구역 3번·종각역 4번 출구 도보 5분)",
        scheduleTag="12/11~2027-01-31 · 매일 18:00~23:00 점등 · 무료",
        meta1Label="기간", meta1Val="2026-12-11 ~ 2027-01-31",
        meta2Label="점등 시간", meta2Val="매일 18:00~23:00",
        meta3Label="입장", meta3Val="무료 · 자유 관람 (전용 주차장 없음)",
        story="\"청계천에 15m 포켓몬 트리가 떴어요!\" 300여 마리 포켓몬이 속성별 미니 트리 4개와 함께 겨울 밤을 밝히는 '포켓몬 트리 빌리지'예요. 입장료 없는 야외 전시라 저녁 산책 삼아 들르기 딱 좋지만, 낮에는 불이 꺼져 있으니 점등 시간을 맞춰 가셔야 합니다. 매일 18시~23시, 이 시간만 기억해 두세요.",
        desc="청계천 장통교 일대에서 2027년 1월 31일까지 열리는 포켓몬코리아의 '포켓몬 트리 빌리지'는 2026 서울빛초롱축제의 일부입니다. 점등은 매일 오후 6시~11시, 입장료는 무료. 을지로입구역 3번 출구나 종각역 4번 출구에서 걸어서 5분이면 닿고, 전용 주차장은 없어 대중교통으로 움직이는 게 편해요.",
    ),
    item(
        id="pokemon_metamong_jamsil", cat="anime", catLabel="🎬 애니", era="new",
        tier="🔥 2/28까지 · 입장 무료", popup=True,
        badges=[{"text": "12/1~2027-02-28", "cls": "hot"}, {"text": "예약 없이 입장", "cls": "free"}],
        title="[잠실] 퍼니즘 포켓몬: 해피 메타몽 — 2/28까지, 서울스카이 B1",
        hook="포켓몬 30주년 메타몽 피규어·굿즈 · 입장 무료, 예약 없이 바로 · 한정 검은 레쿠쟈는 오전에 나가요",
        place="잠실 롯데월드타워 서울스카이 지하 1층 정문 옆",
        scheduleTag="12/1~2027-02-28 · 일~목 10:30~22:00 / 금·토 10:30~23:00",
        meta1Label="기간", meta1Val="2026-12-01 ~ 2027-02-28",
        meta2Label="운영 시간", meta2Val="일~목 10:30~22:00 · 금·토 10:30~23:00 (서울스카이 운영 시간)",
        meta3Label="입장·가격", meta3Val="무료 입장 · 예약 없이 현장 구매 · 피규어 5,800원부터",
        story="포켓몬 30주년을 메타몽의 변신으로 풀어낸 콘셉트 스토어입니다. 메타몽이 다른 포켓몬으로 변신한 피규어가 한가득이라, \"저걸 다 모으면 얼마지?\" 하고 지갑을 쥐게 되죠. 잠실 롯데월드타워 서울스카이 지하 1층에서 예약 없이 무료로 들어갈 수 있으니 잠실 갈 일이 있으면 코스에 넣어 두시길 권해요. 인기 품목은 오전에 나가는 편이라 이른 시간이 유리합니다.",
        desc="관람권 없이 지하 1층 매장으로 바로 들어가면 되고, 2027년 2월 28일까지 열립니다. 손바닥만 한 '해피 메타몽' 피규어(랜덤 18,000원), 4탄 피규어(6종 5,800원), 프리미엄 얼티밋 피규어(170,000원)에 한정 수량 검은 레쿠쟈(270,000원)까지 있어요. 매장 재고는 온라인몰과 따로 움직이고, 명동 롯데백화점 본점 지하 1층에서는 1월 3일까지 두 번째 매장이 열려 있습니다.",
    ),
    item(
        id="playinthebox_pokemon", cat="anime", catLabel="🎬 애니", era="new",
        tier="🔥 12/31까지 · 자유 입장", popup=True,
        badges=[{"text": "9/11~12/31", "cls": "hot"}, {"text": "예약 없이 입장", "cls": "free"}],
        title="[성수] 플레이인더박스 포켓몬·가챠 팝업 — 12/31까지, 연무장길 27",
        hook="포켓몬 30주년 굿즈·랜덤박스·가챠 · 예약 없이 바로, 매일 10:30~20:30",
        place="서울 성동구 연무장길 27 플레이인더박스 성수 (핑크색 건물)",
        scheduleTag="9/11~12/31 · 매일 10:30~20:30 · 자유 입장",
        meta1Label="기간", meta1Val="2026-09-11 ~ 2026-12-31",
        meta2Label="운영 시간", meta2Val="매일 10:30~20:30",
        meta3Label="입장", meta3Val="무료 · 예약 없이 자유 입장",
        story="\"성수 포켓몬 팝업, 12월 31일로 문 닫았어요.\" 서울 성수 연무장길 27, 핑크색 건물 2층이 본 매장이던 플레이인더박스 팝업은 포켓몬 30주년 굿즈에 랜덤박스, 가챠, 피규어가 한가득이었습니다. 예약 없이 매일 10:30~20:30 자유 입장이었고, 카드 자판기는 오후에 품절이 많아 오전에 가는 편이 유리했다고 해요. 지금은 닫힌 매장이라 다음 팝업 소식을 기다리는 수밖에 없네요.",
        desc="성수역 4번 출구에서 도보로 6분, 1층은 작고 포켓몬·산리오·가챠가 모인 2층이 본 매장이라 계단이나 엘리베이터로 올라가면 됐어요. 매장에는 포켓몬 카드 자판기 10대가 들어와 있었고, 입장료 없이 9월 11일 문을 열어 12월 31일까지 운영했습니다.",
    ),
    item(
        id="neverness_fair_jamsil", cat="game", catLabel="🎮 게임", era="new",
        tier="🔥 12/24 오픈 · 특전 카드", popup=True,
        badges=[{"text": "12/24~2027-01-17", "cls": "hot"}, {"text": "15,000원마다 카드 1장", "cls": "free"}],
        title="[홍대·잠실·수원·부산] 이환 2026 페어 in animate — 12/24~1/17",
        hook="애니메이트 4개 매장+온라인샵 · 굿즈 15,000원마다 특전 카드 8종 중 1장",
        place="애니메이트 홍대·잠실롯데·수원·부산점 + 온라인샵",
        scheduleTag="12/24~2027-01-17 · 잠실 월~목 10:00~21:00 / 금~일 10:00~21:30",
        meta1Label="기간", meta1Val="2026-12-24 ~ 2027-01-17",
        meta2Label="참여 매장", meta2Val="애니메이트 홍대·잠실롯데·수원·부산점 · 온라인샵",
        meta3Label="특전", meta3Val="이환 굿즈 15,000원마다 또는 그라떼 구매마다 특전 카드(8종) 1장 랜덤",
        story="\"이환 캐릭터들이 애니메이트에 모였어요!\" 오픈월드 액션 RPG '이환'의 2026 페어가 홍대·잠실롯데·수원·부산점과 온라인샵에서 1월 17일까지 열립니다. MOVIC 굿즈와 특전 카드가 첫날부터 쏟아지니, 이환을 즐기는 분이라면 뭘 살지 목록부터 적어 두고 가시길 권해요. 지출 계획은 미리 세워 두셔야 지갑이 무사합니다.",
        desc="기간은 12월 24일~2027년 1월 17일이에요. MOVIC 아크릴 스탠드 8종, 시민 ID 카드 컬렉션 9종, 메모리얼 클리어카드 16종 같은 새 굿즈가 12월 24일 발매됐고, 관련 굿즈를 15,000원마다 사거나 그라떼 식음료·유상 특전 1점을 사면 특전 카드 8종 가운데 1장을 랜덤으로 줍니다. 티켓·쿠지·캡슐토이·일부 TCG는 특전에서 빠지고, 특전은 소진되면 조기 종료돼요. 매장별 영업시간이 다르니 가기 전에 한 번 확인하고 출발하세요.",
    ),
    item(
        id="wuwa_ajit_gangnam", cat="game", catLabel="🎮 게임", era="new",
        tier="🔥 12/24 오픈 · 티켓링크", popup=True,
        badges=[{"text": "12/24~2027-01-10", "cls": "hot"}, {"text": "80분 연극 '다녀올게'", "cls": "free"}],
        title="[강남] 명조: 띵조 아지트 in 강남 — 12/24 오픈, 1/10까지",
        hook="90분 연극 '다녀올게' + 카페 · 안나(12/24~31) → 루시엘(1/1~10) 테마",
        place="레드버튼 컬처스테이지 2층 (서울 강남구 강남대로 422)",
        scheduleTag="12/24~2027-01-10 · 카페 10:00·12:30 / 연극 15:30·19:00 · 티켓링크 예매",
        meta1Label="기간", meta1Val="2026-12-24 ~ 2027-01-10 (18일)",
        meta2Label="테마", meta2Val="12/24~31 안나 → 2027-01-01~10 루시엘",
        meta3Label="회차·예매", meta3Val="카페 2회(10:00·12:30) · 연극 2회(15:30·19:00) · 티켓링크 단독",
        story="\"명조 첫 오프라인 행사, 1월 10일까지 갑니다!\" 강남에서 열리는 '띵조 아지트 in 강남: 끝과 시작이 만나는 곳'이에요. 90분 연극 '다녀올게'와 캐릭터 테마 카페를 한 공간에서 만날 수 있고, 12월 31일까지는 안나 테마, 1월 1일부터는 루시엘 테마로 분위기가 바뀝니다. 예매는 티켓링크 단독이라 회차부터 잡아 두고 일정을 비워 두시길 권해요.",
        desc="장소는 강남 레드버튼 컬처스테이지 2층, 강남역에서 걸어서 5분 거리고 12월 24일~2027년 1월 10일 열립니다. 회차는 카페 1·2회(10:00~12:00, 12:30~14:30)와 연극 3·4회(15:30~18:00, 19:00~21:30)로 나뉘어요. 1월 1일에는 '띵조 어워즈 2026' 시상식이 3회차에 열려 3회차가 15:30~19:30, 4회차가 20:30~23:00으로 밀렸습니다. 관람 가능 나이는 8세 이상입니다.",
    ),
    item(
        id="haikyuu_fair_animate", cat="anime", catLabel="🎬 애니", era="new",
        tier="🔥 12/24 오픈 · 특전 카드", popup=True,
        badges=[{"text": "12/24~2027-01-17", "cls": "hot"}, {"text": "15,000원마다 카드 1장", "cls": "free"}],
        title="[홍대·잠실·수원·부산] 하이큐!! 비 갠 뒤의 하굣길 페어 — 12/24~1/17",
        hook="애니메이트 4개 매장+온라인샵 · 관련 상품 15,000원마다 비주얼 카드 8종 중 1장",
        place="애니메이트 홍대·잠실롯데·수원·부산점 + 온라인샵",
        scheduleTag="12/24~2027-01-17 · 매장 영업시간 · 특전 소진 시 조기 종료",
        meta1Label="기간", meta1Val="2026-12-24 ~ 2027-01-17",
        meta2Label="참여 매장", meta2Val="애니메이트 홍대·잠실롯데·수원·부산점 · 온라인샵",
        meta3Label="특전", meta3Val="하이큐!! 관련 상품 15,000원마다 비주얼 카드(8종) 1장 랜덤",
        story="\"하이큐!! 애니메이트 페어, 비 갠 뒤의 하굣길!\" 비 오는 날 교복 차림의 하이큐!! 친구들을 새 비주얼로 만나는 페어가 12월 24일~1월 17일 홍대·잠실롯데·수원·부산점과 온라인샵에서 열립니다. 관련 상품 15,000원마다 비주얼 카드 8종 가운데 1장을 랜덤으로 주니, 팬이라면 굿즈와 특전 카드부터 챙길 만하죠. 다만 특전은 고를 수 없고 소진되면 끝이라, 원하는 캐릭터가 있다면 일찍 움직이세요.",
        desc="특전은 기간 중 하이큐!! 관련 상품을 15,000원마다 살 때 비주얼 카드 8종 가운데 1장을 랜덤으로 주는 방식이고, 티켓·쿠지 품목·캡슐토이·쿠마메이트 상품·일부 TCG는 제외됩니다. 제3자 양도와 되팔기는 금지이고, 매장마다 영업시간이 다르니 출발 전에 확인하세요.",
    ),
    item(
        id="mygo_cafe_hapjeong_busan", cat="anime", catLabel="🎬 애니", era="new",
        tier="🔥 12/24 오픈 · 2/7까지", popup=True,
        badges=[{"text": "12/24~2027-02-07", "cls": "hot"}, {"text": "음료 7,000원", "cls": "free"}],
        title="[합정·부산] 뱅드림 It's MyGO!!!!! 콜라보 카페 — 12/24 오픈, 2/7까지",
        hook="카페 점원으로 변신한 MyGO!!!!! 5인 · 음료 7,000원·디저트 11,000원, 1~2주차는 블루 오므라이스",
        place="애니플러스샵 서울 합정점 · 부산 서면점",
        scheduleTag="12/24~2027-02-07 · 매일 10:00~22:00 · 첫날부터 사전예약제",
        meta1Label="기간", meta1Val="2026-12-24 ~ 2027-02-07 (46일)",
        meta2Label="운영 시간", meta2Val="매일 10:00~22:00 (카페 마감 20:30) · 합정·부산 서면 동시",
        meta3Label="메뉴·특전", meta3Val="음료 7,000원 · 디저트 11,000원 · 1~2주차 메뉴 주문 시 엽서 10종 중 1장",
        story="\"뱅드림 MyGO!!!!!, 카페 점원으로 변신!\" 카페 점원 옷을 입은 아논·소요·토모리·타키·라나가 합정과 부산에서 손님을 맞는 'BanG Dream! It's MyGO!!!!! × 애니플러스 콜라보 카페'예요. 12월 24일~2월 7일 애니플러스 서울 합정점과 부산 서면점에서 열리고, 음료 7,000원·디저트 11,000원에 1~2주차 한정 블루 오므라이스까지 차려집니다. 뱅드림 팬이라면 주차별로 바뀌는 특전을 챙기러 가 볼 만하죠.",
        desc="콜라보 음료 5종은 7,000원, 디저트 5종은 11,000원이고, 1~2주차에는 '함께 나아가는 MyGO!!!!! 블루 오므라이스'(26,000원, 아크릴 플레이트 포함)가 하루 한정으로 나와요. 카페 메뉴를 주문하면 1~2주차에는 엽서 10종 가운데 1장을 랜덤으로 주고, 이후 주차 메뉴와 특전은 바뀝니다. 첫 며칠은 다른 애니플러스 카페처럼 네이버 사전예약제(보증금 1인 10,000원, QR 인증 시 환불)로 돌 수 있으니 애니플러스샵 공지를 확인하세요. 영업시간은 합정점이 매일 10:00~22:00(카페 마감 20:30), 부산 서면점이 11:00~22:00이고, 굿즈 구매 특전은 단일 영수증 기준이에요.",
    ),
    item(
        id="disney_dinto_yeouido", cat="anime", catLabel="🎬 애니", era="new",
        tier="🔥 12/24~12/30 · 현장 입장", popup=True,
        badges=[{"text": "12/24~12/30", "cls": "hot"}, {"text": "최대 55% 할인", "cls": "free"}],
        title="[여의도] 디즈니 × 딘토 팝업 — 12/24~12/30, 현장 입장",
        hook="올라프·위니 더 푸 두 구역 포토존·테스터존 · 팝업 한정 최대 55% 할인",
        place="더현대 서울 지하 2층 아이코닉존 (지하철 연결 방향, 영등포구 여의대로 108)",
        scheduleTag="12/24~12/30 · 월~목 10:30~20:00 / 금~일 10:30~20:30 · 무료 입장",
        meta1Label="기간", meta1Val="2026-12-24 ~ 2026-12-30",
        meta2Label="운영 시간", meta2Val="월~목 10:30~20:00 · 금~일 10:30~20:30",
        meta3Label="입장·혜택", meta3Val="무료 · 현장 워크인(예약 없음) · 팝업 한정 최대 55% 할인",
        story="\"겨울왕국 올라프와 곰돌이 푸가 딘토 화장품과 손잡았다!\" 12월 24일~30일 더현대 서울 지하 2층 아이코닉존에서 열렸다가 30일 막을 내린 콜라보 팝업이에요. 포토존·이벤트존·테스터존을 갖춘 두 개의 방에서 최대 55% 할인과 한정 선물이 기다렸으니, 기간 안에 다녀오셨다면 꽤 알찬 구경이었을 거예요. 아쉽게 놓쳤다면 다음 콜라보 소식을 기다려야 합니다.",
        desc="여의도역 3번 출구에서 지하로 7분 거리, 올라프 존과 위니 더 푸 존이 따로 마련돼 있었고 예약 없이 현장 워크인으로 입장하는 무료 팝업이었어요. 올라프 웜·쿨·뉴트럴 세트는 51% 할인, 위니 더 푸 친구들 세트는 46% 할인에 한정 선물이 붙었습니다. 5만 원 이상 사면 올라프 키캡이나 스퀴시를, 7만 원 이상이면 둘 다에 파우치까지 챙겨 줬고 증정품은 소진되면 끝이었어요.",
    ),
    item(
        id="spy_family_popup", cat="anime", catLabel="🎬 애니", era="new",
        svg="spyfamily", tier="🔥 진행 중 · 1/6까지",
        badges=[{"text": "12/16~2027-01-06", "cls": "hot"}, {"text": "3만 원마다 카드", "cls": "free"}],
        title="[합정·부산] 스파이패밀리 팝업 — 12월 16일 오픈", popup=True,
        hook="가면무도회 콘셉트 WIT STUDIO 팝업, 3만 원 단일 영수증마다 일러스트 카드",
        place="애니플러스샵 서울 합정점 · 부산 서면점",
        scheduleTag="12/16~2027-01-06 · 합정 10:00~22:00",
        meta1Label="국내 기간", meta1Val="2026-12-16 ~ 2027-01-06",
        meta2Label="장소", meta2Val="애니플러스샵 합정점 · 부산 서면점",
        meta3Label="특전", meta3Val="3만 원 단일 영수증마다 일러스트 카드 1장",
        story="\"아냐·로이드·요르·본드가 가면무도회 복장으로 나왔다!\" 애니플러스샵 서울 합정점과 부산 서면점에서 12월 16일 문을 연 WIT STUDIO 팝업 「SPY×FAMILY POP UP SHOP -MASQUERADE-」예요. 무도회용 가면과 드레스 차림의 네 사람을 새 일러스트 굿즈로 만날 수 있고, 기간은 1월 6일까지. 스파이패밀리 굿즈는 직접 눈으로 보고 고르는 맛이 있으니 시간을 넉넉히 잡고 가세요. 2027년 2월 6~21일에는 애니메이트 홍대·부산·잠실·수원점으로 옮겨 2차 행사가 이어질 예정입니다.",
        desc="영수증 하나로 일러스트 카드가 따라옵니다. MASQUERADE 대상 상품을 3만 원 단일 영수증으로 결제하면 일러스트 카드 4종 가운데 1장을 랜덤으로 주고, 6만 원을 채우면 2장이에요. 이번 팝업에서 국내에 공개된 라인업은 체키풍 스티커, 아크릴 스탠드, 랜덤 캔뱃지, 아냐 스마트폰 그립까지입니다.",
        blogUrl=BLOG + "34",
    ),
    item(
        id="chiikawa_popup", cat="anime", catLabel="🎬 애니", era="new",
        svg="chiikawa", tier="🔥 우사기·모몽가 품절",
        badges=[{"text": "우사기 07:55 품절", "cls": "hot"}, {"text": "매장 재고 확인", "cls": "free"}],
        title="치이카와 해피밀 2차 — 우사기·모몽가 품절, 카니·시사는 매장마다",
        hook="시작 2시간 만에 2종 소진 · 카운터에서만, 1인 4세트 · 매장별 재고 차이 커요",
        place="전국 맥도날드 · 더현대 서울",
        scheduleTag="12/17 07:00 시작 · 매장 재고 소진 시 종료",
        meta1Label="2차 4종", meta1Val="우사기 · 모몽가 · 카니 · 시사",
        meta2Label="품절 현황", meta2Val="우사기 07:55 · 모몽가 08:50 (강남역점 기준)",
        meta3Label="구매 조건", meta3Val="카운터만 · 1인 4세트 · 세트 4,800원",
        story="12월 17일 오전 7시, 맥도날드 치이카와 해피밀 2차가 문을 열자마자 난리가 났습니다. 첫날 시작 55분 만에 우사기(토끼)가, 1시간 50분 만에 모몽가(하늘다람쥐)가 동이 났죠(강남역점 기준). 카니(헌책방)·시사는 매장마다 남은 물량이 달라 가기 전에 가까운 지점에 전화해 재고를 묻는 게 확실하고, 4,800원짜리 세트에 피규어 1개가 들어가요. 아이보다 어른이 더 진심인 굿즈라, 마음먹었으면 발부터 빨리 움직이시길 권합니다.",
        desc="1인 4세트까지 살 수 있고, 키오스크·M오더·맥드라이브·배달은 막혀 매장 카운터에서만 팝니다(서울역점·양주휴게소점 제외). 추가 판매 일정은 아직 공지되지 않았고, 치이카와 클리닉 팝업은 더현대 서울에서 1월 10일까지 예약제로 열려요.",
        blogUrl=BLOG + "17",
    ),
    item(
        id="jujutsu_exhibition", cat="anime", catLabel="🎬 애니", era="new",
        svg="jujutsu", tier="🔥 연말 전시",
        badges=[{"text": "~2027-02-28", "cls": "hot"}, {"text": "팝업 ~12/27", "cls": "free"}],
        title="[홍대] 주술회전 전시·사멸회유 팝업 — 성인 26,000원, 팝업은 27일까지", popup=True,
        hook="덕스 홍대 '회옥·옥절 / 시부야 사변' 해외 첫 전시, 옆 AK플라자 팝업은 12/27 마감",
        place="덕스(DUEX) 홍대 · AK플라자 홍대 4F",
        scheduleTag="전시 ~2027-02-28 · 팝업 ~12/27",
        meta1Label="전시 기간", meta1Val="2026-12-04 ~ 2027-02-28 (휴관 없음)",
        meta2Label="관람 시간", meta2Val="11:00~19:00 · 입장 마감 18:20",
        meta3Label="관람권", meta3Val="성인 26,000 · 청소년 22,000 · 장애인·유공자 15,000",
        story="\"주술회전 전시, 해외 첫 개최가 서울이다!\" 회옥과 옥절, 그리고 시부야 사변까지 원작 장면과 실물 크기 피규어, 제작 자료로 다시 마주하는 애니메이션 주술회전展 '회옥·옥절 / 시부야 사변'이 서울 덕스(DUEX) 홍대에서 2027년 2월 28일까지 열립니다. 주술회전을 정주행한 분이라면 일정 잡아 두기 좋은 전시죠. 바로 옆 AK플라자 홍대의 사멸회유 팝업은 12월 27일에 막을 내렸으니 그쪽은 아쉽게 놓쳤어요.",
        desc="상시 관람 시간은 12월 7일부터 11:00~19:00, 입장 마감은 18:20이고, 관람권은 성인 26,000원·청소년/어린이 22,000원·장애인/국가유공자 15,000원이며 예매는 YES24·NOL에서 할 수 있어요. 상시 관람 표 1장당 장면 엽서 1장을 랜덤으로 주는데, 12월 21일부터 회옥·옥절 5종이 차례로 바뀌었습니다. 옆 AK플라자 홍대 4층 사멸회유 팝업스토어는 12월 27일(일)까지 굿즈 3만 원마다 증명사진 세트를 랜덤으로 줬어요.",
    ),
    item(
        id="alien_stage_hongdae_busan", cat="anime", catLabel="🎬 애니", era="new",
        tier="🔥 전시 2/15 · 카페 1/19", popup=True,
        badges=[{"text": "전시 12/18~2/15", "cls": "hot"}, {"text": "성인 20,000원", "cls": "free"}],
        title="[홍대·부산] 에일리언 스테이지 전시·콜라보 카페 — 전시 2/15·카페 1/19까지",
        hook="AK플라자 3층 전시는 성인 20,000원 · 5층 애니메이트 카페는 메뉴마다 코스터",
        place="Space Galleria 서울 홍대 (AK플라자 3F) · 애니메이트 카페 홍대·부산점 (5F)",
        scheduleTag="전시 12/18~2027-02-15 · 카페 12/18~2027-01-19 · 입장 마감 21:00",
        meta1Label="전시 기간", meta1Val="2026-12-18 ~ 2027-02-15 · AK플라자 홍대 3층",
        meta2Label="카페 기간", meta2Val="2026-12-18 ~ 2027-01-19 · 애니메이트 카페 홍대 AK·부산점",
        meta3Label="가격·특전", meta3Val="성인 20,000원·청소년/어린이 18,000원 · 티켓당 CD-ROM 스타일 카드 1장",
        story="\"무대 위 표면과 그 뒤의 상처, 전시로 만난다!\" 'ALIEN STAGE EXHIBITION -表裏- 표면과 이면'이 AK플라자 홍대 3층 스페이스 갤러리아에서 2027년 2월 15일까지 열립니다. 같은 건물 5층 애니메이트 카페 홍대점과 부산점에서는 1월 19일까지 콜라보 카페가 함께 열려 팬이라면 둘 다 챙길 만하죠. 다만 한정 상품은 콜라보 메뉴와 같이 주문해야 살 수 있으니 예산 계산은 미리 해 두세요.",
        desc="관람권은 성인 20,000원·청소년/어린이 18,000원으로 멜론티켓에서 날짜별 수량 한정 판매하고, 유료 입장권을 사면 CD-ROM 스타일 카드 6종 가운데 1장을 랜덤으로 줍니다. 콜라보 카페는 메뉴 1개마다 종이 코스터 1장(전반 12/18~1/3·후반 1/4~1/19)이 따라오고, 콜라보 상품·메뉴 30,000원마다 포토카드 1장을 더 줘요. 운영 시간은 평일 11:00~22:00, 주말·공휴일 10:30~22:00이고 입장 마감은 21:00입니다.",
    ),
    item(
        id="rilakkuma_haikyuu_hongdae", cat="anime", catLabel="🎬 애니", era="new",
        tier="🔥 1/13까지 · 3층 두 행사", popup=True,
        badges=[{"text": "12/3~2027-01-13", "cls": "hot"}, {"text": "3만 원마다 특전 2종", "cls": "free"}],
        title="[홍대] 리락쿠마 × 하이큐!! 팝업 & 간식시간 카페 — 12/3~1/13",
        hook="AK플라자 홍대 3층 SMG CAFE MD ZONE · 3만 원 이상 구매 시 두 행사 특전 동시에",
        place="AK플라자 홍대 3층 SMG CAFE MD ZONE (서울 마포구 양화로 188)",
        scheduleTag="12/3~2027-01-13 · 카페 회차 11:00~21:20 (80분제) · 후기 12/24부터",
        meta1Label="기간", meta1Val="2026-12-03 ~ 2027-01-13",
        meta2Label="운영 시간", meta2Val="카페 7회차 11:00~21:20 (회차당 80분) · MD존은 영업시간 내",
        meta3Label="특전", meta3Val="하이큐 MD 3만 원 이상마다 랜덤 포토카드(12종)+리락쿠마 포스트카드(13종) 1장",
        story="\"리락쿠마가 하이큐!! 소년들과 만났어요!\" '리락쿠마 × 하이큐!!' 콜라보 굿즈 9종이 AK플라자 홍대 3층 SMG CAFE MD ZONE에 2027년 1월 13일까지 들어옵니다. MD는 예약 없이 바로 살 수 있고, '하이큐!! 간식시간' 콜라보 카페도 같이 열려요. 다만 이번 홍대 팝업에는 리락쿠마 봉제 인형이 빠져 있으니, 인형을 기대하고 갔다면 살짝 아쉬울 수 있습니다.",
        desc="하이큐 MD를 3만 원 이상 사면 간식시간 랜덤 포토카드 12종과 리락쿠마 포스트카드 13종 가운데 1장씩을 같이 주는데, 카페 음료·디저트와 럭키드로우 금액은 합산되지 않고 영수증도 합칠 수 없어요. 카페는 11:00~21:20을 80분씩 7회차로 운영하고, 12월 24일부터 시작한 후기 카페는 첫 4일(12/24~27)만 네이버 사전 예약제였다가 그 뒤로는 자율 입장이었습니다.",
    ),
    item(
        id="gbc_cafe_hapjeong", cat="anime", catLabel="🎬 애니", era="new",
        tier="🔥 1/10까지 · 예약제", popup=True,
        badges=[{"text": "11/26~2027-01-10", "cls": "hot"}, {"text": "보증금 1만 원 환불", "cls": "free"}],
        title="[합정·부산] 걸즈 밴드 크라이 콜라보 카페 — 1/10까지, 예약 보증금 1만 원",
        hook="합정·부산 서면 동시 운영 · 음료 7,000원·디저트 10,000원, 주문하면 사복 포토카드",
        place="애니플러스샵 서울 합정점 · 부산 서면점",
        scheduleTag="11/26~2027-01-10 · 합정 10:00~21:30 · 예약제(1인 보증금 10,000원)",
        meta1Label="기간", meta1Val="2026-11-26 ~ 2027-01-10",
        meta2Label="운영 시간", meta2Val="합정 10:00~21:30 · 부산 서면 10:00~21:30",
        meta3Label="이용·특전", meta3Val="예약제(1인 보증금 10,000원, QR 인증 시 환불) · 메뉴 주문 시 사복 포토카드(5종) 랜덤",
        story="\"걸즈 밴드 크라이, 카페로 나왔어요!\" 도쿄 토게나시의 다섯 밴드 소녀가 '걸즈 밴드 크라이 × 애니플러스 콜라보 카페'로 2027년 1월 10일까지 애니플러스 서울 합정점과 부산 서면점에서 손님을 맞습니다. 캐릭터별 색을 살린 음료와 디저트, 한정 굿즈가 기다리니 애니를 본 분이라면 예약 잡아 두고 가 볼 만하죠. 다만 예약에는 1인 보증금 10,000원이 붙고, 현장 QR 인증을 해야 전액 환불된다는 점은 기억해 두세요.",
        desc="예약은 애니플러스 오프라인샵 예약 페이지에서 미리 잡아야 하고, 회차 시작 후 30분이 지나면 노쇼로 보증금을 못 돌려받습니다. 취소는 이용일 2일 전 23:59까지 해야 환불돼요. 가격은 음료 7,000원·디저트 1만 원이고, 메뉴를 주문하면 사복 버전 포토카드 5종 가운데 1장을 랜덤으로 줍니다. 12월 24일부터 5~6주차로 넘어가면서 주문 특전은 투명 포토카드 5종, 한정 메뉴는 뮤직 플레이어 아크릴 키링으로 바뀌었고, 굿즈 3만 원 이상 구매 시마다 엽서 5종 가운데 1장도 챙길 수 있어요.",
    ),
    item(
        id="chiikawa_clinic_yeouido", cat="anime", catLabel="🎬 애니", era="new",
        tier="🔥 1/10까지 · 100% 사전예약", popup=True,
        badges=[{"text": "11/27~2027-01-10", "cls": "hot"}, {"text": "팝콘D플레이 예약만", "cls": "free"}],
        title="[여의도] 치이카와 클리닉 팝업 — 1/10까지, 100% 사전예약",
        hook="더현대 서울 5층 웨이브 서울 · 팝콘D플레이 예약만 · 구매 시 클립 메모패드",
        place="더현대 서울 5층 웨이브 서울 (서울 영등포구 여의대로 108)",
        scheduleTag="11/27~2027-01-10 · 월~목 10:30~20:00 / 금~일 10:30~20:30 · 1/1 휴점",
        meta1Label="기간", meta1Val="2026-11-27 ~ 2027-01-10 (1/1 휴점)",
        meta2Label="운영 시간", meta2Val="월~목 10:30~20:00 · 금~일 10:30~20:30 · 30분 단위 입장",
        meta3Label="예약·특전", meta3Val="100% 사전예약(팝콘D플레이) · 구매 시 클립 메모패드 · 15만 원 이상 구급 상자",
        story="\"치이카와가 간호사로 변신!\" 치이카와 친구들이 간호사·의사 복장을 하고 나온 클리닉 팝업이 더현대 서울 5층 웨이브 서울에서 2027년 1월 10일까지 열립니다. 전 기간 100% 사전예약제라 팝콘D플레이 회원만 1인 1매 예약할 수 있고, 본인만 입장하는 방식이에요. 2027년 1월 1일은 더현대 서울 휴점일이라 팝업도 쉬었으니, 가려면 예약 상황부터 확인하고 움직이세요.",
        desc="운영 시간은 월~목 10:30~20:00, 금~일 10:30~20:30이고 입장은 30분 단위예요. 현장 대기는 원칙적으로 받지 않으며, 예약도 30분 단위로 열리는데 취소표가 다시 풀리니 수시로 확인해 보시길 권합니다. 구매하면 클립 메모패드가 따라오고, 15만 원 이상 구매하면 플라스틱 구급 상자를 1인 1개씩 줍니다(소진 시 종료). 동일 품목은 1인 1개, 캡슐토이는 1인 2회까지 살 수 있으니 신분증을 챙겨 가세요.",
    ),
    item(
        id="lovelive_15th_seongsu", cat="anime", catLabel="🎬 애니", era="new",
        tier="🔥 12/31까지 · 30,000원", popup=True,
        badges=[{"text": "11/14~12/31", "cls": "hot"}, {"text": "학생증 73종 랜덤", "cls": "free"}],
        title="[성수] 러브라이브! 15주년 기념 서울 전시회 — 12/31까지, 30,000원",
        hook="어브 스튜디오에서 7개 시리즈 15년을 한눈에 · 입장 시 캐릭터 학생증 73종 중 1장",
        place="어브 스튜디오 (Aube Studio) 성수 · 서울 성동구 아차산로11가길 6",
        scheduleTag="11/14~12/31 · 평일 10:00~19:00 / 주말·공휴일 10:00~20:00 · 1시간 회차제",
        meta1Label="기간", meta1Val="2026-11-14 ~ 2026-12-31",
        meta2Label="운영 시간", meta2Val="평일 10:00~19:00 · 주말·공휴일 10:00~20:00 (1시간 회차·재입장 불가)",
        meta3Label="관람권·특전", meta3Val="30,000원 · 티켓링크 예매 · 캐릭터 학생증 73종 중 1종 랜덤",
        story="\"러브라이브! 15년을 한자리에서!\" 시리즈 일곱 작품의 발자취를 모은 'Love Live! Series 15th Anniversary 서울 전시회'가 12월 31일까지 성수 어브 스튜디오에서 열렸습니다. 노래와 무대, 캐릭터들이 함께 쌓아온 15년을 비주얼과 콘텐츠로 풀어낸 전시였고, 모든 관람객에게 캐릭터 학생증 73종 가운데 1종을 랜덤으로 줬어요. 마지막 날까지 러브라이브! 팬들이 많이 다녀간 전시였습니다.",
        desc="관람료는 온라인과 현장 모두 30,000원이고, 티켓링크에서 날짜와 1시간 단위 회차를 골라 예매하는 방식이었어요. 평일 10:00~19:00, 주말·공휴일 10:00~20:00 운영에 관람 시간은 60분이며 재입장은 되지 않았습니다. 성수역 2번 출구에서 도보 7분 거리이고, 2010년에 출발한 일곱 작품의 15년을 비주얼과 콘텐츠로 담아낸 전시였어요.",
    ),
    item(
        id="disney_starlight_seongsu", cat="anime", catLabel="🎬 애니", era="new",
        tier="🎄 1/31까지 · 입장 무료", popup=True,
        badges=[{"text": "12/8~2027-01-31", "cls": "hot"}, {"text": "주말은 사전예약 우선", "cls": "free"}],
        title="[성수] 디즈니 스타라이트 빌리지 팝업 — 1/31까지, 에스팩토리 D동",
        hook="디즈니 홀리데이 마켓 · 매일 11:00~19:00(입장 마감 18:30) · 주말은 네이버 사전예약 우선",
        place="에스팩토리 D동 1층 (서울 성동구 연무장15길 11)",
        scheduleTag="12/8~2027-01-31 · 매일 11:00~19:00 · 입장 마감 18:30 · 무료",
        meta1Label="기간", meta1Val="2026-12-08 ~ 2027-01-31",
        meta2Label="운영 시간", meta2Val="매일 11:00~19:00 · 입장 마감 18:30",
        meta3Label="입장", meta3Val="무료 · 월~목 현장 대기 / 금~일 네이버 사전예약 우선",
        story="\"크리스마스 소원 남기고 디즈니 티셔츠도 꾸민다!\" '디즈니 스타라이트 빌리지' 팝업이 성수 에스팩토리 D동 1층에서 2027년 1월 31일까지 열립니다. 오너먼트에 소원을 적고 티셔츠를 직접 꾸며 보는 연말 마켓이라, 입장료가 무료인 점도 반갑죠. 금·토·일은 네이버 사전예약자가 먼저 들어가고 현장 대기 줄도 함께 운영되니, 여유롭게 보려면 평일을 노려 보세요.",
        desc="12월 사전예약은 12/11~13과 18~20일이 1차였고, 이후 일정은 노베라 공식 SNS에서 공지합니다. 주소는 연무장15길 11, 성수역 3번 출구에서 가까워요. 매일 11:00~19:00 운영에 입장 마감은 18:30, 월~목은 예약 없이 줄을 서서 순서대로 들어가면 됩니다. 크리스마스 주간과 1월 첫 주말이 가장 붐비니 평일 오전이 비교적 한가해요.",
    ),
    item(
        id="ganadi_post_yeouido", cat="anime", catLabel="🎬 애니", era="new",
        tier="🔥 12/31까지 · 예약제", popup=True,
        badges=[{"text": "12/15~12/31", "cls": "hot"}, {"text": "현장 접수 09:00", "cls": "free"}],
        title="[여의도] 가나디 우체국 팝업 — 12/31까지, 더현대 서울 B1",
        hook="우체부 가나디와 고냐니의 연말 배달 · 네이버 사전예약 또는 당일 현장 예약(09:00 B2 접수)",
        place="더현대 서울 지하 1층 아이코닉존 (서울 영등포구 여의대로 108)",
        scheduleTag="12/15~12/31 · 월~목 10:30~20:00 / 금~일 10:30~20:30 · 예약제",
        meta1Label="기간", meta1Val="2026-12-15 ~ 2026-12-31",
        meta2Label="운영 시간", meta2Val="월~목 10:30~20:00 · 금~일 10:30~20:30 (30분 이용)",
        meta3Label="입장", meta3Val="네이버 사전예약 또는 당일 09:00 B2 연결통로 현장 접수",
        story="\"가나디가 우체부가 되어 사랑을 배달해요!\" 우체부 가나디와 고냐니의 '가나디 우체국' 팝업스토어가 더현대 서울 지하 1층 아이코닉존에 12월 31일까지 차려졌습니다. 여기서만 만나는 한정 굿즈와 우체국 콘셉트 공간이 꾸며져 가나디 팬이라면 마지막 날까지 챙겨 갈 만했어요. 다만 네이버 사전예약이나 당일 현장 예약으로만 입장할 수 있었습니다.",
        desc="현장 예약은 매일 오전 9시에 더현대 서울 지하 2층 지하철 연결 통로 입구에서 접수하고, 알림톡을 받은 뒤 10분 안에 입장해야 해요. 사전예약은 본인 명의로 1인 1회만 가능하며 예약자 본인이 신분증을 확인한 뒤 들어갑니다. 사전예약자가 먼저 들어가고 30분 이용 후 퇴장하면 재입장은 안 되며, 14세 미만은 보호자 명의 예약 시 보호자와 함께 최대 2명까지 입장할 수 있어요.",
    ),
    item(
        id="stranger_things_seongsu", cat="drama", catLabel="📺 드라마", era="new",
        tier="🔥 2/1까지 · 렉트 커먼즈", popup=True,
        badges=[{"text": "12/4~2027-02-01", "cls": "hot"}, {"text": "1층 자유 입장", "cls": "free"}],
        title="[성수] 기묘한 이야기 10주년 팝업 — 2/1까지, 렉트 커먼즈",
        hook="1층 스타코트 몰 카페는 자유 입장 · 2층 스토어는 FAVY 예약 또는 현장 대기 · 스탬프 4개면 포토카드",
        place="렉트 커먼즈 성수 (서울 성동구 연무장5길 9-29)",
        scheduleTag="12/4~2027-02-01 · 매일 11:00~21:00 · 2층 마지막 입장 20:30",
        meta1Label="기간", meta1Val="2026-12-04 ~ 2027-02-01",
        meta2Label="운영 시간", meta2Val="매일 11:00~21:00 · 2층 마지막 입장 20:30",
        meta3Label="입장", meta3Val="1층 자유 입장 · 2층 FAVY 사전예약 또는 현장 대기(30분 단위)",
        story="\"기묘한 이야기 10주년, 호크스가 성수에 왔다!\" 넷플릭스 '기묘한 이야기' 10주년 공식 팝업이 성수 렉트 커먼즈에서 2027년 2월 1일까지 열립니다. 1층은 스타코트 몰을 테마로 한 카페·가챠·포토부스 구역이라 예약 없이 자유롭게 들어갈 수 있고, 서울에서 처음 공개되는 공식 MD와 포토·스탬프 스팟 6곳도 마련됐어요. 스탬프 4개 이상 모으면 한정 포토카드까지 받을 수 있으니 도장 찍는 손 놓치지 마세요.",
        desc="2층 스토어는 FAVY 사전예약이나 현장 대기를 거쳐야 들어갈 수 있고, 30분 단위 회차제로 운영해요. 매일 11:00~21:00, 2층 마지막 입장은 20:30이라 예약을 놓쳤어도 현장 대기로 들어갈 수 있습니다.",
    ),
    item(
        id="aot_final_busan", cat="anime", catLabel="🎬 애니", era="new",
        tier="🔥 4/4까지 · 상시 관람", popup=True,
        badges=[{"text": "11/16~2027-04-04", "cls": "hot"}, {"text": "성인 26,000원", "cls": "free"}],
        title="[부산] 진격의 거인展 FINAL — 4/4까지, 성인 26,000원",
        hook="덕스 부산에서 여는 최종 전시 · 상시 관람 11:00~18:00(입장 마감 17:20) · 휴관 없음",
        place="덕스(DUEX) 부산 (더샵센트럴스타 B1층, 부산진구 중앙대로666번길 50)",
        scheduleTag="11/16~2027-04-04 · 11:00~18:00 (입장 마감 17:20) · 휴관 없음",
        meta1Label="기간", meta1Val="2026-11-16 ~ 2027-04-04 (상시 관람 · 휴관 없음)",
        meta2Label="관람 시간", meta2Val="매일 11:00~18:00 · 입장 마감 17:20",
        meta3Label="관람권", meta3Val="성인 26,000원 · 청소년/아동 22,000원 · 장애인·유공자 15,000원",
        story="\"그날 인류는 떠올렸다, 거인의 공포를!\" '진격의 거인展 FINAL' 부산 전시가 덕스(DUEX) 부산에서 2027년 4월 4일까지 열립니다. 11월 16일부터 상시 관람으로 바뀌어 휴관 없이 매일 11:00~18:00(입장 마감 17:20) 문을 여니, 완결까지 본 분이라면 천천히 다녀와도 좋아요. 새장에 갇혀 있던 굴욕과 거인에게 지배당했던 공포를 다시 마주하는 전시입니다.",
        desc="장소는 부산진구 중앙대로666번길 50, 더샵센트럴스타 지하 1층 덕스 부산이고 관람료는 성인 26,000원, 청소년·아동 22,000원, 장애인·국가유공자 15,000원입니다. 만 7세 이상이면 볼 수 있고, 티켓은 NOL 티켓(예스24)에서 예매해요.",
    ),
    item(
        id="cookierun_lotteworld", cat="game", catLabel="🎮 게임", era="new",
        tier="🔥 3/1까지 · 겨울 축제", popup=True,
        badges=[{"text": "11/21~2027-03-01", "cls": "hot"}, {"text": "퍼레이드 16:30 · 포토타임 3회", "cls": "free"}],
        title="[잠실] 쿠키런 롯데월드 Sweet Winter — 3/1까지, 퍼레이드·AR 체험",
        hook="오븐 밖 세상으로 떠나는 쿠키런 겨울 축제 · 쿠키런 퍼레이드 16:30 · 포토타임 12:30·15:30·17:00 · AR 키링",
        place="롯데월드 어드벤처 (서울 송파구 올림픽로 240) · 부산 롯데월드 어드벤처 동시",
        scheduleTag="11/21~2027-03-01 · 매일 10:00 개장 · 일~목 21:00 / 금·토 22:00",
        meta1Label="기간", meta1Val="2026-11-21 ~ 2027-03-01",
        meta2Label="운영 시간", meta2Val="매일 10:00 개장 · 일~목 21:00 / 금·토 22:00",
        meta3Label="공연·포토타임", meta3Val="퍼레이드 16:30 (1/1~3/1 신규) · 포토타임 12:30·15:30·17:00 (1층 만남의 광장) · AR 체험 키링",
        story="\"쿠키들이 오븐 밖으로! 롯데월드가 쿠키런 월드로 변신합니다.\" 서울 잠실과 부산 롯데월드 어드벤처 곳곳이 쿠키런 캐릭터로 꾸며지는 '쿠키런 X 롯데월드: 스위트 윈터 어드벤처'예요. 2027년 3월 1일까지 운영하고, 두 곳 어느 매장이든 같은 입장권으로 즐길 수 있습니다. 어른 종합이용권 67,000원이면 롯데월드도 쿠키런도 한 번에 챙기는 셈이죠. 방학 맞은 아이 손잡고 가기 딱 좋은 코스예요.",
        desc="부산 롯데월드에서는 11월 28일부터 '매직 윈터 아카데미'가 열려 있고, 1월 1일부터 AR 체험 '매직 윈터 투어'가 더해집니다. 서울 실내 어드벤처 1층 퍼레이드 코스에서는 1월 1일~3월 1일 매일 16:30에 신규 퍼레이드 '쿠키런 퍼레이드: 모험의 시작'이 열리고, 1층 만남의 광장 포토타임 '쿠키런 스마일 위드 프렌드'도 12:30·15:30·17:00 하루 세 번 3월 1일까지 이어져요. 곳곳의 QR 마커 5개를 스캔하는 AR 체험 '쿠키런 AR 어드벤처: 스위트 윈터 투어'를 마치면 1층 로티스엠포리움에서 랜덤 행운 부적 키링 2종을 받을 수 있습니다. 12월 31일까지 함께한 매직캐슬 미디어 매핑과 크리스마스 공연은 막을 내렸고, 쿠키런 굿즈·F&B·체험존과 띠부씰은 수량 소진 시 조기 종료될 수 있어요.",
    ),
    item(
        id="shinchan_exhibition_seongsu", cat="anime", catLabel="🎬 애니", era="new",
        tier="🔥 1/24까지 · 예매 필수", popup=True,
        badges=[{"text": "10/17~2027-01-24", "cls": "hot"}, {"text": "3인 이상 15% 할인", "cls": "free"}],
        title="[성수] 짱구 놀자! 시공간 대모험 체험전 — 1/24까지, 성인 23,000원",
        hook="닷밀·인큐베이스가 만든 인터랙티브 체험전 · 3명 이상 '홀리데이 크루' 15% 할인",
        place="스테이지 비밀 성수 (서울 성동구 연무장5길 9-13)",
        scheduleTag="10/17~2027-01-24 · 매일 11:00~20:00 (입장 마감 19:00)",
        meta1Label="기간", meta1Val="2026-10-17 ~ 2027-01-24",
        meta2Label="운영 시간", meta2Val="매일 11:00~20:00 · 입장 마감 19:00 (관람 약 2시간)",
        meta3Label="관람권", meta3Val="일반 23,000원 · 어린이 20,000원 · 3인 이상 크루 15% 할인",
        story="\"짱구와 시공간 대모험 떠날 사람?\" 짱구와 친구들이 시공간을 넘나드는 인터랙티브 체험전 '놀자! 시공간 대모험'이에요. 직접 몸으로 즐기는 구성이라 아이와 함께 가기 좋고, 12월 17일부터 1월 24일까지 3명 이상이 한 주문으로 '홀리데이 크루 티켓'을 사면 15% 할인됩니다. 관람에 2시간쯤 걸리니 18시 전 입장을 추천하고, 예매는 비밀(bemill)에서 하면 돼요.",
        desc="관람권은 일반(13세 이상) 23,000원, 어린이(12세 이하) 20,000원이고 현장 매표소에서 예매 내역을 확인한 뒤 입장해요. 재입장은 안 되고, 성수역 4번 출구에서 도보 5분 거리입니다. 2027년 1월 24일까지 성수 스테이지 비밀에서 열리며 운영은 닷밀과 인큐베이스 스튜디오가 맡았어요.",
    ),
    item(
        id="drama_heoking", cat="drama", catLabel="📺 드라마", era="new",
        tier="🔥 1/25 첫 방송 · 정경호×전여빈",
        badges=[{"text": "1/25(월) 22:00 첫방", "cls": "hot"}, {"text": "ENA 월화", "cls": "free"}],
        title="혹하는 로맨스 — 1월 25일 첫 방송, 정경호·전여빈 어른 로코",
        hook="조기 갱년기 스타 앵커와 시청률에 목마른 작가가 서로의 연애 세포를 살려내는 이야기 · ENA 월화 밤 10시",
        place="ENA · KT 지니 TV · 쿠팡플레이",
        scheduleTag="2027-01-25(월) 22:00 첫 방송 · 월화 22:00",
        platform=["ott"],
        meta1Label="첫 방송", meta1Val="2027-01-25(월) 밤 10시 · ENA 월화",
        meta2Label="출연", meta2Val="정경호(나이준) · 전여빈(서해윤) · 최대훈(지한수) · 강말금(허미은)",
        meta3Label="연출·극본", meta3Val="이창민 연출 · 이레 극본",
        meta4Label="제작·공개", meta4Val="KT스튜디오지니 기획 · 하우픽쳐스 · ENA·KT 지니 TV·쿠팡플레이",
        story="\"생방송 중 감정이 터진 앵커와 시청률에 목마른 작가가 손을 잡았다!\" 메인 뉴스에서 밀려난 스타 앵커 나이준(정경호)과 작가 서해윤(전여빈)이 서로의 연애 세포를 깨우는 ENA 월화드라마예요. 조기 갱년기를 겪는 두 사람의 어른 로코에 '대행사'를 만든 이창민 감독이 연출을 맡아 기대가 큽니다. 2027년 1월 25일 밤 10시 첫 방송이니, 설 연휴 전에 가볍게 웃고 싶은 분께 권할 만하죠.",
        desc="출연진에는 정경호·전여빈과 함께 최대훈·강말금이 합류합니다. 방송 채널은 ENA, 스트리밍은 KT 지니 TV·쿠팡플레이에서 볼 수 있어요. 12월 23일 공개된 대본 리딩 현장도 화제였습니다.",
        keywords="혹하는로맨스 정경호 전여빈 ENA 월화드라마 이창민 최대훈 강말금 1월25일",
    ),
    item(
        id="music_top01_meomuru", cat="music", catLabel="🎵 뮤직", era="new",
        tier="멜론 TOP100 1위 · 12/23 20시 기준",
        badges=[{"text": "TOP10 1위 · 12/23 기준", "cls": "hot"}, {"text": "유튜브 3,900만 뷰", "cls": "free"}],
        title="머무르 — 꿈꾸던 어른이 되었나요? (멜론 1위 · 12/23 기준)",
        hook="12/23 20시 기준 멜론 TOP100 1위 · 잔잔한 어쿠스틱 위로 · 유튜브 3,900만 뷰",
        place="멜론 · 지니 · 공식 유튜브(머무르 MEOMURU)",
        scheduleTag="12/23 20:00 기준 멜론 TOP100 1위 · 3분 25초",
        chips=["top10", "rain"],
        meta1Label="아티스트", meta1Val="머무르(MEOMURU)",
        meta2Label="곡·앨범", meta2Val="꿈꾸던 어른이 되었나요? · 싱글 (2026-06-23)",
        meta3Label="차트", meta3Val="기준일 2026-12-23 20:00 · 멜론 TOP100 1위 · 유튜브 3,900만 뷰",
        meta4Label="공식 채널", meta4Val="공식 유튜브 @meomuru_official",
        story="어른이 되었다는 말이 왜 이렇게 무거울까요. 잔잔한 기타와 담담한 목소리로 오래 토닥여 주는 머무르의 노래예요. 2026년 6월 23일에 나온 곡이 반년이 지난 12월 23일에도 멜론 TOP100 1위를 달리고 있다니, 요즘 사람들이 얼마나 지쳐 있는지 알 것 같습니다. 퇴근길에 이어폰 끼고 한 번 들으면 가슴 한켠이 뻥 뚫리는 기분이 들지도 모르죠. 밤에 혼자 듣기 좋은 노래를 찾는다면 제가 제일 먼저 권할 곡이에요.",
        desc="유튜브 조회수는 3,900만 회를 넘었고 길이는 3분 25초입니다. 잔잔한 어쿠스틱 사운드에 얹힌 담담한 목소리가 끝나고도 한참 여운을 남깁니다. 출근길보다는 불 끄고 누워서 듣는 쪽을 추천해요.",
        keywords="머무르 MEOMURU 꿈꾸던어른이되었나요 멜론 TOP100 1위 인기곡",
    ),
    item(
        id="music_top02_bestie", cat="music", catLabel="🎵 뮤직", era="classic",
        tier="멜론 TOP100 2위 · 12/23 20시 기준",
        badges=[{"text": "TOP10 2위 · 12/23 기준", "cls": "hot"}, {"text": "13년 만의 역주행", "cls": "free"}],
        title="베스티(BESTie) — 연애의 조건 (Love Options) (멜론 2위 · 12/23 기준)",
        hook="2013년 발표곡이 12월 23일 20시 기준 멜론 2위로 역주행 · 용감한형제 프로듀싱",
        place="멜론 · 지니 · 공식 유튜브(1theK)",
        scheduleTag="12/23 20:00 기준 멜론 TOP100 2위",
        chips=["top10", "drive"],
        meta1Label="아티스트", meta1Val="베스티(BESTie)",
        meta2Label="곡·앨범", meta2Val="연애의 조건 (Love Options) · 싱글 (2013-10-17)",
        meta3Label="차트", meta3Val="기준일 2026-12-23 20:00 · 멜론 TOP100 2위 · 역주행",
        meta4Label="공식 채널", meta4Val="1theK 원더케이 공식 뮤직비디오",
        story="2013년 노래가 13년 만에 차트 2위로 역주행했습니다. 이상형을 솔직하게 늘어놓는 통통 튀는 리듬이 다시 귀에 꽂히는 베스티의 '연애의 조건(Love Options)'이에요. 12월 23일 20시 기준 멜론 TOP100 2위까지 올라왔으니, 옛 향수와 요즘 차트를 한 번에 즐기고 싶다면 이 곡부터 눌러 보시길 권합니다. 연애 중이시라면 가사 한 줄 한 줄이 남 일 같지 않을지도 모르죠. 저는 출근길에 듣다가 괜히 기분이 좋아졌어요.",
        desc="프로듀싱은 용감한형제가 맡았고, 레트로 댄스 리듬 위에 얹은 당당한 가사가 포인트입니다. 원곡 뮤직비디오는 1theK 공식 채널에서 바로 볼 수 있습니다. 옛날 노래라 부담 없이 한 곡 얹어 두기 좋아요.",
        keywords="베스티 BESTie 연애의조건 LoveOptions 역주행 멜론 2위 2013",
    ),
    item(
        id="music_top03_illit", cat="music", catLabel="🎵 뮤직", era="new",
        tier="멜론 TOP100 3위 · 12/23 20시 기준",
        badges=[{"text": "TOP10 3위 · 12/23 기준", "cls": "hot"}, {"text": "10/26 공개", "cls": "free"}],
        title="아일릿(ILLIT) — 체포하겠어 (You’re Under Arrest) (멜론 3위 · 12/23 기준)",
        hook="12/23 20시 기준 멜론 3위 · 미니 'BREAK EVEN' 타이틀곡 · HYBE LABELS 공식 MV",
        place="멜론 · 지니 · 공식 유튜브(HYBE LABELS)",
        scheduleTag="12/23 20:00 기준 멜론 TOP100 3위",
        chips=["top10", "drive"],
        meta1Label="아티스트", meta1Val="아일릿(ILLIT) · BELIFT LAB",
        meta2Label="곡·앨범", meta2Val="체포하겠어 (You’re Under Arrest) · 미니 'BREAK EVEN'",
        meta3Label="차트", meta3Val="기준일 2026-12-23 20:00 · 멜론 TOP100 3위",
        meta4Label="공식 채널", meta4Val="HYBE LABELS 공식 뮤직비디오",
        story="체포하겠어, 이 한 마디가 계속 맴돕니다. 아일릿이 체포 영장을 들고 달려오는 듯한 직진 멜로디에 경쾌한 리듬이 귀를 사로잡아요. 10월 26일 공개한 미니앨범 'BREAK EVEN'의 타이틀곡이고, 12월 23일 20시 기준 멜론 TOP100 3위를 지키고 있습니다. 중독성 있는 한 곡이 필요하시다면 지금 눌러 보세요. 한 번 들으면 며칠은 '체포하겠어'가 머릿속을 맴돌 각오는 하셔야 합니다.",
        desc="뮤직비디오는 HYBE LABELS 공식 유튜브에 올라와 있고, 퍼포먼스 버전도 따로 준비돼 있어요. 이 노래는 소리만 들을 때보다 춤선을 눈으로 같이 봐야 훨씬 맛있습니다.",
        keywords="아일릿 ILLIT 체포하겠어 YoureUnderArrest BREAKEVEN 멜론 3위",
    ),
    item(
        id="music_top04_a2o", cat="music", catLabel="🎵 뮤직", era="new",
        tier="멜론 TOP100 4위 · 12/23 20시 기준",
        badges=[{"text": "TOP10 4위 · 12/23 기준", "cls": "hot"}, {"text": "MV 7,500만 뷰", "cls": "free"}],
        title="A2O LITE — NEON (멜론 4위 · 12/23 기준)",
        hook="A2O LITE 데뷔 싱글 · 10/13 발매 · 12/23 20시 기준 멜론 4위",
        place="멜론 · 지니 · 공식 유튜브(A2O WORLD)",
        scheduleTag="12/23 20:00 기준 멜론 TOP100 4위",
        chips=["top10", "drive"],
        meta1Label="아티스트", meta1Val="A2O, A2O LITE · A2O Entertainment",
        meta2Label="곡·앨범", meta2Val="NEON · 데뷔 디지털 싱글 (2026-10-13)",
        meta3Label="차트", meta3Val="기준일 2026-12-23 20:00 · 멜론 TOP100 4위",
        meta4Label="공식 채널", meta4Val="A2O WORLD 공식 유튜브",
        story="밤 거리 네온을 그대로 옮긴 신스 사운드, A2O LITE가 2026년 10월 13일 내놓은 데뷔 디지털 싱글 'NEON'이에요. 쏟아지는 신스가 길거리 밤공기를 닮았고, 공식 비디오 조회수가 7,500만 회를 넘기며 12월 23일 20시 기준 멜론 TOP100 4위에 올라 있습니다. 드라이브할 때 틀어 두면 분위기가 확 살아나죠. 저는 해 진 직후 도로에서 이 곡을 틀어 봤는데, 스피커가 작아도 꽤 그럴듯했습니다.",
        desc="공식 비디오는 A2O WORLD 공식 유튜브에 올라와 있고, 데뷔 싱글의 분위기를 영상으로 먼저 확인해 보시길 권해요. 어두운 화면에서 신스가 터지는 맛을 눈으로 봐야 곡이 두 배로 좋아집니다.",
        keywords="A2O A2OLITE NEON 멜론 4위 데뷔 싱글",
    ),
    item(
        id="music_top05_rescene_with", cat="music", catLabel="🎵 뮤직", era="new",
        tier="멜론 TOP100 5위 · 12/23 20시 기준",
        badges=[{"text": "TOP10 5위 · 12/23 기준", "cls": "hot"}, {"text": "MV 3,500만 뷰", "cls": "free"}],
        title="리센느(RESCENE) — With (멜론 5위 · 12/23 기준)",
        hook="미니 4집 'PULSE' 타이틀곡 · 11/3 발매 · MV 3,500만 뷰",
        place="멜론 · 지니 · 공식 유튜브(RESCENE)",
        scheduleTag="12/23 20:00 기준 멜론 TOP100 5위",
        chips=["top10"],
        meta1Label="아티스트", meta1Val="리센느(RESCENE)",
        meta2Label="곡·앨범", meta2Val="With · 미니 4집 PULSE (2026-11-03)",
        meta3Label="차트", meta3Val="기준일 2026-12-23 20:00 · 멜론 TOP100 5위",
        meta4Label="공식 영상", meta4Val="유튜브 공식 뮤직비디오",
        story="함께 걷자는 말을 노래로 담았어요. 한겨울에도 포근한 멜로디가 매력인 리센느의 타이틀곡 'With'입니다. 11월 3일 발표한 미니 4집 'PULSE'의 타이틀로 12월 23일 20시 기준 멜론 TOP100 5위에 올랐고, 같은 앨범 수록곡 '백화요란(Inside Out)'도 함께 차트인했으니 앨범을 통째로 들어 볼 만하죠.",
        desc="뮤직비디오는 리센느 공식 유튜브 채널에서 볼 수 있어요. 차가운 바람 부는 날 이어폰 끼고 걸으면 포근한 멜로디가 꽤 잘 어울립니다.",
        keywords="리센느 RESCENE With PULSE 멜론 5위",
    ),
    item(
        id="music_top06_rescene_loveattack", cat="music", catLabel="🎵 뮤직", era="classic",
        tier="멜론 TOP100 6위 · 12/23 20시 기준",
        badges=[{"text": "TOP10 6위 · 12/23 기준", "cls": "hot"}, {"text": "MV 3,400만 뷰", "cls": "free"}],
        title="리센느(RESCENE) — LOVE ATTACK (멜론 6위 · 12/23 기준)",
        hook="2024년 발표곡이 함께 역주행 · 12/23 20시 기준 멜론 6위",
        place="멜론 · 지니 · 공식 유튜브(RESCENE)",
        scheduleTag="12/23 20:00 기준 멜론 TOP100 6위",
        chips=["top10"],
        meta1Label="아티스트", meta1Val="리센느(RESCENE)",
        meta2Label="곡·앨범", meta2Val="LOVE ATTACK · 싱글 (2024-08-27)",
        meta3Label="차트", meta3Val="기준일 2026-12-23 20:00 · 멜론 TOP100 6위",
        meta4Label="공식 영상", meta4Val="유튜브 공식 뮤직비디오",
        story="사랑이 공격해 오는 순간, 펑키하게 받아쳐요. 리센느가 2024년 8월 27일 공개한 'LOVE ATTACK'이 새 앨범 활동을 타고 다시 차트에 올랐습니다. 12월 23일 20시 기준 멜론 TOP100 6위까지 올라온 역주행이라, 기분 전환용 한 곡이 땡길 때 딱 좋아요. 같은 팀 'With'가 5위, '백화요란'이 10위에 나란히 있는 걸 보면 이번에는 리센느가 차트를 씻어 놓은 느낌입니다.",
        desc="공식 뮤직비디오는 리센느 공식 유튜브 채널에 올라와 있어요. 펑키한 베이스라인을 귀로 먼저 맛본 다음 영상으로 확인해 보시길 권합니다.",
        keywords="리센느 RESCENE LOVEATTACK 역주행 멜론 6위 2024",
    ),
    item(
        id="music_top07_choiyuree", cat="music", catLabel="🎵 뮤직", era="classic",
        tier="멜론 TOP100 7위 · 12/23 20시 기준",
        badges=[{"text": "TOP10 7위 · 12/23 기준", "cls": "hot"}, {"text": "비 오는 날 추천", "cls": "free"}],
        title="최유리 — 생각을 멈추다 보면 (멜론 7위 · 12/23 기준)",
        hook="12/23 20시 기준 멜론 7위 · 최유리 자작곡 · 콘서트 앵콜 무대 63만 뷰",
        place="멜론 · 지니 · 공식 음원(지니뮤직)",
        scheduleTag="12/23 20:00 기준 멜론 TOP100 7위",
        chips=["top10", "rain"],
        listenUrl="https://www.genie.co.kr/detail/albumInfo?axnm=84513301",
        meta1Label="아티스트", meta1Val="최유리",
        meta2Label="곡·앨범", meta2Val="생각을 멈추다 보면 · EP '음악, 그리고 설레임' (2023-11-21)",
        meta3Label="차트", meta3Val="기준일 2026-12-23 20:00 · 멜론 TOP100 7위",
        meta4Label="공식 음원", meta4Val="지니뮤직 공식 앨범 페이지",
        story="잠이 안 오는 밤, 생각을 잠깐 멈추고 싶을 때가 있죠. 잔잔한 피아노 선율이 귀를 사로잡는 최유리의 '생각을 멈추다 보면'이에요. 2023년 11월 최유리가 직접 작사·작곡한 곡으로, 12월 23일 20시 기준 멜론 TOP100 7위에 올라 있습니다. 잠들기 전에 틀어 두면 하루의 소음이 슬쩍 멀어지는 기분이 들 거예요. 저는 새벽에 이 곡을 듣다가 결국 다시 잠을 깨고 말았습니다.",
        desc="12월 21일 공개된 콘서트 앵콜 무대 영상은 60만 뷰를 넘겼어요. 공식 음원은 지니뮤직 공식 앨범 페이지에 있으니, 영상과 함께 비교해 들어 보시길 권해요.",
        keywords="최유리 생각을멈추다보면 멜론 7위 비오는날 인디 발라드",
    ),
    item(
        id="music_top08_soyeon", cat="music", catLabel="🎵 뮤직", era="new",
        tier="멜론 TOP100 8위 · 12/23 20시 기준",
        badges=[{"text": "TOP10 8위 · 12/23 기준", "cls": "hot"}, {"text": "기안84 내레이션", "cls": "free"}],
        title="소연(SOYEON) — 퇴사할게여 (Narr. 기안84) (멜론 8위 · 12/23 기준)",
        hook="(여자)아이들 소연 솔로 · 기안84 내레이션 · 12/23 20시 기준 멜론 8위",
        place="멜론 · 지니 · 공식 유튜브(i-dle)",
        scheduleTag="12/23 20:00 기준 멜론 TOP100 8위",
        chips=["top10"],
        meta1Label="아티스트", meta1Val="소연(SOYEON) · (여자)아이들",
        meta2Label="곡·앨범", meta2Val="퇴사할게여 (Narr. 기안84) · '끝내주는 인생' (2026-09-07)",
        meta3Label="차트", meta3Val="기준일 2026-12-23 20:00 · 멜론 TOP100 8위",
        meta4Label="공식 채널", meta4Val="i-dle (아이들) 공식 유튜브 · CUBE",
        story="출근길에 사표 던지고 싶은 날, 이 노래가 대신 속을 시원하게 불러 줍니다. (여자)아이들 소연의 솔로곡 '퇴사할게여'예요. 9월 7일 공개한 곡에 기안84가 내레이션으로 합세했고, 12월 23일 20시 기준 멜론 TOP100 8위에 올라 있으니 직장인이라면 한 번쯤 고개를 끄덕일 만합니다. 기안84 목소리가 들어오는 순간 웃음이 터지는 건 덤이에요.",
        desc="공식 뮤직비디오는 i-dle(아이들) 공식 유튜브 채널에서 볼 수 있어요. 직장인들의 속을 뻥 뚫어 주는 가사가 압권이라, 월요일 아침에 특히 잘 어울립니다.",
        keywords="소연 SOYEON 퇴사할게여 기안84 끝내주는인생 멜론 8위",
    ),
    item(
        id="music_top09_loveisblind", cat="music", catLabel="🎵 뮤직", era="new",
        tier="멜론 TOP100 9위 · 12/23 20시 기준",
        badges=[{"text": "TOP10 9위 · 12/23 기준", "cls": "hot"}, {"text": "80개국 아이튠즈 1위", "cls": "free"}],
        title="코드 쿤스트 × 정국 — Love is Blind (멜론 9위 · 12/23 기준)",
        hook="12/3 공개 · 발매 이틀 만에 80개국 아이튠즈 1위 · 코드 쿤스트 정규 6집 'Prankstar'",
        place="멜론 · 지니 · 공식 유튜브(duover)",
        scheduleTag="12/23 20:00 기준 멜론 TOP100 9위",
        chips=["top10", "drive"],
        listenUrl="https://www.youtube.com/watch?v=12s3TIigzeI",
        meta1Label="아티스트", meta1Val="코드 쿤스트(CODE KUNST) · 정국(BTS)",
        meta2Label="곡·앨범", meta2Val="Love is Blind · 정규 6집 Prankstar (2026-12-03)",
        meta3Label="차트", meta3Val="기준일 2026-12-23 20:00 · 멜론 TOP100 9위",
        meta4Label="공식 채널", meta4Val="duover 공식 유튜브 · 카카오엔터테인먼트",
        story="정국 목소리가 밤공기를 타고 흐르죠. 코드 쿤스트 정규 6집 'Prankstar'의 수록곡 'Love is Blind'예요. 12월 3일 발표되자마자 80개 국가·지역 아이튠즈 톱 송 차트 1위를 휩쓸었고, 방탄소년단 정국의 목소리가 R&B 사운드 위에 얹혔습니다. 12월 23일 20시 기준 멜론 TOP100 9위에 올라 있으니 밤에 듣기 딱 좋아요. 이어폰 끼고 가로등 아래를 걸을 때 틀면 그 밤이 영화처럼 바뀝니다.",
        desc="duover 공식 유튜브에 비주얼 아트워크와 공식 오디오가 올라와 있어요. 소리만으로도 충분하지만, 영상과 같이 보면 곡의 밤 분위기가 두 배로 살아나요.",
        keywords="코드쿤스트 CODEKUNST 정국 JungKook LoveisBlind Prankstar 멜론 9위",
    ),
    item(
        id="music_top10_rescene_insideout", cat="music", catLabel="🎵 뮤직", era="new",
        tier="멜론 TOP100 10위 · 12/23 20시 기준",
        badges=[{"text": "TOP10 10위 · 12/23 기준", "cls": "hot"}, {"text": "세 곡 동시 차트인", "cls": "free"}],
        title="리센느(RESCENE) — 백화요란 (Inside Out) (멜론 10위 · 12/23 기준)",
        hook="미니 4집 'PULSE' 수록곡 · 12/23 20시 기준 멜론 10위 · 같은 앨범 세 곡 동시 차트인",
        place="멜론 · 지니 · 공식 음원(Apple Music)",
        scheduleTag="12/23 20:00 기준 멜론 TOP100 10위",
        chips=["top10"],
        listenUrl="https://music.apple.com/kr/song/%EB%B0%B1%ED%99%94%EC%9A%94%EB%9E%80-inside-out/6828335411",
        meta1Label="아티스트", meta1Val="리센느(RESCENE)",
        meta2Label="곡·앨범", meta2Val="백화요란 (Inside Out) · 미니 4집 PULSE (2026-11-03)",
        meta3Label="차트", meta3Val="기준일 2026-12-23 20:00 · 멜론 TOP100 10위",
        meta4Label="공식 음원", meta4Val="Apple Music 공식 곡 페이지",
        story="한겨울에 피어나는 백화요란, 이름부터 화려하죠. 리센느가 11월 3일 발표한 미니 4집 'PULSE'의 수록곡 '백화요란(Inside Out)'이에요. 터질 듯한 감정을 화려한 멜로디로 터뜨리는 곡으로, 타이틀곡 'With'(5위)와 'LOVE ATTACK'(6위)에 이어 12월 23일 20시 기준 멜론 TOP100 10위까지 올라 세 곡이 나란히 차트인했습니다. 한 앨범에서 세 곡이 차트에 걸린 건 흔한 일이 아니니, 앨범을 통째로 들어 볼 좋은 입구죠.",
        desc="공식 음원은 Apple Music 공식 곡 페이지에서 확인할 수 있습니다. 화려한 멜로디와 보컬을 스트리밍으로 바로 들어 보세요. 세 곡 중 뭐가 제일 좋냐고 물으면 저는 이 곡을 고르겠어요.",
        keywords="리센느 RESCENE 백화요란 InsideOut PULSE 멜론 10위",
    ),
    item(
        id="music_zb1_fine_control", cat="music", catLabel="🎵 뮤직", era="new",
        tier="🔥 1/18 18:00 미니 7집 컴백",
        badges=[{"text": "2027-01-18 18:00 발매", "cls": "hot"}, {"text": "서울 공연 2/5~7", "cls": "free"}],
        title="제로베이스원 — 미니 7집 'FINE CONTROL', 1월 18일 오후 6시",
        hook="파인 다이닝 콘셉트 · 5인 재편 후 두 번째 미니앨범 · 서울 공연 2/5~7 화정체육관 · 일반 예매 12/30 20:00",
        place="주요 음원사이트 · 공식 유튜브(ZEROBASEONE)",
        scheduleTag="2027-01-18(월) 18:00 음원 · 예약 판매 ~1/17 23:59",
        chips=["latest"],
        meta1Label="아티스트", meta1Val="제로베이스원(ZEROBASEONE)",
        meta2Label="앨범", meta2Val="미니 7집 FINE CONTROL · 파인 다이닝 콘셉트",
        meta3Label="예약·공연", meta3Val="예약 판매 ~2027-01-17 · 서울 공연 2027-02-05~07 화정체육관",
        meta4Label="공식 채널", meta4Val="ZEROBASEONE 공식 유튜브 · 웨이크원",
        story="제로베이스원이 파인 다이닝을 차렸습니다. 각자 다른 공간에 있던 다섯 멤버가 한 식탁에 모이는 콘셉트가 눈에 띄는 앨범이에요. 2027년 1월 18일 오후 6시에 발매하는 미니 7집 'FINE CONTROL'은 5인 재편 뒤 두 번째 미니앨범이라 팬이라면 카운트다운을 켜 둘 만합니다. 2월 5~7일 서울 공연까지 이어지니 일정도 미리 비워 두시길 권해요. 음원이 궁금하면 1월 18일 저녁 6시를 알람에 걸어 두세요.",
        desc="일반 예매는 12월 30일 오후 8시에 열렸습니다. 12월 21일 0시에는 트레일러와 앨범 포스터가 공개됐고, 같은 날 월드투어 'INTO THE V' 서울 공연(2월 5~7일, 고려대 화정체육관)도 예고됐습니다. 5월에 낸 미니 6집 'Ascend-' 이후 약 8개월 만의 컴백이죠.",
        keywords="제로베이스원 ZEROBASEONE FINE CONTROL 파인컨트롤 컴백 1월18일 화정체육관 INTO THE V",
    ),
    item(
        id="music_yonezu_harugatomori", cat="music", catLabel="🎵 뮤직", era="new",
        tier="🔥 극장판 약사의 혼잣말 OST",
        badges=[{"text": "12/14 디지털 발매", "cls": "hot"}, {"text": "MV 800만 뷰", "cls": "free"}],
        title="요네즈 켄시 — 'Harugatomori (春が灯り)', 극장판 약사의 혼잣말 OST",
        hook="극장판 약사의 혼잣말: 망비의 비보 메인 테마 · 12/14 디지털 싱글과 MV 공개 · 국내 1/20 개봉",
        place="주요 음원사이트 · 공식 유튜브(Kenshi Yonezu)",
        scheduleTag="2026-12-14 디지털 발매 · 국내 영화 2027-01-20 개봉",
        chips=["latest"],
        meta1Label="아티스트", meta1Val="요네즈 켄시(Kenshi Yonezu) · REISSUE RECORDS",
        meta2Label="곡·용도", meta2Val="Harugatomori (春が灯り) · 극장판 약사의 혼잣말: 망비의 비보 메인 테마",
        meta3Label="발매", meta3Val="2026-12-14 디지털 싱글 · 작사·작곡 요네즈 켄시",
        meta4Label="공식 채널", meta4Val="Kenshi Yonezu 米津玄師 공식 유튜브",
        story="그리운 마음을 피아노에 담았어요. 요네즈 켄시가 극장판 '약사의 혼잣말: 망비의 비보' 메인 테마로 만든 'Harugatomori (春が灯り)'예요. 일본 동요를 바탕에 깐 따뜻한 피아노 선율이 인상적이고, 12월 14일 디지털 싱글로 나온 뒤 뮤직비디오 조회수 800만 뷰를 넘겼습니다. 영화 개봉을 기다리는 분이라면 예고편보다 이 곡을 먼저 들어 보세요. 극장 문을 열기 전에 마음이 먼저 따뜻해집니다.",
        desc="뮤직비디오 감수는 영화 감독 나가누마 노리유키가 맡았어요. 요네즈 켄시는 일본 동요 '튤립'과 '너희들 어디야'에서 영감을 받아 곡을 만들었다고 밝혔습니다. 영화는 2027년 1월 20일 국내에서 개봉해요.",
        keywords="요네즈켄시 KenshiYonezu Harugatomori 春が灯り 하루가토모리 약사의혼잣말 OST 극장판 망비",
    ),
    item(
        id="music_fujiikaze_seoul", cat="music", catLabel="🎵 뮤직", era="new",
        tier="🔥 1/9 고척스카이돔",
        badges=[{"text": "2027-01-09 18:00", "cls": "hot"}, {"text": "132,000~210,000원", "cls": "free"}],
        title="후지이 카제 내한 — 1월 9일 고척스카이돔, Prema 월드 투어",
        hook="약 2년 만의 내한 · 6등급 132,000~210,000원 · 멜론티켓 단독 · 1인 4매 · 12/8부터 일괄배송",
        place="서울 고척스카이돔",
        scheduleTag="2027-01-09(토) 18:00 · 서울 고척스카이돔",
        chips=["latest"],
        meta1Label="공연", meta1Val="2027-01-09(토) 18:00 · 서울 고척스카이돔",
        meta2Label="가격", meta2Val="플로어 210,000·198,000·187,000원 / 지정석 165,000·154,000·132,000원",
        meta3Label="예매·관람", meta3Val="멜론티켓 단독 · 1인 4매 · 8세 이상 · 12/8부터 순차 배송",
        meta4Label="공식 채널", meta4Val="Fujii Kaze 공식 유튜브 · Prema World Tour 공식 페이지",
        story="후지이 카제가 2년 만에 고척돔으로 돌아옵니다. 2024년 고척돔 공연 이후 약 2년 만의 내한이에요. 2027년 1월 9일 오후 6시 서울 고척스카이돔에서 'Prema' 앨범을 들고 무대에 서니, 지난번에 못 갔다면 이번이 다시 잡은 기회죠. 티켓은 132,000원~210,000원 6등급이고 관람 등급은 8세 이상입니다. 고척돔에 그 목소리가 울릴 걸 생각하면 벌써부터 목이 마르네요.",
        desc="'2027 Prema 월드 투어 - 서울'이라는 이름으로 열리는 공연이에요. 티켓은 멜론티켓 단독 판매이고 회원별 1인 4매까지 예매할 수 있습니다. 셋리스트와 러닝타임은 공연 전까지 공개되지 않아요.",
        keywords="후지이카제 내한 고척스카이돔 Prema 월드투어 1월9일 멜론티켓",
    ),
    item(
        id="music_rain_younha", cat="music", catLabel="🎵 뮤직", era="classic",
        tier="☔ 비 오는 날",
        badges=[{"text": "비 오는 날 플레이리스트", "cls": "free"}, {"text": "20주년 스페셜 클립", "cls": "cat"}],
        title="윤하(YOUNHA) — 기다리다 (비 오는 날)",
        hook="비 오는 날 가장 먼저 떠오르는 발라드 · 20주년 에디션 스페셜 클립 공개",
        place="주요 음원사이트 · 공식 유튜브(YOUNHA OFFICIAL)",
        scheduleTag="비 오는 날 · 밤에 듣기 좋은 발라드",
        chips=["rain"],
        meta1Label="아티스트", meta1Val="윤하(YOUNHA)",
        meta2Label="곡·앨범", meta2Val="기다리다 (20th Anniversary Edition) · 싱글",
        meta3Label="공식 영상", meta3Val="20주년 스페셜 클립 · 2023년 공개",
        meta4Label="공식 채널", meta4Val="YOUNHA OFFICIAL 유튜브",
        story="비 오는 날이면 왜 이 노래가 생각날까요. 창밖에 빗줄기가 보일 때마다 다시 재생하게 되는 윤하의 대표 발라드 '기다리다'예요. 2007년에 나온 곡이지만 지금도 비 오는 날 플레이리스트에서 빠지지 않으니, 빗소리 들리는 밤에 한번 틀어 보시길 권합니다. 저는 창문 열고 빗소리랑 겹쳐 들을 때가 제일 좋아요.",
        desc="데뷔 20주년이던 2023년에는 '20th Anniversary Edition' 스페셜 클립이 YOUNHA OFFICIAL 채널에 공개됐어요. 잔잔한 피아노와 애절한 목소리가 비 오는 밤 공기에 잘 어울립니다.",
        keywords="윤하 기다리다 비오는날 플레이리스트 발라드 20주년",
    ),
    item(
        id="music_rain_paulkim", cat="music", catLabel="🎵 뮤직", era="classic",
        tier="☔ 비 오는 날",
        badges=[{"text": "비 오는 날 플레이리스트", "cls": "free"}, {"text": "2016 발매", "cls": "cat"}],
        title="폴킴(Paul Kim) — 비 (비 오는 날)",
        hook="어느새 내리는 비를 담담하게 노래한 폴킴의 감성 발라드",
        place="주요 음원사이트 · 공식 유튜브(뉴런뮤직)",
        scheduleTag="비 오는 날 · 출근길에 듣기 좋은 발라드",
        chips=["rain"],
        meta1Label="아티스트", meta1Val="폴킴(Paul Kim)",
        meta2Label="곡·앨범", meta2Val="비 · 싱글 (2016-06)",
        meta3Label="공식 영상", meta3Val="뉴런뮤직 공식 뮤직비디오",
        meta4Label="공식 채널", meta4Val="neuron music 유튜브",
        story="비 오는 날 아침에 어울리는 목소리예요. 비 오는 날의 공기와 냄새를 그대로 담아낸 폴킴의 '비'예요. 2016년 6월에 나온 싱글로, 담담하고 따뜻한 목소리가 갑자기 찾아온 마음을 잔잔하게 그립니다. 비 오는 날 아침이나 출근길에 틀어 두기 좋습니다. 윤하의 '기다리다'가 밤의 노래라면 이 곡은 아침의 노래입니다.",
        desc="뮤직비디오는 뉴런뮤직 공식 유튜브 채널에 올라와 있어요. 비 내리는 창가에서 한 번쯤 눌러 보시길. 커피 한 잔 옆에 두고 들으면 딱 좋아요.",
        keywords="폴킴 PaulKim 비 비오는날 플레이리스트 발라드",
    ),
    item(
        id="music_snow_exo", cat="music", catLabel="🎵 뮤직", era="classic",
        tier="❄️ 눈 오는 날",
        badges=[{"text": "눈 오는 날 플레이리스트", "cls": "free"}, {"text": "겨울 시즌송", "cls": "cat"}],
        title="EXO — 첫 눈 (The First Snow) (눈 오는 날)",
        hook="첫눈이 오면 가장 먼저 찾게 되는 겨울 시즌송 · 2013 발매",
        place="주요 음원사이트 · 공식 유튜브(EXO - Topic)",
        scheduleTag="눈 오는 날 · 겨울 시즌송",
        chips=["snow"],
        meta1Label="아티스트", meta1Val="EXO(엑소)",
        meta2Label="곡·앨범", meta2Val="첫 눈 (The First Snow) · 겨울 스페셜 앨범 '12월의 기적'",
        meta3Label="발매", meta3Val="2013-12-09 · SM엔터테인먼트",
        meta4Label="공식 채널", meta4Val="EXO - Topic 공식 오디오",
        story="첫눈 오는 날엔 역시 이 노래입니다. 첫눈이 내리는 날의 들뜬 마음을 경쾌한 리듬에 담은 EXO의 겨울 시즌송 '첫 눈'이에요. 2013년 겨울 스페셜 앨범 '12월의 기적'에 실린 곡으로, 해마다 첫눈이 오면 차트에 다시 올라오곤 하죠. 눈 오는 날 플레이리스트에 넣어 두시길 권합니다. 첫눈 예보만 뜨면 이 노래부터 찾는 사람이 꽤 많아요.",
        desc="공식 오디오는 EXO - Topic 채널에 올라와 있어요. 겨울 시즌송의 경쾌한 리듬을 그대로 들을 수 있습니다.",
        keywords="EXO 엑소 첫눈 TheFirstSnow 눈오는날 겨울 시즌송",
    ),
    item(
        id="music_snow_jungseunghwan", cat="music", catLabel="🎵 뮤직", era="classic",
        tier="❄️ 눈 오는 날",
        badges=[{"text": "눈 오는 날 플레이리스트", "cls": "free"}, {"text": "아이유 작사", "cls": "cat"}],
        title="정승환 — 눈사람 (The Snowman) (눈 오는 날)",
        hook="아이유가 작사한 겨울 발라드 · 안테나 공식 뮤직비디오",
        place="주요 음원사이트 · 공식 유튜브(안테나 Antenna)",
        scheduleTag="눈 오는 날 · 겨울 밤 발라드",
        chips=["snow"],
        meta1Label="아티스트", meta1Val="정승환",
        meta2Label="곡·앨범", meta2Val="눈사람 · 정규 1집 선공개 (2018-02-06)",
        meta3Label="작사·작곡", meta3Val="작사 아이유 · 작곡 김제휘",
        meta4Label="공식 채널", meta4Val="안테나 Antenna 공식 유튜브",
        story="눈이 녹으면 사라지는 눈사람처럼, 정승환의 발라드 '눈사람'이에요. 조용히 멀어져 가는 마음을 그린 곡으로, 2018년 2월 공개한 정규 1집 선공개곡이자 아이유가 작사하고 김제휘가 작곡했습니다. 눈 오는 겨울 밤에 가만히 듣기 좋아요. 아이유가 쓴 가사라고 생각하고 들으면 또 다른 맛이 나요.",
        desc="뮤직비디오는 안테나 공식 유튜브 채널에 올라와 있습니다. 눈 내리는 밤, 이어폰 끼고 천천히 감상해 보시길.",
        keywords="정승환 눈사람 TheSnowman 아이유 겨울 발라드 눈오는날",
    ),
    item(
        id="music_snow_iu", cat="music", catLabel="🎵 뮤직", era="classic",
        tier="❄️ 눈 오는 날",
        badges=[{"text": "눈 오는 날 플레이리스트", "cls": "free"}, {"text": "겨울 시즌송", "cls": "cat"}],
        title="아이유 — 미리 메리 크리스마스 (눈 오는 날)",
        hook="크리스마스를 앞둔 설렘을 담은 아이유의 겨울 앨범 수록곡 · 2010 발매",
        place="주요 음원사이트 · 공식 유튜브(IU - Topic)",
        scheduleTag="눈 오는 날 · 크리스마스 시즌송",
        chips=["snow"],
        meta1Label="아티스트", meta1Val="아이유(IU) · 천둥(MBLAQ) 피처링",
        meta2Label="곡·앨범", meta2Val="미리 메리 크리스마스 · 미니앨범 'REAL' (2010-12-09)",
        meta3Label="발매", meta3Val="2010-12-09 · 카카오엔터테인먼트",
        meta4Label="공식 채널", meta4Val="IU - Topic 공식 오디오",
        story="크리스마스 전에 마음을 먼저 전하고 싶을 때 듣는 곡이에요. 아이유의 경쾌한 겨울곡 '미리 메리 크리스마스'예요. 2010년 12월 미니앨범 'REAL'에 실린 곡으로 MBLAQ 천둥이 피처링을 맡았고, 크리스마스를 앞둔 겨울마다 차트에 다시 오르니 시즌마다 꺼내 듣기 좋습니다. 12월이 되면 자연스럽게 입에 붙는 멜로디가 매력이에요.",
        desc="공식 오디오는 IU - Topic 채널에 올라와 있습니다. 겨울마다 다시 듣게 되는 시즌송을 바로 재생해 보세요.",
        keywords="아이유 IU 미리메리크리스마스 MerryChristmasAhead 겨울 눈오는날 크리스마스",
    ),
    item(
        id="music_drive_bol4", cat="music", catLabel="🎵 뮤직", era="classic",
        tier="🌙 드라이브·야간",
        badges=[{"text": "드라이브·야간 플레이리스트", "cls": "free"}, {"text": "2016 발매", "cls": "cat"}],
        title="볼빨간사춘기 — 우주를 줄게 (드라이브·야간)",
        hook="밤길 드라이브에 어울리는 청량한 어쿠스틱 · 원곡 뮤직비디오",
        place="주요 음원사이트 · 공식 유튜브(SUPER SOUND Bugs!)",
        scheduleTag="드라이브·야간 · 밤길에 듣기 좋은 어쿠스틱",
        chips=["drive"],
        meta1Label="아티스트", meta1Val="볼빨간사춘기(BOL4)",
        meta2Label="곡·앨범", meta2Val="우주를 줄게 · 정규 1집 'RED PLANET' (2016-08-29)",
        meta3Label="발매", meta3Val="2016-08-29 · Shofar Music",
        meta4Label="공식 채널", meta4Val="SUPER SOUND Bugs! 공식 유튜브",
        story="밤길 드라이브엔 이 노래죠. 별이 쏟아지는 밤길에 창문을 열고 달리고 싶어지는 청량한 어쿠스틱 곡이에요. 볼빨간사춘기가 2016년 정규 1집 'RED PLANET'의 타이틀곡으로 내놓았고, 밝은 기타와 보컬이 야간 드라이브에 잘 어울립니다. 밤에 가볍게 틀어 두기 좋아요. 한강 다리 건널 때 이 곡이 나오면 자동으로 속도가 살짝 올라갑니다.",
        desc="뮤직비디오는 SUPER SOUND Bugs! 공식 유튜브 채널에서 볼 수 있어요. 밤길 드라이브에 얹어 듣기 좋은 곡입니다. 창문 열고 틀면 더 좋아요.",
        keywords="볼빨간사춘기 BOL4 우주를줄게 드라이브 야간 플레이리스트",
    ),
    item(
        id="kusuriya_movie", cat="anime", catLabel="🎬 애니", era="new",
        svg="kusuriya", tier="🔥 국내 1월 20일 개봉 확정",
        badges=[{"text": "국내 2027-01-20", "cls": "hot"}, {"text": "일본 145만 돌파", "cls": "free"}],
        title="극장판 약사의 혼잣말: 망비의 비보 — 1월 20일 국내 개봉 확정, 요네즈 켄시 OST",
        hook="국내 2027-01-20 개봉 확정 · 일본 12/11 개봉 10일 만에 145만 명 · 주제가 요네즈 켄시 'Harugatomori — When Spring Glows'",
        place="극장 (국내 2027-01-20 개봉)",
        scheduleTag="국내 2027-01-20(수) 개봉 · 일본 12/11 개봉 · 119분",
        meta1Label="원작", meta1Val="일향하",
        meta2Label="국내 개봉", meta2Val="2027-01-20 · 수입 에스엠지홀딩스",
        meta3Label="주제가", meta3Val="요네즈 켄시 'Harugatomori — When Spring Glows' · 성우 유키 아오이·오오츠카 타케오",
        story="\"약사와 가면 쓴 미남이 이번엔 물 위의 도시로!\" 후궁을 떠난 두 사람이 보물의 주인과 시신의 비밀을 따라가는 극장판 '약사의 혼잣말: 망비의 비보'예요. TV 애니 '약사의 혼잣말' 첫 극장판이자 원작자 일향하가 직접 쓴 신작 오리지널 스토리로, 2027년 1월 20일 국내 개봉이 확정됐습니다. 본편을 재미있게 봤다면 극장에서 이어 볼 만하죠. 다만 러닝타임이 짧지 않으니 시간은 넉넉히 잡아 두세요.",
        desc="수입은 에스엠지홀딩스, 배급은 NEW가 맡았고, 메인 테마는 요네즈 켄시가 쓴 'Harugatomori — When Spring Glows'예요. 12월 22일 국내 개봉 확정과 함께 메인 포스터·메인 예고편이 공개됐습니다. 일본에서는 12월 11일 개봉해 열흘 만에 145만 명을 모았고 상영 시간은 119분이에요. 5년 전 숨진 중급비 루오칭의 마지막 소원에서 시작해 남쪽 수상도시로 향하는 이야기입니다.",
        blogUrl=BLOG + "12",
    ),
    item(
        id="dune3", cat="movie", catLabel="🍿 영화", era="new",
        svg="dune3", tier="👑 연말 최대작",
        badges=[{"text": "12/22 누적 65만", "cls": "hot"}, {"text": "박스오피스 2위", "cls": "cat"}],
        title="듄: 파트 3 — 누적 65만 돌파(12/22), 박스오피스 2위",
        hook="12/22 기준 누적 650,186명 · 개봉 첫 주 주간 54만 6,155명 · IMAX 3주 독점 · 150분 7초",
        place="극장 (IMAX · 4DX)",
        scheduleTag="12/16(수) 개봉 · 150분 · 상영 중",
        meta1Label="감독/주연", meta1Val="드니 빌뇌브 · 티모테 샬라메",
        meta2Label="러닝타임", meta2Val="150분 7초 · 12세",
        meta3Label="12/22 성적", meta3Val="누적 650,186명 (2위, KOBIS 12/22 집계)",
        story="\"황제가 된 폴, 그러나 예언은 그를 폭군으로 몰아갑니다.\" 드니 빌뇌브 감독이 마무리하는 '듄: 파트 3'는 12월 16일 한국에서 세계 최초로 개봉해 12월 22일 누적 65만 명을 넘기며 흥행 2위를 달리고 있어요. 사막의 예언과 가장 사랑한 사람 사이에서 흔들리는 폴의 이야기이니, 아직 안 봤다면 큰 화면으로 볼 가치가 충분합니다. 150분이 넘는 러닝타임과 어두운 전개는 호불호가 갈릴 수 있어요.",
        desc="영진위 12/17 집계를 보면 개봉 첫날 10만 5,243명, 12월 17일(목) 하루 73,529명을 더해 누적 181,918명, 매출 점유율 17.8%로 박스오피스 2위예요. 989개 스크린에서 3,076회 상영했고, 그날 극장가 전체 관객 47만 5,912명 가운데 듄과 둠스데이가 95%를 가져갔습니다. 티모테 샬라메·젠데이아·로버트 패틴슨·플로렌스 퓨·안야 테일러 조이·하비에르 바르뎀·제이슨 모모아가 나오고 150분 7초·12세 관람가예요. 65mm 촬영에 150분 중 71분이 확장 화면비이고, 워너–IMAX 3주 독점이라 국내 아이맥스는 2027년 1월 초까지 듄 몫입니다. 12월 22일에도 누적 650,186명으로 박스오피스 2위를 지켰습니다(영진위 12/22 집계).",
        blogUrl=BLOG + "32",
    ),
    item(
        id="doomsday", cat="movie", catLabel="🍿 영화", era="new",
        svg="doomsday", tier="🔥 박스오피스 1위",
        badges=[{"text": "12/22 누적 311만", "cls": "hot"}, {"text": "박스오피스 1위", "cls": "cat"}],
        title="어벤져스: 둠스데이 — 누적 311만 돌파, 박스오피스 1위",
        hook="12/22 기준 누적 3,117,344명 · 12/21 하루 18만 4,919명으로 6일 연속 1위 · 149분 36초 · 12세",
        place="극장 (인피니티 비전·4DX·스크린X)",
        scheduleTag="12/16(수) 개봉 · 149분 · 상영 중",
        meta1Label="감독/주연", meta1Val="루소 형제 · 로버트 다우니 주니어",
        meta2Label="러닝타임", meta2Val="149분 36초 · 12세",
        meta3Label="12/22 성적", meta3Val="누적 3,117,344명 (1위, KOBIS 12/22 집계)",
        story="\"어벤져스·판타스틱4·엑스맨이 한 화면에!\" 여러 세계가 한 점으로 모이고, 오래 영웅이었던 얼굴이 재앙의 얼굴로 돌아오는 '어벤져스: 둠스데이'예요. 12월 16일 개봉해 일주일 만에 누적 300만을 넘기며 박스오피스 1위를 달리고 있으니, 연말 극장 대작을 놓치고 싶지 않다면 서두르는 게 좋습니다.",
        desc="개봉 전 예매량만 167만 6천 장으로, '엔드게임'에 이어 역대 두 번째 규모였습니다. 로버트 다우니 주니어가 닥터 둠을 맡고 크리스 에번스·크리스 헴스워스가 돌아온 작품은 149분 36초·12세 관람가이고, 듄이 아이맥스를 선점한 탓에 국내에서는 인피니티 비전·돌비·4DX·스크린X로 상영했죠. 첫날 67만 6,499명으로 1위에 올랐고, 12월 17일(목)에도 하루 375,241명(매출 점유율 77.2%)을 모아 이틀 만에 누적 105만 2,635명을 돌파했어요(영진위 12/17 집계). 2,409개 스크린에서 9,558회를 걸었고, 2위 듄: 파트 3와의 일일 격차는 30만 명이 넘었습니다. 12월 21일에는 하루 18만 4,919명을 더해 6일 연속 1위를 지켰고, 12월 22일에는 누적 311만 7,344명(영진위 12/22 집계)으로 300만 고지를 밟았습니다.",
        blogUrl=BLOG + "32",
    ),
    item(
        id="second_signal", cat="drama", catLabel="📺 드라마", era="new",
        svg="second_signal", tier="👑 최고 기대작",
        badges=[{"text": "8회 12/28", "cls": "hot"}, {"text": "8부작", "cls": "cat"}],
        title="두번째 시그널 — 무전기가 다시 울린다",
        hook="이제훈·김혜수 귀환 · 월·화 22:00, 5회 6.0% 자체 최고",
        place="tvN · 티빙",
        scheduleTag="12/7 첫방 · 월화 22:00 · 8회(최종) 12/28",
        meta1Label="편성/회차", meta1Val="tvN 월·화 22:00 · 8부작",
        meta2Label="출연", meta2Val="이제훈 · 김혜수 · 조진웅 · 안재홍",
        meta3Label="다음 회", meta3Val="8회(최종) 12/28(월) 22:00 · 편성 계산",
        story="\"11시 23분, 또 그 무전기가 울렸어요.\" 다른 시간을 사는 형사와 프로파일러가 같은 진범을 쫓는 이야기, tvN '두번째 시그널'이에요. 2016년 '시그널' 이후 10년 만에 돌아온 후속작으로, 12월 28일 8회(마지막회) 방영을 끝으로 막을 내렸습니다. 이제 몰아 보기 딱 좋은 때죠. 전작을 안 보셨다면 1기부터 정주행하는 쪽이 훨씬 재미있습니다.",
        desc="8회는 12월 28일(월) 밤 10시에 방영됐고, 다시보기는 티빙에서 볼 수 있어요. 12월 7일 첫 방송에서는 1·2회를 연달아 내보냈고, 12월 15일 방송된 5회는 전국 6.0%(닐슨, 보도 기준)로 자체 최고를 세웠습니다. 6회는 12월 21일 밤 10시, 7회는 12월 22일 밤 10시에 공개됐어요.",
    ),
    item(
        id="sacred_jewel", cat="drama", catLabel="📺 드라마", era="new",
        svg="sacred_jewel", tier="👍 사극 강추",
        badges=[{"text": "12/27 8회 22:30", "cls": "hot"}, {"text": "14부작", "cls": "cat"}],
        title="신의 구슬 — 1258년 고려, 보주 호송대",
        hook="안보현·이성민 사극 · 12/27(일) 8회 22:30 · 토 22:40 / 일 22:30, 쿠팡플레이 동시 공개",
        place="JTBC · 쿠팡플레이",
        scheduleTag="12/5 첫방 · 토 22:40 / 일 22:30 · 7회 12/26 방영 · 8회 12/27 22:30",
        meta1Label="편성/회차", meta1Val="JTBC 토 22:40 / 일 22:30 · 14부작",
        meta2Label="출연", meta2Val="안보현 · 이성민 · 수현 · 하윤경",
        meta3Label="최근 회차", meta3Val="8회 12/27(일) 22:30 (7회는 12/26 방영)",
        story="\"서로 다른 조직의 두 사내와 황녀가 같은 배에 올랐다!\" 30년 전쟁이 끝난 고려, 나라를 살릴 성물을 옮기는 배 위에서 두 사내와 황녀가 같은 방향을 보게 되는 액션 멜로 사극 '신의 구슬'이에요. 12월 27일 8회가 방영됐으니 사극을 좋아한다면 시작해 볼 만합니다. 토일 저녁 편성이라 본방을 놓치기 쉽다면 쿠팡플레이 다시보기를 활용하세요.",
        desc="6회는 12월 20일, 7회는 12월 26일(토) 22:40, 8회는 12월 27일(일) 22:30에 방영됐습니다. JTBC 토 22:40·일 22:30 방송이고 쿠팡플레이 동시 공개와 독점 다시보기, 해외는 아마존 프라임 비디오예요. 1258년 고려를 무대로 관음보주 호송대와 그들을 구하려는 황녀의 여정을 그린 14부작이고, 안보현(백결)·이성민(최구)·수현(경화궁주 왕희)·하윤경(걸승)·윤균상이 출연합니다.",
    ),
    item(
        id="love_actually", cat="movie", catLabel="🍿 영화", era="new",
        svg="loveactually", tier="🎄 12/23 재개봉",
        badges=[{"text": "12/23 재개봉", "cls": "hot"}, {"text": "씨네큐 시리즈 티켓", "cls": "free"}],
        title="러브 액츄얼리 재개봉 12월 23일 — 씨네큐 시리즈 티켓, GV·팝업은 20일 마감",
        hook="12월 23일 재개봉 · 씨네큐 신도림은 시리즈 티켓 특전, CGV왕십리 GV·삼청동 팝업은 20일 마감",
        place="전국 극장 · CGV왕십리 · 씨네큐 신도림",
        scheduleTag="12/23(수) 재개봉 · 130분 · 15세",
        meta1Label="재개봉", meta1Val="2026-12-23(수) · 130분 · 15세",
        meta2Label="스페셜 GV", meta2Val="12/20(일) 16:00 CGV왕십리 · 원소윤·최다은 PD (종료)",
        meta3Label="재개봉 특전", meta3Val="씨네큐 신도림 시리즈 티켓(~소진) · CGV 용산·여의도 굿즈패키지 12/19~20",
        story="\"크리스마스엔 역시 이 영화죠.\" 리처드 커티스 감독의 2003년 원작이 12월 23일 전국 극장에서 다시 돌아옵니다. 크리스마스를 앞둔 런던에서 열 가지 사랑이 하나의 밤으로 이어지는 로맨틱 코미디인데, 연말마다 꺼내 보는 팬이라면 한 번 더 챙길 만하죠. 스케치북에 적은 고백처럼 말하지 못한 마음이 먼저 말을 걸어오는 영화예요.",
        desc="개봉일인 12/23부터 씨네큐 신도림에서 시리즈 티켓을 소진 시까지 선착순으로 줍니다. 그 전인 12월 20일(일) 오후 4시 CGV왕십리에서는 코미디언 원소윤·SBS 라디오 최다은 PD가 함께하는 스페셜 GV가 열렸고, CGV 용산아이파크몰·여의도 굿즈패키지 상영회(12월 19~20일)와 삼청동 팝업스토어(평일 14~20시·주말 11~18시, 12월 20일까지)는 20일로 막을 내렸어요. 상영 시간은 130분·15세이고 휴 그랜트·리암 니슨·콜린 퍼스·엠마 톰슨·키이라 나이틀리가 출연합니다.",
        blogUrl=BLOG,
    ),
    item(
        id="gift_drama", cat="drama", catLabel="📺 드라마", era="new",
        svg="gift_drama", tier="🔥 본방사수",
        badges=[{"text": "12/27 8회 21:10", "cls": "hot"}, {"text": "12부작", "cls": "cat"}],
        title="기프트 — 전국 꼴찌 야구부의 한 시즌",
        hook="김우빈, 선수 재능이 등급으로 보이는 야구부 감독으로 · 12부작 토·일 21:10 · 12/27(일) 8회 21:10",
        place="tvN · 티빙 · 넷플릭스",
        scheduleTag="12/5 첫방 · 토일 21:10 · 7회 12/26 방영 · 12/27(일) 8회 21:10",
        meta1Label="편성/회차", meta1Val="tvN 토·일 21:10 · 12부작",
        meta2Label="출연", meta2Val="김우빈 · 서은수 · 차빈 · 한시현",
        meta3Label="최근 회차", meta3Val="8회 12/27(일) 21:10 (7회는 12/26 방영)",
        story="\"재능이 숫자로 보이는 감독, 꼴찌 야구부를 맡다!\" 공 하나에 인생이 걸린 아이들과, 사람의 재능이 숫자로 보이기 시작한 김우빈표 감독이 만나는 '기프트'예요. 꼴찌를 1등으로 만드는 대신 자기 안의 규칙부터 무너지는 이야기로, 12월 27일 8회가 방영됐고 결방이 없으면 2027년 1월 10일에 종영합니다. 김우빈의 새 연기를 보고 싶었다면 지금부터 따라가도 늦지 않아요.",
        desc="방송 일정은 5회 12/19(토) 21:10, 6회 12/20, 7회 12/26(토) 21:10, 8회 12/27(일) 21:10 순으로 이어졌어요. 4회(12/13)는 전국 7.0%·최고 7.8%(닐슨, 보도 기준)로 자체 최고 기록을 세웠고, 카카오웹툰 원작 12부작입니다. 전 프로야구 투수코치 정민용(김우빈)이 전국 최하위 덕천고 야구부 감독으로 부임하면서 이야기가 출발합니다.",
    ),
    item(
        id="kratea", cat="game", catLabel="🎮 게임", era="new",
        svg="kratea", tier="🔥 개방 중 · 입문 85,500",
        badges=[{"text": "12/21 06:00 개방", "cls": "hot"}, {"text": "적색 아티팩트 10단계", "cls": "free"}],
        title="마비노기 모바일 크라테야 — 12월 21일 6시 오픈, 입문 85,500",
        hook="시즌3 첫 4인 레이드 · 입문 85,500·어려움 112,000 · 적색 아티팩트(10단계) · 어비스 신규 3구역 동시 개방",
        place="모바일 · PC (마비노기 모바일)",
        scheduleTag="12/21 06:00 크라테야 개방 · 도전! 크라테야 ~2027-01-14 05:59",
        meta1Label="개방", meta1Val="2026-12-21 06:00 · 입문·어려움 (매우 어려움 2027년 1월)",
        meta2Label="입장 조건", meta2Val="입문 전투력 85,500(권장 90,000)·마도 저항 2,000 / 어려움 112,000(118,000)·2,900",
        meta3Label="주요 보상", meta3Val="적색 아티팩트(10단계) · 금빛 영광의 휘장 조각 · 어스름불(10단계)",
        story="\"시즌3 첫 4인 레이드, 불과 검의 화신이 왔다!\" 불과 검을 다루는 전투의 화신 '크라테야'가 시즌 첫 4인 레이드로 등장했어요. 입문에서 패턴부터 익히고 어려움에서 적색 아티팩트를 노리는 구성이라 복귀 유저도 한 번 도전해 볼 만하죠. 다만 입장 전투력이 입문 85,500·어려움 112,000이라 스펙이 모자라면 패턴을 외우기도 전에 문부터 못 들어갑니다.",
        desc="권장 전투력은 입문 90,000·마도 저항 2,000, 어려움 118,000·2,900이고, 레이드 메뉴는 캐릭터 100레벨부터 열립니다. 12월 21일 오전 6시에 문을 연 마비노기 모바일 시즌3 첫 4인 레이드 '적염의 군주: 크라테야'는 입문·어려움 난이도로 시작했고, 같은 시각 기존 '화이트 서큐버스' 레이드와 어려움 1·30·50회 처치 타이틀은 막을 내렸습니다. 룬다 어비스 신규 3구역(해저에 버려진 신전·환영의 닻·진홍의 요람)과 필드보스 '아에라칸'도 함께 열렸어요. 보상은 적색 아티팩트(10단계)가 어려움 이상 클리어와 고양이 선장 상점에서, 신화 방어구 인챈트 스크롤 '어스름불(10단계)'은 금빛 영광의 휘장 조각 90개로 상점에서 나옵니다. 이벤트 '도전! 크라테야'는 2027년 1월 14일 5시 59분까지고, 룬다 어비스 주간 전리품 3회는 기존·신규 구역이 같이 써요.",
        blogUrl=BLOG + "47",
    ),
    item(
        id="genshin_73", cat="game", catLabel="🎮 게임", era="new",
        svg="genshin73", tier="🔥 진행 중 · 기원 1/5까지",
        badges=[{"text": "12/16 12:00 오픈", "cls": "hot"}, {"text": "원석 600", "cls": "free"}],
        title="원신 7.3 「그녀가 사랑한 세상」 — 12월 16일 업데이트",
        hook="아나스타샤·다니카 전반 기원 열림, 점검·문제 수정 원석 600개",
        place="PC · 모바일 · PS5 · Xbox",
        scheduleTag="12/16 업데이트 · 전반 기원 ~2027-01-05",
        meta1Label="업데이트", meta1Val="2026-12-16 07:00~12:00 점검 (KST)",
        meta2Label="전반 기원", meta2Val="아나스타샤(얼음·활) · 다니카(번개·양손검)",
        meta3Label="후반 기원", meta3Val="1/5 저녁 니콜·바르카 복각",
        story="\"스네즈나야의 얼음 여왕과 궁정 하녀장이 여행자 앞에 섰어요!\" 원신 7.3 「그녀가 사랑한 세상」이 12월 16일 낮 12시에 열렸습니다. 티바트에 땅 신성화가 번지는 가운데 정해진 운명에 맞서는 제7장의 마지막 이야기를 다루고, 전반 기원은 2027년 1월 5일 18:59까지 이어져요. 신규 얼굴을 노린다면 남은 기원 기간부터 체크해 두세요.",
        desc="점검 보상 원석 300개와 문제 수정 보상 300개는 우편함에서 12/19 오전 7시까지 수령 가능했어요. 전반 기원은 아나스타샤(얼음·활)·다니카(번개·양손검), 후반 기원은 니콜·바르카 복각으로 구성됩니다. 신규 성유물 「창세의 유물」·「옥빛 하늘 노래」와 상시 보스 불가사리 키메라, 메타트론도 함께 추가됐어요.",
        blogUrl=BLOG + "33",
    ),
    item(
        id="maple_winter", cat="game", catLabel="🎮 게임", era="new",
        svg="maple", tier="✅ 점검 완료",
        badges=[{"text": "12/17 09:00 업데이트 완료", "cls": "hot"}, {"text": "최고 레벨 350", "cls": "cat"}],
        title="메이플스토리 겨울 업데이트 — 12월 17일 점검 완료, 최고 레벨 350",
        hook="최고 레벨 350과 울티마 폴리스, 챌린저스 월드 시즌5가 열려 있어요",
        place="PC",
        scheduleTag="12/17(목) 03:00~09:00 점검",
        meta1Label="점검", meta1Val="2026-12-17 03:00~09:00 (6시간)",
        meta2Label="최고 레벨", meta2Val="300 → 350 · 울티마 폴리스",
        meta3Label="쇼케이스 선물", meta3Val="12/17 점검 후 ~12/30 23:59",
        story="\"300레벨 벽이 열렸다, 이제 350까지!\" 12월 17일 겨울 업데이트로 최고 레벨 350과 새 지역 울티마 폴리스, 챌린저스 월드 시즌5, 겨울 이벤트가 한꺼번에 열렸으니 메이플을 놓고 있었던 분이라면 복귀를 고민해 볼 만했어요. 다만 쇼케이스 선물은 12월 30일에 마감해 이미 받을 수 없습니다.",
        desc="쇼케이스 선물은 훈장 교환권·데미지 스킨·포스터·상급 EXP 2,000·메카베리 입장권 5종이었고, 수령 기간은 12월 30일 23:59까지였습니다. 12월 17일(목) 오전 3시~9시 6시간 전체 월드 점검을 마치고 업데이트가 열렸고, 300레벨 이상 신규 지역 '울티마 폴리스'와 챌린저스 월드 시즌5, 겨울 이벤트 '사막에 눈이 내리면'이 한꺼번에 시작됐어요.",
    ),
    item(
        id="epic_free", cat="game", catLabel="🎮 게임", era="new",
        svg="epic", tier="🔥 진행 중 · 1/5까지",
        badges=[{"text": "12/18 03:00 세일 시작", "cls": "hot"}, {"text": "어워드 투표 ~1/3", "cls": "free"}],
        title="스팀 겨울세일 — 12월 18일 새벽 3시 시작, 18일간",
        hook="1월 5일 새벽 3시까지 · 스팀 어워드 14개 부문+명예의 전당 투표(~1/3)도 함께",
        place="Steam (PC·맥·스팀덱)",
        scheduleTag="12/18 03:00 ~ 2027-01-05 03:00 · 18일",
        meta1Label="세일 기간", meta1Val="2026-12-18 03:00 ~ 2027-01-05 03:00",
        meta2Label="스팀 어워드", meta2Val="12/18 03:00 ~ 2027-01-03 03:00 · 14개 부문+명예의 전당",
        meta3Label="함께 열린 세일", meta3Val="에픽 연말 세일 ~2027-01-08 01:00 · 최대 75%",
        story="\"장바구니 정리할 시간!\" 12월 18일 새벽 3시에 열린 스팀 겨울세일이 2027년 1월 5일 새벽 3시까지 18일간 이어집니다. 세일 기간 동안 2026 스팀 어워드 투표도 함께 열려 있는데, 투표는 1월 3일에 먼저 닫히니 계정이 있다면 미리 던져 두시길 권해요. 세일은 아직 여유가 있어요.",
        desc="이번 10회째를 맞아 '지난 10년 최고의 게임' 명예의 전당이 새로 생겼고, 후보는 위쳐 3·발더스 게이트 3·레드 데드 리뎀션 2·엘든 링·GTA 5입니다. 최고의 게임 후보는 붉은사막, 포르자 호라이즌 6, 바이오하자드 레퀴엠, 007 퍼스트 라이트, 팬텀 블레이드 제로까지 다섯 편이에요. 투표는 부문별 결선 후보 5개 중 하나를 고르는 14개 부문으로 진행되며, 미화 5달러 이상 결제한 계정 가운데 제한 없는 계정만 투표할 수 있습니다. 1월 3일 새벽 3시에 마감되는 순간 결과도 함께 발표돼요. 에픽 연말 세일은 1월 8일 새벽 1시까지 최대 75%이고, 이미 가진 게임을 빼고 계산하는 번들도 함께 열렸습니다.",
        blogUrl=BLOG + "41",
    ),
    item(
        id="lostark_showcase", cat="game", catLabel="🎮 게임", era="new",
        svg="lostark", tier="🔥 12/23 2부 개막",
        badges=[{"text": "12/23 세이크리아 개방", "cls": "hot"}, {"text": "신규 클래스 트레이서", "cls": "free"}],
        title="로스트아크 '신들의 전쟁' — 12/23 세이크리아 개방, 트레이서 합류",
        hook="쇼케이스 공개 · 2부 개막 12/23, 알데바란의 바다·동료 시스템 · 샤르니에 1/20",
        place="PC",
        scheduleTag="12/23(수) 1차 업데이트 · 샤르니에 1/20 · 니타 카베라 4월",
        meta1Label="업데이트", meta1Val="2026-12-23(수) '신들의 전쟁' 2부 개막",
        meta2Label="신규 대륙·클래스", meta2Val="신성제국 세이크리아 · 신규 클래스 트레이서",
        meta3Label="신규 레이드", meta3Val="그림자 레이드 샤르니에 1/20(4인) · 니타 카베라 4월",
        story="\"로스트아크 '신들의 전쟁' 2부, 12월 23일 개막!\" 에스더의 자리에 서는 모험가의 이야기가 이어집니다. 샨디에게 '진멸'을 물려받은 모험가가 새벽과 황혼이 갈라선 신성제국 세이크리아를 무대로 새 에피소드 '진멸의 주인'과 신규 클래스를 만나요. 12월 23일 한꺼번에 열렸으니 모험가라면 다시 접속할 이유가 제법 많습니다. 사전등록 쿠폰과 윈터 쇼케이스 보상 쿠폰도 2027년 3월까지라 넉넉하니, 계정만 챙겨 두고 천천히 복귀해도 됩니다.",
        desc="사전등록은 23일 정기점검 전까지였고, 사전등록 쿠폰 5종은 23일 점검 뒤부터 2027년 3월 17일까지 등록할 수 있어요. 쇼케이스 감사 쿠폰 '26윈터쇼케이스감사선물'도 2027년 3월 17일 점검 전까지 유효합니다. 12월 19일 윈터 쇼케이스에서 공개된 2부 로드맵을 보면, 신규 해역 '알데바란의 바다'(테마 섬 17개·생명의 숨결·바다 낚시)와 여호크·롱보우·크로스보우 드로우 액션을 쓰는 '트레이서'가 함께 열리고, 노말은 싱글 전용으로 바뀌며 NPC와 4인 파티를 꾸리는 '동료 시스템'이 들어옵니다. 1월 20일에는 4인 그림자 레이드 '접목의 인형사 샤르니에', 4월에는 스페셜 레이드 '니타 카베라', 2027년 여름에는 신 레이드 '크라테르'가 예고돼 있어요.",
    ),
    item(
        id="wuwa_40", cat="game", catLabel="🎮 게임", era="new",
        svg="wuwa40", tier="4.0 업데이트 적용 중 · ~2027-02-02",
        badges=[{"text": "12/22 4.0 업데이트 적용", "cls": "hot"}, {"text": "안나 픽업 중 · 루시엘 1/14", "cls": "free"}],
        title="명조 4.0 — 12/22 업데이트 적용, 신규 5성 안나·루시엘",
        hook="4.0 버전 ~2027-02-02 · 신규 지역 버팔로 산맥·스트라이더 메카슈트 · 안나 픽업 중, 루시엘 1/14",
        place="PC · 모바일 · PS5 · Xbox",
        scheduleTag="12/22(화) 05:00~12:00 점검 후 4.0 오픈 · 2027-02-02까지",
        meta1Label="업데이트", meta1Val="2026-12-22 05:00~12:00 점검 후 4.0 오픈 (사전 다운로드 12/20 11:00 시작)",
        meta2Label="버전 기간", meta2Val="2026-12-22 ~ 2027-02-02",
        meta3Label="신규 5성", meta3Val="안나(용융·증폭기) 12/22~ · 루시엘(회절·권총) 2027-01-14~",
        story="\"명조 4.0, 메카슈트 타고 황야를 달린다!\" 새 공명자와 메카슈트가 메마른 황야를 누비는 4.0 버전, 「저물어 가는 고향, 아물지 않은 상처」예요. 12월 22일 점검 뒤 열려 2027년 2월 2일까지 약 6주간 이어지니, 복귀 유저라면 새 지역 '버팔로 산맥'부터 둘러보세요. 용량이 제법 커서(고품질 HD 기준 PC 약 31GB·모바일 약 20GB) 미리 공간을 비워 두는 게 좋습니다.",
        desc="신규 5성은 22일부터 안나(용융·증폭기), 1월 14일부터 루시엘(회절·권총)이고 전용 무기는 '악몽의 욕망'·'미야오'예요. 사전 다운로드는 12월 20일(일) 11시에 열렸고, 12월 22일(화) 오전 5시~낮 12시 점검을 마치고 4.0이 열렸습니다. 점검 보상으로 별의 소리 300개·결정 용제 2개를 우편함에서 받을 수 있었는데, 22일 새벽 5시 전 캐릭터 생성·우편 개방 조건이었죠. 탑승 장비 '스트라이더 메카슈트'와 조수 임무 제5장 제1막도 함께 열려 있어요.",
    ),
    item(
        id="hsr_48", cat="game", catLabel="🎮 게임", era="new",
        svg="hsr48", tier="4.8 업데이트 적용 중 · 픽업 ~2027-02-01",
        badges=[{"text": "12/23 4.8 업데이트 적용", "cls": "hot"}, {"text": "아스트라 야오 무료 지급", "cls": "free"}],
        title="스타레일 4.8 '필름에서 온 여행객' — 12/23 업데이트, 젠레스 존 제로 콜라보",
        hook="4.8 업데이트 적용 · 엘렌·아스트라 야오 픽업 ~2027-02-01 · 아스트라 야오는 4.8 기간 로그인하면 100% 지급",
        place="PC · 모바일 · PS5",
        scheduleTag="12/23(수) 업데이트 · 픽업 ~2027-02-01",
        meta1Label="업데이트", meta1Val="2026-12-23 · 4.8 '필름에서 온 여행객' 적용 중",
        meta2Label="신규 5성", meta2Val="엘렌(얼음·파멸) · 아스트라 야오(양자·화합)",
        meta3Label="무료 지급", meta3Val="아스트라 야오+육성 재료 (5.0 종료 전까지)",
        story="\"젠레스 존 제로 콜라보, 스타레일에 상륙!\" 4.8 '필름에서 온 여행객'이 개척자 앞에 두 별을 데려왔습니다. 블랙홀과 진령이 뒤섞인 수용소에서 다른 세계의 여행자가 다시 모습을 드러내고, 콜라보로 엘렌과 아스트라 야오가 한정 5성으로 합류했죠. 아스트라 야오는 4.8 기간 로그인만 하면 육성 재료(레벨 60)와 함께 100% 지급되니, 스타레일을 쉬고 있었다면 이번 기회에 다시 들어가 볼 만합니다.",
        desc="이벤트 워프는 2027년 2월 1일까지 열려 있어요. 12월 23일 4.8 업데이트와 함께 합류한 얼음·파멸 엘렌, 양자·화합 아스트라 야오를 뽑을 수 있고, 아스트라 야오는 5.0이 끝나기 전까지 무료로 받으니 수령 기한을 놓치지 마세요. 4.7 픽업은 12월 22일에 종료됐고, 아케론·단항·음월·경원 무료 선택도 4.8 업데이트 전에 마감됐습니다.",
    ),
    item(
        id="poe2", cat="game", catLabel="🎮 게임", era="new",
        img="assets/poe2.png", tier="🔥 지금 강추",
        badges=[{"text": "1.0 정식 출시", "cls": "hot"}, {"text": "완전 무료", "cls": "free"}],
        title="패스 오브 엑자일 2 (PoE2) — 1.0 무료 출시",
        hook="얼리 액세스 끝, 10개 직업·26개 전직과 새 리그가 열렸어요",
        place="PC · PS5 · Xbox",
        scheduleTag="12/12 정식 출시 · 무료",
        meta1Label="출시/상태", meta1Val="12/12 정식 출시 (무료)",
        meta2Label="장르", meta2Val="핵앤슬래시 RPG",
        meta3Label="초보 추천", meta3Val="위치(리치) · 워리어(타이탄)",
        story="\"디아블로 감성, 이제 무료로!\" 악으로 물든 레이클라스트 대륙에 다시 깨어난 타락의 씨앗 — 패스 오브 엑자일 2가 12월 12일 1.0 정식 버전으로 무료 전환됐어요. 수백 가지 스킬 젬을 조합해 내 손으로 쓸어버리는 타격감에 한 번 잡으면 새벽 4시까지 못 끊는다는 그 게임이죠. 10개 직업, 26개 전직에 5·6막과 신규 리그까지 열려 디아블로를 좋아하는 분이라면 한번 붙잡아 볼 만합니다. 이번엔 지갑 열 일이 없으니 부담도 없습니다 ㅎㅎ",
        desc="얼리 액세스를 끝내고 완전 무료로 전환됐어요. 새 리그 이름은 '레이클라스트의 정복자들'이고, 초반 벽에 막히기 싫다면 소환수를 부리는 위치(리치)나 단단한 워리어(타이탄)로 출발하는 편이 가장 수월합니다.",
        blogUrl=BLOG + "24",
    ),
    item(
        id="gear_headset", cat="game", catLabel="🎮 게임", era="new",
        svg="headset", tier="🎧 가성비 추천",
        badges=[{"text": "7.1만 원부터", "cls": "free"}, {"text": "배터리 120시간", "cls": "cat"}],
        title="무선 게이밍 헤드셋 추천 3종",
        hook="7만 1천 원부터, 배터리 120시간까지 — 밤새 파밍하는 사람 기준",
        place="PC · PS5 · 콘솔",
        scheduleTag="12/19 가격 확인 기준",
        meta1Label="최저가", meta1Val="71,310원부터",
        meta2Label="배터리", meta2Val="최대 120시간",
        meta3Label="기준", meta3Val="로켓배송·정품 최저가",
        story="무선 헤드셋은 배터리 시간이 반을 정하는데, 18시간짜리와 120시간짜리는 충전하는 습관부터 달라집니다. 밤새 파밍하는 사람이면 배터리와 무선 지연을 먼저 보고 고르는 게 맞습니다. 세 모델 모두 쿠팡에서 실제로 결제되는 가격으로만 골랐으니, 표에서 마음에 드는 걸 콕 집어 보세요.",
        desc="쿠팡에서 실제로 결제되는 가격 세 개만 비교했어요. 가장 싼 모델은 7.1만 원부터이고, 세 모델의 가격과 스펙은 글에 표로 정리해 뒀으니 결제 전에 한 번 더 확인해 보세요.",
        blogUrl=BLOG + "18",
    ),
    item(
        id="tantara", cat="drama", catLabel="📺 드라마", era="new",
        svg="tantara", tier="✅ 파트3 공개 중 · 22부작 완결",
        badges=[{"text": "파트3 공개 중", "cls": "hot"}, {"text": "16~22화 완결 · 전 회차 청불", "cls": "free"}],
        title="천천히 강렬하게 — 파트3 12월 25일 17시 공개, 22부작 완결",
        hook="노희경 작가·송혜교·공유 · 파트3 16~22화 공개 중 · 매주 금 17:00 통공개 · 전 회차 청불",
        place="넷플릭스",
        scheduleTag="파트2 12/18(금) 17:00 · 파트3 12/25(금) 17:00 · 매주 금 공개",
        meta1Label="공개", meta1Val="파트2 9~15화 12/18(금) · 파트3 16~22화 12/25(금) · 모두 17:00",
        meta2Label="출연", meta2Val="송혜교 · 공유 · 김설현 · 차승원",
        meta3Label="제작", meta3Val="노희경 극본 · 이윤정 연출 · 전 회차 청불",
        story="\"무대 조명이 뜨거울수록 사람 사이는 천천히 타들어 간다.\" 가난을 뚫고 음악판에 발을 들인 여자와 그 꿈을 지키려는 남자의 이야기예요. 1960~80년대 한국 연예계를 그린 노희경 작가·송혜교·공유의 넷플릭스 드라마로, 12월 25일 마지막 파트가 공개되며 22부작이 완결됐습니다. 송혜교의 새 얼굴을 보고 싶었다면 이제 한 번에 몰아 보기 좋겠네요. 다만 전 회차 청소년 관람불가라 가족과 함께 보기는 어렵습니다.",
        desc="넷플릭스에서 파트1(1~8화) 12/11, 파트2(9~15화) 12/18, 파트3(16~22화) 12/25에 세 파트로 나눠 공개했고, 전부 오후 5시에 올라왔어요. 송혜교(민자)·공유(동구)·김설현·차승원·이하늬·나문희가 출연하고, 노희경 작가가 극본을, 이윤정 감독이 연출을 맡았습니다.",
        blogUrl=BLOG + "48",
    ),
    item(
        id="family_plan2", cat="drama", catLabel="📺 드라마", era="new",
        svg="family_plan", tier="🔥 매주 금 20:00",
        badges=[{"text": "12/18 첫 공개", "cls": "hot"}, {"text": "8부작", "cls": "cat"}],
        title="가족계획 시즌2 — 매주 금 저녁 8시, 기억을 고치는 엄마",
        hook="배두나·백윤식이 다시 뭉쳤다 · 쿠팡플레이 8부작, 매주 금 20:00",
        place="쿠팡플레이",
        scheduleTag="12/18(금) 20:00 공개 · 매주 금요일",
        meta1Label="공개", meta1Val="12/18(금) 20:00 · 이후 매주 금 20:00",
        meta2Label="회차", meta2Val="8부작 (보도 기준)",
        meta3Label="출연", meta3Val="배두나 · 백윤식 · 박병은 · 로몬",
        story="\"엄마가 사람의 기억을 마음대로 만질 수 있다면?\" 배두나가 연기하는 기억 편집자 영수와, 그 능력 덕에 한솥밥을 먹게 된 가족들의 이야기예요. 시즌1에서 나쁜 사람들을 상대했듯, 시즌2에서도 정리하는 일은 고스란히 가족에게 되돌아옵니다. 12/18(금) 저녁 8시 공개 뒤 첫 2주는 2회씩, 그다음부터 매주 1회씩 올라오니 쿠팡플레이에서 따라가기 좋아요.",
        desc="매주 금요일 저녁 8시에 공개되고, 시즌1은 6부작이었고 시즌2는 8부작(보도 기준)이에요. 백윤식·박병은·로몬·이수현이 함께합니다.",
        blogUrl=BLOG,
    ),
    item(
        id="your_ground", cat="drama", catLabel="📺 드라마", era="new",
        svg="your_ground", tier="🎄 크리스마스 첫방",
        badges=[{"text": "12/25 첫방", "cls": "hot"}, {"text": "10부작", "cls": "cat"}],
        title="너의 그라운드 — 한효주·공명 야구 로맨스",
        hook="무너진 선수와 전직 변호사 · 금·토 21:50, 크리스마스 첫방",
        place="MBC · Viki",
        scheduleTag="12/25 첫방 · 금토 21:50",
        meta1Label="편성/회차", meta1Val="MBC 금·토 21:50 · 10부작(보도)",
        meta2Label="출연", meta2Val="한효주 · 공명 · 성준 · 김신록",
        meta3Label="첫방", meta3Val="12/25(금)",
        story="\"부상 하나로 커리어가 멈춰 버린 야구선수를, 전직 변호사 출신 에이전트가 다시 그라운드로 끌어올리려 합니다.\" 계약서에 적히지 않은 마음이 야구보다 먼저 흔들리는 MBC 금토드라마 '너의 그라운드'예요. 12월 25일(금) 밤 9시 50분 첫 방송으로 문을 열어 10부작이 이어지니, 배우 조합이 궁금했다면 크리스마스 연휴에 1화부터 챙겨 보시길 권해요.",
        desc="한효주는 전직 변호사 출신 에이전트 서희승을, 공명은 부상으로 멈춘 야구선수 강해환을 맡았어요. 10부작(보도 기준)이고 성준·김신록이 함께하며, 해외 시청은 Viki에서 가능합니다.",
    ),
    item(
        id="goblin_drama", cat="drama", catLabel="📺 드라마", era="classic",
        svg="goblin", tier="👑 인생작 강추",
        badges=[{"text": "🏛️ 추억의 레전드", "cls": "classic"}],
        title="쓸쓸하고 찬란하神 - 도깨비 (2016)",
        hook="겨울만 되면 다시 찾는 레전드 · 공유·김고은, 금·토 20:00 방영작",
        place="티빙(TVING) · 넷플릭스",
        scheduleTag="금·토 20:00 · 16부작(완결)",
        meta1Label="편성/회차", meta1Val="tvN 금·토 20:00 · 총 16부작 (완결)",
        meta2Label="출연 배우", meta2Val="공유 · 김고은 · 이동욱 · 유인나",
        meta3Label="다시보기", meta3Val="티빙 · 넷플릭스 스트리밍",
        story="\"눈이 오면 또 1화부터 트는 그 드라마.\" 가슴에 검을 꽂은 939살 도깨비가 불멸을 끝내려면 인간 신부가 필요합니다. 검을 뽑아 줄 수 있는 유일한 소녀를 만나고, 저승사자까지 끼어든 기묘한 동거가 시작되는 2016년 tvN 드라마 '도깨비'예요. 날이 추워지면 습관처럼 다시 트는 겨울 인생작이죠. 아직 안 봤다면 주말 밤에 시작해 볼 만합니다.",
        desc="김은숙 작가 특유의 티키타카에 에일리·크러쉬 OST까지, 지금 다시 봐도 하나도 촌스럽지 않아요. 주말 저녁 20시 tvN 편성으로 만날 수 있습니다.",
    ),
    item(
        id="signal_drama", cat="drama", catLabel="📺 드라마", era="classic",
        svg="signal", tier="👑 역대급 강추",
        badges=[{"text": "🏛️ 추억의 레전드", "cls": "classic"}, {"text": "후속작 종영", "cls": "hot"}],
        title="시그널 (2016) — 한국 수사물 끝판왕",
        hook="무전기 하나로 이어진 과거와 현재 · 금·토 20:30 · 후속작은 12월 28일 종영",
        place="티빙(TVING) · 넷플릭스",
        scheduleTag="금·토 20:30 · 16부작(완결)",
        meta1Label="편성/회차", meta1Val="tvN 금·토 20:30 · 총 16부작 (완결)",
        meta2Label="출연 배우", meta2Val="이제훈 · 김혜수 · 조진웅",
        meta3Label="정주행 팁", meta3Val="후속작 본 뒤 1기부터",
        story="\"1989년의 형사가 무전기 너머로 부른다, 밤 11시 23분.\" 현재의 프로파일러와 과거의 형사가 힘을 합쳐 미제 사건의 진범을 쫓는 2016년 tvN 드라마 '시그널'이에요. 시간이 지나도 한국 드라마 명작 TOP 3에서 빠지지 않는 작품입니다. 아직 안 봤다면 후속작 '두번째 시그널'이 끝난 지금이 1기부터 정주행하기 딱 좋은 때죠.",
        desc="후속작은 12월 28일 8회를 끝으로 막을 내렸고, 다시보기는 티빙에서 볼 수 있습니다. 실제 미제 사건을 모티브로 한 촘촘한 각본과 배우들의 명연기, '과거는 바뀔 수 있습니다'라는 대사까지 아직도 회자되는 작품이에요.",
    ),
    item(
        id="cross2", cat="movie", catLabel="🍿 영화", era="new",
        svg="cross2", tier="👍 크리스마스 추천",
        badges=[{"text": "12/25 넷플릭스", "cls": "hot"}, {"text": "113분 · 15세", "cls": "cat"}],
        title="크로스 2 — 12월 25일 넷플릭스, 113분 액션",
        hook="황정민·염정아 부부 귀환, 이번엔 국보 문화재 환수 작전",
        place="넷플릭스",
        scheduleTag="12/25(금) 공개 · 113분 · 15세",
        meta1Label="감독/출연", meta1Val="이명훈 · 황정민 · 염정아",
        meta2Label="함께", meta2Val="정만식 · 윤경호 · 임성재 · 차인표 · 김국희",
        meta3Label="전편", meta3Val="크로스 (2024) · 100분",
        story="\"부부가 국보급 문화재를 지킨다, 그게 작전이다!\" 2024년 '크로스'의 속편 '크로스 2'는 주부인 척 살던 특수요원과 강력범죄수사대 에이스 부부가 다시 뭉친 액션물이에요. 문화재가 사라진 밤을 그린 113분짜리로, 12월 25일 크리스마스에 넷플릭스에서 전 세계 동시 공개됐습니다. 극장 나들이 대신 집에서 가볍게 볼 액션을 찾는다면 추천할 만합니다.",
        desc="전편은 2024년 8월 9일 공개된 100분짜리로 넷플릭스에 올라 있고, 이번 속편은 극장 개봉 없이 넷플릭스 단독으로 15세 이상 관람가에 공개됐어요. 황정민(강무)·염정아(미선) 부부가 국보급 문화재의 해외 유출을 막는 작전에 뛰어들고, 정만식·윤경호·임성재·차인표·김국희가 함께했습니다.",
    ),
    item(
        id="hope_movie", cat="movie", catLabel="🍿 영화", era="new",
        svg="hope", tier="👑 안방 개봉",
        badges=[{"text": "넷플릭스 공개", "cls": "hot"}, {"text": "청룡 최우수작품", "cls": "classic"}],
        title="호프 — 나홍진, 안방으로 온다",
        hook="극장 460만 관객, 12월 9일 넷플릭스 공개 · 156분",
        place="넷플릭스",
        scheduleTag="12/9 공개 · 156분 · 15세",
        meta1Label="감독/출연", meta1Val="나홍진 · 황정민 · 조인성 · 정호연",
        meta2Label="러닝타임", meta2Val="156분 · 15세",
        meta3Label="수상", meta3Val="제47회 청룡 최우수작품상",
        story="\"총을 든 사람과 총이 없는 사람, 누가 더 무서울까?\" 산불이 난 밤 통신이 끊긴 마을에 호랑이가 내려왔다는 소문이 돕니다. 나홍진 감독의 SF 스릴러 '호프'로, 7월 15일 개봉해 460만 관객을 넘긴 작품이 12월 9일 넷플릭스에 올라왔어요. 극장에서 못 봤다면 안방에서 이어 볼 만하죠. 칸 경쟁 부문에 초청되고 청룡 최우수작품상까지 받은 작품이라 부담 없이 눌러도 되는 선택지입니다.",
        desc="배경은 비무장지대 인근의 가상 마을 호포항이고, 황정민(범석)·조인성(성기)·정호연(성애)에 테일러 러셀·알리시아 비칸데르·마이클 패스벤더가 합류했어요. 캐스팅만 봐도 묵직한 무게감이 느껴집니다.",
    ),
    item(
        id="cgv_perk", cat="movie", catLabel="🍿 영화", era="new",
        svg="cinema", tier="🎟️ 꿀팁 강추",
        badges=[{"text": "관람 당일만", "cls": "hot"}, {"text": "6곳 온라인", "cls": "free"}],
        title="CGV 특전 받는법 — 재고 확인부터 5단계",
        hook="영화 끝난 뒤 매표소에서! 용산·왕십리 등 6곳은 앱 온라인 신청만",
        place="CGV 전국 (6곳 온라인)",
        scheduleTag="관람 당일 · 종료 시각 이후",
        meta1Label="지급 기준", meta1Val="티켓 종료 시각 이후 · 당일만",
        meta2Label="수량", meta2Val="1좌석 1개 · 1회차 최대 8개",
        meta3Label="재고 확인", meta3Val="CGV앱 → 경품현황",
        story="\"티켓의 상영 종료 시각, 그때가 특전 받으러 가는 신호예요.\" 영화가 끝난 뒤 매표소로 향하는 5분이 특전을 가릅니다. CGV 특전은 관람 당일, 티켓에 적힌 상영 종료 시각이 지난 뒤 매표소에서 받기 때문에 다음 날에 가면 소용없어요. 영화 보러 갔으면 특전부터 챙기시길 권합니다.",
        desc="용산아이파크몰·영등포타임스퀘어·왕십리·울산삼산·천안터미널·대구 6곳은 현장 수령 대신 앱 온라인 선착순 신청에 붙어야 받을 수 있어요. 4DX·SCREENX 전용 포스터처럼 상영관 조건이 붙는 특전도 있습니다. 극장별 재고는 CGV 앱에서 미리 확인하면 헛걸음이 없어요.",
        blogUrl=BLOG + "26",
    ),
    item(
        id="interstellar_movie", cat="movie", catLabel="🍿 영화", era="classic",
        svg="interstellar", tier="👑 인생영화 강추",
        badges=[{"text": "🏛️ 인생 명작", "cls": "classic"}],
        title="인터스텔라 (Interstellar, 2014)",
        hook="우주 SF의 정점! IMAX 재개봉 때마다 매진되는 크리스토퍼 놀란 명작",
        place="넷플릭스 · 쿠팡플레이",
        scheduleTag="169분 · IMAX 재개봉",
        meta1Label="주연 배우", meta1Val="매튜 맥커너히 · 앤 해서웨이",
        meta2Label="감독/음악", meta2Val="크리스토퍼 놀란 · 한스 짐머",
        meta3Label="러닝/쿠키", meta3Val="169분 · 쿠키 없음",
        story="\"식량이 사라져 가는 지구를 떠나, 딸을 살릴 답을 우주에서 찾는다.\" 한스 짐머의 웅장한 파이프 오르간과 블랙홀·상대성 이론을 스크린에 펼쳐낸 크리스토퍼 놀란의 '인터스텔라'예요. 딸을 살리기 위해 우주로 떠난 아빠가 '1시간이 지구의 7년'이 되는 행성에 발을 들이는 이야기죠. 개봉 10년이 훌쩍 넘었지만 겨울마다 다시 꺼내 보고 싶어지는 영화 1순위입니다. 아직 안 봤다면 주말 밤에 한번 틀어 보시길 권합니다.",
        desc="2014년 작품이고, 크리스토퍼 놀란 감독이 연출을 맡았으며 매튜 맥커너히·앤 해서웨이·제시카 차스테인이 출연합니다. 169분 러닝타임에 쿠키 영상은 없어요.",
    ),
    item(
        id="angels_egg", cat="anime", catLabel="🎬 애니", era="new",
        svg="angelsegg", tier="🎄 연말 극장 기대",
        badges=[{"text": "12/30 국내 첫 개봉", "cls": "hot"}, {"text": "41년 만의 첫 극장 개봉", "cls": "free"}],
        title="천사의 알 4K — 12월 30일 국내 첫 극장 개봉",
        hook="오시이 마모루·아마노 요시타카, 41년 만의 첫 극장 개봉 · 71분·12세",
        place="극장 · CGV용산아이파크몰 (GV)",
        scheduleTag="12/30(수) 개봉 · 프리미어 GV 12/23",
        meta1Label="개봉", meta1Val="2026-12-30(수) · 4K 복원판",
        meta2Label="감독/아트", meta2Val="오시이 마모루 · 아마노 요시타카",
        meta3Label="프리미어 GV", meta3Val="12/23(수) 19:40 · CGV용산아이파크몰",
        story="\"비가 그치지 않는 세계, 소녀는 커다란 알을 안고 물에 잠긴 도시를 걷습니다.\" 알 안에 무엇이 들었는지는 아무도 모르는 '공각기동대' 오시이 마모루 감독의 1985년 OVA가 '천사의 알'이에요. 4K 복원판으로 12월 30일 국내 극장에 처음 걸려, 41년 만에 첫 극장 개봉을 맞았습니다. 아마노 요시타카의 아트 디렉션을 큰 화면으로 볼 기회죠.",
        desc="개봉 전인 12월 23일 오후 7시 40분 CGV용산아이파크몰에서는 씨네21 송경원 편집장이 해설을 맡은 프리미어 GV가 열렸어요. 러닝타임은 71분이고 관람 등급은 12세 이상입니다.",
    ),
    item(
        id="changu_movie", cat="anime", catLabel="🎬 애니", era="new",
        svg="changu", tier="👨‍👩‍👧 연말 가족",
        badges=[{"text": "12/3 개봉", "cls": "classic"}, {"text": "전체관람가", "cls": "free"}],
        title="극장판 짱구는 못말려: 기기괴괴! 나의 요괴 바캉스",
        hook="12월 3일 개봉, 100분 · 아이와 같이 보기 좋은 연말 극장 애니",
        place="극장",
        scheduleTag="12/3 개봉 · 100분",
        meta1Label="개봉", meta1Val="2026-12-03",
        meta2Label="러닝타임", meta2Val="100분 · 전체관람가",
        meta3Label="장르", meta3Val="애니메이션 · 코미디",
        story="\"짱구가 겨울에 요괴 세계로?!\" 짱구와 떡잎마을 친구들이 낯선 세계를 무대로 소동을 벌이는 극장판이에요. 12월 3일 개봉한 가족 애니라 연말에 아이와 함께 보기 좋고, 극장가에 가족물이 드문 시기라 상영관 고르기도 수월합니다. 100분 전체관람가이니 부담 없이 들어가도 됩니다.",
        desc="극장판 짱구는 못말려 시리즈의 2026년 작품이고, 상영 시간은 100분·전체관람가예요. 연말 가족 영화로 가볍게 보기 좋습니다.",
    ),
    item(
        id="cyberpunk_nc", cat="anime", catLabel="🎬 애니", era="new",
        svg="cyberpunk", tier="🔥 2027 기대작",
        badges=[{"text": "2027 넷플릭스", "cls": "free"}, {"text": "8편 옴니버스", "cls": "cat"}],
        title="사이버펑크: 나이트 시티 스토리즈",
        hook="엣지러너 2가 아니다, 키아누 리브스가 존니 실버핸드로 귀환",
        place="넷플릭스 (2027)",
        scheduleTag="2027 공개 · 8편",
        meta1Label="공개", meta1Val="2027년",
        meta2Label="구성", meta2Val="8편 옴니버스",
        meta3Label="한국 참여", meta3Val="레드독컬처하우스 · 조영광 감독",
        story="\"전설의 록커보이가 돌아온다!\" TGA 2026에서 처음 모습을 드러낸 넷플릭스 애니메이션으로, 여덟 개의 단편이 나이트 시티를 저마다 다른 각도에서 비추는 옴니버스예요. 그중 한 편에서 존니 실버핸드가 다시 등장하고, '엣지러너 2'와는 다른 8편 구성이라 사이버펑크 2077 팬이라면 2027년 공개를 기다려 볼 만합니다.",
        desc="세계 7개 스튜디오가 나눠 제작했고, 국내에서는 레드독컬처하우스와 조영광 감독이 한 편을 맡았어요. 키아누 리브스는 'The Pen & The Sword' 편에서 존니 실버핸드로 돌아옵니다.",
        blogUrl=BLOG + "21",
    ),
]

PICKS = [
    {"tag": "1월 8일 새벽 1시까지", "tone": "hot", "title": "에픽 무료 페이데이 3", "line": "1~4인 협동 하이스트 FPS · 32,300원 → 0원 · 스팀 47% 복합적 · 한국어 화면·자막 · 7일", "url": BLOG + "41"},
    {"tag": "~1/26까지 사전예약", "tone": "hot", "title": "오딘Q 사전예약", "line": "보상 6종(길들인 말·캐시 호각 선택 상자·골드 50만·강화석 2종·골드 던전 충전권) · 2027-01-26 한·대·일 동시 출시 · 1/12 쇼케이스 · 1/14 캐릭터명 선점", "url": BLOG + "68"},
    {"tag": "1/4 오후 6시 발매 · 정규 6집", "tone": "soon", "title": "아이유 정규 6집 'Unknown Person'", "line": "타이틀곡 'Good girl recipe' · 12곡 전곡 단독 작사·무피처링 · 음원 1/4 18시·실물 1/5 · MV 1/7 0시", "url": BLOG + "71"},
    {"tag": "~1/3까지", "tone": "soon", "title": "명동 해피 메타몽 팝업", "line": "롯데백화점 본점 B1 퍼니즘 · 1/3 마감 · 서울스카이(2/28)보다 먼저 닫혀요", "url": "https://gamebebe.tistory.com/pages/collab-popup-calendar"},
]


# ─────────────── 일정(D-day)·검색 키워드 메타 ───────────────
# eventDate: 카드에 띄울 다음 일정 날짜(YYYY-MM-DD)
# eventEnd : 기간이 있는 일정의 끝 날짜 (없으면 하루짜리)
# eventLabel: 그 일정을 부르는 짧은 이름
# eventOpen : 날짜가 지나도 계속되는 항목(상영 중·공개 중)은 True → '지난 일정'으로 밀지 않는다
EVENTS = {
    # v73 (2027-01-02): 1/2 10:00 공개 블로그 /82 롤 시즌 시작일(랭크 질주·27.1 패치) 카드 신규 추가
    "lol_season_2027_start": ("2027-01-07", "", "27.1 패치·랭크 질주 시작", False),
    # v71 (2027-01-02): 1/1 공개 블로그 4편(/80·/88·/81·/89) 카드 신규 추가
    "skz_run_it_seoul": ("2027-01-02", "2027-01-02", "고척 2일차 공연", False),
    "attamamma_next": ("2027-02-05", "", "다음 편 공개", True),
    "the_twin_drama": ("2027-01-01", "", "넷플릭스 공개", True),
    "jan_2027_games": ("2027-01-15", "2027-01-28", "1월 출시 게임", False),
    "jan_2027_movies": ("2027-01-01", "2027-01-27", "1월 개봉 영화", True),
    "netflix_jan_2027": ("2027-01-05", "2027-01-27", "넷플릭스 1월 신작", False),
    "gwangju_pokemon_fossil": ("2026-12-19", "2027-08-31", "포켓몬 화석 박물관 특별전", False),
    "lol_season3_end": ("2027-01-06", "2027-01-06", "2026 시즌 3 종료", False),
    "nikke_new_year": ("2026-12-31", "2027-01-27", "신년 업데이트·픽업", True),
    # (v63) 12/31 점검·업데이트 당일 기준 — 종료일 1/27(교환 코드), 픽업 1/22
    "harry_potter_drama": ("2026-12-25", "", "1·2화 공개 · 매주 월 10시", True),
    "kratea": ("2026-12-21", "", "크라테야 개방", True),
    "genshin_73": ("2026-12-16", "2027-01-05", "전반 기원", False),
    "black_desert": ("2026-12-25", "2026-12-31", "쿠폰 9종 마감", False),
    "maple_winter": ("2026-12-17", "2026-12-17", "겨울 업데이트", False),
    "gfl2_2nd_coupon": ("2026-12-30", "2026-12-30", "2주년 쿠폰 마감", False),
    "epic_free": ("2026-12-18", "2027-01-05", "스팀 세일", False),
    "mh_outlanders_s1": ("2026-12-25", "2027-02-18", "시즌 1 개막", False),
    "epic_payday3": ("2027-01-01", "2027-01-08", "에픽 무료", False),
    "odinq_prereg": ("2026-12-29", "2027-01-26", "사전예약", False),
    "gukjesijang2": ("2027-01-27", "", "극장 개봉", True),
    "pubg_christmas_dinner": ("2026-12-24", "2026-12-31", "배그 크리스마스 디너", False),
    "lostark_showcase": ("2026-12-23", "", "신들의 전쟁 업데이트", False),
    "wuwa_40": ("2026-12-22", "2027-02-02", "4.0 업데이트", False),
    "hsr_48": ("2026-12-23", "2027-02-01", "4.8 업데이트", False),
    "sll_winter": ("2026-12-27", "", "결승 결과 낙구리방범대 3:1 우승", False),
    "poe2": ("2026-12-12", "", "무료 출시", True),
    "tantara": ("2026-12-25", "", "파트3 공개", True),
    "family_plan2": ("2026-12-25", "", "3·4회 공개", True),
    "gift_drama": ("2026-12-27", "", "8회 방영", False),
    "sacred_jewel": ("2026-12-27", "", "8회 방영", False),
    "second_signal": ("2026-12-28", "", "마지막회", False),
    "your_ground": ("2026-12-25", "", "첫방", True),
    "dune3": ("2026-12-16", "", "극장 개봉", True),
    "doomsday": ("2026-12-16", "", "극장 개봉", True),
    "love_actually": ("2026-12-23", "", "재개봉", True),
    "cross2": ("2026-12-25", "", "넷플릭스 공개", True),
    "hope_movie": ("2026-12-09", "", "넷플릭스 공개", True),
    "spy_family_popup": ("2026-12-16", "2027-01-06", "팝업", False),
    "chiikawa_popup": ("2026-12-17", "", "해피밀 2차", True),
    "jujutsu_exhibition": ("2026-12-04", "2027-02-28", "전시", False),
    "angels_egg": ("2026-12-30", "", "국내 개봉", True),
    "angry_birds_3": ("2026-12-26", "", "4구 키캡 상영회·무대인사", True),
    "changu_movie": ("2026-12-03", "", "개봉", True),
    # v29 팝업·전시·콜라보 카페
    "lotteria_pokemon_train": ("2026-12-23", "", "키링 판매 시작", True),
    "pokemon_metamong_jamsil": ("2026-12-01", "2027-02-28", "팝업", False),
    "pokemon_metamong_myeongdong": ("2026-12-11", "2027-01-03", "팝업", False),
    "pokemon_tree_village": ("2026-12-11", "2027-01-31", "팝업·전시", False),
    "playinthebox_pokemon": ("2026-09-11", "2026-12-31", "팝업", False),
    "shinchan_bakery_jamsil": ("2026-12-23", "2027-02-21", "팝업", False),
    "shinchan_exhibition_seongsu": ("2026-10-17", "2027-01-24", "전시", False),
    "wuwa_ajit_gangnam": ("2026-12-24", "2027-01-10", "팝업", False),
    "neverness_fair_jamsil": ("2026-12-24", "2027-01-17", "팝업", False),
    "rilakkuma_haikyuu_hongdae": ("2026-12-03", "2027-01-13", "팝업·콜라보", False),
    "haikyuu_fair_animate": ("2026-12-24", "2027-01-17", "팝업", False),
    "gbc_cafe_hapjeong": ("2026-11-26", "2027-01-10", "콜라보 카페", False),
    "alien_stage_hongdae_busan": ("2026-12-18", "2027-02-15", "전시·콜라보", False),
    "mygo_cafe_hapjeong_busan": ("2026-12-24", "2027-02-07", "콜라보 카페", False),
    "chiikawa_clinic_yeouido": ("2026-11-27", "2027-01-10", "팝업", False),
    "lovelive_15th_seongsu": ("2026-11-14", "2026-12-31", "전시", False),
    "disney_starlight_seongsu": ("2026-12-08", "2027-01-31", "팝업", False),
    "ganadi_post_yeouido": ("2026-12-15", "2026-12-31", "팝업", False),
    "stranger_things_seongsu": ("2026-12-04", "2027-02-01", "팝업", False),
    "aot_final_busan": ("2026-11-16", "2027-04-04", "전시", False),
    "cookierun_lotteworld": ("2026-11-21", "2027-03-01", "팝업", False),
    "disney_dinto_yeouido": ("2026-12-24", "2026-12-30", "팝업", False),
    # v31 (2026-12-23) 최신 소식·뮤직
    "kusuriya_movie": ("2027-01-20", "", "국내 개봉", False),
    "twisted_wonderland_anime": ("2026-12-23", "2027-02-10", "2화 공개·매주 수요일", False),
    "neverness_1_6": ("2026-12-23", "", "1.6 업데이트", True),
    "drama_uiwon": ("2027-01-16", "", "첫 방송", False),
    "drama_heoking": ("2027-01-25", "", "첫 방송", False),
    "music_iu_unknown_person": ("2027-01-04", "", "정규 6집 발매", False),
    "music_fujiikaze_seoul": ("2027-01-09", "", "내한 공연", False),
    "music_yonezu_tour_seoul": ("2027-01-14", "2027-01-17", "내한 공연", False),
    "music_zb1_fine_control": ("2027-01-18", "", "미니 7집 발매", False),
    "music_yonezu_harugatomori": ("2026-12-14", "", "OST 디지털 발매", True),
}

# 검색에 걸리게 할 별칭·배우·플랫폼 (제목·줄거리에 없는 말만 적는다)
KEYWORDS = {
    "lol_season_2027_start": "롤 시즌 시작일 롤 시즌1 시작일 2027 시즌 1 랭크 질주 Ranked Rush 27.1 패치 1월 6일 1월 7일 배치 1판 아이언 4 아이언 IV MMR 영원한 토큰 45승 15승 영원한 상점 승리의 스킨 변형 스킨 명예 3레벨 용맹의 방패 도벽 타이탄의 화신 LoL 클래식 리그오브레전드",
    "skz_run_it_seoul": "스트레이 키즈 Stray Kids 스키즈 RUN IT SEOUL SPECIAL 고척스카이돔 콘서트 1월 2일 쿠팡플레이 생중계 SR석 R석 S석 NOL 인터파크 월드투어",
    "attamamma_next": "아따맘마 NEXT 아따맘마NEXT 제11화 초참배 모두의 소원 유튜브 무료 신에이동화 키무라 타쿠 킨모쿠세이 사라바 아따맘마 라디오 FM니시도쿄",
    "the_twin_drama": "넷플릭스 더 트윈 The Twin 제이미 도넌 맥켄지 데이비스 니콜라 애덤 리 1인 2역 6부작 노르웨이 트윈 리메이크 스코틀랜드",
    "jan_2027_games": "2027년 1월 출시 게임 1월 출시 게임 2027 신작 무한대 ANANTA 스트레인저 댄 헤븐 메트로이드 래버너스 언틸 던 2 Fate EXTRA Record 위치브룩 트로피코 7 스팀 겨울세일 다이렉트",
    "jan_2027_movies": "2027년1월개봉영화 1월개봉영화 2027년1월개봉예정영화 뽀로로극장판하늘도시대모험 와일드우드 우리는외계인 그랑프리오브유럽 정가네 고딩형사 쥬만지오픈월드 제로AD 트로피 약사의혼잣말망비의비보 블루록 극장판브레드이발소 광야시대 겨울방학영화",
    "netflix_jan_2027": "넷플릭스 1월 신작 넷플릭스 신작 2027년 1월 넷플릭스 공개작 1월 공개 예정작 흑백요리사 시즌3 흑백요리사3 흑백요리사3 공개일 1월5일 삼체 시즌2 삼체2 삼체2 6화 1월14일 푸른 눈의 사무라이 시즌2 푸른 눈2 푸른눈2 1월19일 사카모토 데이즈 시즌2 사카모토2 사카모토 데이즈2 오징어 게임 더 VIP 챌린지 오징어게임 VIP 챌린지 8화 1월27일 원펀맨 시즌3 지니 앤 조지아 시즌4",
    "gwangju_pokemon_fossil": "광주 포켓몬 화석 박물관 광주 포켓몬 국립광주과학관 포켓몬화석박물관 화석 박물관 특별전 광주 가볼만한곳 견고라스 타르보사우루스 암나이트 암모나이트 2027년 8월31일 사전예약 매일 10시",
    "lol_season3_end": "롤 시즌 종료일 롤 시즌3 종료 2026 롤 시즌3 승리의 리븐 랭크 보상 15승 명예 3레벨 롤 랭크 초기화 2027 롤 시즌1 랭크 질주 리그오브레전드 26.24 패치 27.1 패치 승리 크로마 영원석",
    "harry_potter_drama": "해리포터 해리포터드라마 해리포터와마법사의돌 해리포터쿠팡플레이 쿠팡플레이 HBO해리포터 해리포터출연진 해리포터드라마공개일 도미닉맥러플린 해리포터자막 해리포터더빙",
    "kratea": "마비노기모바일 크라테야 적염의군주 적색아티팩트 룬다어비스 아에라칸 어스름불 전투력 마도저항",
    "genshin_73": "원신 겐신 아나스타샤 다니카 기원 가챠",
    "black_desert": "검은사막 쿠폰 검은사막 연말 쿠폰 12월 31일 마감 FINALCOUNTDOWN LOSTCHAPTER BEYONDTHEVEIL AWAKENINGAGENT LIGHTUPNIGHT2026 THEBALLISCOMING FACEWHATREMAINS WHISPERSWITHIN TOMORROWUNFOLDS 26PlayersChoice RADIANTADVENTURE 모험가지원센터 펄어비스",
    "maple_winter": "메이플 메이플스토리 350 울티마 챌린저스",
    "epic_free": "스팀 세일 겨울할인 윈터세일 스팀어워드 어워드 투표 할인",
    "mh_outlanders_s1": "몬스터헌터 아웃랜더스 몬헌 아웃랜더스 시즌1 작일의 하늘 창광의 밤 용암 호수 유미아 비트라나 진오우거 루가 에알다 테오 테스카토르 베로다 융정화 융광종",
    "nikke_new_year": "승리의여신 니케 신년업데이트 대형업데이트 도로시갓데스 도로시 갓데스 스노우화이트 헤비암즈 재모집 1월1일 픽업 12월31일 점검 FAIRYTALESEND 레이드러시 챔피언아레나 신년스텝업 선택확정모집 BONUSRECRUIT 115회 교환코드 DOROTHY2027GIFT MATIS2027GIFT EDEN2027GIFT COUNTERS2027GIFT GODDESS2027GIFT 시프트업 레벨인피니트",
    "gfl2_2nd_coupon": "소녀전선2 소녀전선2쿠폰 소녀전선2 2주년 쿠폰 소녀전선2 망명 교환 코드 리딤코드 2주년쿠폰 일리온포위전 하오플레이 12월30일 쿠폰 BBRSTP86ES",
    "epic_payday3": "에픽 무료게임 페이데이 3 PAYDAY3 Payday 3 스타브리즈 Starbreeze 하이스트 FPS 1~4인 협동 은행 금고 한국어지원 미스터리게임16 홀리데이세일 에픽게임즈",
    "odinq_prereg": "오딘Q 오딘Q 사전예약 오딘Q: 발키리스콜 발키리스콜 오딘Q 출시일 오딘Q 보상 오딘Q 캐릭터명 선점 캐릭터명선점 카카오게임즈 라이온하트 라이온하트 스튜디오 라이온하트스튜디오 신작 MMORPG 사전예약 1월 26일",
    "lostark_showcase": "로아 로스트아크 신들의전쟁 사전등록 세이크리아 트레이서 샤르니에",
    "wuwa_40": "명조 웨이브 안나 루시엘 사전다운로드 점검 보상 버팔로 산맥 스트라이더",
    "hsr_48": "스타레일 붕괴 엘렌 아스트라야오 젠레스",
    "sll_winter": "롤 리그오브레전드 이스포츠 e스포츠 SOOP SLL 윈터 결승 결과 낙구리방범대 교톰사고 우승 스맵 너구리 미르 리퍼 엑스큐트 우승상금",
    "poe2": "패스오브엑자일 피오이2 무료",
    "gear_headset": "게이밍 헤드셋 무선 추천 가성비",
    "tantara": "천천히강렬하게 천천히강렬하게파트3 천천히강렬하게공개일 천천히강렬하게몇부작 넷플릭스 송혜교 공유 노희경",
    "family_plan2": "가족계획 배두나 백윤식 쿠팡플레이",
    "gift_drama": "기프트 김우빈 야구 웹툰 tvN",
    "sacred_jewel": "신의구슬 안보현 이성민 사극 JTBC",
    "second_signal": "두번째시그널 시그널 이제훈 김혜수 조진웅",
    "your_ground": "너의그라운드 한효주 공명 야구 MBC",
    "goblin_drama": "도깨비 공유 김고은 이동욱 겨울",
    "signal_drama": "시그널 이제훈 김혜수 수사물",
    "dune3": "듄 파트3 듄3 티모테 샬라메 젠데이아 아이맥스 IMAX",
    "doomsday": "어벤져스 마블 닥터둠 다우니 아이언맨",
    "love_actually": "러브액츄얼리 크리스마스 팝업 재개봉",
    "cross2": "크로스 황정민 염정아 액션",
    "hope_movie": "호프 나홍진 조인성 정호연",
    "cgv_perk": "CGV 특전 굿즈 포스터 재고",
    "interstellar_movie": "인터스텔라 놀란 한스짐머",
    "spy_family_popup": "스파이패밀리 팝업 합정 부산 애니플러스",
    "chiikawa_popup": "치이카와 먼작귀 맥도날드 우사기 모몽가 카니 시사",
    "jujutsu_exhibition": "주술회전 전시 홍대 덕스 사멸회유",
    "angels_egg": "천사의알 오시이마모루 아마노 4K",
    "angry_birds_3": "앵그리버드3 앵그리버드 더 무비 3 버드 아일랜드를 지켜라 애니메이션 크리스마스영화 롯데시네마 특전 4구 키캡 무대인사 소닉",
    "kusuriya_movie": "약사의혼잣말 극장판 망비 요네즈켄시 Harugatomori 하루가토모리 1월20일 145만",
    "changu_movie": "짱구 극장판 요괴 가족",
    "cyberpunk_nc": "사이버펑크 나이트시티 엣지러너 키아누리브스",
    # v29 팝업·전시·콜라보 카페
    "lotteria_pokemon_train": "롯데리아 포켓몬 열차 키링 피카츄 두리쥐 얼루기 이브이 롯데잇츠",
    "pokemon_metamong_jamsil": "포켓몬 메타몽 해피메타몽 퍼니즘 플레이인더박스 서울스카이 롯데월드타워",
    "pokemon_metamong_myeongdong": "포켓몬 메타몽 해피메타몽 퍼니즘 롯데백화점 본점 명동",
    "pokemon_tree_village": "포켓몬 트리빌리지 청계천 장통교 서울빛초롱축제 크리스마스 트리 점등",
    "playinthebox_pokemon": "플레이인더박스 성수 포켓몬 30주년 가챠 랜덤박스 피규어 연무장길",
    "shinchan_bakery_jamsil": "짱구 베이커리 카페 팝퍼블 잠실 겨울 시즌 포모도로 파스타 딸기 파르페",
    "shinchan_exhibition_seongsu": "짱구 체험전 시공간 대모험 스테이지 비밀 성수 닷밀 비밀 bemill",
    "wuwa_ajit_gangnam": "명조 워더링웨이브 띵조 아지트 강남 연극 다녀올게 안나 루시엘 레드버튼",
    "neverness_fair_jamsil": "이환 Neverness to Everness 애니메이트 페어 특전 카드 MOVIC",
    "rilakkuma_haikyuu_hongdae": "리락쿠마 하이큐 간식시간 콜라보 카페 SMG CAFE AK플라자 홍대",
    "haikyuu_fair_animate": "하이큐 비 갠 뒤의 하굣길 페어 애니메이트 홍대 잠실 수원 부산 비주얼 카드",
    "gbc_cafe_hapjeong": "걸즈 밴드 크라이 걸밴크 애니플러스 합정 서면 콜라보 카페",
    "alien_stage_hongdae_busan": "에일리언 스테이지 전시 표면과 이면 ALIEN STAGE 스페이스 갤러리아 애니메이트 카페",
    "mygo_cafe_hapjeong_busan": "뱅드림 뱅드림! 마이고 MyGO 애니플러스 합정 서면 콜라보 카페 블루 오므라이스",
    "chiikawa_clinic_yeouido": "치이카와 먼작귀 클리닉 팝업 더현대 서울 웨이브 서울 팝콘D플레이 사전예약",
    "lovelive_15th_seongsu": "러브라이브 15주년 전시회 어브 스튜디오 성수 티켓링크 학생증",
    "disney_starlight_seongsu": "디즈니 스타라이트 빌리지 팝업 성수 에스팩토리 홀리데이 마켓 노베라",
    "ganadi_post_yeouido": "가나디 우체국 팝업 더현대 서울 아이코닉존 캐샵 HNF 고냐니",
    "stranger_things_seongsu": "기묘한 이야기 10주년 팝업 넷플릭스 렉트 커먼즈 성수 스타코트 몰 FAVY",
    "aot_final_busan": "진격의 거인전 FINAL 부산 덕스 DUEX 전시",
    "cookierun_lotteworld": "쿠키런 롯데월드 스위트 윈터 어드벤처 퍼레이드 포토타임",
    "disney_dinto_yeouido": "디즈니 딘토 팝업 더현대 서울 올라프 위니더푸 곰돌이 푸",
    # v31 (2026-12-23) 최신 소식·뮤직
    "twisted_wonderland_anime": "트위스티드원더랜드 트위스테 에피소드오브사바나클로 디즈니플러스 레오나킹스칼라 유우 그림",
    "neverness_1_6": "이환 NTE NevernessToEverness 니샤 일로이 인형의아름다운소원 다양체이론 푸카파라다이스",
    "drama_uiwon": "의원님이보우하사 김윤석 김선호 tvN 토일드라마 귀신 구영진 차재림 박신우 권종관 김현빈 류경수 장영남 최광일 안은진 오정세 16부작 1월16일",
    "gukjesijang2": "국제시장2 국제시장2개봉일 국제시장2출연진 윤제균 이성민 강하늘 문소리 오달수 김금순 정성일 박진주 우지현 진만 세주 국제시장 2027년1월영화 CJ ENM 1월27일",
    "drama_heoking": "혹하는로맨스 정경호 전여빈 ENA 월화드라마 이창민 최대훈 강말금",
    "music_top01_meomuru": "머무르 MEOMURU 꿈꾸던어른이되었나요 멜론 TOP100 1위 인기곡",
    "music_top02_bestie": "베스티 BESTie 연애의조건 LoveOptions 역주행 멜론 2위 2013",
    "music_top03_illit": "아일릿 ILLIT 체포하겠어 YoureUnderArrest BREAKEVEN 멜론 3위",
    "music_top04_a2o": "A2O A2OLITE NEON 멜론 4위 데뷔 싱글",
    "music_top05_rescene_with": "리센느 RESCENE With PULSE 멜론 5위",
    "music_top06_rescene_loveattack": "리센느 RESCENE LOVEATTACK 역주행 멜론 6위 2024",
    "music_top07_choiyuree": "최유리 생각을멈추다보면 멜론 7위 비오는날 인디 발라드",
    "music_top08_soyeon": "소연 SOYEON 퇴사할게여 기안84 끝내주는인생 멜론 8위",
    "music_top09_loveisblind": "코드쿤스트 CODEKUNST 정국 JungKook LoveisBlind Prankstar 멜론 9위",
    "music_top10_rescene_insideout": "리센느 RESCENE 백화요란 InsideOut PULSE 멜론 10위",
    "music_iu_unknown_person": "아이유 IU 정규6집 UnknownPerson Goodgirlrecipe 컴백 1월4일 이별로부터 WhiteBlackberry A Known Person 월드투어 방콕 무피처링",
    "music_zb1_fine_control": "제로베이스원 ZEROBASEONE FINE CONTROL 파인컨트롤 컴백 1월18일 화정체육관 INTO THE V",
    "music_yonezu_harugatomori": "요네즈켄시 KenshiYonezu Harugatomori 春が灯り 하루가토모리 약사의혼잣말 OST 극장판 망비",
    "music_yonezu_tour_seoul": "요네즈켄시 내한 인스파이어아레나 GHOST 월드투어 1월14일 1월16일 1월17일 NOL 레몬 KICKBACK 라이브네이션코리아 취소표",
    "music_fujiikaze_seoul": "후지이카제 내한 고척스카이돔 Prema 월드투어 1월9일 멜론티켓",
    "music_rain_younha": "윤하 기다리다 비오는날 플레이리스트 발라드 20주년",
    "music_rain_paulkim": "폴킴 PaulKim 비 비오는날 플레이리스트 발라드",
    "music_snow_exo": "EXO 엑소 첫눈 TheFirstSnow 눈오는날 겨울 시즌송",
    "music_snow_jungseunghwan": "정승환 눈사람 TheSnowman 아이유 겨울 발라드 눈오는날",
    "music_snow_iu": "아이유 IU 미리메리크리스마스 MerryChristmasAhead 겨울 눈오는날 크리스마스",
    "music_drive_bol4": "볼빨간사춘기 BOL4 우주를줄게 드라이브 야간 플레이리스트",
}

for _it in ITEMS:
    _ev = EVENTS.get(_it["id"])
    if _ev:
        _it["eventDate"], _it["eventEnd"], _it["eventLabel"], _it["eventOpen"] = _ev
    _kw = KEYWORDS.get(_it["id"])
    if _kw:
        _it["keywords"] = _kw

# v62 (2026-12-31): 마감 시각(분 단위) — eventEnd 당일 이 시각이 지나면 종료(지난 일정)로 본다.
EVENT_END_TIMES = {
    "epic_payday3": "01:00",
    "genshin_73": "18:59",
    "epic_free": "03:00",
    "lol_season3_end": "23:59",
    "gfl2_2nd_coupon": "18:59",
    "pubg_christmas_dinner": "11:00",
    "black_desert": "23:59",
}
# v62: 쿠폰·교환 코드 원탭 복사 버튼용 코드 목록(상세 창에만 표시)
COUPON_CODES = {
    "gfl2_2nd_coupon": ["BBRSTP86ES", "T8AKFT8KCY", "3FW7K69JXR"],
    "nikke_new_year": ["DOROTHY2027GIFT", "MATIS2027GIFT", "EDEN2027GIFT", "COUNTERS2027GIFT", "GODDESS2027GIFT"],
    "black_desert": ["FINALCOUNTDOWN", "AWAKENINGAGENT", "LOSTCHAPTER", "BEYONDTHEVEIL", "TOMORROWUNFOLDS", "WHISPERSWITHIN", "FACEWHATREMAINS", "THEBALLISCOMING", "LIGHTUPNIGHT2026"],
    "lostark_showcase": ["26윈터쇼케이스감사선물"],
}
for _it in ITEMS:
    if _it["id"] in EVENT_END_TIMES:
        _it["eventEndTime"] = EVENT_END_TIMES[_it["id"]]
    if _it["id"] in COUPON_CODES:
        _it["couponCodes"] = COUPON_CODES[_it["id"]]


# ─────────────── 플랫폼/태그 빠른 필터 ───────────────
# ott: 넷플릭스·티빙·쿠팡플레이 등 스트리밍 / pc: 스팀·PC
# mobile: 모바일·콘솔 / theater: 극장·팝업·매장
PLATFORMS = {
    "lol_season_2027_start": ["pc"],
    "jan_2027_movies": ["theater"],
    "netflix_jan_2027": ["ott"],
    "gwangju_pokemon_fossil": ["theater"],
    "lol_season3_end": ["pc"],
    "harry_potter_drama": ["ott"],
    "kratea": ["pc", "mobile"],
    "genshin_73": ["pc", "mobile"],
    "black_desert": ["pc", "mobile"],
    "maple_winter": ["pc"],
    "epic_free": ["pc"],
    "mh_outlanders_s1": ["mobile"],
    "nikke_new_year": ["pc", "mobile"],
    "gfl2_2nd_coupon": ["mobile", "pc"],
    "epic_payday3": ["pc"],
    "odinq_prereg": ["mobile", "pc"],
    "gukjesijang2": ["theater"],
    "lostark_showcase": ["pc"],
    "wuwa_40": ["pc", "mobile"],
    "hsr_48": ["pc", "mobile"],
    "sll_winter": ["ott"],
    "poe2": ["pc"],
    "gear_headset": ["pc", "mobile"],
    "tantara": ["ott"],
    "family_plan2": ["ott"],
    "gift_drama": ["ott"],
    "sacred_jewel": ["ott"],
    "second_signal": ["ott"],
    "your_ground": ["ott"],
    "goblin_drama": ["ott"],
    "signal_drama": ["ott"],
    "dune3": ["theater"],
    "doomsday": ["theater"],
    "love_actually": ["theater"],
    "cross2": ["ott"],
    "hope_movie": ["ott"],
    "cgv_perk": ["theater"],
    "interstellar_movie": ["ott"],
    "spy_family_popup": ["theater"],
    "chiikawa_popup": ["theater"],
    "jujutsu_exhibition": ["theater"],
    "angels_egg": ["theater"],
    "angry_birds_3": ["theater"],
    "kusuriya_movie": ["theater"],
    "changu_movie": ["theater"],
    "cyberpunk_nc": ["ott"],
    # v29 팝업·전시·콜라보 카페 (모두 오프라인 · theater + popup)
    "lotteria_pokemon_train": ["theater"],
    "pokemon_metamong_jamsil": ["theater"],
    "pokemon_metamong_myeongdong": ["theater"],
    "pokemon_tree_village": ["theater"],
    "playinthebox_pokemon": ["theater"],
    "shinchan_bakery_jamsil": ["theater"],
    "shinchan_exhibition_seongsu": ["theater"],
    "wuwa_ajit_gangnam": ["theater"],
    "neverness_fair_jamsil": ["theater"],
    "rilakkuma_haikyuu_hongdae": ["theater"],
    "haikyuu_fair_animate": ["theater"],
    "gbc_cafe_hapjeong": ["theater"],
    "alien_stage_hongdae_busan": ["theater"],
    "mygo_cafe_hapjeong_busan": ["theater"],
    "chiikawa_clinic_yeouido": ["theater"],
    "lovelive_15th_seongsu": ["theater"],
    "disney_starlight_seongsu": ["theater"],
    "ganadi_post_yeouido": ["theater"],
    "stranger_things_seongsu": ["theater"],
    "aot_final_busan": ["theater"],
    "cookierun_lotteworld": ["theater"],
    "disney_dinto_yeouido": ["theater"],
}

for _it in ITEMS:
    _pt = PLATFORMS.get(_it["id"])
    if _pt:
        _it["platform"] = _pt


# ──────────────────── 카드 썸네일 · 제작/개발사 ────────────────────
# 썸네일은 docs/images/<id>.jpg 로 전부 넣어 두었다(37편 전부).
# company = 상세 창의 추가 정보 행 (라벨, 값).
COMPANY = {
    "jan_2027_movies": ("정보 기준", "영화진흥위원회 KOBIS · 한국영상자료원 KMDb · 2026-12-28 확인"),
    "netflix_jan_2027": ("유통·플랫폼", "넷플릭스"),
    "gwangju_pokemon_fossil": ("주최·기획", "국립광주과학관 · 포켓몬코리아 (일본 국립과학박물관·포켓몬컴퍼니 기획)"),
    "harry_potter_drama": ("배급·플랫폼", "HBO 오리지널 · 쿠팡플레이 국내 독점 (와우 회원 전용 안내)"),
    "kratea": ("개발·배급", "넥슨 · 데브캣"),
    "genshin_73": ("개발·배급", "호요버스(HoYoverse)"),
    "black_desert": ("개발·배급", "펄어비스"),
    "maple_winter": ("개발·배급", "넥슨(넥슨코리아)"),
    "epic_free": ("운영", "밸브(Valve) · 스팀 스토어"),
    "mh_outlanders_s1": ("개발·서비스", "티미 스튜디오 그룹(TiMi Studio Group) · 가레나(Garena) · CAPCOM 라이선스"),
    "nikke_new_year": ("개발·서비스", "시프트업(SHIFT UP) · 레벨인피니트"),
    "gfl2_2nd_coupon": ("개발·배급", "MICA Team · 하오플레이(HaoPlay) · 한국 서비스"),
    "epic_payday3": ("개발·배급", "Starbreeze Entertainment"),
    "odinq_prereg": ("개발·서비스", "라이온하트 스튜디오(LIONHEART STUDIO) · 카카오게임즈"),
    "gukjesijang2": ("제작·배급", "CJ ENM STUDIOS·JK FILM 제작 · CJ ENM 배급"),
    "pubg_christmas_dinner": ("개발·배급", "크래프톤(KRAFTON) · PUBG: 배틀그라운드"),
    "lostark_showcase": ("개발·배급", "스마일게이트 RPG"),
    "wuwa_40": ("개발·배급", "쿠로게임즈(Kuro Games)"),
    "hsr_48": ("개발·배급", "호요버스(HoYoverse)"),
    "sll_winter": ("주최·중계", "SOOP · 종목 리그 오브 레전드(라이엇 게임즈)"),
    "poe2": ("개발·배급", "그라인딩 기어 게임즈(GGG)"),
    "gear_headset": ("제조사", "로지텍 · 하이퍼엑스 · 스틸시리즈"),
    "tantara": ("유통·플랫폼", "넷플릭스"),
    "family_plan2": ("유통·플랫폼", "쿠팡플레이"),
    "gift_drama": ("유통·플랫폼", "tvN · 티빙 · 넷플릭스 (원작 카카오웹툰)"),
    "sacred_jewel": ("유통·플랫폼", "JTBC · 쿠팡플레이 · 아마존 프라임 비디오"),
    "second_signal": ("유통·플랫폼", "tvN · 티빙"),
    "your_ground": ("유통·플랫폼", "MBC · Viki"),
    "goblin_drama": ("제작·방송", "화앤담픽처스 · tvN"),
    "signal_drama": ("유통·플랫폼", "tvN · 티빙 · 넷플릭스"),
    "dune3": ("제작·배급", "레전더리 픽처스 · 워너브라더스"),
    "doomsday": ("제작·배급", "마블 스튜디오 · 월트디즈니"),
    "love_actually": ("제작·배급", "워킹 타이틀 필름스 · 유니버설"),
    "cross2": ("유통·플랫폼", "넷플릭스 독점"),
    "hope_movie": ("유통·플랫폼", "넷플릭스"),
    "cgv_perk": ("운영", "CJ CGV"),
    "interstellar_movie": ("제작·배급", "싱크로피 픽처스·레전더리 · 파라마운트"),
    "spy_family_popup": ("운영·원작", "애니플러스샵 · 원작 제작 WIT STUDIO"),
    "chiikawa_popup": ("운영", "한국맥도날드"),
    "jujutsu_exhibition": ("주최·주관", "애니메이션 주술회전展 홍대 (DUEX) · 예매 YES24·NOL"),
    "angels_egg": ("제작·배급", "Studio DEEN · 국내 수입·배급 판씨네마"),
    "angry_birds_3": ("제작·배급", "수입·배급 롯데엔터테인먼트 · 감독 존 라이스"),
    "kusuriya_movie": ("제작·배급", "TOHO animation STUDIO · 국내 배급 NEW"),
    "changu_movie": ("제작·배급", "신에이 동화·ADK · 국내 배급 CJ ENM"),
    "cyberpunk_nc": ("유통·제작", "넷플릭스 독점 · 세계 7개 스튜디오"),
    # v29 팝업·전시·콜라보 카페
    "lotteria_pokemon_train": ("운영", "롯데리아 · 롯데잇츠"),
    "pokemon_metamong_jamsil": ("운영", "플레이인더박스 · 서울스카이(롯데월드타워)"),
    "pokemon_metamong_myeongdong": ("운영", "플레이인더박스 · 롯데백화점 본점"),
    "pokemon_tree_village": ("주최·운영", "포켓몬코리아 · 2026 서울빛초롱축제"),
    "playinthebox_pokemon": ("운영", "플레이인더박스 성수"),
    "shinchan_bakery_jamsil": ("운영", "팝퍼블 잠실점 · 대원미디어"),
    "shinchan_exhibition_seongsu": ("주최·운영", "닷밀 · 인큐베이스 스튜디오"),
    "wuwa_ajit_gangnam": ("주최·운영", "쿠로게임즈 · 레드버튼 컬처스테이지"),
    "neverness_fair_jamsil": ("주최·운영", "애니메이트 코리아 · 이환(Neverness to Everness)"),
    "rilakkuma_haikyuu_hongdae": ("운영", "SMG STORE · AK플라자 홍대"),
    "haikyuu_fair_animate": ("주최·운영", "애니메이트 코리아 · 하이큐!!"),
    "gbc_cafe_hapjeong": ("주최·운영", "애니플러스샵 · 걸즈 밴드 크라이"),
    "alien_stage_hongdae_busan": ("주최·운영", "스페이스 갤러리아 서울 홍대 · 애니메이트 카페"),
    "mygo_cafe_hapjeong_busan": ("주최·운영", "애니플러스샵 · BanG Dream! It's MyGO!!!!!"),
    "chiikawa_clinic_yeouido": ("주최·운영", "팝콘D플레이 · 더현대 서울"),
    "lovelive_15th_seongsu": ("주최·운영", "TAKIEL Inc. · SpaceY · 어브 스튜디오"),
    "disney_starlight_seongsu": ("주최·운영", "디즈니코리아 · 노베라(다날엔터테인먼트)"),
    "ganadi_post_yeouido": ("주최·운영", "HNF(캐샵) · 더현대 서울"),
    "stranger_things_seongsu": ("주최·운영", "넷플릭스 · 아이디어플랩"),
    "aot_final_busan": ("주최·주관", "㈜웨이즈비 · ㈜덕스앤덕스 · 덕스(DUEX) 부산"),
    "cookierun_lotteworld": ("주최·운영", "롯데월드 어드벤처 · 데브시스터즈"),
    "disney_dinto_yeouido": ("주최·운영", "딘토(Dinto) · 더현대 서울"),
}

# 방영·공개 요일/편성 검색어 (카드 한 줄·메타·상세 표와 같은 값)
SLOT_KW = {
    "harry_potter_drama": "쿠팡플레이 금요일 금 17:00 공개 1·2화 8부작",
    "tantara": "넷플릭스 금요일 금 17:00 공개 파트 공개",
    "family_plan2": "쿠팡플레이 금요일 금 20:00 공개",
    "gift_drama": "tvN 토일 토요일 일요일 21:10 편성",
    "sacred_jewel": "JTBC 토일 토요일 22:40 일요일 22:30 편성",
    "second_signal": "tvN 월화 월요일 화요일 22:00 편성",
    "your_ground": "MBC 금토 금요일 토요일 21:50 편성",
    "goblin_drama": "tvN 금토 금요일 토요일 20:00 편성 완결",
    "signal_drama": "tvN 금토 금요일 토요일 20:30 편성 완결",
}

# 블로그 첫 화면으로 가던 카드를 실제 관련 페이지로 보낸다.
# (개별 글이 있으면 그 글 번호, 없으면 달력 허브·카테고리 — 모두 200 OK 확인)
CAT_NEW = "https://gamebebe.tistory.com/category/%EC%8B%A0%EC%9E%91%C2%B7%ED%8C%A8%EC%B9%98%20%EC%86%8C%EC%8B%9D"
CAT_ANIME = "https://gamebebe.tistory.com/category/%EC%95%A0%EB%8B%88%C2%B7%EC%84%9C%EB%B8%8C%EC%BB%AC%EC%B2%98"
MONTH_HUB = BLOG + "pages/hyeyeok-2026-12"
POPUP_CAL = BLOG + "pages/collab-popup-calendar"
MUSIC_CAL = BLOG + "pages/music-calendar-2027"
BLOG_LINK = {
    # 개별 글 (실제 발행됨)
    "lol_season_2027_start": (BLOG + "82", "롤 시즌 시작일 글 보기 →"),
    "skz_run_it_seoul": (BLOG + "89", "스트레이 키즈 콘서트 글 보기 →"),
    "attamamma_next": (BLOG + "81", "아따맘마 NEXT 제11화 글 보기 →"),
    "the_twin_drama": (BLOG + "88", "넷플릭스 더 트윈 공개 글 보기 →"),
    "jan_2027_games": (BLOG + "80", "2027년 1월 출시 게임 정리 글 보기 →"),
    "netflix_jan_2027": (BLOG + "67", "넷플릭스 1월 신작 정리 글 보기 →"),
    "gwangju_pokemon_fossil": (BLOG + "65", "광주 포켓몬 화석 박물관 예매 글 보기 →"),
    "lol_season3_end": (BLOG + "66", "롤 시즌 종료일 글 보기 →"),
    "harry_potter_drama": (BLOG + "61", "해리 포터 드라마 1·2화 공개 글 보기 →"),
    "kratea": (BLOG + "47", "크라테야 공략 글 보기 →"),
    "maple_winter": (BLOG + "35", "메이플 점검 글 보기 →"),
    "love_actually": (BLOG + "36", "러브 액츄얼리 재개봉 글 보기 →"),
    "epic_free": (BLOG + "41", "스팀 겨울세일 글 보기 →"),
    "mh_outlanders_s1": (BLOG + "60", "몬스터헌터 아웃랜더스 시즌 1 글 보기 →"),
    "nikke_new_year": (BLOG + "62", "니케 신년 방송 쿠폰·도로시 픽업 글 보기 →"),
    "gfl2_2nd_coupon": (BLOG + "78", "소녀전선2 2주년 쿠폰 글 보기 →"),
    "epic_payday3": (BLOG + "41", "에픽 무료 게임 글 보기 →"),
    "odinq_prereg": (BLOG + "68", "오딘Q 사전예약 글 보기 →"),
    "drama_uiwon": (BLOG + "69", "의원님이 보우하사 글 보기 →"),
    "gukjesijang2": (BLOG + "70", "국제시장2 개봉일 글 보기 →"),
    "music_iu_unknown_person": (BLOG + "71", "아이유 컴백 글 보기 →"),
    "music_yonezu_tour_seoul": (BLOG + "72", "요네즈 켄시 내한 글 보기 →"),
    "jan_2027_movies": (BLOG + "77", "2027년 1월 개봉 영화 정리 글 보기 →"),
    # 게임 업데이트 소식 허브
    "lostark_showcase": (BLOG + "43", "로스트아크 쇼케이스 글 보기 →"),
    "wuwa_40": (BLOG + "45", "명조 4.0 사전 다운로드 글 보기 →"),
    "hsr_48": (CAT_NEW, "신작·패치 소식 더 보기 →"),
    # 애니 소식 허브
    "angels_egg": (BLOG + "42", "천사의 알 개봉 글 보기 →"),
    "angry_birds_3": (BLOG + "59", "앵그리버드 3 개봉 글 보기 →"),
    "changu_movie": (CAT_ANIME, "애니 소식 더 보기 →"),
    # 팝업·전시 달력 (2026-12-20 17:08 개별 글 /46 발행 → 개별 글로 연결)
    "jujutsu_exhibition": (BLOG + "46", "주술회전 전시회 글 보기 →"),
    # 천천히 강렬하게 — 2026-12-21 17:11 /48 발행(파트3 25일 공개) → 개별 글로 연결
    "tantara": (BLOG + "48", "천천히 강렬하게 글 보기 →"),
    "family_plan2": (MONTH_HUB, "12월 총정리 보기 →"),
    "gift_drama": (MONTH_HUB, "12월 총정리 보기 →"),
    # v71 메모(2027-01-02 02:20): 블로그 /90(1/2 12:30 공개 예정)이 아직 403이라 sacred_jewel blogUrl은 MONTH_HUB 유지.
    #   2027-01-02 12:30 이후 https://gamebebe.tistory.com/90 이 200(신의 구슬)으로 확인되면
    #   sacred_jewel blogUrl을 MONTH_HUB → BLOG + "90" · CTA "신의 구슬 글 보기 →" 으로 교체할 것(그 전에 바꾸면 깨진 링크).
    "sacred_jewel": (MONTH_HUB, "12월 총정리 보기 →"),
    "second_signal": (MONTH_HUB, "12월 총정리 보기 →"),
    "your_ground": (MONTH_HUB, "12월 총정리 보기 →"),
    "goblin_drama": (MONTH_HUB, "12월 총정리 보기 →"),
    "signal_drama": (MONTH_HUB, "12월 총정리 보기 →"),
    "cross2": (MONTH_HUB, "12월 총정리 보기 →"),
    "hope_movie": (MONTH_HUB, "12월 총정리 보기 →"),
    "interstellar_movie": (MONTH_HUB, "12월 총정리 보기 →"),
    # v29 팝업·전시·콜라보 카페 — 블로그 팝업·전시 달력으로 연결
    "lotteria_pokemon_train": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    "pokemon_metamong_jamsil": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    "pokemon_metamong_myeongdong": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    "pokemon_tree_village": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    "playinthebox_pokemon": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    "shinchan_bakery_jamsil": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    "shinchan_exhibition_seongsu": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    "wuwa_ajit_gangnam": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    "neverness_fair_jamsil": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    "rilakkuma_haikyuu_hongdae": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    "haikyuu_fair_animate": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    "gbc_cafe_hapjeong": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    "alien_stage_hongdae_busan": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    "mygo_cafe_hapjeong_busan": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    "chiikawa_clinic_yeouido": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    "lovelive_15th_seongsu": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    "disney_starlight_seongsu": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    "ganadi_post_yeouido": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    "stranger_things_seongsu": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    "aot_final_busan": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    "cookierun_lotteworld": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    "disney_dinto_yeouido": (POPUP_CAL, "팝업·전시 달력 더 보기 →"),
    # v31 (2026-12-23) 최신 소식·뮤직
    "twisted_wonderland_anime": (BLOG + "57", "트위스티드 원더랜드 글 보기 →"),
    "neverness_1_6": (BLOG + "55", "이환 1.6 정리 글 보기 →"),
    "music_top01_meomuru": (MUSIC_CAL, "신곡·컴백 캘린더 더 보기 →"),
    "music_top02_bestie": (MUSIC_CAL, "신곡·컴백 캘린더 더 보기 →"),
    "music_top03_illit": (MUSIC_CAL, "신곡·컴백 캘린더 더 보기 →"),
    "music_top04_a2o": (MUSIC_CAL, "신곡·컴백 캘린더 더 보기 →"),
    "music_top05_rescene_with": (MUSIC_CAL, "신곡·컴백 캘린더 더 보기 →"),
    "music_top06_rescene_loveattack": (MUSIC_CAL, "신곡·컴백 캘린더 더 보기 →"),
    "music_top07_choiyuree": (MUSIC_CAL, "신곡·컴백 캘린더 더 보기 →"),
    "music_top08_soyeon": (MUSIC_CAL, "신곡·컴백 캘린더 더 보기 →"),
    "music_top09_loveisblind": (MUSIC_CAL, "신곡·컴백 캘린더 더 보기 →"),
    "music_top10_rescene_insideout": (MUSIC_CAL, "신곡·컴백 캘린더 더 보기 →"),
    "music_zb1_fine_control": (MUSIC_CAL, "신곡·컴백 캘린더 더 보기 →"),
    "music_yonezu_harugatomori": (MUSIC_CAL, "신곡·컴백 캘린더 더 보기 →"),
    "music_fujiikaze_seoul": (MUSIC_CAL, "신곡·컴백 캘린더 더 보기 →"),
    "music_rain_younha": (MUSIC_CAL, "신곡·컴백 캘린더 더 보기 →"),
    "music_rain_paulkim": (MUSIC_CAL, "신곡·컴백 캘린더 더 보기 →"),
    "music_snow_exo": (MUSIC_CAL, "신곡·컴백 캘린더 더 보기 →"),
    "music_snow_jungseunghwan": (MUSIC_CAL, "신곡·컴백 캘린더 더 보기 →"),
    "music_snow_iu": (MUSIC_CAL, "신곡·컴백 캘린더 더 보기 →"),
    "music_drive_bol4": (MUSIC_CAL, "신곡·컴백 캘린더 더 보기 →"),
}

for _it in ITEMS:
    _bl = BLOG_LINK.get(_it["id"])
    if _bl:
        _it["blogUrl"], _it["blogCta"] = _bl
    _kw = SLOT_KW.get(_it["id"])
    if _kw:
        _it["keywords"] = ((_it.get("keywords") or "") + " " + _kw).strip()
    _it["imageUrl"] = IMG_BASE + _it["id"] + ".jpg" + IMAGE_QUERY.get(_it["id"], "")
    _co = COMPANY.get(_it["id"])
    if _co:
        _it["meta4Label"], _it["meta4Val"] = _co

# 공식 채널(tvN DRAMA·쿠팡플레이·MBCdrama·Netflix Korea 등)에서 확인한 예고편만.
# 유튜브 oEmbed로 채널명을 대조하고 watch?v= 주소가 200 OK인 영상만 적는다.
TRAILERS = {
    "harry_potter_drama": "9lu3luUnlIg",
    "kratea": "m7oR0tqm06k",
    "genshin_73": "QmlpZjYQAak",
    # v63: black_desert 항목이 연말 쿠폰 안내로 바뀌어 각성 에이전트 예고편(FDFNOsLqVbI) 연결 해제
    "maple_winter": "1ddYR2UQtZ8",
    "wuwa_40": "lhfmkjzVQ-4",
    "hsr_48": "eYPJqHbbYZM",
    "dune3": "kikZn258jvE",
    "doomsday": "Oae1ZnQ15gQ",
    "love_actually": "6TIv6l5V0uA",
    "spy_family_popup": "kca1wvko9mU",
    "angels_egg": "TQUJda_xDfQ",
    "kusuriya_movie": "rIpRDUp25yg",
    "changu_movie": "1PlABXle2PA",
    "poe2": "NpK-q2hoazc",
    "cross2": "KtoOnubCMWg",
    "tantara": "Xd3euvJgCPU",
    "family_plan2": "cBHXKJiXFJs",
    # v1.2.11: 국내 드라마 4편 공식 예고편 추가
    "gift_drama": "DrUWWPN8-9g",
    "sacred_jewel": "-XrnClLiOLE",
    "second_signal": "4BoKOq43TD0",
    "your_ground": "M6j4wXGRJ18",
    # v12: 로스트아크 '신들의 전쟁' 공식 트레일러(로스트아크 LOST ARK 공식 채널)·점프페스타 2027 슈퍼 스테이지 공식 생중계(점프 채널)
    "lostark_showcase": "dyFtFPFze9I",
    # v10: 공식 예고편 9편 추가 (docs/data.json 221673d)
    "epic_free": "0VV4ioVUtcU",
    "gukjesijang2": "4bGeW5ellD4",
    # v38 (2026-12-25): 공식 채널 '몬스터헌터 아웃랜더스'(@MHO_KR) 모험가 소개 | 유미아 (oEmbed·200 확인)
    "mh_outlanders_s1": "eKHz42rbJBg",
    "sll_winter": "X7gW4FUWH0Y",
    "goblin_drama": "QKo8j4QQFfc",
    "signal_drama": "LVNFVj6j-ms",
    "hope_movie": "DrNM5QhAr_M",
    "interstellar_movie": "d2VN6NNa9BE",
    "cyberpunk_nc": "mRmIINaUnmg",
    # v14: 애니메이션 주술회전展 한국 전시 공식 PV(DUEX 덕스 공식 채널, 12/20 oEmbed·200 확인)
    "jujutsu_exhibition": "3kLYnIW0xpM",
    # v31 (2026-12-23): 공식 채널 oEmbed·제목 대조 완료 — 최신 소식·뮤직 공식 MV/예고편
    "twisted_wonderland_anime": "e3C5gcUex7U",
    "neverness_1_6": "-RxSHNpIW6Y",
    "drama_uiwon": "wsoCZC_kvz8",
    "music_top01_meomuru": "GxChUrrY4bc",
    "music_top02_bestie": "NPqtL1dtrlA",
    "music_top03_illit": "V2V9-9VhYJo",
    "music_top04_a2o": "D968qfUZMUE",
    "music_top05_rescene_with": "pey3E47eSc8",
    "music_top06_rescene_loveattack": "9XttLI0oH0I",
    "music_top08_soyeon": "7mDDM0eBWR0",
    "music_top09_loveisblind": "VkpkUWj_hgQ",
    "music_iu_unknown_person": "nP1xjFX86Po",
    "music_zb1_fine_control": "zats8_CIHMI",
    "music_yonezu_harugatomori": "khwBi-fJ1Wo",
    "music_yonezu_tour_seoul": "SX_ViT4Ra7k",
    "music_fujiikaze_seoul": "ptiK8U4WlSc",
    "music_rain_younha": "hDRUSK5UpjU",
    "music_rain_paulkim": "Q0sGc0WUago",
    "music_snow_exo": "h0b4nw7NDhA",
    "music_snow_jungseunghwan": "5U_rbLPhY9U",
    "music_snow_iu": "w14rSMl35ro",
    "music_drive_bol4": "9U8uA702xrE",
}
for _it in ITEMS:
    _vid = TRAILERS.get(_it["id"])
    if _vid:
        _it["trailerUrl"] = "https://www.youtube.com/watch?v=" + _vid

# 필수 칸 검증: 모든 항목에 개발·배급/제작·유통 행(meta4), 드라마에는 요일·시각 편성
for _it in ITEMS:
    assert _it.get("meta4Label") and _it.get("meta4Val"), "meta4 missing: " + _it["id"]
    if _it["cat"] == "drama":
        _slot = (_it.get("meta1Val") or "") + " " + (_it.get("scheduleTag") or "")
        assert re.search(r"(월|화|수|목|금|토|일)", _slot), "drama weekday missing: " + _it["id"]
        assert re.search(r"\d{1,2}:\d{2}", _slot), "drama time missing: " + _it["id"]


# ─────────────────────────── 목록 정렬 ───────────────────────────
# 2026-12-24 v34: 선민님 지시("나중에 올린게 위로가는게 맞는거아냐?")에 따라
# 빌드 시점 날짜로 다시 정렬하지 않고, ITEMS에 적힌 순서 그대로(최신 발행·갱신 순 —
# 맨 위가 가장 최근) 앱·data.json·미니앱에 싣는다. 새 소식이나 수정한 글은 ITEMS 맨 앞에 둔다.


# ─────────────────────────── 출력 ───────────────────────────
def js(v):
    return json.dumps(v, ensure_ascii=False)


def data_items():
    out = []
    for it in ITEMS:
        row = {k: v for k, v in it.items() if k != "img"}
        out.append(row)
    return out


def data_json():
    assert isinstance(LATEST_APP_VERSION_CODE, int) and LATEST_APP_VERSION_CODE > 0
    assert LATEST_APP_VERSION_NAME and LATEST_APP_UPDATE_NOTE
    return {
        "updated_at": UPDATED_AT,
        "version": VERSION,
        "latest_app_version_code": LATEST_APP_VERSION_CODE,
        "latest_app_version_name": LATEST_APP_VERSION_NAME,
        "latest_app_update_note": LATEST_APP_UPDATE_NOTE,
        "picks": PICKS,
        "items": data_items(),
    }


ITEM_KEYS = [
    "id", "cat", "catLabel", "era", "img", "imageUrl", "svg", "tier", "badges",
    "title", "hook", "place", "scheduleTag",
    "meta1Label", "meta1Val", "meta2Label", "meta2Val", "meta3Label", "meta3Val",
    "meta4Label", "meta4Val",
    "story", "desc", "keywords", "platform", "popup", "eventDate", "eventEnd", "eventEndTime", "eventLabel", "eventOpen", "couponCodes", "chips", "listenUrl", "blogUrl", "trailerUrl", "blogCta",
]


def js_items():
    lines = ["let ITEMS = ["]
    for it in ITEMS:
        lines.append("  {")
        for k in ITEM_KEYS:
            if k == "badges":
                parts = ["{ text: %s, cls: %s }" % (js(b["text"]), js("badge-" + b["cls"])) for b in it.get("badges", [])]
                lines.append("    badges: [%s]," % ", ".join(parts))
            elif k in it and it[k] not in (None, ""):
                lines.append("    %s: %s," % (k, js(it[k])))
        lines.append("  },")
    lines.append("];")
    return "\n".join(lines)


def js_posters():
    lines = ["const POSTER_SVG = {"]
    keys = list(POSTERS.keys())
    for i, k in enumerate(keys):
        comma = "," if i < len(keys) - 1 else ""
        lines.append("  %s: `%s`%s" % (k, POSTERS[k], comma))
    lines.append("};")
    return "\n".join(lines)


def js_picks():
    lines = ["const PICKS = ["]
    for i, p in enumerate(PICKS):
        comma = "," if i < len(PICKS) - 1 else ""
        lines.append("  { tag: %s, tone: %s, title: %s, line: %s, url: %s }%s" % (
            js(p["tag"]), js(p["tone"]), js(p["title"]), js(p["line"]), js(p["url"]), comma))
    lines.append("];")
    return "\n".join(lines)


def splice_html(path):
    src = io.open(path, encoding="utf-8").read()
    src, n1 = re.subn(r"const POSTER_SVG = \{.*?\n\};\s*\n\s*const DEFAULT_COVER",
                      js_posters() + "\n\nconst DEFAULT_COVER", src, count=1, flags=re.S)
    src, n2 = re.subn(r"let ITEMS = \[.*?\n\];\s*\n\s*// 내장 목록 원본",
                      js_items() + "\n\n// 내장 목록 원본", src, count=1, flags=re.S)
    src, n3 = re.subn(r"const PICKS = \[.*?\n\];\n",
                      js_picks() + "\n", src, count=1, flags=re.S)
    assert n1 == 1 and n2 == 1 and n3 == 1, (path, n1, n2, n3)
    d = datetime.datetime.fromisoformat(UPDATED_AT)
    dow = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"][d.weekday()]
    src, n4 = re.subn(r'<span class="brand-date">\d{4}\.\d{2}\.\d{2} LIVE</span>',
                      '<span class="brand-date">%s LIVE</span>' % d.strftime("%Y.%m.%d"), src, count=1)
    src, n5 = re.subn(r'<span class="brand-date" id="pickDate">[^<]*</span>',
                      '<span class="brand-date" id="pickDate">%s %s</span>' % (d.strftime("%m.%d"), dow), src, count=1)
    assert n4 == 1 and n5 == 1, (path, n4, n5)
    io.open(path, "w", encoding="utf-8").write(src)


# ─────────────────────── 썸네일 검증(이미지 중복 방지) ───────────────────────
# 카드 썸네일 docs/images/<id>.jpg는 800x450 JPEG여야 하고, 서로 같은 그림이면 안 된다.
# 예전에 black_desert.jpg가 kratea.jpg와 같은 그림으로 들어가 두 카드가 똑같이 보인 적이 있어
#(v24, 2026-12-21) 빌드할 때마다 해시·유사도를 검사하고 하나라도 걸리면 빌드를 멈춘다.
IMAGE_SIZE = (800, 450)
IMG_DHASH8_MAX = 8    # 8x8 dHash 해밍 거리(64비트) — 0이면 같은 그림, 8 이하면 사실상 중복(정상 38장 최솟값 12)
IMG_DHASH16_MAX = 48  # 16x16 dHash 보조 기준(256비트, 정상 최솟값 86)


def _dhash(path, size=8):
    """이미지를 size x size gray 로 줄여 가로 이웃 픽셀보다 밝으면 1, 어두우면 0인 비트 해시."""
    from PIL import Image
    with Image.open(path) as im:
        gray = im.convert("L").resize((size + 1, size))
        px = gray.tobytes()  # row-major 8-bit luminance
    bits = 0
    for r in range(size):
        row = r * (size + 1)
        for c in range(size):
            bits = (bits << 1) | (1 if px[row + c] > px[row + c + 1] else 0)
    return bits


def _hamming(a, b):
    return bin(a ^ b).count("1")


def check_images(items=None, img_dir=None, strict=True):
    """38장 썸네일의 존재·형식·크기·이름과 해시/유사도 중복을 검사한다. 문제 목록을 돌려준다."""
    from PIL import Image
    items = ITEMS if items is None else items
    img_dir = img_dir or os.path.join(ROOT, "docs", "images")
    problems, sigs = [], []
    for it in items:
        iid = it["id"]
        name = os.path.basename((it.get("imageUrl") or "").split("?")[0]) or (iid + ".jpg")
        path = os.path.join(img_dir, name)
        if name != iid + ".jpg":
            problems.append("[%s] imageUrl 파일명이 id와 달라요: %s" % (iid, name))
        if not os.path.isfile(path):
            problems.append("[%s] 썸네일 파일이 없어요: docs/images/%s" % (iid, name))
            continue
        try:
            with Image.open(path) as im:
                im.load()
                fmt, size = im.format, im.size
        except Exception as e:  # 깨진 JPEG
            problems.append("[%s] 썸네일을 열 수 없어요(%s): %s" % (iid, e, name))
            continue
        if fmt != "JPEG":
            problems.append("[%s] 썸네일이 JPEG가 아니에요: %s (%s)" % (iid, fmt, name))
        if size != IMAGE_SIZE:
            problems.append("[%s] 썸네일 크기가 %dx%d가 아니에요: %dx%d (%s)" % (iid, IMAGE_SIZE[0], IMAGE_SIZE[1], size[0], size[1], name))
        with open(path, "rb") as f:
            sha = hashlib.sha256(f.read()).hexdigest()
        sigs.append((iid, name, sha, _dhash(path, 8), _dhash(path, 16)))
    seen_sha = {}
    for iid, name, sha, _d8, _d16 in sigs:
        if sha in seen_sha:
            problems.append("[%s] %s와 바이트까지 같은 파일이에요(sha256)" % (iid, seen_sha[sha]))
        else:
            seen_sha[sha] = iid
    for i in range(len(sigs)):
        for j in range(i + 1, len(sigs)):
            a, b = sigs[i], sigs[j]
            h8, h16 = _hamming(a[3], b[3]), _hamming(a[4], b[4])
            if h8 <= IMG_DHASH8_MAX or h16 <= IMG_DHASH16_MAX:
                problems.append("[%s] ↔ [%s] 같은 그림으로 보여요(중복 의심, dHash8 %d·dHash16 %d)" % (a[0], b[0], h8, h16))
    if problems and strict:
        raise AssertionError("썸네일 검사 실패 — 고치고 다시 빌드하세요:\n  - " + "\n  - ".join(problems))
    return problems


def main():
    check_images()  # 중복·깨진 썸네일이면 아래 출력을 쓰지 않고 여기서 멈춘다
    with io.open(os.path.join(ROOT, "docs", "data.json"), "w", encoding="utf-8") as f:
        json.dump(data_json(), f, ensure_ascii=False, indent=2)
        f.write("\n")
    for rel in ("app/src/main/assets/index.html", "../../mini-apps/enter-radar/index.html"):
        splice_html(os.path.join(ROOT, rel))
    print("items:", len(ITEMS))
    for c in ("game", "drama", "movie", "anime", "music"):
        print(" ", c, sum(1 for i in ITEMS if i["cat"] == c))
    print("posters:", len(POSTERS))
    print("images:", len(ITEMS), "장 검사 통과 (중복 0)")


if __name__ == "__main__":
    if "--check-images" in sys.argv:
        _probs = check_images(strict=False)
        print("이미지 문제:", len(_probs))
        for p in _probs:
            print("  -", p)
        sys.exit(1 if _probs else 0)
    main()
