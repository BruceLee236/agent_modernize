# 코드 리뷰 — 올리기 (review-diff, 기준점 baseline-upgrade 대비)

결론: **필수 수정 없음.** 목표 환경 `Ran 22 tests … OK`, 바뀐 파일은 모두 승인된 「바꿀 파일」 안.

## 리뷰의 참고 4건과 처리
| 참고 | 처리 |
|---|---|
| 실제 DB 이관 미확인 | 원본 DB 복사본(`../bakerydemodb.baseline`을 저장소 밖에 복사)에 `.venv-new`로 `migrate`: 페이지 31 · 이미지 37 · 폼 제출 1 · 태그 13 · 블로그 태그 12 그대로, 페이지 목록(id · 제목 · slug · 공개) 해시 동일. 복사본에서 띄운 서버의 API 7종이 golden과 같음. **실제 `bakerydemodb`에는 적용하지 않음** |
| 마이그레이션 머리말 Django 6.1.4 | 6.0.11에서 `makemigrations --check --dry-run` → `No changes detected` (내용 문제 없음, 머리말은 생성 당시 판) |
| 영향 요약 숫자 | 수정함 |
| 아이콘 정적 파일 | 복사본 서버에서 `/static/fontawesome/css/fontawesome.css` · `…/fonts/fontawesome-webfont.woff2` 200. 파일은 원본(1.1.4)과 바이트 동일. 눈으로 본 확인은 아직 없음 |

## 이번 올리기에서 알게 된 것 (결정과 함께)
- Django 6.1은 Wagtail 8.1 마이그레이션과 권한 이름 변경이 겹쳐 `migrate` 끝에서 실패 → `Django>=6.0,<6.1`로 고정
- Wagtail 6.0부터 검색 기록 복사 마이그레이션이 no-op → 2.16에서 한 번에 올리면 `wagtailsearch_query` 6건 · `querydailyhits` 6건은 이관되지 않음(페이지 · 이미지에는 영향 없음)
- `bread` 검색 기대값 6→5건: 원본 DB 검색의 id 충돌 오탐(Bagel) 제거
- 화 · 목 영업 상태가 항상 closed인 원본 버그는 그대로 유지
