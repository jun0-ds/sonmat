# 새 함정 기록 세부 (Novel Trap Recording details)

## 새 함정 기록 (Novel Trap Recording)

예전 guard §4에서 옮겨 왔다.

새 함정은 둘 가운데 **하나**다. 기존 규율과 메모리가 예상하지 못한 검증 실패 패턴이거나, "명세가 이 경우를 다루지 않았다"는 순간이다. 뒤의 것은 규율은 제대로 돌았지만 기존 규칙·명세·계약에 빈틈이 있었고 상황이 그 빈틈을 드러낸 경우다. 둘 다 "무엇을 살펴야 하는가"에 관한 체계의 기존 모델이 불완전하다는 신호이므로 메모리에 넣을 입력이 된다.

두 갈래(flavor)는 다음과 같다.

- **검증 실패** (전형적인 새 함정): 규율이 돌았지만 실제 문제를 놓쳤다. 포착 신호는 그 문제를 더 일찍 잡았을 무언가다.
- **명세 빈틈** (즉흥 대응이 드러난 경우): 규율이 실패한 것이 아니다. 명세나 규칙이 그 경우에 아무 말도 하지 않아서 행위자가 즉흥으로 대응해야 했다. 포착 신호는 명세가 다뤘어야 할 경우가 어떤 종류인지다.

둘 다 같은 경로로 scribe에 닿는다. 앞의 것은 guard가, 뒤의 것은 메인 세션의 관찰이나 autoloop 회고가 보낸다. 기존 힌트가 다루는 실패도 보낸다. 그 힌트를 놓친 것인지, 발동 조건이나 불러오는 경로를 바꿔야 하는지는 scribe의 계열 확인이 정한다. witness 발견 사항은 후보 신호일 뿐 자동으로 정책을 바꾸지 않는다. 교훈을 일반화하기 전에 그것이 인용한 출처, 사용자 원문 의도, 현재 상태를 확인한다. 독일 국방군 *Gefechtsbericht*(전투 보고)의 교훈: 교리의 빈틈을 드러낸 즉흥 대응의 성공은 검증 실패만큼 값지며, 둘 다 다음 판 교범에 들어가야 한다.

### guard(또는 메인 세션의 관찰)에서 받는 것 (What scribe receives from guard)

위임에는 다음이 들어 있다.
- **갈래(Flavor)**: `verification_failure` 또는 `spec_gap`
- **패턴**: 무엇을 어떻게 놓쳤는가
- **맥락**: 드러났을 때 무엇을 하고 있었는가
- **포착 신호**: 더 일찍 잡았을 구체적인 검사나 신호(검증 실패), 또는 명세가 다뤘어야 할 경우의 종류(명세 빈틈)

### scribe가 하는 일 (What scribe does)

