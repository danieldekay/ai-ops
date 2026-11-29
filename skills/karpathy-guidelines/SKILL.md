---
name: karpathy-guidelines
description: "Use at the moment of implementing a non-trivial change — before the first edit — when about to add an abstraction, wrapper, config option, or extra scope that was not asked for, when no verifiable success criterion is stated, or when about to write code whose failure mode is not yet understood. Also use when reviewing or refactoring existing code and tempted to improve adjacent lines. Encodes think-before-coding, simplicity-first, surgical changes, and goal-driven execution with a verify loop."
license: MIT
author: Daniel Kaesmayr
metadata:
  version: "1.1.0"
  category: workflow
  adopted_from:
    repo: multica-ai/andrej-karpathy-skills
    path: skills/karpathy-guidelines
    commit: 2c606141936f1eeef17fa3043a72095b4765b9c2
    adopted_on: "2026-11-29"
---

# Karpathy Guidelines

Behavioral guidelines to reduce common LLM coding mistakes, derived from [Andrej Karpathy's observations](https://x.com/karpathy/status/2015883857489522876) on LLM coding pitfalls.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## Relationship to sibling skills

`grounding-before-coding` owns evidence mapping — read the real code before asserting how it behaves. `scoping-changes` owns sizing — what this change owes and what it does not. This skill owns think-first and goal-driven execution: surface the assumption, pick the smaller shape, then convert the task into a criterion you can loop on until it verifies. The overlap with those two is deliberate; the difference is the moment each one fires — this one at the instant of the first edit, and again whenever a "make it work" criterion would otherwise have to be re-clarified every turn.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

## Provenance

Adopted from `multica-ai/andrej-karpathy-skills` (path `skills/karpathy-guidelines`, commit `2c606141936f`) on 2026-11-29, MIT. It is **no longer an APM dependency**: this file is canonical in `danieldekay/ai-ops` and editable in place. The four pillar sections are verbatim from upstream; the frontmatter description was rewritten to name concrete trigger moments, because the original "use when writing, reviewing, or refactoring code" lost every trigger race against the more specific workflow-discipline skills.

> Adapted from multica-ai/andrej-karpathy-skills (MIT) — https://github.com/multica-ai/andrej-karpathy-skills
