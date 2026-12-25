## 3. 루프 정의 템플릿 (Loop Definition Templates)

### 개발 루프 (Dev loop)
```yaml
loop:
  name: "Feature / bug fix"
  modify: "src/ relevant files"
  run: "uv run pytest tests/ -v"
  evaluate:
    metrics: ["test_pass_rate"]
  judge:
    keep: "All tests pass"
    discard: "Existing tests broken"
    refine: "New tests pass, some existing fail"
  witness:
    commit: skip        # default; `required` runs witness every iteration
    forest: required    # loop-exit forest check
  exit: "All tests pass + self-review done"
```

### 글쓰기 루프 (Writing loop)
```yaml
loop:
  name: "Editing pass"
  modify: "target document"
  run: "One editing pass — show diff"
  evaluate:
    criteria: ["consistency", "flow", "conciseness"]
    require_user_confirmation: true
  judge:
    keep: "Improved over previous"
    discard: "Worse — original was better"
    refine: "Partly improved, partly over-edited"
  witness:
    commit: skip        # default
    forest: required    # still worth checking at exit
  exit: "Fewer than 5 changes in a pass"
```

`require_user_confirmation: true`는 글쓰기나 디자인처럼 자동 판단을 믿기 어려운 분야에 쓴다. keep/discard 전에 반드시 바뀐 내용을 보여 주고 승인을 받는다.

### `witness` 필드 참조 (field reference)

루프 정의마다 witness 범위를 지정하는 것이 좋다. 생략하면 `commit: skip`과 `forest: required`가 기본값이다.

| 필드 | 값 | 뜻 |
|---|---|---|
| `witness.commit` | `required` \| `optional` \| `skip` | `[Judge]` keep 파이프라인에서 commit-gate witness를 돌릴지 정한다. 기본값 `skip`이면 돌리지 않고 의도와의 일치는 루프를 끝낼 때 확인한다. `required`는 회차 커밋이 곧바로 배포되거나 되돌리기 어려울 때 쓴다. `optional`이면 witness를 돌리되 발견 사항은 참고용으로 보여 준다. |
| `witness.forest` | `required` \| `optional` \| `skip` | 루프를 끝낼 때 session-forest witness를 돌릴지 정한다. 세션에서 파일을 3개 이상 건드렸거나 사용자가 범위를 넓히는 지시를 했으면 기본값은 `required`다. `skip`은 명시적으로 파일 하나만 다루는 루프에만 알맞다. |

두 필드 모두 메인 세션이 실행 중에 스스로 바꿀 수 없다. 켠 관문을 끄거나 `witness.forest`를 `skip`으로 두려면 `loop.yaml`에 미리 선언해야 한다. 근거는 `agents/sonmat-witness.md` §witness를 부르는 때 (When witness is invoked)를 본다.
