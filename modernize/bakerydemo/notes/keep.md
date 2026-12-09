# 지킬 기능 체크리스트 (keep)

한 줄 = 유저가 하는 일 → 보이는 결과. 값은 2022 원본(Wagtail 2.16, `legacy-start`)에서 직접 잰 것이다. 번호는 `notes/contract.md`의 F번호이고, 마지막 칸은 그 줄을 지키는 테스트다.
확인 방법: 원본 서버(8040)를 띄워 `curl`로 화면 · API를 읽고, 같은 값을 임시 DB 테스트로 고정했다. **브라우저로 눈으로 본 확인은 하지 않았다**(☰ 단추는 마크업만 확인).

| 번호 | 유저가 하는 일 | 보이는 결과 | 테스트 |
|---|---|---|---|
| F1 | 홈(`/`)을 연다 | 제목 "Welcome to the Wagtail Bakery!" | `test_f1_menu_reaches_every_screen` |
| F1 | 위 메뉴를 차례로 누른다 | Breads · Locations · Blog · Gallery · Contact Us · About 여섯이 모두 200으로 열린다 | 〃 |
| F1 | 좁은 창에서 ☰를 누른다 | `collapse` 단추가 `#main-navigation`을 가리키고 그 요소가 있다(실제 접기는 브라우저 JS) | `test_f1_menu_mobile_toggle_markup` |
| F2 | `/blog/`를 연다 | 글 6개, 순서: Great Icelandic Baking Show → Desserts with Benefits → Bread and Circuses → Joy of (Baking) Soda → Greatest Thing Since Sliced Bread → Tracking Wild Yeast | `test_f2_blog_list_order` |
| F2 | 태그 `yeast`를 누른다 | 그 태그의 글 3개만 남는다(Tracking Wild Yeast · Bread and Circuses · Joy of Soda). 태그 8개 모두 같은 방식 | `test_f2_blog_tag_filters` |
| F3 | `/breads/`를 연다 | 빵 11종, 빵마다 원산지(Origin)와 종류(Type). 예: Bolani = Afghanistan · Flatbread, Bhakri = India Pakistan · Unleavened Flatbread | `test_f3_breads_origin_and_type` |
| F4 | `/locations/`를 연다 | 매장 6곳. 제목과 주소가 어긋난 채로: Hof=`/locations/new-york/`, Vik=`/locations/london/`, Selfoss=`/locations/wellington/` | `test_f4_locations_list_and_hours` |
| F4 | 매장 페이지를 연다 | 요일별 영업시간(`MON: 09:00 - 18:00 UTC` …)이 보인다 | 〃 |
| F4 ★ | 영업 시간 안에 매장 페이지를 연다 | "This location is currently open", 시간 밖이면 "Sorry, this location is currently closed". 경계(09:00 · 18:00 포함)까지 | `test_f4_location_status_*` |
| F4 ★ | 화요일 · 목요일에 연다 | 영업시간 안이어도 항상 closed (원본의 알려진 동작, 그대로 유지) | `…tuesday_and_thursday_always_closed` |
| F5 | `/search/?q=bread` 등으로 검색한다 | 맞는 글 · 빵 · 매장이 나온다. `iceland` 7건 · `yeast` 1건 · `bread` 5건(원본은 6건, Bagel 오탐 제거 — 승인된 변경) | `test_f5_search_results` |
| F5 | 검색어 없이 `/search/`를 연다 | 결과가 비어 있다 | `test_f5_search_without_query` |
| F6 | `/contact-us/`를 연다 | 입력 칸: subject · your_name · your_email · purpose · body | `test_f6_contact_form_fields` |
| F6 | 문의를 보낸다 | 감사 화면("We've received your message…"), 문의가 저장되고 `us@example.com`으로 메일이 간다 | `test_f6_contact_submit_shows_thanks` |
| F6 | 빠진 칸으로 보낸다 | 감사 화면이 뜨지 않고 저장되지 않는다 | `test_f6_contact_invalid_is_not_saved` |
| F7 ★ | 외부 시스템이 `/api/v2/pages/`를 읽는다 | 항목 30건(20건씩 2쪽), 키 `id · meta · title`, 값이 golden과 같다. 종류별 `fields=*`도 같다. `limit=50`은 400 + `limit cannot be higher than 20` | `test_f7_*` |
| F8 ★ | 외부 시스템이 `/api/v2/images/`를 읽는다 | 이미지 37건, 값이 golden과 같다 | `test_f8_api_images` |
| F9 ★ | DB를 확인한다 | 페이지 31 · 이미지 37 · 종류별 수가 같다 | `test_f9_data_counts` |
| F10 | `/gallery/` · `/sitemap.xml`을 연다 (분석에서 더함) | 갤러리 200, 사이트맵 주소 30개 | `test_f10_*` |