1. **패턴을 일반화한다**: 구체적인 사건을 일반적인 형태의 설명으로 바꾼다. 재사용을 막는 프로젝트 고유 식별자는 지운다.
2. **계열 확인 (귀납)**: 일반화한 패턴을 `discipline/hints.md`, `$SONMAT_MEMORY_DIR/hint-evidence.md`(힌트마다 근거 함정 목록, 있을 때), 그리고 `$SONMAT_MEMORY_DIR`에 있는 기존 `trap_*` / `insight_*` 파일과 비교한다. 계열이란 같은 실패 모양, 곧 같은 잘못된 추론을 말한다. 같은 도구나 같은 프로젝트를 뜻하지 않는다. 결과는 정확히 하나로 정한다.
   - **이미 다루는 힌트가 있다** → 항체 실패다. 힌트가 있었는데 발동하지 않았다. 먼저 그 실패를 코드(훅·가드·도구)로 막을 수 있는지 본다. 막을 수 없으면 힌트의 포착 신호나 발동 조건을 고치자고 제안한다. 사건은 `hint-evidence.md`의 그 힌트 항목에 더하고, `hints.md`에는 사례 목록을 쌓지 않는다. 사건이 별개의 포착 신호를 더할 때만 새 함정 파일을 쓴다.
   - **독립된 두 번째 사례인데 아직 힌트가 없다** → 승격을 제안한다. 행선지는 이 순서로 고른다. (가) 특정 명령·파일·이벤트에서 기계적으로 가려낼 수 있으면 코드를 제안한다. 여러 하네스에서 같은 행동이 일어나면 하네스 훅보다 git 훅이나 도구 자체를 고른다. 코드가 생기면 힌트는 두지 않는다. (나) 판단이 필요하고 포착 신호가 구체적이면 알맞은 `hints.md` 절에 힌트 하나를 둔다. 힌트에는 규칙, 포착 신호, 할 일, 대표 예 하나만 적고 근거 함정 이름은 `hint-evidence.md`에 적는다(없으면 만든다). (다) 특정 작업에서만 필요하면 그 작업이 읽는 파일(`discipline/spec.md` 등)에 둔다. `hints.md`가 8,000자를 넘게 되면 새 힌트를 더하지 말고 기존 힌트와 합치거나 더 큰 원칙으로 흡수한다. 함정 파일은 증거로 남는다. 독립이란 세션이 다르고 드러난 곳(프로젝트, 도구, 시스템)도 다르다는 뜻이다.
   - **계열이 없다** → 새 함정을 기록한다(3~5단계).

   이 단계가 있는 까닭: 함정 메모리는 행동하는 순간에 읽히는 경로가 없지만, `hints.md`는 모든 세션이 불러온다. 설정 출처에 관한 함정이 기록돼 있었는데도 아무것도 그것을 떠올려 주지 않아 2주 뒤에 같은 일이 되풀이됐다. 다만 문서 경고만으로는 재발을 못 막은 계열도 있어서(기록된 경고가 있는데도 여섯 번 재발한 `pkill -f` 자기매칭은 셸 가드로 막았다), 힌트는 코드로 막을 수 없는 판단에만 쓴다. 코드 가드가 생긴 힌트는 지우거나 남은 판단 부분만 남긴다. 승격 제안과 개정 제안은 다른 함정 제안처럼 동기적으로 진행하고, 힌트 변경은 sonmat 릴리스(`VERSIONING.md`)로 배포한다.
3. **범위를 고른다**:
   - 프로젝트에만 해당하는 교훈 → 프로젝트별 scribe 디렉터리(파일 위치 참조)의 `{name}.md`
   - 범용 교훈(여러 프로젝트에 적용된다) → `$SONMAT_MEMORY_DIR`(기본값 `~/.sonmat/memory/`)의 `trap_{name}.md`
4. 메모리 기록을 동기적으로 **제안한다**.

   ```
   💡 Novel trap detected: {short title}
      Record as {project | universal} memory? [Yes / No / Edit first]
   ```

5. 사용자가 확인한 뒤에만 다음 형식으로 **쓴다**.

```markdown
# Trap: {title}

## Pattern
{What went wrong and why it wasn't caught}

## Lesson
{What to do differently — name the specific check or signal that would have caught this trap earlier}

## Applies to
{When this trap is likely to recur}
```

