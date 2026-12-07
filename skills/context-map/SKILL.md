---
name: context-map
description: 'Generate a map of all files relevant to a task before making changes using LeanCTX call-graph and AST tools (SymDex CLI as code-symbol fallback)'
author: Daniel Kaesmayr
metadata:
  version: "1.2.0"
  category: dev
---

# Context Map

Before implementing any changes, analyze the codebase and create a context map using **efficient tools first**.

> SymDex MCP is disabled in pi (`~/.pi/agent/mcp.json`); do not call `mcp_symdex-mcp_*` tools. Retrieval quality verdict 2026-09-27: lean-ctx wins for both prose and code — SymDex CLI remains only as a code-symbol fallback (see below).

## Mandatory Toolchain

**DO NOT** use raw `read_file`/`grep_search` for exploration. Use these in order:

### Primary: LeanCTX

| Step | Tool | Purpose |
|------|------|---------|
| 1 | `ctx_compose task="..."` | Ranked files with inline symbols — replaces 3-5 tool calls |
| 2 | `ctx_read mode=signatures` | All fn/class/type sigs via tree-sitter AST |
| 3 | `ctx_read mode=map` | Deps + exports + API signatures (85-95% savings) |
| 4 | `ctx_callgraph action=callers` | Who calls this function (tree-sitter) |
| 5 | `ctx_callgraph action=callees` | What this function calls (tree-sitter) |
| 6 | `ctx_search action=symbol` | AST-precise symbol lookup |
| 7 | `ctx_search action=semantic` | BM25 search by meaning |
| 8 | `ctx_graph action=related` | BFS blast radius from a file |
| 9 | `ctx_graph action=impact` | Reverse dep analysis |
| 10 | `ctx_impact` | Deep change impact: trace dep chains + build graphs |
| 11 | `ctx_routes` | Extract HTTP routes from web frameworks |
| 12 | `ctx_overview task="..."` | Multi-resolution project map |

### Fallback: SymDex CLI (code-symbol lookup only)

Only when lean-ctx cannot answer a symbol question (e.g. cross-repo symbol search outside the current workspace):

```bash
symdex search "<name>"          # find functions/classes by name across indexed repos
symdex find "<name>"            # exact symbol lookup
symdex callers "<fn>"           # who calls it (indexed repos)
symdex callees "<fn>"           # what it calls
symdex outline <file>           # symbols in one file
symdex text "<term>"            # single-term text search (multi-word fails)
```

### LeanCTX CLI (when MCP unavailable)

```bash
lean-ctx read <file> -m signatures    # AST signatures
lean-ctx read <file> -m map           # deps + exports
lean-ctx grep <pattern>               # compressed search
lean-ctx ls <dir>                     # compact tree
lean-ctx graph related <file>         # blast radius
lean-ctx graph impact <file>          # reverse deps
lean-ctx health                       # code health score
```

**Fallback**: If lean-ctx and the SymDex CLI are both unavailable, use `grep_search` / `read_file` only for the specific files identified.

## Task

{{task_description}}

## Instructions

1. **Compose context** — `ctx_compose task="{{task_description}}"` for ranked files + inline symbols (broad evidence)
2. **Trace call graph** — For each primary symbol: `ctx_callgraph action=callers` + `action=callees` to find dependencies
3. **Get file outlines** — `ctx_read mode=map` (or `mode=signatures`) for each affected file (not full reads)
4. **Find tests** — `ctx_search action=symbol` or regex search for `test_<feature>`
5. **Find patterns** — `ctx_search action=semantic` for existing conventions
6. **Check index freshness** — `lean-ctx verify-cache`; if stale, `lean-ctx index build`

## Output Format

```markdown
## Context Map

### Files to Modify
| File | Purpose | Changes Needed | Callers | Callees |
|------|---------|----------------|---------|---------|
| path/to/file | description | what changes | X calls it | it calls Y |

### Dependencies (may need updates)
| File | Relationship | Call Graph Evidence |
|------|--------------|---------------------|
| path/to/dep | imports X from modified file | `ctx_callgraph action=callees` → symbol |

### Test Files
| Test | Coverage | Found via |
|------|----------|-----------|
| path/to/test | tests affected functionality | `ctx_search action=symbol` |

### Reference Patterns
| File | Pattern | Found via |
|------|---------|-----------|
| path/to/similar | example to follow | `ctx_search action=semantic` |

### Risk Assessment
- [ ] Breaking changes to public API (check `ctx_callgraph action=callers` count)
- [ ] Database migrations needed
- [ ] Configuration changes required
- [ ] High caller count → high blast radius
```

Do not proceed with implementation until this map is reviewed.
