---
name: scribe
description: '세션이 끝나도 남아야 할 것을 기록한다. bridge note, journal, 마일스톤 진행, 사용자 교정에서 찾은 프로젝트 규칙(AGENTS.md), guard가 감지한 새 함정, witness 판정이 대상이다. 사용자가 세션을 마무리하거나 넘기려 할 때("마무리하자", "인계해 줘", "새 세션으로 넘어갈게"), 루프·작업이 끝났을 때, 같은 교정이 두 번 나왔을 때 쓴다. 규칙·함정 기록은 사용자 확인 뒤에만 쓴다. 이전 기록을 찾는 일(requery)에는 쓰지 않는다.'
user-invocable: false
---

# Scribe — 작업 뒤 기록 층 (Post-Work Persistence Layer)

scribe는 sonmat 체계에서 축 하나를 맡는다. **지금 세션이 끝난 뒤에도 남아야 하는 모든 것**이다. 다음 세션을 위한 bridge note, 이력을 위한 journal 항목, 마일스톤 진행 체크박스, 사용자가 같은 것을 되풀이해 바로잡으면서 드러난 프로젝트 규칙, guard가 표시한 새 함정, 결정 지점에서 나온 witness 판정이 여기에 든다. 기록은 모두 scribe를 거친다.

이 역할은 감지(guard), 비교(witness), 완결성 확인(punch)과 다르다. 그 스킬들은 무언가를 찾아낸다. scribe는 찾아낸 것 가운데 무엇을 남길 만한지, 어디에 둘지를 정한다.

scribe는 사용자가 직접 부르지 **않는다**(`/scribe` 명령이 없다). 메인 세션과 다른 스킬이 부르는 절차다. 세션 마무리를 요청받으면 메인 세션이 위임하고, 루프를 끝낼 때 autoloop가 백그라운드 scribe에 위임하고, 작업 중에 guard가 새 함정과 프로젝트 규칙을 넘기고, 결정 지점(`agents/sonmat-witness.md` §결정 지점)에서 나온 witness 판정이 scribe로 흘러든다. 사용자는 마무리하자거나 맥락을 남겨 달라고 말하면 되고, scribe라는 이름을 댈 필요는 없다.

## 핵심 규칙 (Critical)

아래는 이 스킬에서 무를 수 없는 규칙이다. 각 규칙의 원문 위치는 그대로 두었다.

- **선언적인 파일은 사용자 확인 없이 쓰지 않는다.** "`AGENTS.md`나 메모리 기록처럼 선언적인 파일은 사용자의 명시적 승인 없이 절대 쓰면 안 되기 때문에" 제안을 주고받는 대화를 메인 세션이 직접 진행한다.(작동 방식) 프로젝트 규칙도 "**확인 없이 절대 쓰지 않는다**".(프로젝트 규칙 기록)
- **명시적 세션 마무리는 저장을 확인한 뒤에 완료를 알린다.** "완료를 알리기 전에 그 파일들에 이번 세션 항목이 실제로 있는지 확인한다. ... 위임했다는 것만으로는 완료가 아니다."(위임한 뒤)
- **witness에 scribe 기록을 넘기지 않는다.** "witness를 띄우는 프롬프트에는 이전 판정, ... 그 밖의 scribe 기록을 절대 넣지 않는다."(격리 경계) 제외 항목의 정본 목록은 `agents/sonmat-witness.md` §witness가 보지 않는 것 (What witness does NOT see)에 있다.
- **내용을 보여 주지 않고 보내지 않는다.** 새 함정을 GitHub에 올릴 때도 "**내용을 먼저 보여 주지 않고 절대 보내지 않는다.**"(새 함정 기록)

---

## 작동 방식: 동기와 백그라운드 (Operation modes: synchronous vs background)

scribe는 무엇을 기록하느냐에 따라 두 방식으로 돈다. 방식마다 사용자와 주고받는 약속이 달라서 이 구분이 중요하다.

