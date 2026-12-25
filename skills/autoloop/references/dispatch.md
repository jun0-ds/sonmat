# 서브에이전트 위임 세부 (Dispatch details)

## worker 프롬프트 구성 (Worker prompt composition, L2/L3)
```
[1. Role]       — 1 line. Debugger/executor/researcher/reviewer.
[2. Discipline] — core.md + hints.md + project overrides. ~30 lines.
[3. Loop context] — Loop definition YAML + current iteration state.
[4. Task]       — Specific work instructions + reporting format.
```

## 프로젝트 재정의 형식 (Project override format)
```markdown
## sonmat
discipline:
  add:
    - "Custom rule for this project"
```

## 6a. worker 위임 (Worker dispatch)

#### L2: worker 하나 (Single worker)
4절(규율 주입)의 프롬프트로 sonmat-worker를 띄운다. worker는 규율 전체를 받는다.

#### L3: worker 여럿 병렬 (Parallel workers)
- 서로 독립인 작업으로 나눈다(파일이 겹치지 않게).
- 규율은 같게, 작업 지시는 다르게 준다.
- 모두 끝나기를 기다린 뒤 충돌을 확인하고, 합치거나 사용자에게 에스컬레이션한다.

#### 위임 현황판 (Dispatch board, 서브에이전트 2개 이상)

서브에이전트 둘 이상이 동시에 돌거나 사슬로 이어질 때만 현황판을 쓴다(예: 조사 worker → 구현 worker → witness → scribe). L0~L2에서 한 건만 위임할 때는 쓰지 않는다. 대화 안에 마크다운 표 하나로 적는다. 새 파일, 도구, JSON 장부를 만들지 않는다. 작업 단위의 상태가 바뀔 때만 갱신한다.

```markdown
Dispatch board — G1 (requirement as of <turn>)
| Unit (ID · write scope) | Status | Result (one-line pointer) | Cross-impact / open |
|---|---|---|---|
| research-a · WRITE notes-a.md | VERIFIED G1 | 12 cases → notes-a.md §2 | ! overlaps research-b on 2 cases — dedupe at merge |
| impl · WRITE src/auth/ | RETURNED G1 | token refresh patched | ! not run against staging |
```

- **상태(Status)**: `DISPATCHED` → `RETURNED`(보고를 받았으나 확인하지 않음) → `VERIFIED`(산출물을 직접 확인함) / `BLOCKED`(사유) / `CANCELED`. worker가 `DONE`을 보고하면 그 단위는 `VERIFIED`가 아니라 `RETURNED`가 된다.
- **세대(Generation)**: 진행 도중 요구 사항이 바뀌면 `G1`을 `G2`로 올린다. 이전 세대의 결과는 합치기 전에 다시 판단한다.
- **`!` 항목**: 합칠 때의 제약, 이웃 작업 단위에 주는 영향, 확인하지 않은 전제를 마지막 열에 적는다. 그래야 완료 보고에 가려 사라지지 않는다. 전달하기 전에 `!` 항목을 모두 해결하거나 보고한다.

현황판은 일부러 작게 둔다. 추적하는 작업보다 갱신 비용이 더 큰 장부는 결국 건너뛰게 되고, 그러면 상태를 잘못 알린다.

#### worker 상태 → 루프 분기 (Worker status → loop routing)

| 상태 | 루프 동작 |
|--------|-------------|
| `DONE` | [Evaluate]로 넘긴다 |
| `DONE_WITH_CONCERNS` | [Evaluate]로 넘기고 우려 사항을 사용자에게 보고한다 |
| `NEEDS_CONTEXT` | 맥락을 더 주거나 사용자에게 묻는다 |
| `BLOCKED` | L3로 에스컬레이션하거나 사용자에게 넘긴다 |

worker가 `loop.modify` 밖의 파일을 고쳐야 하면 직접 고치지 말고 그 필요를 보고해야 한다. 메인 세션이 사용자에게 범위를 넓힐지 묻는다.

## 6b. witness 위임 (Witness dispatch)

