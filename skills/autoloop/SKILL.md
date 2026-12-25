---
name: autoloop
description: '여러 파일을 고치거나 되풀이가 필요한 작업을 기획→정의→실행→평가→판단→기록 루프로 끝까지 돌리고, 사용자에게 올릴 지점을 판단한다. 사용자가 "끝까지 알아서 해", "루프 돌려", "자율로 진행해"라고 하거나 마일스톤 단위 구현을 맡길 때 쓴다. 파일 하나로 한 번에 끝나는 수정, 질문 답변, 조사만 하는 요청에는 쓰지 않는다.'
user-invocable: true
---

# Autoloop — 자율 루프 절차 (Autonomous Loop Protocol)

## 핵심 규칙 (Critical)

아래는 이 스킬에서 무를 수 없는 규칙이다. 각 규칙의 원문 위치는 그대로 두었다.

- **witness 판정은 메인이 뒤집지 않는다.** "메인 세션이 스스로 판단해서 witness 판정을 뒤집는 일은 없다. witness가 틀렸다고 보면 사용자에게 에스컬레이션하고, 결코 자동으로 우회하지 않는다."(§6b)
- **witness 띄우는 프롬프트에 다른 자료를 넣지 않는다.** "witness의 입력은 사용자 발화 원문, 산출물, 그리고 선택적으로 §6b에서 정의한 승인 기준선 묶음 그대로뿐이다. 그 밖에는 아무것도 넣지 않는다."(§4)
- **witness에 넣는 사용자 발화는 transcript에서 뽑는다.** "사용자 발화 원문은 메인 기억으로 모으지 않고 `scripts/user-turns.py` 출력을 그대로 넣는다. 스크립트가 실패하면 메인 기억으로 몰래 대신하지 않고 사용자에게 알린다."(§6b)
- **커밋마다 witness를 띄울지는 `loop.yaml`의 구조적 결정이다.** "커밋마다 witness를 띄울지는 `loop.yaml`에 정한 구조적 결정이다(`witness.commit: required | optional | skip`, 기본값 `skip`). 메인 세션이 실행 중에 켜거나 끌 일이 결코 아니다."(`references/judge-pipeline.md`)
- **자기 검토만을 관문으로 삼지 않는다.** "루프가 자기 검토 *하나만* 관문으로 삼는다면 설계가 망가진 것이다."(§2 [Judge])
- **승인된 정의의 계약 필드를 바꾸려면 재승인을 받는다.** "새 근거 때문에 승인된 목표, `loop.modify`, `loop.constraints`, `loop.judge`가 바뀌거나 기준선이 명시적으로 없앤 동작을 되살려야 한다면, 현재 기준선과 수정안을 보여 주고 다시 승인받은 뒤에 수정안을 실행한다."(§1)

## 0. 진입 분기 (Entry Routing)

작업을 받으면 복잡도를 판단한다.

| 신호 | L0 (바로 실행) | 전체 루프 |
|--------|-------------|-----------|
| 고칠 파일 | 1개 | 여러 개 |
| 되풀이 필요 | 한 번에 끝남 | 되풀이할 것으로 예상됨 |

**L0**: 기획 질문과 정의를 건너뛴다. core.md와 hints.md를 적용한 뒤 실행하고 검증하면 끝난다. 발동 신호가 걸리면 전체 루프로 에스컬레이션한다.

**전체 루프**: 1절로 넘어간다.

**bridge note 확인**: 어떤 작업이든 시작하기 전에 sonmat bridge note가 있는지 확인한다. 위치는 `$SONMAT_PROJECTS_BASE/<slug>` 안의 `bridge-note.md`이고, 기본값은 `~/.sonmat/projects/<slug>/`이다. `<slug>`는 cwd 경로의 `/`를 `-`로 바꾼 값이다. 여기에 없으면 예전 위치인 `.claude/sonmat/`를 본다. 관련 맥락이 있으면 말없이 반영한다. 새 작업과 직접 관련될 때만 사용자에게 언급한다.


## 1. 기획 질문 (Planning Questions)

루프 정의가 없으면 대화로 만든다. 질문을 한꺼번에 다 하지 말고 두세 개씩 묻는다.

### 필수 질문 (Required Questions)

| # | 질문 | 채우는 항목 |
|---|----------|----------|
| 1 | 최종 목표는 무엇인가? | `loop.name` + 목표 |
| 2 | 어떤 파일이나 범위를 고치는가? | `loop.modify` |
| 3 | 고친 뒤 무엇을 실행하는가? | `loop.run` |
| 4 | 결과를 어떻게 평가하는가? | `loop.evaluate` |
| 5 | keep/discard/refine 기준은 무엇인가? | `loop.judge` |
| 6 | 제약은 무엇인가? (손대면 안 되는 파일, 시간, 보존 구역) | `loop.constraints` |
| 7 | 언제 멈추는가? | `loop.exit` |

