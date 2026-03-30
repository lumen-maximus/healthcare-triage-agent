---
description: Propose a new change - create it and generate all artifacts in one step (no RagCode)
---

Propose a new change - create the change and generate all artifacts in one step.

I'll create a change with artifacts:
- proposal.md (what & why)
- design.md (how)
- tasks.md (implementation steps)

When ready to implement, run /opsx:apply

---

**Input**: The argument after `/opsx:propose` is the change name (kebab-case), OR a description of what the user wants to build.

**Steps**

1. **If no input provided, ask what they want to build**

   Use the **AskUserQuestion tool** (open-ended, no preset options) to ask:
   > "What change do you want to work on? Describe what you want to build or fix."

   From their description, derive a kebab-case name (e.g., "add user authentication" → `add-user-auth`).

   **IMPORTANT**: Do NOT proceed without understanding what the user wants to build.

2. **Create the change directory**
   ```bash
   openspec new change "<name>"
   ```
   This creates a scaffolded change at `openspec/changes/<name>/` with `.openspec.yaml`.

3. **Load Exploration Context (skip re-discovery)**

   Before running any discovery, check for prior exploration work:

   a. **Check `ragcode/targets.json`** in the change directory:
      - If it exists with entries that have `discovery_tool` populated → these symbols are already discovered
      - Do NOT re-run discovery for symbols that already have targets.json entries
      - Only discover symbols/files that the change needs but targets.json doesn't cover

   b. **Check `/memories/session/explore-findings.md`** (same-conversation handoff):
      - If it exists → read it for discovered files, locked symbols, and impact analysis
      - Use these findings to skip equivalent discovery calls
      - Convert findings into targets.json entries if not already there

   c. **If neither exists** → proceed to full discovery in Step 4

