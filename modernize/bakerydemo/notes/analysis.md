# 원인 · 범위 분석 — bakerydemo 올리기

표시: [확인] 설치된 패키지 메타데이터나 코드 검색으로 직접 확인 / [추측] 목표 판을 받아 보기 전이라 확인하지 못함.
분석 시각: 2026-12-09. 내려받기는 하지 않았다(PyPI 접근 전).

## 1. 의존성 사슬 (설치된 Wagtail 2.16.3의 `Requires-Dist`에서 읽음) [확인]

| Wagtail 2.16.3이 요구 | 목표와 부딪히는 곳 |
|---|---|
| `Django >=3.2,<4.1` | 목표 Django 6은 이 범위 밖 → Wagtail을 올리지 않고는 Django를 올릴 수 없다 |
| `Pillow >=4.0.0,<10.0.0` | 설치된 Pillow 9.5.0 (`lock-2022.txt`). Python 3.12용 설치 파일이 없다는 교안 주장은 [추측] |
| `Willow >=1.4,<1.5` · `django-modelcluster >=5.2,<6.0` · `django-taggit >=2.0,<3.0` · `django-treebeard >=4.5.1,<5.0` · `djangorestframework >=3.11.1,<4.0` · `django-filter >=2.2,<22` · `draftjs-exporter <3` · `beautifulsoup4 <4.10` | 상한이 모두 걸려 있어 한 패키지만 올릴 수 없다 → **Wagtail을 먼저 올려야 나머지가 풀린다** |

사슬 요약: `Django 6` ← 막는 것 `Wagtail 2.16(Django<4.1)` ← Wagtail을 올리려면 `Python ≥3.11`(교안 [추측])이 필요 → Python 3.10으로는 목표에 갈 수 없다. 따라서 **Wagtail · Django · Python · 그 상한 패키지들은 한 묶음으로 올려야 한다.** (이것이 요청서의 「한 번에」의 근거다.)

보조 [확인]: `wagtailfontawesome 1.1.4`는 `wagtail>=1.4.0`만 요구한다 — 상한은 없지만 Wagtail 8과 실제로 호환되는지는 [추측].

## 2. 코드에서 깨질 곳 (검색한 패턴과 건수) [확인: 현재 코드의 사용 건수 / 추측: 목표 판에서 사라졌는지]

| 후보 | 검색한 패턴 | 건수 | 근거 |
|---|---|---|---|
| 옮겨진 임포트 `wagtail.core` | `from wagtail.core…` (7 models + 4 fields + 1 blocks + 1 단독) | 13줄, 파일 8개 | `base/models.py` `blog/models.py` `breads/models.py` `locations/models.py` `blocks.py` `search/views.py` `urls.py` `navigation_tags.py` 등. Wagtail 3.0에서 `wagtail`로 이동은 [추측] |
| 옮겨진 `edit_handlers` | `wagtail.admin.edit_handlers` 4 · `wagtail.images.edit_handlers` 4 · `wagtail.snippets.edit_handlers` 1 | 9줄 | 4개 모델 파일. 패널 사용 총 34곳(`StreamFieldPanel` `ImageChooserPanel` 등) — `FieldPanel`로 통합은 [추측] |
| `StreamField(` 선언 | `StreamField\(` | 7곳 | `use_json_field` 인자가 0곳. 새 판에서 JSON 필드로 바뀐 것과 마이그레이션 필요 여부는 [추측] |
| `modeladmin` | `wagtail.contrib.modeladmin` | 1줄(`base/wagtail_hooks.py`) + `settings/base.py` 앱 등록 | 별도 패키지로 분리됐다는 것은 [추측] |
| 설정 파일 | `USE_L10N = True`(`settings/base.py:152`), `INSTALLED_APPS`의 `wagtail.core` · `debug_toolbar` | — | Django 5에서 `USE_L10N` 제거는 [추측] |
| 마이그레이션 | wagtail 필드를 참조하는 마이그레이션 | 9개 파일 | 이 파일들이 새 판에서 임포트되는지는 설치 후 확인 |
| 템플릿 | `{% load … %}` 태그 라이브러리 | `wagtailcore_tags` `wagtailimages_tags` `wagtailuserbar` `wagtailfontawesome` 등 | 이름 유지 여부 [추측] |
| 프런트 | jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond | `templates/base.html:42-43` `includes/head.html:46-47` | 낡았지만 **판 올리기를 막지는 않는다.** 올릴지는 별도 결정 |

Django 쪽 직접 문제(`ugettext` `force_text` `render_to_response` `url()` `default_app_config`): 검색 결과 **0건** [확인]. Django 4.0 → 6에서 코드 수정이 필요한 곳은 `USE_L10N` 하나뿐으로 보인다(제거 여부는 [추측]).

## 3. 올리는 방법 두 가지

| | (가) 새 가상환경에 목표 판을 한 번에 설치하고, 실패하는 곳을 테스트로 찾아 고친다 | (나) 중간 판(예: Wagtail LTS)을 거쳐 나눠 올린다 |
|---|---|---|
| 바꿀 파일 | 위 표의 앱 파일 + `requirements/*.txt` + 설정 | 단계마다 같은 파일을 여러 번 |
| 위험 | 한 번에 터지는 곳이 많아 원인 구분이 어렵다 | 단계마다 Python · Django 조합이 달라 가상환경을 여러 개 만든다 |
| 되돌리기 | 기준점 태그 + 가상환경 삭제로 충분(`.venv`는 그대로) | 단계마다 기준점이 필요 |
| 지킬 기능 | 테스트가 모두 통과할 때까지 같은 기준으로 확인 | 단계마다 확인 |

**추천: (가).** 요청서의 목표가 「한 번에」이고, 원본 가상환경(`.venv`)을 건드리지 않으므로 되돌리기가 쉽다. 막히면 (나)로 전환한다(기준점은 이미 있다).

## 4. 영향 범위
- 앱 파일 12개가 wagtail을 임포트한다. 그 중 화면이 쓰는 모델 파일 4개(`base` `blog` `breads` `locations`)가 가장 크다.
- 영향받는 기능: 메뉴 · 블로그 · 빵 · 매장 · 검색 · 문의 · API · 데이터 (요청서 여덟 줄 전부). 체크리스트에 없는 기능: **갤러리**(`GalleryPage` · `/gallery/`)와 **사이트맵**(`/sitemap.xml`) — 테스트에 더할 줄로 제안한다.
- `bakerydemo/tests/`는 아직 없다.

## 5. 건드리지 않을 것
`bakerydemo/base/fixtures/` · `bakerydemo/media/` · `bakerydemodb` · `notes/request.md` · `settings/base.py`의 SECRET_KEY · API 키(범위 밖) · `/admin/`용 패널은 임포트만 맞추고 동작은 바꾸지 않는다.

## 6. 확인하지 못한 것
1. **목표 판 조합이 실제로 설치되는지.** 「Wagtail 8.1」이 PyPI에 있고 그 요구 판이 Django 6 · Python 3.12와 맞는지는 받아 봐야 안다. (교안의 가정.)
2. 목표 판에서 사라진 이름의 정확한 목록(위 표의 「추측」 줄 전부).
3. `/api/v2/` 응답 형식이 8.1에서 바뀌는지 → 골든 파일 비교로 확인.
4. 취약점 건수(교안 「100건 이상」)는 직접 집계하지 않았다.
5. `wagtailfontawesome` 등 서드파티 패키지가 새 판을 지원하는지.
