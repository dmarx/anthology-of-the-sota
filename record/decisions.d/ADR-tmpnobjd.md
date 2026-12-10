---
status: Active
title: 'A Skimmed note can source a practice for what it read'
version: 1
tags:
- evidence
- record
date: '2026-12-10'
summary: >-
  At the owner's word, a practice may source a paper whose only reading is
  a skim, provided the sections the skim covered are the ones the practice
  rests on and the practice says which. This amends one clause of [ADR-025](ADR-025.md),
  which called a skim "explicitly not enough to source a practice from".
  Rejected: re-reading every skimmed source in full before it may be cited,
  and demoting the practices that already rest on a skim.
---
<!-- inactive-ok-file: NOTE-tmp24v56, SOTA-tmp2hhe0, SOTA-tmp3qq5b — Proposed/Skimmed; cited as related work, its status noted where it bears -->

# ADR-tmpnobjd: A Skimmed note can source a practice for what it read

## Context

[ADR-025](ADR-025.md) defined `Skimmed` as "abstract, figures and selected sections.
Honest and useful, and explicitly not enough to source a practice from",
and `luria.yaml`'s vocabulary repeats that. The practice-filing brief has
always said something different: read the evidence, re-open the paper
wherever the note lacks the number, and render the figure if the claim
rests on it. A worker following it reads exactly the sections the practice
needs and no more, which is a skim by [ADR-025](ADR-025.md)'s definition.

The two came apart when the readings done in passing were recorded
(curation of 2026-12-10). Twenty-one new notes were all `Skimmed`, and
some of them are the only reading of a paper a practice already sources.
[SOTA-tmp3qq5b](../practices.d/SOTA-tmp3qq5b.md) sources [LIT-414](../literature.d/LIT-414.md), and [SOTA-tmp2hhe0](../practices.d/SOTA-tmp2hhe0.md) sources the L2 half of its
claim from DeltaNet's Table 1 ([LIT-195](../literature.d/LIT-195.md), [NOTE-tmp24v56](../notes.d/NOTE-tmp24v56.md)). The `record-reading`
brief had told its workers a skim cannot source. Under that rule both
practices were defects. Under the filing brief they were correctly filed.

## Decision

A `Skimmed` note can source a practice when the sections it covers are the
ones the practice rests on. Each note says near the top which sections,
tables and figures were read, and the `record-reading` brief requires it.
So the condition is checkable by reading the note, not by trusting a
status.

The practice still has to show the evidence: the numbers, with their
baseline, scale and run count. A skim that saw only the abstract supports
nothing, because an abstract is a claim and not a measurement. Neither
does a reading of one section whose result the practice then generalizes
beyond. What the skim did not read belongs in the practice's Conditions
whenever it could bear on the claim. Example: a method sourced on a
paper's ablation table, when the paper's appendix ablations were not
read.

`Read` keeps what only it licenses: a note's `Claims` table, and the
standing to say what a paper as a whole establishes. NOTE's `active:
Read` in `luria.yaml` is unchanged. Citing a `Skimmed` note in prose is
still acknowledged at the site, and the acknowledgement is where the
citing document says which sections it relies on.

## Alternatives considered

- **Keep [ADR-025](ADR-025.md)'s clause, and re-read every skimmed source in full before
  a practice may cite it.** That would cost a full reading per source to
  confirm what the relevant section already showed. It would also defeat
  filing papers `Deferred`, which exists to postpone exactly that cost.
- **Demote the practices that rest on a skim.** A practice's status is
  about the evidence, and the evidence did not change when the reading
  was recorded. Recording a reading cannot weaken a practice that was
  correct before it was recorded.
- **Let any note source, whatever it covered.** That drops the condition
  that gives the rule its content. A skim of the abstract would source a
  practice on the paper's own assertion, and [DP-005](../../docs/design-principles.md#dp-5) already says assertion
  is not evidence.

## Consequences

[ADR-025](ADR-025.md) stays `Active`. Only its sentence on sourcing is amended, and
`luria.yaml`'s `Skimmed` blurb now carries this decision's wording. The
`record-reading` brief (v3) drops its prohibition. The `file-practice` brief
(v5) asks a practice sourced on a skim to name the sections it rests on.
No lint enforces the condition: whether a skim covered the sections that
matter is a reading question, not something the lint can check.
