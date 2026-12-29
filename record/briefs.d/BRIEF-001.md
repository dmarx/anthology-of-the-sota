---
number: 1
status: Active
title: File one paper into the anthology
short_label: "File one paper"
slug: file-paper
summary: >-
  filing one paper as a LIT note and a Read NOTE, with the corrections it
  forces and every instruction it gives as a candidate practice
revision: 2
date: '2026-12-28'
preface:
- SEC-005
purpose: >-
  File one paper into the anthology as a LIT note and a Read NOTE, report the corrections it forces on existing entries, and list every instruction it gives as a candidate practice.
used:
- date: '2026-12-09'
  pr: https://github.com/dmarx/anthology-of-the-sota/pull/411
  outcome: >-
    v1, unpersisted (a scratchpad brief plus a per-group addendum), across
    four batches: the nucleation first and second tiers, the diffusion
    drafters, and a third batch of fifteen. Notes and corrections were
    sound, and the workers caught two false premises in the addenda (ZeTT
    compared only FOCUS and FVT; DiffuSpec trains nothing). But question
    (e) asked whether a practice was "already covered" and the third
    batch's addendum said "be strict: a practice needs a controlled
    result". Against DP-006 that is the endorsement bar used as the filing
    bar: fifteen papers produced no practice, and at least eight
    instructions with real evidence went unfiled. Persisted as v2 with
    (e) rewritten.
---

# BRIEF-001: File one paper into the anthology

## Parameters

- `{PAPER}`: the paper, as an arXiv id (preferred), a DOI, or a URL.
- `{PAPER_TEXT}`: the path of its extracted text (`pdftotext -layout`),
  with the PDF beside it. Read all of it, appendix included.
- `{DATE}`: the filing date, for the LIT's `date:`.
- `{SIBLINGS}`: other papers filed concurrently in the batch, named by
  arXiv id only, since their codes do not exist yet.
- `{FOCUS}`: the batch's own part: the entries already filed that this
  paper bears on (read each before writing), and any questions the lead
  wants answered specifically. A premise in `{FOCUS}` is the lead's, and
  can be wrong: check it against the paper and say so if it is.

## The brief

Before writing, read two worked examples and copy their structure and
register: [LIT-877](../literature.d/LIT-877.md) (a LIT note) and [NOTE-434](../notes.d/NOTE-434.md) (a Read note:
Contribution, Key insight, Assumptions, Key results, Claims, Method,
Concepts, Connections, Recommendations, Bearing on the record,
Limitations, Open questions).

1. **Check the paper is not already filed**: `grep -rl "{PAPER}" record/`.
   If it is, stop and report.
2. **`luria new lit`** and fill it in. Frontmatter as in the example:
   status Active, the title exactly as on the paper, version 1, tags,
   `date: '{DATE}'`, `published` (the arXiv v1 date), the identifier,
   `first_author`, keywords, summary. Tags come from the closed `topics`
   vocabulary in `luria.yaml`; the first is the primary topic, and tag
   liberally wherever a reader browsing that topic would expect the paper.
   Declare `extends:` and other relations only where true, and explain each
   in body prose ([ADR-063](../decisions.d/ADR-063.md)).
   The summary and takeaways state only what the body of the paper
   supports, with the numbers: the baseline, the scale and the number of
   runs. Say where a headline claim is computed rather than measured, a
   single run, or unablated.
3. **`luria new note`**: `status: Read`, `paper:` your LIT's code, the
   title identical to the LIT's. Its "Bearing on the record" section finds
   the practices (`record/practices.d`), theories (`record/theory.d`) and
   LIT notes the paper bears on (grep), and says how: evidence, adoption,
   or contradiction.
4. Remove any scaffold placeholder directive you do not need.

## Your report

- **(a)** The paths and codes you created.
- **(b)** The load-bearing numbers, each with its line in `{PAPER_TEXT}`.
- **(c)** Gaps between the abstract and the body.
- **(d)** Sentences in existing entries that this paper shows wrong,
  overstated or incomplete: the file, the current text and the proposed
  text.
- **(e)** **Every instruction the paper gives or supports**, each worded
  as a practice title (an imperative: what to do, when). Filing is not
  endorsement ([DP-006](../../docs/design-principles.md#dp-6)): the question for each is only whether the paper
  contains the instruction, not whether the evidence is strong. For each,
  give:
  - the evidence, honestly graded: ablated or not, controlled or not, at
    what scale, how many runs, how many independent groups;
  - the `status` and `consensus` it would be filed at (weak evidence means
    `Proposed` and `unreplicated`, not absence), and a `promote_when`
    naming what would earn more;
  - the nearest existing practice, by code, and whether this instruction
    is **the same claim** (then it is evidence for that one), **a
    condition or refinement of it** (then propose the edit, under (d)), or
    **a different claim** (then it is a new practice). Overlapping a
    topic is not the same claim.
  An instruction you think is wrong is still listed, with why: a practice
  can be filed `Rejected` or `contested`. Say "none" only if the paper
  tells a reader to do nothing at all.
- **(f)** What you could not read (figures and the like).
- **For the retro**, as the standing instructions say.

## Known failure modes

- v1's (e) asked whether a practice was "already covered", and one
  addendum demanded a controlled result. Workers then reported "covered"
  for any topical overlap and "none warranted" for anything unreplicated.
  v2 asks for every instruction and separates the three dispositions.
- A lead's addendum can carry a false premise (that ZeTT compared all three
  embedding initialisations; that all three diffusion drafters distil).
  `{FOCUS}` now says the worker should check it.

## Changes

- v2 (2026-12-09): persisted from the scratchpad. (e) rewritten to apply
  [DP-006](../../docs/design-principles.md#dp-6): list every instruction, grade its evidence into a status rather
  than a verdict, and say whether it is the same claim as, a refinement of,
  or different from the nearest practice. Per-batch addenda become the
  `{FOCUS}` parameter, and a "For the retro" section is required.
- v1 (2026-12-09): the scratchpad brief, unpersisted.
