#!/usr/bin/env python3
"""
retro.py — parse a Claude Code session JSONL for retrospective analysis.

Usage:
    python3 retro.py <session.jsonl>

Outputs PROJECT_ROOT, SESSION, TURNS, then ---CONVERSATION--- followed by
the formatted conversation. Consumed by the /retro slash command.
"""

import json
import sys
from datetime import datetime
from pathlib import Path

CONTEXT_RESTORATION_MARKER = "This session is being continued from a previous conversation"


def extract_text(content):
    """Extract plain text from a message content field."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            b.get("text", "") for b in content
            if isinstance(b, dict) and b.get("type") == "text"
        )
    return ""


def parse_session(path):
    """
    Parse JSONL session into a list of readable turns.
    Filters: empty text, context-restoration injections, tool-only turns.
    Returns list of {role, text, timestamp, cwd} dicts.
    """
    turns = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue

            if obj.get("type") not in ("user", "assistant"):
                continue

            msg = obj.get("message", {})
            text = extract_text(msg.get("content", "")).strip()
            if not text:
                continue
            if CONTEXT_RESTORATION_MARKER in text[:300]:
                continue

            turns.append({
                "role": msg.get("role", "unknown"),
                "text": text,
                "timestamp": obj.get("timestamp", "")[:16],
                "cwd": obj.get("cwd", ""),
            })

    return turns


def find_project_root(turns):
    """Derive project root from the cwd field in the session turns."""
    for t in turns:
        if t["cwd"]:
            return Path(t["cwd"])
    return Path.cwd()


def build_conversation_text(turns):
    """Format turns into a readable conversation string."""
    lines = []
    for t in turns:
        role = "USER" if t["role"] == "user" else "ASSISTANT"
        lines.append(f"[{role}] {t['timestamp']}")
        lines.append(t["text"])
        lines.append("")
    return "\n".join(lines)


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 retro.py <session.jsonl>")
        sys.exit(1)

    session_path = Path(sys.argv[1])
    if not session_path.exists():
        print(f"Error: session file not found: {session_path}", file=sys.stderr)
        sys.exit(1)

    turns = parse_session(session_path)
    project_root = find_project_root(turns)
    conversation_text = build_conversation_text(turns)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = project_root / "retro" / f"retro_{timestamp}.md"
    output_path.parent.mkdir(exist_ok=True)

    print(f"PROJECT_ROOT:{project_root}")
    print(f"SESSION:{session_path}")
    print(f"OUTPUT_PATH:{output_path}")
    print(f"TURNS:{len(turns)}")
    print("---CONVERSATION---")
    print(conversation_text)


if __name__ == "__main__":
    main()