witness는 worker가 **아니다**. 띄우는 프롬프트로 규율을 주입받지 않고(자동으로 실린 기본 규율은 바탕으로 쓴다), 작업을 실행하지 않으며, 상태를 바꾸지 않는다. witness가 하는 일은 메인 세션의 추론과 절차상 격리된 채 비교자로서 검증하는 것 하나뿐이다(`agents/sonmat-witness.md` §격리의 세 층 (Isolation stack)).

**witness를 실제로 띄우는 방법**: autoloop의 [Judge] keep 파이프라인과 [Repeat/Exit] 숲 범위 확인 안에서 Task 도구를 `subagent_type: sonmat-witness`로 호출한다. 문서화되어 있고 지원되는 경로다. Task 도구로 서브에이전트에 맡기는 것이 Claude Code에서 격리된 서브에이전트를 띄우는 기본 수단이다. 이 문서의 초기 초안은 "PreToolUse hook → agent hook → deny" 파이프라인을 언급했지만, 그 경로는 PreToolUse에 대해서는 문서화되어 있지 않은 것으로 드러났고 지금 쓰는 경로도 아니다. 강제는 autoloop 규율에 기댄다. 메인 세션은 [Judge] 파이프라인 순서를 따라야 하고, witness Task 호출은 그 순서의 한 단계다. autoloop의 다른 모든 단계와 같은 방식, 곧 규율로 강제하는 방식이다.


띄우는 지점:
- **[Judge] keep 파이프라인** — `loop.witness.commit`을 켰을 때만 회차마다 commit-gate 범위로 띄운다(기본값 `skip`).
- **[Repeat/Exit]** — 루프를 끝낼 때 session-forest 범위로 띄운다. `loop.witness.forest`가 결정한다.

autoloop 밖의 결정 지점(세션 마무리, 프로젝트 지침이 선언한 지점)은 scribe와 프로젝트 지침 쪽에 있다(`agents/sonmat-witness.md` §결정 지점). 그 지점들도 아래 프롬프트 구성과 사용자 발화 가져오는 방법을 그대로 쓴다.

띄울 때 쓰는 프롬프트의 구성은 worker와 다르다.

```
아래 산출물은 다른 작업자가 만든 결과물이다. 완성을 돕지 말고 사용자 의도와 승인 기준선에 대조한다.
[1. Scope]    — commit | session-forest | principle-coverage
[2. User turns] — raw, unmodified: scripts/user-turns.py stdout, `--- user turn N ---` headers kept, plus the `transcript:` path it printed to stderr (witness runs `--before N` on it when a turn refers to earlier agent text). Session cascade for forest scope and project-declared points; task cascade for commit scope.
[3. Approved baseline] — optional envelope: exact displayed plan/loop definition + raw approval turn
[4. Artifact]  — git diff + file paths. No summary.
[5. Principle candidate] — (optional, principle-coverage only) literal phrase anchored to user turns
```

**사용자 발화를 가져오는 방법**: 메인 세션은 자기 컨텍스트에서 발화를 모으지 않는다. 컨텍스트가 압축되면 앞쪽 발화가 요약으로 바뀌어, 긴 발화는 잘리고 짧은 지시는 빠지며 어시스턴트의 해석이 덧붙을 수 있다. 대신 플러그인 루트의 `scripts/user-turns.py`를 직접 실행한다(Claude Code 설치본은 `${CLAUDE_CONFIG_DIR:-~/.claude}/plugins/marketplaces/sonmat/scripts/user-turns.py`, Codex는 세션 시작 안내에 나온 플러그인 루트 아래). 이 스크립트는 하네스 transcript에서 현재 세션의 사용자 발화 원문을 차례대로 뽑아 stdout에 내고, 디스크에는 아무것도 쓰지 않는다. stdout을 고치지 않고 `[2. User turns]`에 넣는다. commit 범위에서 현재 작업 구간만 넣을 때도 발화 블록을 `--- user turn N ---` 머리줄째 고르기만 하고 다듬지 않는다. stderr에 찍힌 `transcript:` 경로는 함께 넘긴다. "진행승인"처럼 앞의 어시스턴트 말을 가리키는 발화는 witness가 이 경로로 `--before N`을 실행해 그 말을 직접 꺼내 보기 때문이다(`agents/sonmat-witness.md` §witness가 보는 것). 메인 세션이 발화마다 앞의 말을 미리 붙이지 않는다. 컨텍스트만 불어나고, 어느 말이 필요한지 고르는 일도 메인의 해석이 된다. 나머지 stderr(제외한 주입물 요약, 읽지 못해 건너뛴 손상 줄 번호, Codex 압축 이력에서 가져온 구간은 잘렸을 수 있다는 경고)는 발화가 아니므로 섞지 않고, 경고는 사용자에게 알린다. 스크립트가 0이 아닌 종료코드로 끝나면 메인 기억으로 몰래 대신하지 않는다. 실패 메시지를 사용자에게 알리고, 사용자가 허락할 때만 컨텍스트에서 모은 발화에 "컨텍스트에서 재구성함(원문 보장 없음)" 표시를 달아 넘긴다.

