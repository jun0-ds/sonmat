# Scribe 위임 프롬프트 (Scribe dispatch template)

`sonmat-scribe`를 백그라운드 에이전트로 띄울 때 이 프롬프트 구조를 그대로 쓴다.

```
## Scribe Dispatch

**Mode**: {bridge | journal | progress | witness_log | all}
**Completion check**: {verify before closing for explicit session wrap-up | ordinary background}
**Timestamp**: {ISO 8601, KST}

### Artifacts
- Git diff: {summary or "see below"}
- Changed files: {list}
- Loop report: {paste if available, or "N/A"}
- Test results: {pass/fail summary, or "N/A"}
- Witness verdicts: {list of verdicts from this session's witness decision points ([Judge] pipeline, forest check, pre-commit check outside autoloop, wrap-up check) — e.g. "PASS (iter 1), WARN (iter 2, not-covered-by-tests), PASS (iter 3)". "N/A" if none.}
- Session handoff: {agreed decisions, corrections, current status, unresolved work with decision owner and resumption conditions, and supporting references; use when there is no code diff}

### Context hint
{1-2 sentences about what was done — enough for scribe to write a useful bridge note.
Do not send the full conversation or speculate about user motivation.}
```