### 건너뛰는 규칙 (Skip rules)
- 작업 설명에서 이미 답한 것은 묻지 않고 채운다.
- 맥락에서 분명히 짐작할 수 있는 것은 묻지 않고 채운다.
- 최소한 `modify`, `run`, `evaluate`는 확보한다.

### 확인 (Confirmation)
시작하기 전에 루프 정의 YAML을 보여 주고 사용자의 승인을 받는다.
L0 작업은 한 줄 요약으로 충분하다. "이렇게 진행할게요: [요약]. 아니면 말해 주세요."
L0 안내 뒤에 사용자가 아무 말이 없으면 원래 요청 범위 안에서 평소대로 실행해도 된다. 다만 그것으로 승인 기준선 묶음이 생기지는 않는다. 승인 기준선 묶음에는 사용자가 명시적으로 승인한 발화가 있어야 한다.

사용자가 승인하면 그때 보여 준 정의가 실행 기준선으로 고정된다. 보여 준 내용을 그대로, 승인 발화 원문과 함께 보존한다. 승인은 정의에서 빠진 기존 계약을 고치지 않는다. 새 근거가 나오면 그 기준선 안에서 구현 세부는 바꿀 수 있다. 그러나 새 근거 때문에 승인된 목표, `loop.modify`, `loop.constraints`, `loop.judge`가 바뀌거나 기준선이 명시적으로 없앤 동작을 되살려야 한다면, 현재 기준선과 수정안을 보여 주고 다시 승인받은 뒤에 수정안을 실행한다. 안전이나 개인정보와 부딪치면 실행을 멈추되, 대안을 사용자 대신 고르지 않는다.


## 2. 루프 절차 (Loop Protocol)

```
[Plan] → [Define] → [Execute] → [Evaluate] → [Judge] → [Record] → [Repeat/Exit]
```

### [Plan]
- 정의가 없으면 1절의 질문을 진행한다.
- 정의가 있으면 [Define]으로 넘어간다.
- 마일스톤 규모의 기획이면 L3로 에스컬레이션한다(아래 참조).

**브레인스토밍** (간단하지 않은 기획일 때):
처음 떠오른 방법을 그대로 채택하지 않는다. worker(§6a)에 브레인스토밍 프롬프트를 주어 위임한다. 제약, 우선순위, 트레이드오프를 달리한 변형 N개를 만들어 어느 것도 고르지 말고 목록으로 돌려달라고 한다. 메인 세션은 변형들을 서로 비교한 뒤 사용자에게 선택지로 보여 준다. 이것은 [Execute]가 아니라 [Plan] 단계에서 worker를 하나 띄우는 `L2`다. worker의 출력은 [Define]으로 바로 가지 않고, 사용자에게 보여 주도록 메인 세션으로 돌아간다.

**마일스톤 기획** (plan 스킬에서 흡수):
`progress.md`의 구조를 바꾸자는 요청이면 L3로 에스컬레이션한다. 기획 질문 네 개와 `progress.md` 초안 형식은 `references/reporting.md`의 마일스톤 기획 절에 있다. 사용자에게 검토받은 뒤 그 초안을 기준으로 진행한다.

### [Define]
- 이번 회차의 루프 정의 YAML을 확정한다.
- 이번 회차에 무엇을 고칠지 구체적으로 정한다.
- 첫 회차에는 기준선(현재 테스트 결과, 현재 지표)을 잡는다.

### [Execute]
- 파일을 고치기 전에 git이 추적하는 파일인지 확인한다.
  - 추적되는 파일: discard하면 `git restore`로 되돌린다.
  - 추적되지 않는 파일: discard할 때 되돌릴 수 있도록 원본을 메모리에 들고 있는다.
- `loop.modify` 범위 안에서만 고친다.
- 고치기 전에 `loop.constraints`를 확인한다.
- `loop.run` 명령을 실행하고 출력을 모은다.

### [Evaluate]
- `loop.evaluate` 기준으로 결과를 잰다.
- 직전 회차와 비교한다(첫 회차면 기준선과 비교한다).
- 평가는 숫자와 근거를 붙여 보여 준다.

### [Judge] — 세 갈래 판단