| 방식 | 언제 | 메인 세션을 멈추는가? | 하는 일 |
|---|---|---|---|
| **백그라운드** | 작업이 끝난 뒤(루프 종료, 작업 완료, 세션 종료) | 평범한 위임이면 멈추지 않는다. 사용자가 명시적으로 마무리를 요청한 세션이면 닫기 전에 완료를 확인한다 | bridge note, journal 추가, 진행 체크박스 갱신, witness 판정 기록 |
| **동기** | 작업 도중, 발견 사항을 쓰기 전에 사용자 확인이 필요할 때 | 멈춘다. 메인 세션이 멈추고 사용자에게 예/아니오를 받는다 | 프로젝트 규칙 제안(`AGENTS.md`에 쓴다), 새 함정 제안(메모리에 쓴다) |

평범한 백그라운드 기록은 맡기고 잊는다. 산출물을 주어 sonmat-scribe에 위임하고 사용자와 계속 대화한다. 사용자가 명시적으로 세션 마무리를 요청했다면 메인 세션은 결과를 기다리고, 저장된 기록을 확인한 뒤에 마무리를 알린다. 동기 기록은 사용자 확인을 거쳐야 한다. `AGENTS.md`나 메모리 기록처럼 선언적인 파일은 사용자의 명시적 승인 없이 절대 쓰면 안 되기 때문에, 제안을 주고받는 대화는 메인 세션이 직접 그 자리에서 진행한다.

두 방식이 모두 scribe에 속하는 까닭은 **축이 같기** 때문이다(세션에서 찾은 것을 기록한다). 다른 것은 사용자와 주고받는 약속뿐이다. 둘을 서로 다른 스킬로 나누지 않는다. 나누면 기록 축이 쪼개지고, 다른 스킬은 무엇을 누구에게 넘겨야 할지 헷갈리게 된다.

---

## witness를 보호하는 격리 경계 (Isolation boundaries)

메인 세션은 witness 피드백을 바탕으로 산출물을 고치고 그 결과에서 배워도 된다. 격리는 witness를 새로 부를 때마다 적용된다. 새 witness는 이전 판정이나 실행한 쪽의 해석을 받지 않고, 사용자 원래 요청, 있을 때는 유효한 승인 기준선, 실제 산출물을 비교한다. 메인 세션이 피드백에서 배운다고 해서 그것만으로 이 경계가 깨지지는 않는다.

격리 경계는 다음과 같다.

- 다음 작업을 시작할 때 메인 세션이 읽는 bridge note에는 짧은 PASS/WARN/BLOCK/AUTHORITY_CONFLICT 표시, 따로 확인한 수정 결과, 승인된 결정, 아직 풀리지 않은 상태를 담을 수 있다. 발견 사항 원문, 판정 근거를 인용한 글, 그 근거를 되풀이할 뿐인 요약은 journal에 두고, 자세한 내용이 필요하면 journal로 링크한다.
- journal에는 witness 발견 사항과 그 인용을 자세히 담는다. 자동으로 불러오지는 않지만, 메인 세션이 회고나 기획을 할 때 §journal 열람 (Journal Access)에 따라 읽을 수 있다. 기록된 판정은 그 출처에 대조해 확인할 보고일 뿐, 판정이 옳았다는 증거가 아니다.
- AGENTS.md의 Project Rules, 승인된 메모리 기록, 승격된 힌트는 평소 불러오는 경로로 메인 세션과 worker에 닿을 수 있다. AGENTS.md는 Codex가 기본으로 불러온다. 이런 규칙을 기록하거나 고치려면 여전히 기존 확인 절차와 계열 확인 절차를 거쳐야 한다. witness 발견 사항 하나만으로 새 규칙을 만들 수는 없다.

