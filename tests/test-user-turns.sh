#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SCRIPT="$REPO_ROOT/scripts/user-turns.py"
FIXTURES="$REPO_ROOT/tests/fixtures/user-turns"
TEST_ROOT="$(mktemp -d)"
trap 'rm -rf "$TEST_ROOT"' EXIT

# Run without inheriting the caller's harness session.
run() {
  env -u CLAUDE_CODE_SESSION_ID -u CODEX_THREAD_ID "$@"
}

expect_fail() {
  local label="$1"
  shift
  if "$@" >"$TEST_ROOT/out" 2>"$TEST_ROOT/err"; then
    printf '%s: expected a non-zero exit\n' "$label" >&2
    exit 1
  fi
  if [ -s "$TEST_ROOT/out" ]; then
    printf '%s: printed partial output on failure\n' "$label" >&2
    exit 1
  fi
  grep -q 'user-turns:' "$TEST_ROOT/err"
}

test -x "$SCRIPT"

# Claude Code: strings and blocks, queued prompts in file order, harness items excluded,
# repeated short instructions kept.
run "$SCRIPT" --transcript "$FIXTURES/claude.jsonl" >"$TEST_ROOT/claude.out" 2>"$TEST_ROOT/claude.err"
# printf keeps the trailing spaces of turn 3: output must not be trimmed.
printf '%s\n' \
  '--- user turn 1 ---' '가짜 요청 하나: 노란 상자를 고쳐 줘.' \
  '--- user turn 2 ---' '작업 도중 보낸 가짜 메시지' '[image]' \
  '--- user turn 3 ---' '가짜 요청 둘' '  들여쓴 둘째 줄  ' '' '빈 줄 뒤 셋째 줄' \
  '--- user turn 4 ---' '진행해' \
  '--- user turn 5 ---' '진행해' \
  '--- user turn 6 ---' '가짜 그림 설명' '[image]' \
  | diff -u - "$TEST_ROOT/claude.out"
grep -q 'chat-history-summary=1' "$TEST_ROOT/claude.err"
grep -q 'interrupt=2' "$TEST_ROOT/claude.err"
# One isMeta record plus one subagent report delivered as a queued prompt.
grep -q 'isMeta=2' "$TEST_ROOT/claude.err"
grep -q 'task-notification=2' "$TEST_ROOT/claude.err"
grep -q 'local-command-stdout=1' "$TEST_ROOT/claude.err"
if grep -q '가짜' "$TEST_ROOT/claude.err"; then
  printf 'stderr leaked transcript content\n' >&2
  exit 1
fi

# Claude Code: zero user turns is a failure, not an empty success.
expect_fail 'claude without user turns' run "$SCRIPT" --transcript "$FIXTURES/claude-empty.jsonl"

# Codex fork: inherited turns come from the leading replacement_history (with a warning),
# injected context is dropped, and the later compaction adds no duplicates.
run "$SCRIPT" --transcript "$FIXTURES/codex-fork.jsonl" >"$TEST_ROOT/fork.out" 2>"$TEST_ROOT/fork.err"
diff -u - "$TEST_ROOT/fork.out" <<'EOF'
--- user turn 1 ---
예전 가짜 요청 하나
--- user turn 2 ---
예전 가짜 요청 둘
둘째 줄
--- user turn 3 ---
진행해
--- user turn 4 ---
진행해
--- user turn 5 ---
가짜 그림 확인 요청
[image]
--- user turn 6 ---
압축 뒤 가짜 요청
EOF
grep -q 'turns 1-3 .*replacement_history.*truncated' "$TEST_ROOT/fork.err"
grep -q 'AGENTS.md=2' "$TEST_ROOT/fork.err"
grep -q 'turn_aborted=1' "$TEST_ROOT/fork.err"

# Codex main thread: raw turns before a compaction are already in the file, so its
# replacement_history is not replayed and no truncation warning is raised.
run "$SCRIPT" --transcript "$FIXTURES/codex-main.jsonl" >"$TEST_ROOT/main.out" 2>"$TEST_ROOT/main.err"
diff -u - "$TEST_ROOT/main.out" <<'EOF'
--- user turn 1 ---
가짜 메인 요청 하나
--- user turn 2 ---
가짜 메인 요청 둘
EOF
if grep -q 'replacement_history' "$TEST_ROOT/main.err"; then
  printf 'main thread warned about compaction history it did not use\n' >&2
  exit 1
fi