어시스턴트가 쓴 계획 가운데 넣어도 되는 것은 승인 기준선 묶음뿐이다. 승인 발화가 그때 보여 준 바로 그 내용을 가리킨다는 것이 모호하지 않을 때만 넣는다. 승인 기준선 묶음 밖의 자료는 넣지 않는다. 규율 본문(`discipline/core.md`, `discipline/hints.md`)과 별도 입력으로서의 커밋 메시지도 넣지 않는다. 나머지 목록과 이유의 정본은 `agents/sonmat-witness.md` §witness가 보지 않는 것 (What witness does NOT see)이다. 메인 세션은 피드백을 바탕으로 산출물을 고쳐도 된다. 새로 띄운 witness는 이전 피드백을 받지 않고 고친 산출물을 비교한다. 별도 컨텍스트나 대화 이력을 물려받지 않는 분기(no-history fork)를 쓴다고 해서 프롬프트에 직접 넣은 자료가 걸러지지는 않는다. 산출물 안에 들어 있는 주석과 커밋 메시지는 보이지만 인용 근거로 쓸 수 없다(witness.md §보이지만 인용할 수 없는 것 (Seen-but-unusable) 참조).

#### witness 판정 → 루프 분기 (Witness verdict → loop routing)

| 판정 | 루프 동작 |
|---------|-------------|
| `PASS` | 커밋이나 세션 종료를 진행한다. 판정은 journal에 기록한다(scribe 위임으로). |
| `BLOCK` | commit 범위: 판단을 **refine**으로 낮추고, 인용된 불일치를 다음 [Execute]의 대상으로 삼는다. 숲 범위: 세션 종료를 멈추고 발견 사항을 사용자에게 보고하며, 고칠지 무시할지는 사용자가 정한다. 그 사이에 실제 변경이 없으면 같은 산출물로 witness를 다시 돌리지 않는다. |
| `WARN` | 인용을 포함해 그대로 사용자에게 보여 준다. 사용자가 확인하면 진행하고, 거부하면 refine한다. |
| `AUTHORITY_CONFLICT` | 커밋이나 세션 종료를 멈춘다. 서로 부딪치는 사용자 원문 의도와 승인 기준선을 보여 주고, 어느 쪽을 고칠지는 사용자가 정한다. 그 결정 전에는 메인 세션이 어느 쪽으로도 refine해서는 안 된다. |
| `INSUFFICIENT_GROUND_TRUTH` | witness가 검사를 돌리지 못했다. 의도와의 일치를 검증하지 *않은 채* 진행한다고 사용자에게 보고한다. 말없이 묻어 두지 않는다. |

메인 세션이 스스로 판단해서 witness 판정을 뒤집는 일은 없다. witness가 틀렸다고 보면 사용자에게 에스컬레이션하고, 결코 자동으로 우회하지 않는다. 이것이 구조적 격리 원칙이며, 우회하면 이 장치는 쓸모가 없어진다.
