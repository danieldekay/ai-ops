# Third-Party Skills — Curated List

Skills Daniel likes from other authors. These are **dependencies**, never vendored
here (see `skill-management`: never commit third-party skills into ai-ops as
authored IP). They are pulled at install time via APM from their upstream repos.

If a third-party skill needs Daniel-specific adjustments, write a small **overlay
skill** (owned, references the original) — existing examples in
`~/.pi/agent/pi-hermes-memory/skills/`.

## Global (user-scope, `~/.apm/apm.yml`)

| Skill | Source | What it does | Notes |
|---|---|---|---|
| systematic-debugging | `obra/superpowers/skills/` | root-cause debugging before fixing | workflow discipline |
| test-driven-development | `obra/superpowers/skills/` | red-green-refactor discipline | workflow discipline |
| requesting-code-review | `obra/superpowers/skills/` | how to ask for review | workflow discipline |
| receiving-code-review | `obra/superpowers/skills/` | how to process review feedback | workflow discipline |
| writing-plans | `obra/superpowers/skills/` | multi-step task planning | workflow discipline |
| executing-plans | `obra/superpowers/skills/` | working through a plan batch-by-batch | workflow discipline |
| brainstorming | `obra/superpowers/skills/` | intent/requirements exploration before creative work | workflow discipline |
| using-superpowers | `obra/superpowers/skills/` | skill-first response ritual | workflow discipline |
| writing-skills | `obra/superpowers/skills/` | authoring/verifying skills themselves | meta |
| grill-me | `julianoczkowski/designer-skills/skills/` | adversarial questioning of assumptions | design |
| handoff | `marcusglee11/LifeOS/.claude/skills/` | structured handoff block format | used by end-session-hygiene |
| lean-ctx | `yvgude/lean-ctx/skills/` | context-engineering CLI/MCP usage | |
| skill-auditor | `useai-pro/openclaw-skills-security/skills/` | security audit before installing foreign skills | run before any new third-party install |
| agent-browser | `vercel-labs/agent-browser/` | browser automation CLI | cross-runtime |
| skill-creator | `anthropics/skills/skills/skill-creator/` | heavy skill authoring/evals/benchmarks | confirmed 2026-10-21, declared globally |
| clean-code | `jackjin1997/ClawForge/skills/clean-code/` | Robert C. Martin Clean Code principles | confirmed via frontmatter source line, declared globally |
| awesome-copilot instructions | `github/awesome-copilot/` | community instruction pack | agent-skills target |
| find-skills | `vercel-labs/skills/skills/find-skills/` | discover/install skills from the ecosystem | skills.sh official; declared 2026-10-21 |
| agentic-eval | `github/awesome-copilot/skills/agentic-eval/` | self-critique / evaluator-optimizer patterns | installed copy identical; declared 2026-10-21 |
| lesson-learned | `softaworks/agent-toolkit/skills/lesson-learned/` | SE lessons from git history | installed copy identical; declared 2026-10-21 |
| compound-learnings | `parcadei/continuous-claude-v3/.claude/skills/compound-learnings/` | turn session learnings into permanent capabilities | installed copy identical; declared 2026-10-21 |
| self-learning | `kulaxyz/self-learning-skills/skills/self-learning/` | /learn — harvest golden paths into skills | third-party BUT our copy has local path corrections — keep manual, overlay-style; do not force-reinstall |

## Project-scoped (declared in repo `apm.yml`, e.g. the ansible repo)

| Skill | Source | What it does |
|---|---|---|
| home-assistant-best-practices | `homeassistant-ai/skills/` | HA automation patterns, entity hygiene |
| home-assistant-manager | `komal-SkyNET/claude-skill-homeassistant/` | HA config ops over SSH/MCP |
| ansible-automation | `aj-geddes/useful-ai-prompts/skills/` | playbook/role templates |
| zigbee2mqtt | `szkocot/skills/` | Z2M converters, device pairing |
| avoid-ai-writing | `conorbronsdon/avoid-ai-writing/` | AI-ism detection/rewriting (vendored copy excluded from pre-commit) |

## Fleet-authored (no upstream found — GitHub + skills.sh search 2026-10-21)

These live only in `~/.agents/skills/` and were written by Daniel's agent fleet.
**Next step: canonicalize into `danieldekay/ai-ops/skills/`, then declare via
APM** (same as the navigators and end-session-hygiene were):

`agent-development` (probable fuxicodex/Fuxi or sickn33 origin, path unverified) ·
`ontology` · `clean-architecture` (NOT in ClawForge despite same pack style)

Consolidated 2026-10-21 (no longer pending): `zettelkasten` + `zettelkasten-mcp`
→ one canonical `zettelkasten` v2.0.0; `deep-research` v1 + `dk.v2.deep-research`
→ one `deep-research` v3.0.0; 7 navigator routers → one `navigator` v2.0.0;
`lean-ctx-handoff` and `context-mode` retired; `self-learning` re-authored
v2.0.0 (wiki-first, harness-agnostic).

Also authored + already canonical in ai-ops: `zettelkasten-orchestrator`
(committed 2026-10, declared globally).

Note: `debugging-strategies` and `uncle-bob-craft` from
`sickn33/agentic-awesome-skills` exist upstream but are NOT installed anywhere
— dropped from the manual list 2026-10-21 (re-add via APM if wanted).

## Adopted from third-party (now authored — no longer a dependency)

| Skill | Was | Adopted | Why |
|---|---|---|---|
| verification-before-completion | `obra/superpowers/skills/` @ `2ce8aa15` | 2026-11-29 | Stopped being an external dependency so the verification *chain* rules could be added in place: implemented ≠ deployed ≠ externally verified, author-as-worst-verifier, silent-vs-visible gate downgrade. Now canonical in `skills/verification-before-completion/`; edit here, not in `~/.agents/skills/`. |
| karpathy-guidelines | `multica-ai/andrej-karpathy-skills/skills/` @ `2c60614` | 2026-11-29 | Adopted to fix trigger starvation: the upstream description ("use when writing, reviewing, or refactoring code") lost every trigger race against the more specific workflow-discipline skills, so it was installed for two months and rarely fired. Its four pillar sections are unchanged and verbatim; only the description was rewritten to name concrete trigger moments (first edit, unrequested abstraction, no verifiable success criterion, unknown failure mode) plus a sibling-boundary note against `grounding-before-coding` and `scoping-changes`. Was declared in `~/.apm/apm.yml` only — it never had a row in the global table above. Now canonical in `skills/karpathy-guidelines/`; edit here, not in `~/.agents/skills/`. |

## Superseded / retired

| Skill | Source | Status |
|---|---|---|
| context-mode | `mksglu/context-mode/` | evaluated as superseded by lean-ctx (2026-10-18); archive copy in ansible repo only |

---

Rules recap: pull from source, pin in `apm.lock.yaml`, never hand-edit lockfiles,
audit new third-party skills with `skill-auditor` before first install.
