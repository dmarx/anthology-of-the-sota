---
number: 6
status: Active
title: Apply a sweep's refinement sentences to existing practices
short_label: "Apply sweep refinements"
slug: apply-refinements
summary: >-
  applying the refinement sentences a sweep proposed, each checked against
  its paper and the practice it edits
revision: 3
date: '2026-12-28'
preface:
- SEC-005
purpose: >-
  Apply the refinement sentences a practice sweep proposed to existing practices, after checking each against the paper and the practice it edits.
used:
- date: '2026-12-10'
  pr: https://github.com/dmarx/anthology-of-the-sota/pull/412
  outcome: >-
    v1, one writer over sweeps A-E: edits to 27 practices, one
    `contested_by` (LIT-876 on SOTA-466) and one `source` (LIT-879 on
    SOTA-096) added. Checking against the papers corrected or dropped six
    sweep numbers and caught three sentences that widened their source.
    v2 settles the two questions it raised.
---

# BRIEF-006: Apply a sweep's refinement sentences to existing practices

## Parameters

- `{SWEEPS}`: the sweep output files whose "refinement" rows and
  refinement sentences you apply.
- `{DONE}`: refinements the lead has already applied. Skip them.
- `{PAPERS}`: where the papers' extracted texts are.

## The brief

This brief lets you edit existing practices, which the writer's standing
instructions otherwise forbid, but only by inserting or replacing the
sentences the sweeps proposed. For each refinement:

1. **Open the practice and find the anchor** the sweep names. If the
   practice already says it, or a later edit made it moot, skip it and say
   so.
2. **Check every number** in the sentence against the paper's text (or the
   LIT/NOTE where the paper is not at `{PAPERS}`). A number read off a plot
   says so. Drop or correct any number you cannot find; never add one.
3. **Check the claim against the practice.** A refinement narrows, scopes
   or qualifies a practice; it does not reverse it. If the sentence would
   contradict the practice's title, do not apply it: report it as a
   candidate `contested_by` or a status question for the lead.
4. **Insert it** where the sweep says, matching the surrounding register.
   Write bare codes. Keep the sentence short; the sweep's wording is a
   draft.
5. **Relations.** Where the sweep proposes adding a paper to `source:` or
   `contested_by:`, do it only if the paper's evidence is about the
   practice's own claim, add a comment line saying what it contributes, and
   make sure the body cites the code in prose saying what it showed
   ([ADR-063](../decisions.d/ADR-063.md)).
6. **A relation added is a revision**: bump `version:` and add a
   `history:` entry saying what joined and why. Sentences that only scope
   or illustrate do not.
7. **Optional sentences** in a sweep are applied when they check out;
   suggested edits to the `consensus_note` of "same" rows are not
   refinements and are left to the lead.
8. **Do not write `pattern-ok` directives**; the lead writes them from the
   lint.

## Your report

- One line per refinement: applied, adjusted (how), or skipped (why), with
  the file.
- Every relation you added.
- Any number you corrected or dropped, with what the paper says.
- **For the retro**, as the standing instructions say.

## Known failure modes

- Sweep sentences can quietly widen their source: a number for one
  baseline applied to another, a hybrid's result applied to a separate
  model, a related rule read as evidence for the practice's own. Scope
  each in the prose.

## Changes

- v3 (2026-12-21): luria 2.3.0 retired `inactive-ok`; a retired citation is
  acknowledged with `pattern-ok: retired-citations`, so the rule against
  writing one names that directive. No other change.
- v2 (2026-12-10): a relation added bumps the version with a history
  entry; optional sentences and consensus-note suggestions settled; the
  widening failure mode.
- v1 (2026-12-10): written for the 2026-12-10 practice sweep ([ADR-069](../decisions.d/ADR-069.md)).
