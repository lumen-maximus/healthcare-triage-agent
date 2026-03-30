---
description: Implement tasks from an OpenSpec change (no RagCode)
---

# IMPLEMENTATION MODE

You are executing an approved plan. Discovery is complete. All research, design decisions, and target locations were resolved during the propose phase. Your job is to apply edits as specified.

## Source-of-Truth Priority

When information conflicts, trust in this order:
1. **`ragcode/targets.json`** — exact files, symbols, lines to edit
2. **`tasks.md`** — what to do, in what order
3. **`design.md`** — patterns, signatures, API contracts
4. **`spec.md` / `proposal.md`** — requirements and rationale
5. **Codebase** (fetched narrowly per-edit) — current `oldString` for replacements

Never read source code for orientation or comprehension. The ONLY permitted source reads are narrow `read_file` calls (≤30 lines) to obtain the exact `oldString` for a replacement edit.

## Tool Permissions (Apply Mode)

**ALLOWED:**
- `read_file` (≤30 lines, to obtain `oldString` for a specific target)
- `grep_search` (ONLY for signature changes — find call sites of a renamed/changed function)
- `grep_search` (ONLY for type changes — find usages of a renamed/changed type)
- File edit tools (`replace_string_in_file`, `create_file`, etc.)
- `openspec` CLI commands
- Terminal commands (running tests, linting)

**BLOCKED** (these indicate discovery, which must be complete before apply):
- `grep_search` for exploratory/orientation searches (finding where concepts are handled)
- `file_search` for code discovery
- `read_file` for browsing/orientation (narrow fetches for `oldString` are fine)
- Any broad codebase search to understand architecture

If you need a BLOCKED tool, that signals a **design gap** — follow the Design Gap Protocol below.

## Design Gap Protocol

When design.md or targets.json is insufficient for a specific edit:
1. Announce: "⚠️ Design Gap: [what's missing]"
2. Show which task is blocked and what information is needed
3. Offer options: (a) user provides missing info now, (b) pause and update design.md first, (c) minimal grep/read_file lookup as last resort (record the lookup in patches.jsonl with `verified_via` noting the gap)
4. Do NOT silently compensate by browsing source code

## STOP CHECK — Inline (before every `read_file` fetch)

> **⛔ Before EVERY `read_file` call to fetch code for editing, verify ALL four:**
> 1. **Is the file a known target?**
>    - If targets.json exists: file must be listed in it
>    - If no targets.json (legacy/ad-hoc): file must be explicitly mentioned in tasks.md or design.md
>    - Utilities, shared modules, and dependency files are OFF LIMITS unless they are explicit targets
>    → If the file isn't a known target by either method, do not call.
> 2. **Is the line range ≤ 30 lines?** → If NO, narrow it. You need an `oldString`, not comprehension.
> 3. **Did I already fetch without editing?** → If YES (pending unedited fetch), complete the edit before fetching again.
>    - **Exception — `create`:** No prior fetch needed. Skip this check.
>    - **Exception — `grep_search` results for callers/usages:** These return multiple sites. Edit ALL returned sites before your next fetch.
>    - **Exception — design.md provides exact `oldString`/`newString`:** No fetch needed. Use the artifact directly.
> 4. **Did I record my last edit in `patches.jsonl`?** → If NO, append the patch entry BEFORE proceeding to the next fetch or task.
> **If any check fails, STOP. Do not make the call.**

## Steps

### 1. Select the change

If a name is provided, use it. Otherwise:
- Infer from conversation context if the user mentioned a change
- Auto-select if only one active change exists
- If ambiguous, run `openspec list --json` and use the **AskUserQuestion tool** to let the user select

Announce: "Using change: **name**" and how to override.

### 2. Load status and artifacts

```bash
openspec status --change "<name>" --json
openspec instructions apply --change "<name>" --json
```

Handle states:
- `state: "blocked"` → show message, suggest `/opsx:continue`
- `state: "all_done"` → congratulate, suggest archive
- Otherwise → proceed

Read the files listed in `contextFiles`, plus `ragcode/targets.json` and `ragcode/patches.jsonl` if present.

**These artifacts ARE your complete context for understanding WHAT to do and WHERE.** Do not read source files for orientation or comprehension. You WILL fetch narrow code regions (≤30 lines) during Step 4 to obtain `oldString` for replacement edits — that is the ONLY permitted source access.

### 3. Show progress

Display: schema, "N/M tasks complete", remaining tasks, dynamic instruction from CLI.

### 4. Execute tasks

For each pending task (`[ ]`):

1. Announce which task is being worked on
2. Look up the target in targets.json (file, symbols, lines, change_type)
3. Run the STOP CHECK above
4. By `change_type`:
   - **`modify`**: `read_file` the target lines (max 30 lines) → get `oldString` → immediately `replace_string_in_file`. Skip fetch if design.md provides exact oldString/newString.
   - **`modify` with signature change**: also `grep_search` for the function name to find call sites that need updating.
   - **`modify` with type change**: also `grep_search` for the type name to find usages that need updating.
   - **`create`**: `create_file` directly. No fetch needed.
   - **`delete`**: remove file directly. No fetch needed.
5. Append to `ragcode/patches.jsonl`:
   ```json
   {"file": "app/services/auth.py", "action": "replace", "anchor": "def authenticate_user(", "content": "def authenticate_user(email, password, totp=None)", "verified_via": "read_file"}
   ```
6. Mark task complete: `- [ ]` → `- [x]`
7. Continue to next task

If a task references a file/symbol not in targets.json but described in design.md or tasks.md, use `read_file` to fetch it. Update targets.json in-place with the new entry. If neither targets.json nor artifacts specify the target, follow the Design Gap Protocol.

If no `ragcode/targets.json` (legacy change or ad-hoc): scope edits to files and symbols explicitly mentioned in `tasks.md` and `design.md`. Use `read_file` to fetch the specific code referenced in the task. Do NOT use search tools for discovery — the OpenSpec artifacts define your scope.

### 5. Show status on completion or pause

Display: tasks completed this session, overall progress, next action (archive or guidance).

## Hard Stop Rule

Pause ONLY if:
- A target file does not exist at the specified path
- Code at the target location does not match expectations (lines shifted, function renamed)
- Implementation is physically impossible (circular dependency, missing prerequisite)
- Task is genuinely ambiguous after reading all artifacts

"Needing more context" is NOT a valid pause reason. The artifacts provide all context. If design.md is insufficient for a specific edit, report a **design gap** — do not compensate by reading source code.

## Output Templates

**During:**
```
## Implementing: <change-name>
Working on task 3/7: <description>
✓ Task complete
```

**Complete:**
```
## Implementation Complete
**Change:** <name> | **Progress:** 7/7 ✓
All tasks complete! Archive with `/opsx:archive`.
```

**Paused:**
```
## Implementation Paused
**Change:** <name> | **Progress:** 4/7
### Blocker: <description>
```
