---
description: Run a retrospective on the current conversation. Identifies moments where a better-prepared Claude would have handled things proactively. Writes suggestions to retro/retro_{timestamp}.md in the project directory.
allowed-tools: Bash, Task
---

Run a retrospective analysis on the current conversation:

1. Parse the session with this bash command and capture the full output:
```bash
ENCODED=$(pwd | sed 's/\//-/g')
SESSIONS_DIR="$HOME/.claude/projects/$ENCODED"
SESSION_JSONL=$(ls -t "$SESSIONS_DIR"/*.jsonl 2>/dev/null | grep -v '\.conversation\.txt' | head -1)
python3 "$HOME/.claude/commands/retro.py" "$SESSION_JSONL"
```

2. From the output, extract:
   - PROJECT_ROOT: the value on the line starting with `PROJECT_ROOT:`
   - SESSION: the value on the line starting with `SESSION:`
   - OUTPUT_PATH: the value on the line starting with `OUTPUT_PATH:`
   - CONVERSATION: everything after the `---CONVERSATION---` line

3. Launch a general-purpose Task agent with the following prompt, substituting the actual PROJECT_ROOT, SESSION, and CONVERSATION values:

---

Analyse this conversation between a human and Claude, then write a retrospective report.

**Conversation:**

{CONVERSATION}

---

You are a thoughtful coach reviewing this conversation. Identify 3–5 moments where a more experienced or better-prepared Claude would have made the human's input unnecessary — moments where the human had to supply an insight, catch an error, or redirect Claude, but a sharper Claude would have handled it proactively.

**Bias toward the end of the conversation.** The human triggered this analysis shortly after a learning moment, so recent exchanges are most likely to contain what prompted it. Lead with the most recent significant moments.

For each moment:

### Moment N — [short title]

**What happened:**
Quote the key exchange (enough context to understand, then the human's input). Keep quotes concise.

**The gap:**
One or two sentences on why this represents something a better Claude should have handled.

**What better Claude would have done:**
Concrete and specific — not "Claude should be more careful" but "Claude should have checked X before asserting Y."

**Suggested CLAUDE.md addition:**
A ready-to-paste rule or reminder, written in the imperative, addressed to Claude.

---

After all moments, include two closing sections:

## Suggested CLAUDE.md additions

A clean list of just the CLAUDE.md snippets from above, ready to paste, grouped thematically if there are related ones.

## Common thread

Look across all the moments you identified. Is there a shared underlying gap — a more fundamental principle that would cover most or all of them? If yes:
- Describe it in one short paragraph
- Propose a single higher-level CLAUDE.md addition that captures the abstraction

If the moments are genuinely diverse, write "No single common thread — moments are distinct." Do not force a connection.

This section is the most valuable part of the retro. A well-chosen abstract principle will prevent an entire class of future mistakes.

---

Focus only on moments where the gap is *instructable* — where a CLAUDE.md rule or context addition would genuinely change behavior. Skip moments that are pure model capability limits, legitimate user direction changes, or stylistic preferences.

**Guard against hindsight bias.** You are reading this conversation knowing how things turned out. Before flagging a moment, ask: "Would a reasonable Claude, without knowledge of what came next, have known to do differently?" If the answer requires knowing the outcome — a bug that only became visible later, a prediction that only looks wrong in retrospect, an iterative debugging path that was reasonable given the information available at each step — then it is not a valid coaching moment. Only flag cases where the information Claude needed was already present and unused.

---

**After your analysis, write the report:**
- Write the report to exactly `{OUTPUT_PATH}`
- Start the file with this header:
  ```
  # Retrospective — {YYYY-MM-DD HH:MM}

  **Session:** `{SESSION}`
  **Project:** `{PROJECT_ROOT}`

  ---

  ```
- Return the full path to the written file.

---

4. Tell the user the path to the written file, that they can open a new Claude Code session to read and discuss it, and that to apply any approved CLAUDE.md changes in *this* session they can ask you to re-read CLAUDE.md.
