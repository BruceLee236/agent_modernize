# 검증 기준 — bakerydemo 올리기

이 표들은 도구가 아니라 사람과 Claude가 채우는 기록이다. 기준점 커밋(`baseline-upgrade`) 뒤에는 「문제 기록」 절만 고쳐 적는다.

## 지킬 기능
`feature-tests` 스킬이 채운다. 번호 · 기능 이름은 `notes/checklist.md`의 말 그대로 쓴다.

| 번호 | 기능 | 테스트 이름 | 원본(2022) 결과 | 목표 판 결과 |
|---|---|---|---|---|
| F1 | 메뉴: 홈과 위 메뉴로 모든 화면에 간다 | `test_f1_menu_reaches_every_screen` | 통과 | 통과 |
| F1 | 메뉴: 좁은 화면에서는 ☰ 단추로 메뉴가 열린다 (마크업만 확인) | `test_f1_menu_mobile_toggle_markup` | 통과 | 통과 |
| F2 | 블로그: 글 목록의 순서가 그대로이다 | `test_f2_blog_list_order` | 통과 | 통과 |
| F2 | 블로그: 태그를 누르면 그 태그의 글만 남는다 | `test_f2_blog_tag_filters` | 통과 | 통과 |
| F3 | 빵: 빵마다 원산지와 종류가 보인다 | `test_f3_breads_origin_and_type` | 통과 | 통과 |
| F4 | 매장: 목록과 영업시간이 그대로이다 | `test_f4_locations_list_and_hours` | 통과 | 통과 |
| F4 ★ | 매장: 영업 상태 문구(열린 시각) | `test_f4_location_status_open_inside_hours` | 통과 | 통과 |
| F4 ★ | 매장: 영업 상태 문구(경계 09:00 · 08:59 · 18:00 · 18:01) | `test_f4_location_status_boundaries` | 통과 | 통과 |
| F4 ★ | 매장: 영업 상태 문구가 요일마다 다르다 | `test_f4_location_status_depends_on_weekday` | 통과 | 통과 |
| F4 ★ | 매장: 화요일 · 목요일은 항상 닫힘(원본의 알려진 동작) | `test_f4_location_status_tuesday_and_thursday_always_closed` | 통과 | 통과 |
| F5 | 검색: 맞는 글 · 빵 · 매장이 나온다 | `test_f5_search_results` | 기대값 변경 전 통과(Bagel 포함 6건) | 통과 |
| F5 | 검색: 검색어가 없으면 결과가 비어 있다 | `test_f5_search_without_query` | 통과 | 통과 |
| F6 | 문의: 입력 칸이 그대로 있다 | `test_f6_contact_form_fields` | 통과 | 통과 |
| F6 | 문의: 보내면 감사 화면 · 저장 · 메일 | `test_f6_contact_submit_shows_thanks` | 통과 | 통과 |
| F6 | 문의: 빠진 칸이 있으면 저장되지 않는다 | `test_f6_contact_invalid_is_not_saved` | 통과 | 통과 |
| F7 ★ | 외부 연동 API: `/api/v2/pages/` 항목 이름과 값 | `test_f7_api_pages` | 통과 | 통과 |
| F7 ★ | 외부 연동 API: 종류별 `fields=*` | `test_f7_api_pages_by_type_with_fields` | 통과 | 통과 |
| F7 | 외부 연동 API: limit 20 초과는 거절 | `test_f7_api_limit_error` | 통과 | 통과 |
| F8 ★ | 외부 연동 API: `/api/v2/images/` | `test_f8_api_images` | 통과 | 통과 |
| F9 ★ | 데이터: 페이지 31 · 이미지 37 · 종류별 수 | `test_f9_data_counts` | 통과 | 통과 |
| F10 | 갤러리 (체크리스트에 없던 기능) | `test_f10_gallery` | 통과 | 통과 |
| F10 | 사이트맵 (체크리스트에 없던 기능) | `test_f10_sitemap` | 통과 | 통과 |

원본 환경 요약: 기준점 커밋(ae99e7b)에서 `Ran 22 tests … OK`(두 번 실행해 같음). 목표 환경(Python 3.12.16 · Django 6.0.11 · Wagtail 8.1): `Ran 22 tests … OK`. ★ = 올리면서 깨지기 쉬운 기능.

