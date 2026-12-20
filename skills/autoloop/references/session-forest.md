# 세션 숲 범위 witness 확인 (Session forest witness)

## 숲 범위 확인 (Forest scope check)

scribe에 위임하기 전에, 아래 조건 가운데 하나라도 맞으면 witness를 **세션 숲 범위**(session forest scope)로 띄운다. 이 세션의 승인 기준선 묶음이 있으면 함께 넘기고, 기억에 의존해 다시 만들어 내지 않는다.

| 조건 | witness 범위 |
|---|---|
| 세션에서 서로 다른 파일을 3개 이상 건드렸다 | `session-forest` |
| 세션의 사용자 발화 가운데 범위를 넓히는 표현("전체", "모든", "시스템 전반", "일관되게", "across all" 등)이 하나라도 있다 | `principle-coverage` |
| `loop.yaml`에 `witness.forest: required`가 있다 | 선언한 대로 |

autoloop 밖 세션의 명시적 마무리에서도 scribe가 이 표를 그대로 쓴다(`skills/scribe/SKILL.md` §언제 위임하는가). 그때 `loop.yaml` 줄은 해당하지 않는다.

숲 범위 witness는 (a) 세션 전체의 사용자 발화를 차례대로 모은 것(메인 기억이 아니라 `scripts/user-turns.py` 출력 그대로, 가져오는 방법은 `skills/autoloop/references/dispatch.md` §6b), (b) 있을 때는 승인 기준선 묶음, (c) 세션 동안 쌓인 `git diff`를 받는다. 발견 사항은 다음과 같이 처리한다.

- `PASS` 또는 `WARN` → scribe 위임으로 넘어간다. WARN은 사용자에게 그대로 보여 주고, 사용자가 무시하기로 할 수 있다.
- `BLOCK` → 평범한 keep 종료라면 아직 scribe에 위임하지 않는다. BLOCK 발견 사항을 사용자에게 보고한다. 루프 종료를 멈추고, 고칠지([Execute]로 돌아간다) 무시할지(불일치를 인정하고 진행한다)는 사용자가 정한다.
- `AUTHORITY_CONFLICT` → 평범한 종료라면 scribe에 위임하지도 `[Execute]`로 돌아가지도 않는다. 서로 부딪치는 출처를 보고하고, 어느 쪽 지시를 고칠지 사용자가 정할 때까지 기다린다.
- `INSUFFICIENT_GROUND_TRUTH` → 사용자에게 보고하고 scribe 위임으로 넘어간다.

메인 세션 혼자서는 세션이 끝날 때 "숲 검토"를 믿을 만하게 해낼 수 없다. 이 확인은 그 검토를 구조로 대신한다. 사용자 발화만 보도록 격리된 비교자는, 여러 파일에 반쯤만 적용했거나 끊긴 참조를 남긴 종류의 누락을 잡는다. 메인 세션의 추론은 이런 누락을 그냥 통과시키기 쉽다. 전체 정의는 `agents/sonmat-witness.md` §범위 규모 (Scope scales)를 본다.