witness가 받는 것은 사용자 발화 원문, 산출물, 그리고 선택적으로 승인 기준선 묶음 하나다. 이 묶음에는 그때 보여 준 계획 그대로와 승인 발화 원문이 들어 있다. 그 밖의 자료는 절대 넣지 않는다. 목록과 이유의 정본은 `agents/sonmat-witness.md` §witness가 보지 않는 것 (What witness does NOT see)이고, 메인 세션은 `skills/autoloop/SKILL.md`의 §6b witness 위임 (Witness dispatch)에 따라 이 입력을 새로 구성한다. 별도 컨텍스트나 대화 이력을 물려받지 않는 분기(no-history fork)를 쓴다고 해서, 제외해야 할 자료를 프롬프트에 직접 넣는 일까지 막히지는 않는다. 입력 구성 규칙과 인용 규칙은 절차상 의무이고 플랫폼이 보장하는 것이 아니다. [피드백 경계 결정](../../docs/decisions/2026-11-10-feedback-and-witness-input-boundary.md)을 본다.

---

## 위임 절차 (Dispatch Protocol)

### 언제 위임하는가 (When to dispatch)

사용자가 지금 세션을 닫거나 넘기자고 명시적으로 요청하면, 작은 작업이나 대화라서 자동으로 건너뛰는 조건보다 그 요청이 앞선다. 정해진 문구 목록이 아니라 맥락에서 사용자의 뜻을 알아본다. 마무리 표현을 설명하거나 인용하는 것은 요청이 아니다. 코드 diff가 없으면 메인 세션이 사실만 정리한 세션 인계를 산출물로 넘긴다. 무엇을 남길 만한지 검토하고, 같은 기록을 겹쳐 쓰지 않으며, 새로 남길 것이 없으면 그렇다고 알린다. 이 요청이 있다고 해서 기존 확인 절차를 넘어 새 프로젝트 규칙이나 함정 기록을 써도 되는 것은 아니다.

**마무리 전 숲 범위 witness**: 명시적인 마무리·인계 요청이면 scribe에 위임하기 전에 `skills/autoloop/references/session-forest.md`의 숲 범위 확인 조건을 autoloop 밖 세션에도 그대로 적용한다(`loop.yaml` 조건은 루프가 있을 때만 해당한다). 조건에 맞으면 그 파일이 정한 입력으로 witness를 띄우고, 판정은 scribe 위임 산출물에 함께 넘긴다. `BLOCK`이나 `AUTHORITY_CONFLICT`면 마무리를 멈추고 어떻게 할지 사용자에게 묻는다. `WARN`과 `INSUFFICIENT_GROUND_TRUTH`는 그 파일의 처리대로 사용자에게 알리고 넘어간다. autoloop을 끝내며 이미 숲 범위 witness를 돌렸고 그 뒤 변경이 없으면 다시 띄우지 않는다. 세션에서 바뀐 파일이 하나도 없으면 비교할 산출물이 없으므로 범위를 넓히는 표현이 있어도 띄우지 않는다. 이 확인도 메인 세션의 판단이 아니라 그 표의 조건으로 띄운다.

| 조건 | 방식 | 기능 |
|-----------|------|-----------|
| 명시적인 세션 마무리 / 인계 요청 (작업 크기와 상관없이, 대화만 했어도) | 백그라운드, 닫기 전에 확인 | 필요한 만큼 bridge + journal(+ 마무리 전 witness 판정). 로컬 기록 규칙을 따른다 |
| **keep**으로 루프 종료 | 백그라운드 | bridge + journal + progress + witness 판정 |
| **discard**로 루프 종료 | 백그라운드 | journal만 |
| 루프 밖 작업 완료 (파일 3개 이상 변경) | 백그라운드 | bridge + journal |
| 루프 밖 작업 완료 (파일 1~2개) | — (위임하지 않음) | 들이는 비용이 얻는 값보다 크다 |
| 맥락이 끝나지 않은 채 세션 종료 (자동 위임, 명시적 마무리 요청 없음) | 백그라운드 | bridge만 |
| L0 / 사소한 작업 | — (위임하지 않음) | — |
| **guard가 새 함정 감지** (작업 크기와 상관없이) | **동기** | `novel_trap` — 사용자 확인 뒤 메모리에 쓴다 |
| **프로젝트 규칙 패턴 감지** (작업 크기와 상관없이) | **동기** | `project_rule` — 사용자 확인 뒤 `AGENTS.md`에 쓴다 |

