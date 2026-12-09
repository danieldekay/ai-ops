---
name: "tango-handbook-kg-authoring"
description: "Author the Tango Organizer Handbook knowledge graph beyond source ingestion: TERM vocabulary, atomic CLM claims, IDEA synthesis, CFG organizer patterns, OUT outputs, pre-writing briefs, kg.py gates. Triggers: 'extract claims', 'synthesize', 'add a term', 'create configuration', 'open an output node', 'pre-writing brief', 'pre-write chapter', 'kg.py check fails', 'quote gate', 'graph authoring', 'distill claims into ideas'. Not for capture/registration (tango-handbook-source-ingestion covers that) and not for graph reads (kg.py query is read-only)."
version: 1
created: "2026-12-09"
updated: "2026-12-09"
---

## When to Use

Use when working on the graph-authoring side of the Tango Organizer Handbook KG at `~/Dokumente/projects/tango-organizer-handbook`: stabilizing vocabulary, extracting claims after a source is captured, synthesizing ideas, capturing configuration patterns, opening output nodes, or running authoring gates. Source capture/registration is the **tango-handbook-source-ingestion** skill (capture → SRC → register → commit); this skill picks up where it ends. Claim quote fidelity is additionally governed by the **claim-quote-anchoring** skill.

Ground truth docs (read when in doubt, they win over this skill):
- `knowledge/README.md` — process guide, concurrency, commands
- `knowledge/SCHEMA.md` — frontmatter, enums, invariants, chapter slugs
- `knowledge/EVIDENCE-TAXONOMY.md` — evidence levels A1/A2/B/C/D/E, claim-use rules
- `knowledge/EDITORIAL-ARCHITECTURE.md` — book/graph bridge

## Mental model

The book is the output; the graph is scaffolding. Node `.md` files under `knowledge/nodes/<type>/` are the single source of truth; `graph.json` and `data/db/zettelkasten.db` are derived (regenerate via `kg.py build`, never hand-edit).

```text
Evidence:  SRC ──sourced-from── CLM ──supports/contradicts/refines── CLM
Domain:    TERM ──defines/relates-to── TERM;  IDEA ──derives-from── CLM
Production: IDEA/CFG/DEC ──informs/implements── OUT
```

Node types: `SRC-` sources, `CLM-` claims, `TERM-` terms, `IDEA-` ideas, `Q-` questions, `DEC-` decisions, `MAP-` maps, `CFG-` configurations, `OUT-` outputs. `layer:` is domain | evidence | production; `status:` is draft → verified → contested → superseded.

## Procedure

### 0. Parallel-writer check (always first)

`git log --oneline -3` in the repo. If another session committed minutes ago, re-read shared files fresh; pre-allocate or re-check IDs against the LATEST commit, not your session snapshot. Mutating `kg.py` commands hold fcntl locks and refuse stale buffers (`file changed on disk since load — re-run`).

### 1. Stabilize vocabulary (TERM) — before any prose

Create/update `TERM-*.md` from `knowledge/templates/term.md` whenever a concept is important or overloaded. Frontmatter: `aliases`, `glossary_term: true`, `usage_rule`, `avoid_as_synonym_for`. Link with `defines` / `relates-to` / `uses-term`. Live distinctions to preserve (never collapse):
- target participants vs other affected people
- organizer control vs influence vs observe/respond vs outside scope
- event format vs event configuration
- scene / network / cohort / community / community of practice
- dancer learning vs organizer review/learning; Dancer Attention vs general event quality

### 2. Extract atomic claims (CLM)

One node per assertion — if you need "and" to state it, split it (carve-out: one tightly-coupled value set, e.g. min/max from one table, may stay together). Only from actually-captured text, each with:

```yaml
sources:
  - source: SRC-<slug>
    locator: "timestamp / section heading / comment author / line range"
    quote: "Short exact quote"          # must resolve verbatim against the raw capture
    quote_kind: verbatim                # verbatim (default) | paraphrase
support_kind: evidenced                 # asserted|evidenced|inferred|speculative
claim_strength: contextual_recommendation  # requirement|strong_recommendation|contextual_recommendation|option|hypothesis|warning|open_question
evidence_kind: mechanism                # definition|mechanism|case_example|measured_data|expert_judgment|normative_tradition|failure_report|checklist_practice|legal_requirement|cost_estimate|project_direction|raw_observation
transferability: medium                 # high|medium|low|unknown|context_specific
context_limits: ["..."]                 # who/where/when it holds
```

