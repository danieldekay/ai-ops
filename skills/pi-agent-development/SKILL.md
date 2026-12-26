---
name: pi-agent-development
description: >
  Create, audit, and validate pi agent definition files (agent markdown + YAML
  frontmatter) for pi-subagents dispatch. Use when the user says "create an agent",
  "add an agent", "write a subagent", "agent frontmatter", "check my agents",
  "fix agent config", "agent permissions", or when agent dispatch fails with schema
  errors like "X must be allow, ask, or deny". Covers frontmatter schema,
  permission-block contract, runner/launcher fields, builtin shadowing, and dispatch
  testing. NOT for Claude Code agent plugins.
author: Daniel Kaesmayr
metadata:
  version: "1.0.0"
  category: pi
---

## When to Use

Use when creating or editing pi agent definition files under ~/.pi/agent/agents/ (or shadowing a pi-subagents builtin), when auditing existing agent files for schema validity, or when subagent dispatch fails with an error naming a frontmatter field (e.g. "permissions.path_read must be allow, ask, or deny", "frontmatter 'launcher' is invalid"). Also use before hand-writing a permission block or an external-cli runner. Not for Claude Code/Cursor/Codex agent plugins — pi only.

## Procedure

1. Locate the schema truth before writing anything: ~/.pi/agent/npm/node_modules/pi-subagents/src/runs/shared/permissions.js (permission block) and src/agents/agents.js (frontmatter parsing), plus docs/agents.md and docs/tool-reference.md in the same package.
2. Choose scope: ~/.pi/agent/agents/<name>.md for user agents; a same-name file shadows a builtin agent (builtin list: scout, worker, reviewer, oracle, researcher, delegate, etc.).
3. Write frontmatter using ONLY validated fields: name, aliases, description, tools, excludeTools, thinking (low|medium|high), model (provider/id, optional ':level' effort suffix), systemPromptMode (replace|append), inheritProjectContext, inheritGlobalContext, inheritSkills, defaultContext (fresh|fork), defaultReads, defaultProgress, acceptanceRole (writer|read-only), async, output, permission, runner, launcher, machine, memory.
4. Write the permission block ONLY as literal tool name -> scalar allow|ask|deny. Never glob maps, never a bash key, never gate contact_supervisor/intercom/structured_output.
5. Write the markdown body as the agent system prompt (systemPromptMode: replace) or appended context (append). For fresh/replace children brief everything — they see nothing else.
6. Validate: attempt a trivial dispatch of the agent (subagent with a 1-line task) and check it launches without a schema error; errors name the exact offending field.
7. For external-CLI lanes use runner: {type: external-cli, command: <cli>, args: [...], promptDelivery: stdin}; runner and launcher are mutually exclusive with each other and with machine placements.
8. Back up before editing an agent file with a non-.md suffix (e.g. scout.md.pre-fix) — the loader only reads *.md, so other suffixes stay inert.

## Pitfalls

- permission: {path_read: {"*": "allow", "*.env": "deny"}} throws at dispatch — the validator accepts only scalar allow|ask|deny per key; per-glob rules do not exist in this schema (learned 2026-12-26 fixing scout.md and explore.md).
- There are no per-command shell allowlists either: "lean-ctx *": "allow" under shell: was silently non-matching even where it parsed. Constrain shell behavior through the agent prompt and tools: list.
- permission.bash is explicitly rejected (pi-guard owns bash policy); contact_supervisor/intercom/structured_output cannot be gated.
- Misspelled tool keys in permission are accepted but never match — silent no-op, not an error. Copy tool names from the agent's own tools: field.
- launcher cannot be set in settings overrides — only in a user agent file; it also cannot be combined with runner.type external-cli/external-job or machine.
- Herdr/Rex/machine-placed children do not support permission rules, tool budgets or outputSchema at all.
- Unknown frontmatter fields may parse silently — validate against agents.js rather than trusting a field you saw in another file.
- Backup files must not end in .md (use .pre-fix style suffixes) or the agent loader picks them up as duplicate agents.

## Verification

1. Dispatch the agent with a trivial task; launch succeeds with no field-validation error.
2. Run a permission-sensitive probe (e.g. read-only scout doing lean-ctx grep) and confirm no unexpected user approval prompts and no blocked reads.
3. grep the agent file for glob-map patterns (": \"*\"") under permission: — zero matches required.
4. Backups present as *.pre-<tag> and not matching *.md in the agents directory listing.