동기 위임(아래 두 줄)은 메인 세션이 아래 §프로젝트 규칙 기록 (Project Rule Recording)과 §새 함정 기록 (Novel Trap Recording)의 절차를 따라 그 자리에서 처리한다. 백그라운드 위임은 아래 프롬프트 구조로 sonmat-scribe 에이전트를 띄운다.

### 위임하는 방법 — 백그라운드 (How to dispatch)

`sonmat-scribe`를 백그라운드 에이전트로 띄우고 다음 프롬프트 구조를 쓴다.

템플릿 전체(mode, 완료 확인, 타임스탬프, 산출물, 맥락 힌트)는 `references/dispatch-template.md`에 있다. 백그라운드 위임을 띄울 때 읽어 그대로 채운다.

### 위임한 뒤 (After dispatch)

- 평범한 백그라운드 위임이면 기다리지 말고 사용자와 계속 대화한다.
- 명시적인 세션 마무리라면 DONE / PARTIAL / SKIP과 기록한 파일 경로를 받는다. 완료를 알리기 전에 그 파일들에 이번 세션 항목이 실제로 있는지 확인한다. 저장하지 못한 것이 있거나 새로 남길 것이 없으면 그렇다고 분명히 알린다. 위임했다는 것만으로는 완료가 아니다.
- scribe는 `bridge-note.md`와 `journal.md`를 프로젝트별 scribe 디렉터리(파일 위치 참조)에, `progress.md`를 프로젝트 루트에 쓴다.
- 다음 작업을 시작할 때 `bridge-note.md`가 있으면 읽는다. 맥락으로 쓰고 작업을 이어 간다.

---

## bridge note 읽기 (Bridge Note Consumption)

간단하지 않은 작업을 시작할 때 scribe 디렉터리의 `bridge-note.md`를 확인하고, 있으면 말없이 읽어 맥락으로 쓴다. **bridge note는 사실이 아니라 가설로 다룬다.** 주장을 근거로 행동하기 전에 실제 코드나 상태에 대조해 확인하고, 관찰과 다르면 관찰을 믿는다.

다섯 단계의 세부 순서와 언급 문구는 `references/bridge-and-journal.md`를 읽는다. 작업을 시작할 때 bridge note를 볼 때 읽는다.

---

## bridge note 작성 원칙 (Bridge Note Authoring Principles)

scribe가 bridge note를 쓸 때는 네 원칙이 핵심이다. 그 밖의 절은 선택이다. 작업에 필요한 것은 쓰고, 분량만 늘릴 것은 뺀다.

1. **남은 일은 지시가 아니라 상태로 쓴다.**
2. **피해야 할 함정(Traps to Avoid)이 있으면 반드시 쓴다.**
3. **bridge note는 사실이 아니라 가설이다.**
4. **완결성보다 간결함을 앞세운다.**

각 원칙의 근거와 예, 선택 절 목록은 `references/bridge-and-journal.md`를 읽는다. bridge note를 쓸 때 읽는다.

---

## journal 열람 (Journal Access)

journal(scribe 디렉터리의 `journal.md`, 파일 위치 참조)은 쌓아만 두는 기록이다. 컨텍스트에 자동으로 불러오지 **않는다**. 사용자가 지난 기록을 묻거나, 진행 요약을 요청하거나, 회고·기획에 이력 맥락이 필요할 때만 읽는다.