| 판단 | 조건 | Git 동작 |
|----------|-----------|------------|
| **keep** | `loop.judge.keep` 충족 | 자기 검토 → guard(운영 검사) → `witness.commit`을 켰을 때만 witness(의도·기준선 일치) → 커밋 |
| **discard** | `loop.judge.discard` 충족 | `git restore`(되돌림) |
| **refine** | 일부만 나아짐 | 잘된 부분은 두고 잘못된 부분을 고쳐 다시 실행 |

keep 파이프라인은 자기 검토와 guard를 차례로 거치고, `loop.witness.commit`을 켰으면 witness까지 거친다. 의도와의 일치는 기본으로 루프를 끝낼 때 숲 범위에서 확인한다. 어느 관문이든 판단을 낮출 수 있고, 막는 판정이 나오면 keep이 아니라 refine이 된다. 관문마다 실제로 무엇을 보장하는지, witness 신뢰도를 어떻게 다뤄야 하는지는 `references/judge-pipeline.md`를 읽는다. keep을 판정할 때 읽는다.

witness의 `AUTHORITY_CONFLICT`는 refine할 대상을 고르는 신호가 아니다. 판단을 멈추고 어느 쪽 지시를 고칠지 사용자에게 묻는다.

**보존 구역** (글쓰기처럼 주관적인 분야): refine이나 discard를 하다가 어떤 부분은 "이전 판이 더 나았다"는 것이 드러나면 그 부분을 `loop.constraints`에 더한다. 회차마다 사용자 확인을 받아 보존 구역을 갱신한다.

**에스컬레이션 확인**: 판단할 때마다 FOR(Feeling of Rightness, 맞다는 느낌)를 발동 신호 4개(5절)에 비춰 스스로 점검한다. 하나라도 걸리면 에스컬레이션한다.

### [Record]
- keep: 커밋 메시지에 회차 번호와 지표 변화를 넣는다.
- discard: 왜 버렸는지 적는다(다음 회차에 같은 실수를 막는다).
- refine: 무엇을 남기고 무엇을 고칠지 적는다.

### [Repeat/Exit]
- `loop.exit`을 충족하면 루프를 끝내고 최종 보고를 낸다.
- 충족하지 못하면 [Define]으로 돌아간다.
- 끝낼 때는 전체 회차 수, 지표 변화 궤적, 최종 상태를 적는다.
- **루프 산출물**: 다음 루프로 맥락을 이어 가야 하면 출력 경로, 핵심 결과, 다음 루프의 제약을 기록한다.

**숲 범위 witness 확인** (끝낼 때, scribe보다 먼저):

scribe에 위임하기 전에, 세션에서 서로 다른 파일을 3개 이상 건드렸거나 사용자가 범위를 넓히는 표현을 썼거나 `loop.yaml`에 `witness.forest: required`가 있으면 witness를 **세션 숲 범위**(session forest scope)로 띄운다. 이 세션의 승인 기준선 묶음이 있으면 함께 넘기고, 기억에 의존해 다시 만들어 내지 않는다. 띄우는 조건 표, witness가 받는 입력, 판정별 처리, 이 확인이 필요한 까닭은 `references/session-forest.md`를 읽는다. 루프를 끝내기 전에 읽는다.

**scribe 위임** (끝낼 때, 숲 범위 witness 다음):
- **keep**: scribe에 mode `all`(bridge + journal + progress)로 위임한다. 루프 보고, git diff, 숲 범위 witness 판정을 산출물로 넣는다.
- **discard**: scribe에 mode `journal`로만 위임한다. 무엇을 시도했고 왜 실패했는지 기록한다.
- **사용자가 명시적으로 세션 마무리나 인계를 요청했다면**, keep이든 discard든 scribe의 마무리 절차로 bridge와 journal에 무엇을 남길지 검토한다. `BLOCK`이나 `AUTHORITY_CONFLICT`가 풀리지 않은 채 남아 있으면 기록을 생략하지 말고, 멈춘 상태와 아직 내려지지 않은 결정을 기록한다. 이것은 끝나지 않은 일을 넘기는 인계이지 keep 판정이나 무시 결정이 아니며, 실행은 멈춘 채로 둔다. witness 격리는 여기에도 그대로 적용된다. bridge에는 짧은 판정 표시만 두고, 발견 사항은 journal에 둔다.
- 평범한 종료에서는 scribe가 백그라운드에서 돈다. 기다리지 말고 사용자와 계속 대화한다. 종료가 명시적인 세션 마무리 요청에 답하는 것이라면 scribe의 완료 확인 절차를 따르고, 저장된 기록을 확인한 뒤에 마무리를 알린다.

### 회고 (Retrospective, 3회차 이상일 때)
- 시도한 방법의 순서가 최선이었는가?
- 어디서 의도와 결과가 갈라졌는가?
- 시도하지 않은 방법 가운데 더 나았을 법한 것은 무엇인가?
- 루프 보고에 1~2줄 요약을 넣는다.