### 뮤테이션 확인 (일부러 넣은 버그를 테스트가 잡는가)
저장소 밖 복사본에서 앱 코드에 버그를 하나씩 넣고 목표 환경에서 22개 테스트를 돌렸다. **14개 중 13개를 잡았다.**

| 기능 | 넣은 버그 | 결과 | 잡은 테스트 |
|---|---|---|---|
| F2 | 블로그 순서 뒤집기 | 잡았다 | `test_f2_blog_list_order` |
| F2 | 태그 필터 제거 | 잡았다 | `test_f2_blog_tag_filters` |
| F4★ | 영업 마감 경계 한 칸(`gte`→`gt`) | 잡았다 | `test_f4_location_status_boundaries` |
| F4★ | 영업 시작 경계 한 칸(`lte`→`lt`) | 잡았다 | `test_f4_location_status_boundaries` |
| F4★ | 화·목 버그를 고쳐 버리기 | 잡았다 | `…tuesday_and_thursday_always_closed` |
| F3 | 빵 원산지 표시 제거 | 잡았다 | `test_f3_breads_origin_and_type` |
| F3 | 빵 목록 쪽 크기 12→5 | 잡았다 | `test_f3_breads_origin_and_type` |
| F5 | 검색에서 블로그 빼기 | 잡았다 | `test_f5_search_results` |
| F5 | 검색에서 매장 빼기 | 잡았다 | `test_f5_search_results` |
| F6 | 문의 감사 문구 제거 | 잡았다 | `test_f6_contact_submit_shows_thanks` |
| F7★ | API pages 이름 바꾸기 | 잡았다 | `test_f7_api_pages` 외 2개 |
| F8★ | API images 제거 | 잡았다 | `test_f8_api_images` |
| F10 | 사이트맵 제거 | 잡았다 | `test_f10_sitemap` |
| F1 | 메뉴에서 `in_menu()` 필터 제거 | **놓쳤다 (동치 변이)** | — |

놓친 1건은 테스트의 빈틈이라기보다 데이터의 한계다: 예제 데이터에서 메뉴에 오르는 페이지 6개가 모두 `show_in_menus=1`이고 숨긴 페이지가 없어서 필터를 지워도 화면이 같다. 숨긴 페이지가 생겼을 때의 동작은 이 데이터로는 확인할 수 없다.

### 기대값 변경 (기준점 이후, 사람이 승인)
- 일자: 2026-12-09. 승인: 사람(대화에서 「권장안으로 진행」).
- `test_f5_search_results`의 `bread` 검색 기대값: 6건 → 5건(`/breads/bagel/` 제거). 이유: 원본 Wagtail 2.16의 DB 검색이 id가 같은 이미지(id 39 「Rye Bread」)를 빵 페이지 39번 Bagel의 일치로 잘못 인식한 오탐이다(Bagel의 본문은 비어 있고 제목에 bread가 없다). Wagtail 8에서 사라졌다. 그래서 이 한 기능은 원본 환경에서 새 기대값으로는 통과하지 않는다.
- 테스트의 임포트 경로: `wagtail.models` 우선, 없으면 `wagtail.core.models`(양쪽 판에서 돌게). 기대값 변경 아님.

## 문제 기록

### 원인 분석 추천안
`analyze-cause` 스킬이 채운다.