journal에 witness 판정을 어떻게 기록하는지는 `references/bridge-and-journal.md`를 읽는다. witness 판정이 산출물에 들어 있을 때 읽는다.

---

## 프로젝트 규칙 기록 (Project Rule Recording)

예전 guard §2에서 옮겨 왔다.

프로젝트 규칙은 사용자가 어시스턴트도 당연히 안다고 여기는 암묵적 관례다. 작업 중에 guard가 신호를 감지하고, scribe가 그것을 `AGENTS.md`에 기록한다.

### 프로젝트 지침 파일 계약 (Project instruction file contract)

- `AGENTS.md`는 프로젝트 지침의 정본이며 `## Project Rules`를 쓸 유일한 대상이다. Codex는 이 파일을 기본으로 불러온다. 이 목적으로 `CODEX.md`를 만들거나 쓰지 않는다.
- 프로젝트에 `CLAUDE.md`가 필요하면 그것은 Claude Code용 어댑터다. `@AGENTS.md`를 불러오고, 그 밖에는 Claude에만 해당하는 추가 내용만 담을 수 있다.
- 기존 `CLAUDE.md`를 덮어쓰거나 말없이 옮기지 않는다. 그 파일에 프로젝트 규칙이 있는데 `AGENTS.md`가 없으면, 나눌 방안을 보여 주고 사용자에게 따로 승인을 받은 뒤에 어느 파일이든 고친다.
- Codex SessionStart hook은 두 파일 어느 것도 만들지 않는다. 사용자가 승인한 프로젝트 규칙 기록으로 `AGENTS.md`를 만들 수는 있다. Claude 어댑터를 만들거나 바꾸는 일은 여전히 명시적이고 검토할 수 있는 변경으로 남는다.

### scribe에 닿는 신호 (Signals that reach scribe)

다음 가운데 하나라도 일어나면 guard(또는 메인 세션의 관찰)가 프로젝트 규칙 제안을 scribe에 위임한다.

- **직접 말함**: 사용자가 "이 프로젝트에서는 항상 X" 같은 말을 한다
- **되풀이한 정정**: 같은 수정을 2번 이상 요청한다
- **구조에서 짐작**: 설정 파일, 테스트 패턴, 이름 짓는 관례가 어떤 규칙을 함축한다

### scribe가 하는 일 (What scribe does)

1. **초안**: 규칙을 한두 줄로, 프로젝트의 주 언어로 쓴다.
2. **동기적으로 제안한다** (백그라운드가 아니다). scribe가 하는 일 가운데 사용자 확인을 기다리며 멈추는 몇 안 되는 작업이다. 결과가 사용자가 직접 읽는 파일에 쓰이기 때문이다.

   ```
   💡 Project rule detected: {draft rule}
      Add to AGENTS.md? [Yes / No / Rephrase]
   ```

3. 사용자가 확인한 뒤에만 프로젝트 `AGENTS.md`의 `## Project Rules` 절에 **쓴다**. 파일이나 절이 없으면 만든다.
4. **확인 없이 절대 쓰지 않는다**. 프로젝트 규칙은 선언적이고 오래 남는다. 잘못 쓴 규칙은 나중에 원인을 찾는 데 비용이 크다.

프로젝트 규칙은 관찰한 실제 작업 방식에서 쌓인다. 그 쌓는 일, 곧 패턴을 지켜보고 일반화하고 그 일반화를 기록하는 일을 scribe가 맡는다.

---

## 새 함정 기록 (Novel Trap Recording)

예전 guard §4에서 옮겨 왔다.

새 함정은 기존 규율과 메모리가 예상하지 못한 검증 실패 패턴이거나, "명세가 이 경우를 다루지 않았다"는 순간이다. 갈래는 검증 실패(`verification_failure`)와 명세 빈틈(`spec_gap`) 둘이다. 둘 다 같은 경로로 scribe에 닿고, guard가 보내거나 메인 세션의 관찰·autoloop 회고가 보낸다. witness 발견 사항은 후보 신호일 뿐 자동으로 정책을 바꾸지 않는다.