### 메모리 갱신 (Memory update, 루프를 끝낼 때)
회고를 마친 뒤 이 루프에서 기존 규율이 다루지 않던 실패나, 기존 힌트가 잡았어야 할 실패가 드러났는지 확인한다.
- 드러났다면 새 함정과 같은 꼴의 내용(패턴, 맥락, 포착 신호, 관련 기존 힌트가 있다면 그것)을 담아 scribe에 위임한다. scribe는 계열 확인으로 새 교훈인지, 힌트를 불러오거나 발동하거나 적용하는 데 생긴 문제인지 가른 다음, 일반화와 사용자 확인, 메모리나 힌트 변경을 맡는다. `skills/scribe/SKILL.md` §새 함정 기록 (Novel Trap Recording)을 본다.
- 프로젝트 교훈이 여럿 쌓였다면, 그 가운데 범용 메모리로 올리거나 scribe §새 함정 기록 (Novel Trap Recording) 2단계(계열 확인)에 따라 힌트로 올릴 것이 있는지 확인한다. 이 일도 scribe에 위임한다.


## 3. 루프 정의 템플릿 (Loop Definition Templates)

개발 루프와 글쓰기 루프의 YAML 예시, 그리고 `witness` 필드 참조 표가 있다. witness 범위를 생략하면 `commit: skip`과 `forest: required`가 기본값이다. 커밋마다 witness를 돌리려면 `loop.yaml`에 미리 선언한다.

템플릿을 복사하거나 `witness` 필드 값을 정할 때 `references/loop-templates.md`를 읽는다.


## 4. 규율 주입 (Discipline Injection)

### 주입 순서 (Injection order)
1. core.md를 불러온다(항상)
2. hints.md를 불러온다(항상 — 관련된 것은 worker가 골라 적용한다)
3. 프로젝트 AGENTS.md의 재정의를 적용한다(`## sonmat` 절이 있을 때. AGENTS.md가 없을 때만 예전 방식인 CLAUDE.md를 쓴다)
4. System 1 처리나 System 2 worker 프롬프트에 주입한다

**제외**: witness의 띄우는 프롬프트에 규율 본문이나 메인의 규율 적용 메모를 넣지 않는다. 하네스가 자동으로 싣는 기본 규율과 전역 지침은 witness의 사고 바탕이며 입력 오염이 아니다(ADR `2026-12-06-witness-shares-discipline`). 판정 기준은 witness 정의의 작동 원칙이다(`agents/sonmat-witness.md` §작동 원칙 (Operating principles) 참조). witness의 입력은 사용자 발화 원문, 산출물, 그리고 선택적으로 §6b에서 정의한 승인 기준선 묶음 그대로뿐이다. 그 밖에는 아무것도 넣지 않는다.

### 프로젝트 재정의 형식 (Project override format)
`AGENTS.md`의 `## sonmat` 절에 규칙을 더하는 형식은 `references/dispatch.md`에 있다.

### worker 프롬프트 구성 (Worker prompt composition, L2/L3)
worker 프롬프트는 Role, Discipline, Loop context, Task 네 층으로 구성한다. 각 층의 내용과 프로젝트 재정의 형식은 `references/dispatch.md`를 읽는다. worker 프롬프트를 만들 때 읽는다.


## 5. 에스컬레이션 체계 (Escalation System)

이중 처리 이론에 바탕을 둔다. 평소에는 System 1이 처리하고, FOR(Feeling of Rightness, 맞다는 느낌)가 떨어지면 System 2로 에스컬레이션한다.

단계는 네 개다. **L0**은 바로 실행하고, **L1**은 멈추고 영향 범위를 확인하며, **L2**는 sonmat-worker 하나를 띄우고(깊은 분석), **L3**는 worker 여럿을 병렬로 띄운다.

발동 신호는 네 개다. 예상과 다른 결과(Surprise), 같은 실패의 반복이나 고친 곳이 다른 곳을 깨뜨림(Error), 참조나 범위가 불분명함(Fluency break), core.md 규칙이나 루프 계획과 부딪침(Conflict)이다.

어떤 신호를 어느 단계로 올리는지, 에스컬레이션과 해소를 어떻게 출력하는지는 `references/escalation.md`를 읽는다. FOR가 떨어지거나 발동 신호가 하나라도 걸릴 때 읽는다.


## 6. 서브에이전트 위임과 분기 (Subagent Dispatch & Routing)

