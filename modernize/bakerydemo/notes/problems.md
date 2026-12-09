# 풀 문제 (problems)

문제 하나에 넷: 문제 · 근거 · 완료 상태 · 확인 방법. 근거는 `notes/gap.md`의 줄 번호다. 상태는 2026-12-09 기준.

## P1. 판 사슬로 목표 판을 설치할 수 없다 — 해결
- 문제: Wagtail 2.16이 Django · Pillow 등 상한을 걸어 하나만 올릴 수 없다. Python 3.10으로는 8.1을 쓸 수 없다.
- 근거: gap.md A1 · A2 · A3
- 완료 상태: `.venv-new`에서 Python 3.12.x · Django 6.x · Wagtail 8.1
- 확인 방법: `python3 ../setup/kituv.py pip list -p .venv-new` → python 3.12.16 · django 6.0.11 · wagtail 8.1

## P2. 옛 임포트 경로와 패널로 앱이 뜨지 않는다 — 해결
- 근거: gap.md B1 · B2 · B3 · B6
- 완료 상태: `manage.py check`가 오류 없이 끝난다(경고는 `WAGTAILADMIN_BASE_URL` 하나)
- 확인 방법: `.venv-new/bin/python manage.py check`

## P3. 마이그레이션 · 예제 데이터 · 모델 정의가 새 판과 어긋난다 — 해결
- 근거: gap.md B4 · B5 · B7
- 완료 상태: 임시 DB에 예제 데이터가 적재되고, `makemigrations --check`에 변경 없음
- 확인 방법: `.venv-new/bin/python manage.py test bakerydemo` → `Ran 22 tests … OK` · `.venv-new/bin/python manage.py makemigrations --check --dry-run` → `No changes detected`

## P4. wagtailfontawesome 비호환 — 해결
- 근거: gap.md A4
- 완료 상태: 패키지 없이 푸터 · 빵 부스러기 아이콘 CSS가 같은 파일로 제공된다
- 확인 방법: 서버를 띄워 `/static/fontawesome/css/fontawesome.css` 200 + 브라우저에서 푸터 아이콘 확인(눈으로 보는 확인은 아직 미실시)

## P5. modeladmin 분리 — 해결
- 근거: gap.md A5
- 완료 상태: `wagtail-modeladmin` 설치, 서버 기동
- 확인 방법: `manage.py check` 통과(위 P2와 같음)

## P6. Django 6.1에서 migrate가 끝에서 실패한다 — 해결(6.0 고정)
- 근거: gap.md A6
- 완료 상태: `Django>=6.0,<6.1`이고 `migrate`가 오류 없이 끝난다
- 확인 방법: DB 복사본에서 `migrate` → 종료 코드 0

## P7. 테스트가 0개였다 — 해결
- 근거: 원본 저장소에 테스트 파일 0개(`git ls-tree -r legacy-start`에서 test 0건)
- 완료 상태: 지킬 기능마다 테스트가 있고 목표 환경에서 모두 통과
- 확인 방법: `.venv-new/bin/python manage.py test bakerydemo` → 22개 OK

## P8. 검색 기록 12건이 한 번에 올리면 이관되지 않는다 — 해결
- 문제: Wagtail 6.0부터 복사 마이그레이션이 no-op이라 `query` 6 · `querydailyhits` 6이 새 테이블로 안 간다.
- 근거: gap.md B8
- 완료 상태: 실제 DB의 새 테이블 `wagtailsearchpromotions_query` 6 · `…_querydailyhits` 6이 원본 값과 같다
- 처리: 실제 `bakerydemodb`에 `migrate` 후 `../bakerydemodb.baseline`에서 `INSERT … SELECT`로 복원(백업 JSON: `../search-history-2022.json`), 이어서 `update_index`.
- 확인 방법: `sqlite3 bakerydemodb "attach '../bakerydemodb.baseline' as old; select count(*) from main.wagtailsearchpromotions_query q join old.wagtailsearch_query o on o.id=q.id and o.query_string=q.query_string"` → 6 (`querydailyhits`도 6). 결과: 6 · 6 일치

## P9. 지원 끝난 프런트 JS — 미해결(범위 밖으로 둠)
- 문제: jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond. ☰ 접기가 의존한다.
- 근거: gap.md C의 F1 · `templates/base.html:42-43` · `includes/head.html:46-47`
- 완료 상태: (선택) 의존 제거 또는 교체. 완료 조건 넷에는 포함되지 않아 이번에는 손대지 않았다.
- 확인 방법: 브라우저 폭 좁혀 ☰ 단추로 메뉴 열기

## P10. 알려진 취약점 — 해결 (140건 → 0건, 직접 집계)
- 문제: 2022 설치 목록에 알려진 취약점이 걸려 있다(교안: 「100건 이상」).
- 근거: `../setup/lock-2022.txt`(38개 패키지)를 `pip-audit --no-deps --disable-pip`로 검사: 6개 패키지에 **140건** — Pillow 9.5.0 71건 · Wagtail 2.16.3 37건 · Django 4.0.10 19건 · djangorestframework 3.15.1 7건 · soupsieve 2.10 3건 · setuptools 81.0.0 3건. 교안의 수치(100건 이상, 절반이 Pillow)와 맞다.
- 완료 상태: 새 환경의 알려진 취약점이 0건
- 확인 방법: `python3 ../setup/kituv.py pip freeze -p .venv-new > freeze.txt` 후 `python3 ../setup/kituv.py tool run pip-audit -r freeze.txt --no-deps --disable-pip` → `No known vulnerabilities found`(41개 패키지). 2026-12-09 기준이며 시간이 지나면 건수는 달라질 수 있다.
