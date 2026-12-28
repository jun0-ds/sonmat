#!/usr/bin/env python3
"""Print the current session's user turns verbatim, in order, for sonmat-witness.

Witness needs the user's own words. After context compaction the main session only
holds a summary of early turns, so this reads the harness transcript instead.
It reads one file and writes nothing to disk.

Both transcript formats are undocumented harness internals. The rules below were
checked against real Claude Code and Codex transcripts (2026-12). When a format
drifts, the script fails loudly instead of printing a partial result.
"""

import argparse
import glob
import json
import os
import re
import sys
from collections import Counter

INTERRUPTS = {'[Request interrupted by user]', '[Request interrupted by user for tool use]'}
# Text blocks the harness (or a client such as Paseo) injects into user messages.
INJECTED = re.compile(
    r'\s*(?:<(chat-history-summary|task-notification|system-reminder'
    r'|local-command-(?:stdout|stderr|caveat)|bash-(?:stdout|stderr)|user-prompt-submit-hook'
    r'|environment_context|user_instructions|recommended_plugins|paseo-system|turn_aborted)>'
    r'|# (AGENTS\.md) instructions)'
)
# Codex wraps each pasted image as <image name=...> + input_image + </image>.
IMAGE_WRAPPER = re.compile(r'\s*(?:<image\b[^>]*>|</image>)\s*\Z')
CODEX_TYPES = {'session_meta', 'response_item', 'compacted', 'turn_context', 'event_msg'}
CLAUDE_TYPES = {'user', 'assistant', 'attachment', 'system'}


def fail(message):
    print(f'user-turns: {message}', file=sys.stderr)
    sys.exit(1)


def warn(message):
    print(f'user-turns: {message}', file=sys.stderr)


def find_transcript():
    claude_id = os.environ.get('CLAUDE_CODE_SESSION_ID')
    codex_id = os.environ.get('CODEX_THREAD_ID')
    if claude_id and codex_id:
        # A harness started inside the other inherits its id; guessing would read the wrong session.
        fail('both CLAUDE_CODE_SESSION_ID and CODEX_THREAD_ID are set; pass --transcript PATH')
    if claude_id:
        root = os.environ.get('CLAUDE_CONFIG_DIR') or os.path.expanduser('~/.claude')
        pattern = os.path.join(root, 'projects', '*', f'{claude_id}.jsonl')
    elif codex_id:
        root = os.environ.get('CODEX_HOME') or os.path.expanduser('~/.codex')
        pattern = os.path.join(root, 'sessions', '**', f'rollout-*-{codex_id}.jsonl')
    else:
        fail('no CLAUDE_CODE_SESSION_ID or CODEX_THREAD_ID in the environment; pass --transcript PATH')
    matches = sorted(glob.glob(pattern, recursive=True))
    if len(matches) != 1:
        fail(f'expected one transcript matching {pattern}, found {len(matches)}')
    return matches[0]


def read_records(path):
    try:
        with open(path, encoding='utf-8') as file:
            # Split on \n only: str.splitlines() would also break on U+2028 inside JSON strings.
            lines = file.read().split('\n')
    except OSError as error:
        fail(f'cannot read {path}: {error}')
    while lines and not lines[-1].strip():
        lines.pop()
    records = []
    unreadable = []
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            if number == len(lines):
                warn('skipped an incomplete last line (the session is probably still writing)')
                continue
            # Real transcripts carry occasional NUL-filled lines. Skipping them keeps every other
            # turn raw, which beats falling back to the main session's compacted memory.
            unreadable.append(number)
            continue
        if isinstance(record, dict):
            records.append(record)
    if unreadable:
        shown = ', '.join(map(str, unreadable[:20])) + (' ...' if len(unreadable) > 20 else '')
        warn(f'skipped {len(unreadable)} unreadable line(s) in {path}: {shown}; '
             'a user turn there may be missing')
    return records


def detect_format(records):
    for record in records:
        if record.get('type') in CODEX_TYPES and 'payload' in record:
            return 'codex'
        if record.get('type') in CLAUDE_TYPES and ('message' in record or 'attachment' in record or 'uuid' in record):
            return 'claude'
    return None


def render(content, excluded):
    """Return the user-written text of one message, or None if nothing user-written remains."""
    blocks = [{'type': 'text', 'text': content}] if isinstance(content, str) else content or []
    parts = []
    for block in blocks:
        kind = block.get('type')
        if kind in ('text', 'input_text'):
            text = block.get('text', '')
            injected = INJECTED.match(text)
            if injected:
                excluded[injected.group(1) or injected.group(2)] += 1
            elif text in INTERRUPTS:
                excluded['interrupt'] += 1
            elif not IMAGE_WRAPPER.match(text):
                parts.append(text)
        elif kind != 'tool_result':
            parts.append('[image]' if kind in ('image', 'input_image') else f'[{kind}]')
    return '\n'.join(parts) if parts else None