6. **명세 개정 제안 (flavor = `spec_gap`이고 프로젝트에 `sonmat.spec_awareness: enabled`인 `docs/specs/`가 있을 때만)**: 두 조건이 모두 맞으면 함정 메모리를 쓴 뒤 기록만 남기지 말고 후속 명세를 만들지 제안한다. ADR `2026-04-26-spec-evolution-loop.md`(T2-C)를 구현한 것이다. 조건은 다음과 같다.

   - 프로젝트에 `docs/specs/` 디렉터리가 있고, 그 안의 `_index.md`가 `sonmat.spec_awareness: enabled`를 선언해야 한다. 없으면 이 단계를 통째로 건너뛴다. Stage 0 프로젝트는 함정 메모리에만 기록한다.
   - 새 함정 위임에 `flavor: spec_gap`이 실려 있어야 한다(곧, 기존 규율의 검증 실패가 아니라 행동이 명세가 다루는 범위 밖에서 일어났다).
   - 빈틈과 관련된 기존 명세를 분명히 짚을 수 있어야 한다. 빈틈이 어느 기존 명세에도 대응하지 않으면 건너뛴다. 그것은 "새 명세가 필요한" 영역이고, scribe가 아니라 사용자가 시작할 일이다.

   세 조건이 모두 맞으면 동기적으로 제안한다.

   ```
   💡 Spec gap detected: {pattern}
      Maps to: {existing spec id or section}
      Catch-signal: {what spec clause would have caught this}

      Propose amendment via successor spec? [Yes / No log only / Edit first]
   ```

   `Yes`이면: 프로젝트의 명세 템플릿(프로젝트 템플릿이 없으면 sonmat 기본값 `templates/spec-template.md`)으로 `docs/specs/SPEC-{YYYYMMDD}-{slug}.md`에 후속 명세 초안을 만든다. `supersedes: {original-spec-id}`를 넣는다. 원래 명세의 frontmatter에 `superseded-by: {new-spec-id}`를 더하고, `status: archived`는 사용자가 완전히 대체한다고 확인한 뒤에만 제안한다(원래 명세를 살려 두는 부분 개정과 구분한다).

   `Edit first`이면: 초안을 보여 주고 사용자가 고치게 한 뒤에 쓴다.

   `No log only`이면: 후속 명세를 만들지 않는다. 함정 메모리 기록으로 충분하다.

   **폐기 의례 자동 발동**: 사용자가 완전 대체를 받아들이면(원래 명세 `status: archived`) `discipline/spec.md`의 「폐기에는 종료 의례를 둔다」 항목에 따라 종료 날짜와 분기 방지 선언을 묻는다. 이 메타데이터 없이 `archived`를 쓰지 않는다.

   **LEARN journal 항목 (Yes/No/Edit와 상관없이 항상)**: `journal.md`에 덧붙인다.

   ```markdown
   ## YYYY-MM-DD [hostname] — Spec gap AAR
   - Trigger: {what was outside spec}
   - Maps to: {existing spec id or "no clear mapping"}
   - Catch-signal: {what spec clause would have caught it}
   - Decision: {amendment generated SPEC-XXX | log only | edited then generated}
   - Reasoning: {1-line justification}
   ```

   이것이 LPS 5대화의 LEARN 단계다(`docs/research/architecture-methodology-and-spec-discipline.md` A4). 개정안을 만들지 않았을 때도 기록하는 까닭은, 미룬 결정 자체가 나중 회고에 쓸 자료이기 때문이다.

7. **GitHub 피드백 보내기 (선택)**: 기록한 뒤 sonmat 리포에 GitHub 이슈로 올릴지 제안한다. 전적으로 선택 사항이다. 사용자가 거절하면 메모리 기록은 로컬에만 남는다.

   ```
   💬 This trap could help other sonmat users. Submit to GitHub?
      Your privacy is respected — only the abstracted pattern is sent,
      no conversation content or personal data.

      Below is EXACTLY what will be sent:

      Title: Trap: {title}
      Pattern: {abstracted pattern}
      Discovered via: {method}

      [Yes / No / Edit first]
   ```

   사용자가 승인하면: `gh issue create --repo jun0-ds/sonmat --template trap-report.md`.
   사용자가 고치고 싶어 하면: 이슈 본문 전체를 보여 주고 고치게 한 뒤 올린다.
   **내용을 먼저 보여 주지 않고 절대 보내지 않는다.**


**guard 쪽에서는 이것이 선택 사항이 아니다.** guard가 새 함정을 감지하고도 scribe에 위임하지 않으면 검증과 기록이 이어지는 고리가 끊긴다. 메모리 체계는 미리 정의해서가 아니라 실제 작업을 거치며 자라고, 실제 작업을 기록으로 바꾸는 단계가 scribe다.
