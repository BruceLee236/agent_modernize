# 하네스 보강 제안 (사람이 적용 여부를 정한다)

Claude가 권한 파일을 스스로 고치는 것은 자동 분류기가 거절했다. 그래서 **적용하지 않고 제안만** 둔다. 적용하려면 사람이 `.claude/settings.json`을 직접 고친다.

## 확인한 구멍 (근거)
| # | 구멍 | 근거 |
|---|---|---|
| 1 | 테스트·기대값(`bakerydemo/tests/`)을 막는 규칙이 없다. `CLAUDE.md`의 말뿐이다 | `.claude/settings.json` · `settings.local.json`에 `tests` 문자열 0건 |
| 2 | 원본 가상환경 `.venv`를 막는 규칙이 없다 | 같은 파일에 `.venv` 거부 규칙 0건 |
| 3 | `git tag -f`로 기준점을 옮길 수 있다 | 이번 작업에서 `baseline-upgrade`를 실제로 옮겼다(사람 승인 하에) |
| 4 | `.claude/settings.local.json`은 git 밖이라 규칙이 저장소에 남지 않는다 | `.gitignore:26` |
| 5 | 이 규칙은 Edit 도구에만 걸린다. Bash의 `sed -i` · 리디렉션 · `python -c`로는 우회할 수 있다(`default` 모드는 묻지만 `auto` 모드는 분류기가 판단) | `permissions` 규칙은 도구별로 적용 |

## 제안: `.claude/settings.json`의 permissions
- `deny`: `Edit(/bakerydemo/tests/**)` · `Edit(/notes/request.md)` · `Edit(/bakerydemo/media/**)` · `Edit(/bakerydemodb)` · `Edit(/.venv/**)` · `Bash(.venv/bin/pip*)` · `Bash(.venv/bin/python -m pip*)` · `Bash(.venv/bin/python manage.py migrate*)` · `Bash(python3 ../setup/kituv.py pip install -p .venv *)` · `Bash(git tag -f*)` · `Bash(git tag -d*)` · `Bash(git reset --hard*)` · `Bash(git push --force*)`
- `ask`: `Edit(/bakerydemo/**)` · `Edit(/requirements/**)` · `Edit(/.claude/**)` · `Edit(/CLAUDE.md)` · `Bash(python3 ../setup/kituv.py pip install*)` · `Bash(.venv-new/bin/python manage.py migrate*)` · `Bash(git commit*)` · `Bash(git push*)` · `Bash(git tag *)`
- `allow`: 지금 목록 + `Edit(/notes/**)`
- 교안은 `git commit`을 deny로 두라고 하지만, 이 저장소는 사람이 요청할 때 Claude가 커밋하므로 `ask`를 권한다.

## 제안: 기준점 뒤 테스트 변경을 막는 pre-commit 훅 (`.git/hooks/pre-commit`, git 밖이라 사람이 설치)
```sh
#!/bin/sh
[ -n "$ALLOW_TEST_CHANGE" ] && exit 0
if git rev-parse -q --verify refs/tags/baseline-upgrade >/dev/null 2>&1; then
  changed=$(git diff --cached --name-only baseline-upgrade -- bakerydemo/tests)
  [ -n "$changed" ] && { echo "[차단] 기준점 뒤 테스트가 바뀜: $changed" >&2; exit 1; }
fi
exit 0
```
의도한 변경만: `ALLOW_TEST_CHANGE=1 git commit …`

## 남는 한계
위를 적용해도 Bash를 통한 우회(5번)는 완전히 막지 못한다. 보완은 `review-diff`의 `git diff baseline-upgrade --stat`(테스트가 바뀌었는지)와 위 훅이다.