# Session discovery from harness environment variables.
mkdir -p "$TEST_ROOT/claude-config/projects/-fake-project" "$TEST_ROOT/codex-home/sessions/2026/01/01"
cp "$FIXTURES/claude.jsonl" "$TEST_ROOT/claude-config/projects/-fake-project/sid-123.jsonl"
cp "$FIXTURES/codex-main.jsonl" "$TEST_ROOT/codex-home/sessions/2026/01/01/rollout-2026-01-01T00-00-00-tid-456.jsonl"
run CLAUDE_CONFIG_DIR="$TEST_ROOT/claude-config" CLAUDE_CODE_SESSION_ID=sid-123 "$SCRIPT" 2>/dev/null \
  | cmp - "$TEST_ROOT/claude.out"
run CODEX_HOME="$TEST_ROOT/codex-home" CODEX_THREAD_ID=tid-456 "$SCRIPT" 2>/dev/null \
  | cmp - "$TEST_ROOT/main.out"
expect_fail 'both harness ids set' run CLAUDE_CONFIG_DIR="$TEST_ROOT/claude-config" CLAUDE_CODE_SESSION_ID=sid-123 \
  CODEX_HOME="$TEST_ROOT/codex-home" CODEX_THREAD_ID=tid-456 "$SCRIPT"
expect_fail 'no session id' run "$SCRIPT"
expect_fail 'unknown session id' run CLAUDE_CONFIG_DIR="$TEST_ROOT/claude-config" CLAUDE_CODE_SESSION_ID=missing "$SCRIPT"

# --before N: the agent's displayed text between turn N-1 and turn N, verbatim.
# Tool calls and sidechain text are not part of what the user saw in the main thread.
run "$SCRIPT" --transcript "$FIXTURES/claude-before.jsonl" --before 2 >"$TEST_ROOT/before.out"
printf '%s\n' '--- agent before user turn 2 ---' '가짜 계획 첫 조각' '' '가짜 계획 둘째 조각' '1. 하나' '2. 둘' \
  | diff -u - "$TEST_ROOT/before.out"
run "$SCRIPT" --transcript "$FIXTURES/codex-before.jsonl" --before 2 >"$TEST_ROOT/before-codex.out"
printf '%s\n' '--- agent before user turn 2 ---' '가짜 코덱스 계획' | diff -u - "$TEST_ROOT/before-codex.out"
expect_fail 'before: no agent text' run "$SCRIPT" --transcript "$FIXTURES/claude-before.jsonl" --before 1
expect_fail 'before: turn out of range' run "$SCRIPT" --transcript "$FIXTURES/claude-before.jsonl" --before 9
# The plain listing still numbers the same turns.
run "$SCRIPT" --transcript "$FIXTURES/claude-before.jsonl" 2>/dev/null | grep -qx -- '--- user turn 2 ---'

# Loud failures: missing file, unknown format.
expect_fail 'missing file' run "$SCRIPT" --transcript "$TEST_ROOT/nope.jsonl"
printf '{"kind":"unknown"}\n' >"$TEST_ROOT/unknown.jsonl"
expect_fail 'unknown format' run "$SCRIPT" --transcript "$TEST_ROOT/unknown.jsonl"

# A corrupt middle line (seen as NUL-filled lines in real transcripts) is skipped, not fatal:
# the rest is still raw text, far better than a context reconstruction. The warning names
# the line so the main session can tell the user a turn may be missing.
{ head -n 2 "$FIXTURES/claude.jsonl"; printf '{"type":"user",\n'; tail -n 1 "$FIXTURES/claude.jsonl"; } >"$TEST_ROOT/corrupt.jsonl"
run "$SCRIPT" --transcript "$TEST_ROOT/corrupt.jsonl" >"$TEST_ROOT/corrupt.out" 2>"$TEST_ROOT/corrupt.err"
grep -q '^--- user turn 1 ---$' "$TEST_ROOT/corrupt.out"
grep -q 'unreadable line.*3' "$TEST_ROOT/corrupt.err"

# A half-written last line (live session) is skipped with a warning.
{ cat "$FIXTURES/claude.jsonl"; printf '{"type":"user","message":{"content":"half'; } >"$TEST_ROOT/live.jsonl"
run "$SCRIPT" --transcript "$TEST_ROOT/live.jsonl" 2>"$TEST_ROOT/live.err" | cmp - "$TEST_ROOT/claude.out"
grep -q 'incomplete last line' "$TEST_ROOT/live.err"

printf 'user-turns tests passed.\n'
