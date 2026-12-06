## 5. 에스컬레이션 체계 (Escalation System)

이중 처리 이론에 바탕을 둔다. 평소에는 System 1이 처리하고, FOR(Feeling of Rightness, 맞다는 느낌)가 떨어지면 System 2로 에스컬레이션한다.

### 발동 신호 4개 (4 Triggers)

| 발동 신호 | 감지 | 예 |
|---------|-----------|---------|
| **Surprise** (놀람) | 예상한 결과와 실제 결과가 다르다 | 통과할 줄 알았던 테스트가 실패했다 |
| **Error** (오류) | 같은 실패가 2번 이상 나거나, 고치면 다른 곳이 깨진다 | 같은 테스트가 두 번 실패했다 |
| **Fluency break** (흐름 끊김) | 참조가 없거나 범위가 불분명하다 | 파일이나 경로를 찾지 못했다 |
| **Conflict** (충돌) | 행동이 core.md 규칙이나 루프 계획과 부딪친다 | core.md 규칙 위반을 감지했거나, 행동이 `loop.constraints`와 어긋나게 된다 |

### 단계 4개 (4 Levels)

| 단계 | 이름 | 행동 |
|-------|------|--------|
| **L0** | System 1 | 바로 실행하고 에스컬레이션하지 않는다 |
| **L1** | System 1 강화 | 멈추고 영향 범위를 확인한다 |
| **L2** | System 2 띄우기 | sonmat-worker 하나를 띄운다(깊은 분석) |
| **L3** | System 2 확장 | worker 여럿을 병렬로 띄운다 |

### 발동 신호 → 단계 대응 (Trigger → Level mapping)

| 상황 | 단계 |
|-----------|-------|
| 처음 나온 예상 밖 결과 | L0 → L1 |
| 같은 실패 2번 | L1 → L2 |
| 고쳤더니 다른 곳이 깨짐 | → L2 |
| 파일이나 경로가 없음 | L0 → L1 (찾아보고 다시 시도) |
| 의존성이 없고 범위도 불분명함 | → L2 |
| core.md 규칙 위반 | → L1 |
| 기존 계획과 범위가 달라짐 | → L2 |
| 마일스톤 규모의 기획 | → L3 |
| L2 worker가 풀지 못함 | → L3 |

### 에스컬레이션 출력 (Escalation output)
```
⚡ [Trigger] detected
  Cause: [specific cause]
  Action: L[N] → [what will be done]
  💡 Tip: [customization suggestion] (when applicable)
```

### 해소 출력 (Resolution output)
```
✓ [Trigger] resolved → L[N] return ([brief explanation])
```