def agent_text(content):
    """Text blocks of one agent message: what the user saw, without tool calls."""
    blocks = [{'type': 'text', 'text': content}] if isinstance(content, str) else content or []
    return [b.get('text', '') for b in blocks if b.get('type') in ('text', 'output_text') and b.get('text')]


def claude_turns(records, excluded):
    turns = []
    before = []  # agent text shown since the previous user turn
    shown = []
    for record in records:
        if record.get('type') == 'assistant':
            if not record.get('isSidechain'):
                shown.extend(agent_text((record.get('message') or {}).get('content')))
            continue
        if record.get('type') == 'user':
            flag = next((f for f in ('isSidechain', 'isMeta', 'isCompactSummary') if record.get(f)), None)
            if flag:
                excluded[flag] += 1
                continue
            text = render((record.get('message') or {}).get('content'), excluded)
        elif record.get('type') == 'attachment' and (record.get('attachment') or {}).get('type') == 'queued_command':
            # Messages sent while the agent was working. Checked: not re-recorded as user records.
            attachment = record['attachment']
            if attachment.get('isMeta'):
                # Reports from subagents and other sessions arrive as queued prompts too.
                # Their isMeta flag sits on the attachment, not on the record.
                excluded['isMeta'] += 1
                continue
            if attachment.get('commandMode') != 'prompt':
                excluded[str(attachment.get('commandMode'))] += 1
                continue
            text = render(attachment.get('prompt'), excluded)
        else:
            continue
        if text is not None:
            turns.append(text)
            before.append(shown)
            shown = []
    return turns, before, 0


def codex_turns(records, excluded):
    # A thread keeps every raw user message in its own file across compactions, so a
    # `compacted` record after raw messages is a copy and is skipped. A forked thread
    # instead starts with the parent's `compacted` record: its replacement_history is
    # the only copy of the parent's earlier turns, and raw records after it are new.
    turns = []
    before = []
    shown = []
    inherited = 0
    raw_seen = False
    for record in records:
        payload = record.get('payload') or {}
        if record.get('type') == 'compacted' and not raw_seen:
            for item in payload.get('replacement_history') or []:
                if item.get('type') == 'message' and item.get('role') == 'assistant':
                    shown.extend(agent_text(item.get('content')))
                elif item.get('type') == 'message' and item.get('role') == 'user':
                    text = render(item.get('content'), excluded)
                    if text is not None:
                        turns.append(text)
                        before.append(shown)
                        shown = []
                        inherited += 1
        elif record.get('type') == 'response_item' and payload.get('type') == 'message' and payload.get('role') == 'assistant':
            shown.extend(agent_text(payload.get('content')))
        elif record.get('type') == 'response_item' and payload.get('type') == 'message' and payload.get('role') == 'user':
            raw_seen = True
            text = render(payload.get('content'), excluded)
            if text is not None:
                turns.append(text)
                before.append(shown)
                shown = []
    return turns, before, inherited


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--transcript', help='transcript file (Claude Code or Codex jsonl); default: current session')
    parser.add_argument('--before', type=int, metavar='N',
                        help="print only the agent's displayed text between user turn N-1 and turn N, "
                             'so witness can read what a short reply such as an approval refers to')
    args = parser.parse_args()

    path = args.transcript or find_transcript()
    records = read_records(path)
    kind = detect_format(records)
    if kind is None:
        fail(f'{path}: no Claude Code or Codex transcript records found')
    excluded = Counter()
    turns, before, inherited = (claude_turns if kind == 'claude' else codex_turns)(records, excluded)
    if not turns:
        fail(f'{path}: no user turns found ({kind} format)')

    if args.before is not None:
        if not 1 <= args.before <= len(turns):
            fail(f'--before {args.before}: the session has user turns 1-{len(turns)}')
        shown = before[args.before - 1]
        if not shown:
            fail(f'--before {args.before}: no agent text before that user turn')
        if args.before <= inherited:
            warn('this agent text comes from Codex compaction history; it may have been truncated')
        print(f'--- agent before user turn {args.before} ---')
        print('\n\n'.join(shown))
        return

    # Lets the main session hand witness the same transcript for --before lookups.
    warn(f'transcript: {path}')
    if excluded:
        summary = ', '.join(f'{name}={count}' for name, count in sorted(excluded.items()))
        warn(f'excluded non-user items: {summary}')
    if inherited:
        warn(f'turns 1-{inherited} come from Codex compaction history (replacement_history), '
             'not raw records; they may have been truncated')
    for number, text in enumerate(turns, 1):
        print(f'--- user turn {number} ---')
        print(text)


if __name__ == '__main__':
    main()