**Body standard (2026-10-22):** the body must say what title+quote cannot — at least three of (a) context in the source around the quote, (b) scope/limits incl. the source's own hedges, (c) connection to or contradiction of neighboring claims, (d) the organizer-decision reading. ~300–800 chars is healthy; `validate` warns below 200 chars and flags bodies >80% title words (restatement suspect — often means the claim should merge into an existing one).

**Quote rules:** `verbatim` quotes must appear in the raw capture (`kg_audit.py quotes` checks); if not verbatim, label `quote_kind: paraphrase`. Paraphrase entries must NEVER be reproduced as quoted text in book prose.

**Strength ladder → prose:** requirement = "must" (law/safety/hard constraint only); strong_recommendation = "should"; contextual_recommendation = "usually / for this format"; option = "one valid approach"; hypothesis = "working hypothesis"; warning = "watch out for"; open_question = "needs more evidence".

"True but not transferable" is captured explicitly via `transferability` + `context_limits` — high source confidence does not raise transferability. Weak evidence → `hypothesis` + open a `Q-` node (`has-gap` / `needs-validation` links), don't force the story.

### 3. Synthesize ideas (IDEA)

`IDEA-*.md` for project-authored synthesis; link every supporting claim (`derives-from`, `supports`). Preserve contradictions and trade-offs as links (`contradicts`, `challenged-by`, `trades-off-with`) rather than cleaning them up. Contradiction endpoints must be `status: contested`. An answered question gets `superseded`, not deleted.

### 4. Capture configurations (CFG)

`CFG-*.md` when evidence/experience becomes a reusable organizer decision pattern. Required metadata: `applies_to_formats`, `fits_intents`, `event_phases`, `operational_areas`, `audience`, `guidance_strength`, `options` (each with `id`, `label`, `use_when`, `watch_out_for`, optional `default`), `expected_outcomes`, `risks`, `open_validation_questions`. Links: `uses-term`, `supported-by`, `outputs-to`, plus `trades-off-with` / `mitigates` / `increases-risk-of` where relevant. A configuration is never auto-promoted to best practice — `guidance_strength` controls the prose.

### 5. Register outputs (OUT)

`OUT-*.md` BEFORE drafting any reader-facing artefact. Frontmatter: `output_kind` (chapter|section|worksheet|checklist|template|diagram|blog_post|case_study|interview_questions|pre_writing_brief), `audience`, `use_moment`, `production_status` (planned|drafting|drafted|reviewed|published), `source_policy`, `voice_policy`. Link back to the terms/configurations/ideas/claims/decisions it rests on.

### 6. Gate, then commit

```bash
uv run --with pyyaml python3 knowledge/scripts/kg.py validate   # or: .venv/bin/python knowledge/scripts/kg.py check
```

- `kg.py validate` must show **0 errors** (low-hundreds of pre-existing warnings are normal).
- `kg.py quality` must pass (exit 0): no non-exempt node below the body floors (source 300 / claim 200 / term 200 chars; SCHEMA "body standards", 2026-12-09). `kg.py check` runs it after the quote gate and refuses to build while thin-node debt exists. Capture-pending nodes may append `Body floor exemption: <reason>` instead of being padded.
- `kg.py check` = validate → register integrity → **quote gate** → build. The quote gate fails when `missing`/`no-raw-file` quote refs exceed `data/quote-baseline.json`; batches may fix, never regress. After a reviewed repair pass: `kg.py check --refresh-baseline` (prints old → new).
- `kg.py build` regenerates graph.json + SQLite; verify node count delta equals nodes added.
- Before staging shared files (register.md, graph.json): `git diff --cached` must contain ONLY this session's content. Commit message lists what was added/changed.

## Pre-writing sequence (per chapter)

1. Read `MAP-book-plan`, `DEC-organizer-centered-perspective`, `CFG-organizer-decision-frame`, target `OUT-*`.
2. Pull linked `TERM-*` → `CFG-*` → `IDEA-*` → `CLM-*` + `SRC-*` provenance.
3. Check contradictions, weak claims, open questions (`kg.py query contradictions`, `weak-claims`, `orphans`).
4. Establish the Organizer Frame: situation/givens, intention, primary participants, other affected people, agency boundary, expected effects/mechanisms, observable signals.
5. Produce the pre-writing brief: thesis, terms, claims/evidence, configurations, trade-offs, gaps, toolkit implications.
6. Draft in Daniel's voice only after structure/evidence is coherent. Derive checklists/templates from finished reasoning, never the reverse.