메모리 기록은 **동기적으로 제안하고, 사용자가 확인한 뒤에만 쓴다.** 갈래 정의, guard에서 받는 항목, 계열 확인 절차, 범위 선택, 명세 개정 제안, GitHub 보내기, LEARN journal 항목은 `references/novel-trap.md`를 읽는다. 새 함정 위임을 받았거나 계열을 확인할 때 읽는다.

**guard 쪽에서는 이것이 선택 사항이 아니다.** guard가 새 함정을 감지하고도 scribe에 위임하지 않으면 검증과 기록이 이어지는 고리가 끊긴다. 메모리 체계는 미리 정의해서가 아니라 실제 작업을 거치며 자라고, 실제 작업을 기록으로 바꾸는 단계가 scribe다.

---

## 진행 관리 (Progress Management)

예전 plan 스킬에서 옮겨 왔다.

### scribe가 맡는 일 — 백그라운드 (What scribe handles)
- `progress.md`에서 끝난 작업·단계에 체크 표시
- 완료 시각 추가
- `progress: {item} done`으로 커밋

### 포그라운드에 남는 일 (What stays in foreground)
- `progress.md` 만들기(사용자 결정)
- 새 마일스톤·단계 추가(구조 변경 = 루프 L3)
- 순서나 우선순위 바꾸기(사용자 결정)

### 마일스톤 기획 — 예전 plan 스킬 (Milestone planning)
마일스톤 수준의 기획("로드맵 만들어 줘", "마일스톤 재구성해 줘")은 이제 루프의 L3 에스컬레이션이 맡는다. 예전 plan 스킬의 기획 질문은 L3로 에스컬레이션할 때 루프의 [Plan] 단계로 흡수됐다.

기획 질문과 `progress.md` 초안 형식의 정본은 `skills/autoloop/references/reporting.md`의 마일스톤 기획 절이다.

---

## 파일 위치 (File Locations)

sonmat 상태는 **`.claude/` 밖에** 둔다. Claude Code는 모든 `.claude/` 디렉터리를 편집 보호하기 때문이다(Edit/Write마다 묻고, `bypassPermissions`가 아니면 끌 수 없다). 위치는 다음과 같이 정한다.

- **프로젝트별 scribe 디렉터리**(아래 `<scribe-dir>`) = `$SONMAT_PROJECTS_BASE/<slug>`(기본값 `~/.sonmat/projects/<slug>`). `<slug>`는 cwd 경로의 `/`를 `-`로 바꾼 값이다(예: `/home/u/proj` → `-home-u-proj`). Claude Code 자체의 `~/.claude/projects/` 방식을 따른 것이다.
- **범용 메모리** = `$SONMAT_MEMORY_DIR`(기본값 `~/.sonmat/memory/`).
- session-start hook이 이 디렉터리들을 만들고, 예전 위치인 `.claude/sonmat/`와 `~/.claude/sonmat/memory/`의 내용을 자동으로 옮긴다. **대체 경로**: `<scribe-dir>`가 비어 있는데 예전 `.claude/sonmat/`에 내용이 있으면 예전 경로를 읽는다.

| 파일 | 위치 | 수명 |
|------|----------|-----------|
| `bridge-note.md` | `<scribe-dir>/bridge-note.md` | 위임할 때마다 덮어쓴다 |
| `journal.md` | `<scribe-dir>/journal.md` | 덧붙이기만 하고, 50개 항목이 차면 보관한다 |
| `journal-archive.md` | `<scribe-dir>/journal-archive.md` | 장기 보관 |
| `progress.md` | 프로젝트 루트 | 함께 관리한다(포그라운드가 만들고 scribe가 갱신한다) |