autoloop는 서로 다른 두 종류의 서브에이전트를 띄운다. 목적, 입력, 결과 처리 규칙이 다르다. 띄우고 결과를 처리하는 방식이 비슷해서 여기에 함께 적었지만, 둘은 서로 바꿔 쓸 수 **없다**.

| 서브에이전트 | 목적 | 입력 | 띄우는 때 |
|---|---|---|---|
| **sonmat-worker** | System 1로 감당하기 어려운 깊은 분석이나 구현 단계를 실행한다 | 규율을 주입한 프롬프트 + 루프 맥락 + 작업 지시 | [Execute] 중 L2/L3 에스컬레이션, 또는 [Plan] 브레인스토밍 |
| **sonmat-witness** | 격리된 컨텍스트에서 산출물이 의도·기준선과 맞는지 검증한다 | 사용자 발화 원문을 차례대로 모은 것(`scripts/user-turns.py` 출력) + (선택) 승인 기준선 묶음 + 산출물(git diff / 파일) — **규율 주입도, 메인 세션의 추론 과정도 넣지 않는다** | [Judge] keep 파이프라인(commit gate) + [Repeat/Exit](session forest) |

### 6a. worker 위임 (Worker dispatch)

L2에서는 4절(규율 주입)의 프롬프트로 sonmat-worker를 하나 띄운다. L3에서는 서로 독립인 작업으로 나눠(파일이 겹치지 않게) 규율은 같게, 작업 지시는 다르게 주어 병렬로 띄운다.

서브에이전트 둘 이상이 동시에 돌거나 사슬로 이어질 때만 대화 안에 마크다운 표 하나로 위임 현황판을 둔다. worker가 `DONE`을 보고해도 그 단위는 `VERIFIED`가 아니라 `RETURNED`다. worker가 `loop.modify` 밖의 파일을 고쳐야 하면 직접 고치지 말고 그 필요를 보고해야 한다.

프롬프트 구성, 현황판 형식, worker 상태별 루프 분기는 `references/dispatch.md`를 읽는다. L2/L3로 worker를 띄울 때 읽는다.

### 6b. witness 위임 (Witness dispatch)

witness는 worker가 **아니다**. 띄우는 프롬프트로 규율을 주입받지 않고(자동으로 실린 기본 규율은 바탕으로 쓴다), 작업을 실행하지 않으며, 상태를 바꾸지 않는다. witness가 하는 일은 메인 세션의 추론과 절차상 격리된 채 비교자로서 검증하는 것 하나뿐이다(`agents/sonmat-witness.md` §격리의 세 층 (Isolation stack)).

autoloop 안에서 띄우는 지점은 둘뿐이다. `loop.witness.commit`을 켰을 때 **[Judge] keep 파이프라인**에서 회차마다 commit-gate 범위로 띄우고, **[Repeat/Exit]**에서 루프를 끝낼 때 session-forest 범위로 띄운다(`loop.witness.forest`가 결정한다). Task 도구를 `subagent_type: sonmat-witness`로 호출한다. autoloop 밖의 결정 지점(세션 마무리, 프로젝트 지침이 선언한 지점)은 scribe와 프로젝트 지침 쪽에 있다(`agents/sonmat-witness.md` §결정 지점).

witness가 받는 것은 사용자 발화 원문, 산출물, 그리고 선택적으로 승인 기준선 묶음 하나다. 사용자 발화 원문은 메인 기억으로 모으지 않고 `scripts/user-turns.py` 출력을 그대로 넣는다. 스크립트가 실패하면 메인 기억으로 몰래 대신하지 않고 사용자에게 알린다. **절대 넣지 않는 것**의 정본 목록은 `agents/sonmat-witness.md` §witness가 보지 않는 것 (What witness does NOT see)에 있다.

띄우는 프롬프트 템플릿, 판정별 루프 분기는 `references/dispatch.md`를 읽는다. witness를 띄우거나 그 판정을 처리할 때 읽는다.

메인 세션이 스스로 판단해서 witness 판정을 뒤집는 일은 없다. witness가 틀렸다고 보면 사용자에게 에스컬레이션하고, 결코 자동으로 우회하지 않는다. 이것이 구조적 격리 원칙이며, 우회하면 이 장치는 쓸모가 없어진다.


## 7. 사용자 성장 (User Growth)

철학: "나쁜 사용자는 없다." 모든 판단을 투명하게 드러내야 사용자가 성장할 수 있다. 원칙 세 개와 루프 보고 형식은 `references/reporting.md`를 읽는다. 루프를 끝내고 보고를 낼 때 읽는다.

간단한 루프(keep 한 번으로 끝남): `📊 1 iteration. [result]. No escalation.`