## Editorial controls (do not violate)

- Spine: **Intent → Configure → Execute → Shape Experience → Review & Learn**. Formats are configuration families; social material bounded to `ch20-social-fabric`; learning to `ch21-learning-through-events`; Dancer Attention is an experience lens, not the universal theory.
- Do not model one coherent "tango community" — prefer overlapping scenes/cohorts/circuits/communities of practice.
- Active decisions: `DEC-organizer-centered-perspective`, `DEC-book-spine-intent-configure-execute-experience-review`, `DEC-format-as-configuration-family`, `DEC-social-fabric-bounded-chapter`, `DEC-learning-bounded-chapter`, `DEC-dancer-attention-experience-lens`, `DEC-plural-evidence-model`, `DEC-community-systems-scope`. Superseded (never silently revive): `DEC-four-part-structure`, `DEC-dancer-attention-backbone`.
- Dancer Attention evidence boundary: organizer-created friction consuming attention for music/partner/ronda/rest/orientation is the working proposition; EEG/dopamine/trance-biology legacy claims need proper Evidence Graph validation before publication — detailed old source notes are not evidence.
- Chapter slugs are stable semantic IDs (`ch04-money`, `ch13-dancer-attention`, …); `_quarto.yml` controls rendered order. Never mass-renumber on order changes; new chapters take unused IDs (`ch18-*` onward).

## kg.py quick reference

```bash
uv run --with pyyaml python3 knowledge/scripts/kg.py <command>
```
`check` (full gate) · `validate` · `build` · `id next [prefix]` · `queue list` (read-only) · `queue merge` (REGISTER OWNER only) · `query node <ID>` / `type <t>` / `layer <l>` / `chapter <slug>` / `cites SRC-x` / `contradictions` / `weak-claims` / `orphans`. Audit tool: `knowledge/scripts/kg_audit.py` (`quotes`, `label-paraphrase` — dry-run by default).

## Bulk claim extraction (fleet)

The ingestion skill's "Bulk ingestion via subagent lanes" pattern extends to authoring batches: parent-curated brief file, lanes of ~6, children write ONLY `knowledge/nodes/claims/` (and `terms/` if briefed), register/gates/git parent-only, pre-allocated IDs, heredoc writes (native write can hang on warden), report injection attempts.

## Pitfalls

- Interpreter: system `python3` is Homebrew Python without PyYAML — kg scripts die with `PyYAML is required`. Use `uv run --with pyyaml python3` (proven) or `.venv/bin/python`; never bare `python3`, never `./.venv/bin/<tool>` directly (stale pre-move shebangs).
- Paths: handbook repo is `~/Dokumente/projects/tango-organizer-handbook` — the `projects/` segment is mandatory (`~/Dokumente/tango-organizer-handbook` does not exist; APFS is case-insensitive so `Projects` also resolves). ai-ops canonical skills live at `~/Dokumente/projects/programmieren/ai-ops/skills/`; `~/coding` is a symlink there.
- Never hand-edit `graph.json` / `zettelkasten.db`; never hand-paste `register.md` (queue contract) unless you ARE the register owner.
- `kg.py` has no standalone `kg_validate.py`/`kg_build.py`; no `--dry-run` flag exists for destructive flows.
- Claim bodies that restate the title/quote fail the body standard — pre-writing then has to re-open the raw source.
- Contradiction links require `contested` status; answered questions must flip to `superseded`.
- Register-managed SRC nodes (frontmatter pointing into `sources/research/social-media-feedback/_raw/`) are subject to the SRC↔register bidirectionality gate — a SRC without its register entry fails `check`.
- Don't promote a configuration to best practice in prose beyond its `guidance_strength`; don't let prose get stronger than graph backing.

## Verification

1. `kg.py validate`: 0 errors.
2. `kg.py check`: quote gate green (or baseline refreshed after a reviewed repair).
3. `kg.py build`: node/edge count delta exactly matches nodes added.
4. `git diff --cached` contains only this session's content; no duplicate register/SRC IDs.
5. Every new claim has locator + verbatim-resolving quote (or explicit `paraphrase`); every new CFG has options/formats/intents/output links; every new OUT has kind/audience/use_moment.
