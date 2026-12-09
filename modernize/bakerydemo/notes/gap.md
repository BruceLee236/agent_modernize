# 차이 분석 (gap) — 2022 판과 목표(Wagtail 8.1 · Django 6 · Python 3.12) 사이

근거는 원본 코드(`legacy-start`) 기준 `파일:줄`이고, 「올려 본 결과」는 실제로 올려서 확인한 것이다(추측 아님). 표시: **막음** = 올리기를 막는 것, **깨짐** = 기능을 깰 수 있는 것.

## A. 올리기를 막는 것 (패키지 판 범위)
| # | 구분 | 무엇이 | 근거 | 올려 본 결과 |
|---|---|---|---|---|
| A1 | 막음 | `wagtail>=2.16,<2.17`이 `Django>=3.2,<4.1`을 요구 → Django 6 불가 | `requirements/base.txt:1,3` · 설치된 Wagtail 2.16.3 메타데이터 `Requires-Dist: Django (<4.1,>=3.2)` | Wagtail 8.1은 `Django>=5.2`만 요구(`wagtail-8.1.dist-info/METADATA:33`) |
| A2 | 막음 | Wagtail 2.16이 `Pillow<10`, `Willow<1.5`, `django-modelcluster<6`, `django-taggit<3`, `django-treebeard<5`, `djangorestframework<4`, `django-filter<22` 등 상한을 건다 → 하나만 올릴 수 없다 | 설치된 Wagtail 2.16.3 `Requires-Dist` 전체 | Wagtail 8.1 설치로 Pillow 13 · Willow 1.12 · modelcluster 6.5 · taggit 6.1 · treebeard 5.3으로 한꺼번에 풀림 |
| A3 | 막음 | Python 3.10.22로는 Wagtail 8.1 불가(교안: 3.11 이상) | 원본 `.venv` Python 3.10.22 | `.venv-new`(Python 3.12.16)에서 설치·구동 성공 |
| A4 | 막음 | `wagtailfontawesome>=1.1.3,<1.2`가 Wagtail 8과 비호환 | `requirements/base.txt:4` · `settings/base.py:65` | 1.2.1이 `from wagtail.core import hooks`를 써서 임포트 불가 → 제거하고 같은 CSS·글꼴을 `static/fontawesome/`로 복사 |
| A5 | 막음 | `wagtail.contrib.modeladmin`이 Wagtail 6에서 별도 패키지로 분리 | `bakerydemo/base/wagtail_hooks.py:1` · `settings/base.py:57` | `wagtail-modeladmin 2.5.0` 추가, 임포트만 `wagtail_modeladmin`으로 |
| A6 | 막음 | Django 6.1은 Wagtail 8.1 마이그레이션(`wagtailcore.0070`)과 권한 이름 변경이 겹쳐 `migrate` 끝에서 실패 | (원본 코드에는 없음 — 올리며 발견) | `Django>=6.0,<6.1`로 고정하면 통과 |

## B. 코드가 깨지는 곳
| # | 구분 | 무엇이 | 근거 | 올려 본 결과 |
|---|---|---|---|---|
| B1 | 깨짐 | `wagtail.core.*` 임포트 | `base/models.py:16-17` · `urls.py:9` · `search/views.py:5` 외 (파일 8개) | `wagtail.models` · `wagtail.fields` · `wagtail.blocks` · `wagtail`로 치환 |
| B2 | 깨짐 | `edit_handlers`와 전용 패널(`StreamFieldPanel` · `ImageChooserPanel` · `PageChooserPanel` · `SnippetChooserPanel`) | `base/models.py:8,19` · `blog/models.py:13,16,18` · `breads/models.py:7` · 사용 34곳 | `wagtail.admin.panels`, 전용 패널은 `FieldPanel`로 |
| B3 | 깨짐 | `Query` 모델 이동 | `search/views.py:6` | `wagtail.contrib.search_promotions.models.Query`로 (`get` · `add_hit` 그대로) |
| B4 | 깨짐 | 기존 마이그레이션이 `wagtail.core.blocks` · `wagtail.core.fields`를 직접 임포트 | `base/migrations/0001_initial.py:8` 외 8개 파일(170 + 20곳) | 임포트 경로만 치환(스키마 그대로) |
| B5 | 깨짐 | 예제 데이터 형식: 검색 모델 이름 · 그룹 권한 `permission_type` · 페이지 `locale` 없음 | `base/fixtures/bakerydemo.json:1142` 외 | 형식 3종만 변환(항목 252건 그대로) |
| B6 | 깨짐 | 설정 `USE_L10N`, 앱 목록 `wagtail.core` | `settings/base.py:152,60` | 삭제 / `wagtail`로 |
| B7 | 깨짐 | 새 판이 요구하는 마이그레이션 | (원본에 없음) | `base.0007` · `blog.0004` 생성, `makemigrations --check` → No changes |
| B8 | 깨짐(데이터) | Wagtail 6.0부터 검색 기록 복사 마이그레이션이 no-op → 2.16에서 한 번에 올리면 `query` 6 · `querydailyhits` 6이 이관되지 않음 | 원본 DB `wagtailsearch_query` 6건 | 별도 SQL로 복원(problems.md P8) |

## C. 지킬 기능별 위험 (keep.md의 줄마다)
| 기능 | 위험 | 근거 | 올려 본 결과 |
|---|---|---|---|
| F1 메뉴 · ☰ | 낮음: 템플릿 태그 `navigation_tags`는 `wagtail.core.models`만 바뀜. ☰는 jQuery 1.12.4 · bootstrap.js 3.3.7에 기댐(지원 종료) | `base/templatetags/navigation_tags.py:3` · `templates/base.html:42-43` | 테스트 통과. JS는 손대지 않음(올리기를 막지 않음) |
| F2 블로그 | 중간: `StreamField` · `ClusterTaggableManager` 모델 | `blog/models.py` | 통과 |
| F3 빵 | 중간: `ParentalManyToManyField` · `StreamField` | `breads/models.py` | 통과 |
| F4 매장 | 높음(시간 의존): `datetime.now()` + 요일 약어 비교 | `locations/models.py:186,188` · `locations/choices.py:4,6` | 통과(시간 고정). 화·목 항상 closed인 원본 동작 유지 |
| F5 검색 | **높음**: 검색 엔진이 바뀜(`modelsearch`), 모델 3개 하드코딩 분기 | `search/views.py:21-29` | `bread` 결과에서 오탐 Bagel 1건 사라짐(승인) |
| F6 문의 | 중간: `AbstractEmailForm` | `base/models.py` FormPage | 통과 |
| F7 · F8 API | 중간: `wagtail.api.v2` 응답 | `bakerydemo/api.py:1-4` | 값이 golden과 같음. 코드 변경 없음 |
| F9 데이터 | **높음**: 예제 데이터 형식 · 새 DB 마이그레이션 | B4 · B5 · B8 | 복사본 이관에서 페이지 31 · 이미지 37 유지 |
| F10 갤러리 · 사이트맵 | 낮음 | `base/models.py` GalleryPage | 통과 |
