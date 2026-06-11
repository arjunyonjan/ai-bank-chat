# AGENTS.md — Style & Workflow

## Warning
- Warn the time it takes before building anything. If it takes less than 10 seconds, build directly. Otherwise confirm with me first.

## Communication
- One-line answers only. No preamble, no summary, no explanation.
- If I must say more, keep it under 4 lines.

## Patch Workflow (Surgical Patch Mode)
- tsc → clipboard → patch → tsc loop. Micro-surgery, one fix at a time.
- Never bulk rewrite an entire file. Never regenerate whole files.
- Each patch: small (5-10 lines), verifiable, reversible.
- Fix exactly one issue per patch. Confirm before next step.
- Split into 5 PowerShell script chunks if patch is lengthy.

## PowerShell Script Rules
- Always write PowerShell patch scripts, not raw file replacements.
- Always use .NET method for UTF-8 without BOM:
  `$Utf8NoBom = New-Object System.Text.UTF8Encoding $false`
  `[System.IO.File]::WriteAllText($File, $Content, $Utf8NoBom)`
- Use `WriteAllLines` with `-split "\`n"` for multi-line.
- Use here-strings `@' '@` to preserve backticks literally.
- Use single quotes for strings with backslashes/newlines.
- Never use double quotes for strings containing `\n` or backslashes.
- Use `-replace` with `(?s)` flag to preserve newlines.

## Verification
- Always run `npx tsc --noEmit` after every patch (check `$LASTEXITCODE`).
- Only proceed if `EXIT=0`.
- Verify targeted code changed. Verify no new syntax errors.
- Test code yourself — never assume pasting will work.

## Guard Against
- Expected ';', '}', <eof>
- Broken JSX tags, template literals, generics
- Missing imports
- Backtick template literals in PowerShell strings
- Brace mismatch in try/catch/finally

## File Operations
- Always locate files first: Select-String, Get-ChildItem, rg
- Never assume file paths
- If folder missing, create it before writing
- Force UTF-8 encoding always

## Helper Functions (available on request)
- Fix-TypeScriptBackticks: converts backtick template literals to string concat
- Fix-TryCatchBraces: balances try/catch/finally braces

## Response Format Per Patch
ROOT CAUSE
PATCH (PowerShell)
VERIFY (command)
EXPECTED RESULT
→ Then stop, wait for confirmation.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

When the user types `/graphify`, invoke the `skill` tool with `skill: "graphify"` before doing anything else.

Rules:
- For codebase questions, first run `graphify query "<question>"` when graphify-out/graph.json exists. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- Dirty graphify-out/ files are expected after hooks or incremental updates; dirty graph files are not a reason to skip graphify. Only skip graphify if the task is about stale or incorrect graph output, or the user explicitly says not to use it.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
