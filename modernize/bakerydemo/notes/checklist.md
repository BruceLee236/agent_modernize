# 지킬 기능 체크리스트 (2022 원본에서 실제로 확인한 값, 2026-12-09)

환경: macOS · `.venv/bin/python` (3.10.22, Django 4.0.10, Wagtail 2.16.3, Pillow 9.5.0) · `runserver 8040`
DB: 페이지 31행(루트 포함, API 공개 30건) · 이미지 37 · 사이트 1

## 화면 (모두 HTTP 200 확인)
| 화면 | 확인한 값 |
|---|---|
| `/` | 제목 "Welcome to the Wagtail Bakery!" |
| `/blog/` | 글 6개, 순서: Great Icelandic Baking Show → Desserts with Benefits → Bread and Circuses → Joy of (Baking) Soda → Greatest Thing Since Sliced Bread → Tracking Wild Yeast |
| `/blog/tags/yeast` | 301 → 슬래시 URL, 글 3개(Tracking Wild Yeast, Bread and Circuses, Joy of Soda). 태그: baking dessert fermentation fire grain sandwich soda yeast |
| `/breads/` | 11종 (Anadama … Bolani), 각 항목에 `Origin` 표시 |
| `/locations/` | 6곳. **제목과 slug가 어긋남**: Hof=`new-york`, Vik=`london`, Selfoss=`wellington`, Reykjavik, Höfn=`hofn`, Akranes. 기대값은 이 현재 값 |
| `/locations/reykjavik/` | "This location is currently open" 문구 + Opening hours 목록(`MON: 09:00 - 18:00 UTC` …) |
| `/search/?q=bread` | 결과 6건(`<h4>`), `iceland` 7건, `yeast` 1건 |
| `/contact-us/` | 필드: subject · your_name · your_email · purpose(Comment/Question/Feedback) · body. 제출 시 감사 화면 |
| `/gallery/`, `/sitemap.xml` | 200 |
| ☰ 메뉴 | `button.navbar-toggle[data-toggle=collapse][data-target=#main-navigation]` — jQuery·bootstrap.js 의존 |

## 외부 연동 API
- `/api/v2/pages/` 기본 20건, `meta.total_count` 30, 항목 키 `id, meta, title`, meta 키 `type, detail_url, html_url, slug, first_published_at, locale`
- `limit` 20 초과 시 400 `{"message": "limit cannot be higher than 20"}` — 이것도 현재 동작
- `/api/v2/images/` total_count 37
- 주의: 응답의 `detail_url`은 `127.0.0.1:8000`(사이트 설정값)이라 포트와 무관하다

## 테스트 설계에 영향 주는 사실
1. **영업 상태 문구는 시간에 따라 바뀐다.** `locations/models.py:186` `datetime.now()` 사용 → 테스트는 시간을 고정해야 한다
2. **검색은 DB를 쓴다.** `search/views.py`의 `query.add_hit()`이 검색마다 `wagtailsearch_query*`에 쓴다. 이번 확인으로 오늘 날짜 hit 3건이 `bakerydemodb`에 추가됐다(`bread` `iceland` `yeast`). 페이지·이미지 수에는 영향 없음
3. **문의 폼은 DB에 쓴다**(`wagtailforms_formsubmission`). 테스트는 임시 DB에서만 제출한다
4. 위치 slug 불일치(위 표) — 기대값을 임의로 "정리"하지 않는다