4. **Codebase Discovery (delta only)**

   Discover the codebase area this change touches. **Skip any discovery already done by explore.**

   - Compare what the change needs (from user description / proposal intent) against what targets.json already has
   - Only run discovery for **undiscovered** symbols/files

   **Discovery Tool Guide:**

   | Intent | Tool | Example |
   |--------|------|---------|
   | Find where a concept is handled | `grep_search` with relevant keywords | `grep_search("authentication")` |
   | Find a function/class definition | `grep_search` with definition pattern | `grep_search("def authenticate_user")` or `grep_search("class UserModel")` |
   | Find who calls a function | `grep_search` for function name | `grep_search("authenticate_user")` across codebase |
   | Find where a type is used | `grep_search` for type name | `grep_search("UserModel")` |
   | Find files by name/pattern | `file_search` with glob | `file_search("**/auth*.py")` |
   | Read specific code region | `read_file` with line range | `read_file("path/to/file.py", 45, 72)` |
   | Understand project structure | `list_dir` | `list_dir("backend/app/services")` |

   - **Merge** new results into existing `ragcode/targets.json` (append, don't overwrite):
     - Match by `file` + `symbols` key — if a target with the same file and overlapping symbols exists, update it
     - If no match, append as a new entry
   - If targets.json doesn't exist yet, create it fresh

   **Discovery skip log:** When skipping discovery for a symbol, briefly note: "Skipping discovery for `symbol_name` — already in targets.json (from explore)"

5. **Get the artifact build order**
   ```bash
   openspec status --change "<name>" --json
   ```
   Parse the JSON to get:
   - `applyRequires`: array of artifact IDs needed before implementation (e.g., `["tasks"]`)
   - `artifacts`: list of all artifacts with their status and dependencies

6. **Create artifacts in sequence until apply-ready**

   Use the **TodoWrite tool** to track progress through the artifacts.

   Loop through artifacts in dependency order (artifacts with no pending dependencies first):

   a. **For each artifact that is `ready` (dependencies satisfied)**:
      - Get instructions:
        ```bash
        openspec instructions <artifact-id> --change "<name>" --json
        ```
      - The instructions JSON includes:
        - `context`: Project background (constraints for you - do NOT include in output)
        - `rules`: Artifact-specific rules (constraints for you - do NOT include in output)
        - `template`: The structure to use for your output file
        - `instruction`: Schema-specific guidance for this artifact type
        - `outputPath`: Where to write the artifact
        - `dependencies`: Completed artifacts to read for context
      - Read any completed dependency files for context
      - Create the artifact file using `template` as the structure
      - Apply `context` and `rules` as constraints - but do NOT copy them into the file
      - Show brief progress: "Created <artifact-id>"

   b. **Continue until all `applyRequires` artifacts are complete**
      - After creating each artifact, re-run `openspec status --change "<name>" --json`
      - Check if every artifact ID in `applyRequires` has `status: "done"` in the artifacts array
      - Stop when all `applyRequires` artifacts are done

   c. **If an artifact requires user input** (unclear context):
      - Use **AskUserQuestion tool** to clarify
      - Then continue with creation

7. **Show final status**
   ```bash
   openspec status --change "<name>"
   ```

8. **Validate handoff readiness**

   Before announcing "Ready for implementation", verify:
   - [ ] All `applyRequires` artifacts have `status: "done"`
   - [ ] `ragcode/targets.json` exists with ≥1 entry
   - [ ] Every task in tasks.md references ≥1 target index via `depends_on_targets`
   - [ ] Every targets.json `lines` range is ≤50 lines
   - [ ] No task uses discovery verbs without specifying exact file + function + change
   - [ ] No `discovery_result` is a vague assessment (must be an imperative edit description)

   If any check fails, fix it before announcing readiness.

**Output**

After completing all artifacts, summarize:
- Change name and location
- List of artifacts created with brief descriptions
- What's ready: "All artifacts created! Ready for implementation."
- Prompt: "Run `/opsx:apply` to start implementing."

**Artifact Creation Guidelines**

- Follow the `instruction` field from `openspec instructions` for each artifact type
- The schema defines what each artifact should contain - follow it
- Read dependency artifacts for context before creating new ones
- Use `template` as the structure for your output file - fill in its sections
- When creating tasks.md: include `depends_on_targets` indexes and `discovery_workflow` for each task, referencing `ragcode/targets.json` entries
- **IMPORTANT**: `context` and `rules` are constraints for YOU, not content for the file
  - Do NOT copy `<context>`, `<rules>`, `<project_context>` blocks into the artifact
  - These guide what you write, but should never appear in the output

**Task & Target Quality (CRITICAL)**

The propose phase IS the discovery. Implementation (`/opsx:apply`) must never need to discover or audit.

- **Every task must be a concrete code edit.** No task should say "identify", "classify", "inventory", "verify", "audit", or "mark" without specifying the exact file, function, and change. If the task is to understand the codebase, that work belongs HERE in the propose step, not in tasks.md.
- **No pure-audit tasks.** Tasks like "Build boundary inventory" or "Classify each module" are propose-phase work. By the time tasks.md is written, the inventory IS targets.json and the classification IS the design.
- **targets.json entries must have narrow line ranges** for the specific function/block (e.g., `"390-420"` for a function), never full-file ranges like `"1-260"`.
- **Each `discovery_result` must describe the specific edit** (e.g., "Wrap httpx call in circuit breaker decorator"), not a vague assessment (e.g., "high-priority dependency surface").
- **Each task must map to at least one target** via `depends_on_targets` indexes. Orphan tasks with no target = audit work that should have been done in propose.
- **Every targets.json `lines` range must be ≤50 lines.** Apply mode enforces ≤30-line fetches, so targets must be at function/block granularity. If a change spans >50 lines, break it into multiple targets at the function level.
- **Every `discovery_result` must use imperative form** (e.g., "Add `circuit_breaker` decorator to `call_api`"), not a passive observation (e.g., "This function calls external APIs").

**Guardrails**
- Create ALL artifacts needed for implementation (as defined by schema's `apply.requires`)
- Always read dependency artifacts before creating a new one
- If context is critically unclear, ask the user - but prefer making reasonable decisions to keep momentum
- If a change with that name already exists, ask if user wants to continue it or create a new one
- Verify each artifact file exists after writing before proceeding to next