- 원인: Wagtail 2.16이 Django<4.1 · Pillow<10 등 상한을 걸어 Django 6 · Python 3.12로 갈 수 없다. 앱 코드는 `wagtail.core` · `edit_handlers` 등 옛 경로를 쓴다(notes/analysis.md §1~2).
- 추천 방법과 이유: (가) 새 가상환경(.venv-new)에 목표 판을 한 번에 설치하고 테스트로 실패한 곳을 고친다 — 요청서가 「한 번에」이고 원본 .venv를 건드리지 않아 되돌리기 쉽다.
- 바꿀 파일: requirements/base.txt · bakerydemo/settings/base.py · bakerydemo/urls.py · bakerydemo/search/views.py · bakerydemo/base/models.py · bakerydemo/base/blocks.py · bakerydemo/base/wagtail_hooks.py · bakerydemo/base/management/commands/load_initial_data.py · bakerydemo/base/templatetags/navigation_tags.py · bakerydemo/blog/models.py · bakerydemo/breads/models.py · bakerydemo/locations/models.py · bakerydemo/templates/includes/head.html · bakerydemo/base/fixtures/bakerydemo.json · bakerydemo/base/migrations/0001_initial.py · bakerydemo/base/migrations/0002_auto_20170329_0055.py · bakerydemo/blog/migrations/0001_initial.py · bakerydemo/blog/migrations/0003_auto_20170329_0055.py · bakerydemo/breads/migrations/0001_initial.py · bakerydemo/breads/migrations/0003_auto_20170329_0055.py · bakerydemo/locations/migrations/0001_initial.py · bakerydemo/locations/migrations/0003_auto_20170329_0055.py · bakerydemo/base/migrations/0007_alter_formfield_choices_and_more.py · bakerydemo/blog/migrations/0004_alter_blogpagetag_tag.py · bakerydemo/static/fontawesome/
  (범위 변경 이력: 처음 추천안에서 빠졌던 것 — 기존 마이그레이션 8개의 임포트 경로, 예제 데이터의 형식 3종, head.html과 static/fontawesome(wagtailfontawesome 대체), 새 마이그레이션 2개 — 를 사람이 승인해 더했다. api.py · gallery_tags.py · production.txt는 바꿀 필요가 없었다.)
- 건드리지 않을 파일: bakerydemo/tests/ · bakerydemo/media/ · bakerydemodb · notes/request.md · 위 목록 밖의 기존 마이그레이션
- 영향 요약: 파일·폴더 25개 항목(앱 코드 12 · 템플릿 1 · 예제 데이터 1 · 마이그레이션 10 · 정적 파일 폴더 1 · 설치 목록 1에 설정 포함)을 바꾸면 메뉴 · 블로그 · 빵 · 매장 · 검색 · 문의 · API · 데이터 전 기능이 영향을 받는다. 결과: 22개 테스트가 목표 환경에서 모두 통과.

### 영향 범위
앞 세 칸은 `analyze-cause`, 마지막 칸은 `feature-tests`가 채운다.

| 바꿀 코드 | 영향받는 기능 | 지킬 기능 번호 | 실행하는 테스트 |
|---|---|---|---|
| `wagtail.core` 임포트 (모든 모델 · 블록 · 뷰) | 모든 페이지 화면, 메뉴, 검색, API | F1 · F2 · F3 · F4 · F5 · F7 · F9 | 위 표의 모든 테스트 |
| `edit_handlers` 패널 34곳 | 페이지 모델 로딩 (`/admin/`은 범위 밖이지만 모델 정의가 같은 파일) | 새 기능 | 모든 테스트가 모델을 불러오므로 간접 확인. 패널 동작 자체(`/admin/`)는 테스트 없음 — 범위 밖 |
| `StreamField` 선언 7곳 | 블로그 · 빵 · 매장 · 홈 · 갤러리 본문 표시 | 새 기능 | F7(`fields=*`의 본문 값) · F10 갤러리. 본문 **화면** 글자 비교는 없음 — 더할지 사람이 정한다 |
| `base/wagtail_hooks.py` (modeladmin) | 서버 기동 자체 | 새 기능 | 모든 테스트(앱 로딩) |
| `settings/base.py` (`USE_L10N`, 앱 목록) | 모든 화면 | 새 기능 | 모든 테스트 |
| `api.py` | 외부 연동 API 응답 (`/api/v2/pages/` · `/api/v2/images/`) | F7 · F8 | `test_f7_*` · `test_f8_api_images` |
| `search/views.py` | 검색 (글 · 빵 · 매장) | F5 | `test_f5_*` |
| `blog/models.py` | 블로그 목록 순서 · 태그 필터 | F2 | `test_f2_*` |
| `breads/models.py` | 빵 원산지 · 종류 | F3 | `test_f3_breads_origin_and_type` |
| `locations/models.py` | 매장 영업시간 · 영업 상태 문구 | F4 ★ | `test_f4_*` (시간 고정) |
| `base/models.py` (FormPage 등) | 문의 폼 제출 · 감사 화면 | F6 | `test_f6_*` |
| 체크리스트에 없는 기능 | 갤러리(`/gallery/`) · 사이트맵(`/sitemap.xml`) | F10 | `test_f10_*` |
