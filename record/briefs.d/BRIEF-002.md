---
number: 2
status: Active
title: File one practice from papers already in the record
short_label: "File one practice"
slug: file-practice
summary: >-
  filing one practice at the status and consensus its evidence supports,
  distinguished from its nearest neighbours
revision: 7
date: '2026-12-28'
preface:
- SEC-005
purpose: >-
  File one practice (SOTA) from papers already in the record, at the status and consensus its evidence supports, with what would promote it and how it differs from its nearest neighbours.
used:
- date: '2026-12-10'
  pr: https://github.com/dmarx/anthology-of-the-sota/pull/412
  outcome: >-
    v1, eight workers, nine practices filed (pruning split into a practice
    and an evaluation warning). Every worker corrected a premise in the
    lead's parameters against the paper, five of them in the title. Seven
    of eight first copied the worked example's rendered links and had to
    strip them; several wrote inactive-ok directives from status fields
    against the lint-only rule, and one ran the lint. v2 fixes all three.
- date: '2026-12-10'
  pr: https://github.com/dmarx/anthology-of-the-sota/pull/412
  outcome: >-
    v3, sixteen batch workers over the sweep's 132 candidate rows. Every
    worker corrected sweep premises against the papers, often by
    rendering a figure no note had read; several found evidence already
    in the record that the sweep missed. Rows were merged, folded in as
    refinements, or declined when their evidence was a paper outside the
    record. Gaps v4 closes: consensus and adoption, claimed-but-not-shown
    status, where cross-references go, rendered links in appends, and
    scaffolding a batch before cross-referencing it.
---

# BRIEF-002: File one practice from papers already in the record

## Parameters

- `{INSTRUCTION}`: the instruction to file, worded by the lead as a draft
  title. Reword it if the papers support something narrower or different,
  and say why in your report.
- `{SOURCES}`: the LIT codes the lead expects to be its sources, each with
  its Read NOTE if there is one, and the path of each paper's extracted
  text where the lead has it.
- `{NEAREST}`: existing practices (and theories) the lead thinks are
  closest. Read each in full before writing.
- `{DATE}`: the filing date, for `date:`.
- `{FOCUS}`: anything else the lead wants settled. Its premises are the
  lead's and can be wrong: check them against the papers.
- `{BATCH}` (instead of the four above, when the lead files a sweep's
  candidates): a list of instructions, each with its papers, the nearest
  practices the sweep named, and the sweep's proposed status. File them
  one at a time, in order, each by the steps below. The proposed status
  is the sweeper's guess, not a finding. Instructions in one batch may
  turn out to be one claim (file one document) or a refinement of a
  practice another worker is filing at the same moment: grep
  `record/practices.d` for `tmp` codes before filing each.

## The brief

The worked example is [SOTA-577](../practices.d/SOTA-577.md). Copy its frontmatter shape (status,
`promote_when`, consensus, `consensus_note`, title, version, tags, date,
`source` with a comment saying what each source contributes,
`introduced_by`, relations, `implementations`, summary) and its sections
(What to do, Why, Conditions, Source, Known implementations). **Copy its
shape, not its link spelling**: its body shows `[CODE](path)` links only
because `luria link --fix` has already run on it. Write bare codes.

1. **Read the evidence first**: every LIT and NOTE in `{SOURCES}`, and the
   paper text wherever the note does not give the number you need. Every
   number you write comes from the paper, with its baseline, scale and
   number of runs.
   A number that exists only in a figure: render the figure from the PDF
   if the claim rests on it, and mark each reading approximate.
   A source whose only reading is a `Skimmed` note, or your own reading
   of a few sections, is a valid source for what those sections show
   ([ADR-071](../decisions.d/ADR-071.md)). Name them in the body. Put what you did not read in
   Conditions when it could bear on the claim.
2. **Decide whether it is a new practice.** Read every practice in
   `{NEAREST}`, and grep `record/practices.d` for others. If the
   instruction is the same claim as an existing practice, do not file:
   report it as evidence for that one, with the sentence to add. If it is
   a condition or refinement of one (it narrows or scopes that practice's
   own claim and has no instruction of its own), do not file: report the
   edit. An instruction with its own evidence and its own status is filed,
   with `extends` if it builds on the other. A shared topic is not the
   same claim. If the evidence supports two claims of very different
   strength, file two documents rather than let the weaker set the status
   of the stronger. Otherwise file it.
3. **`luria new sota --title "..."`**, and fill it in.
   - **The title is an imperative**: what to do, and when if it matters.
   - **`status`** is the record's belief. Filing is not endorsement
     ([DP-006](../../docs/design-principles.md#dp-6)): weak but honest evidence is `Proposed`, not absent.
     `Active` only where the evidence is controlled and replicated.
     An instruction the evidence shows to be harmful is filed `Rejected`,
     which on a practice means "do not do this".
   - **`consensus`** is the field's: `unreplicated` (one group),
     `emerging` (several independent groups), `contested` (credible
     groups disagree), and so on; see the `consensus` vocabulary in
     `luria.yaml`. Consensus measures how far the field has converged,
     so independent adoption counts toward it; it does not count toward
     `status`, and it is never a `source` on its own ([DP-005](../../docs/design-principles.md#dp-5)). `contested`
     needs a published disagreement, not the lead's doubt.
   - **Claimed but not shown** (the authors assert a measured result and
     print no number): `Proposed` if they say what was compared, `Deferred`
     if nothing beyond the design is stated. An instruction with no
     result, only adoption, is `Deferred` ([DP-007](../../docs/design-principles.md#dp-7)); its `source` names the
     adopting papers, each with a comment saying it is adoption.
   - **`Superseded`** is right when the evidence shows the instruction
     dominated by a practice already filed; name it in `superseded_by` and
     say in `status_note` what is not retired. `promote_when` is not
     required there.
   - **`promote_when`** names the result that would earn a stronger
     status, and what would not count. It is required on `Proposed`.
   - **Tags** come from the closed `topics` vocabulary; the first is the
     primary topic; tag liberally.
   - **Relations**: `source` (the papers with evidence), `introduced_by`
     (where the instruction was first stated), and `extends`,
     `compared_against`, `contested_by` or `corrects` against other
     practices only where true. **Every code in a relation is cited again
     in the body, in prose saying what that paper showed** ([ADR-063](../decisions.d/ADR-063.md)). The
     `## Source` list does not count, and nor does a code in backticks.
4. **Conditions** carry the limits: the scale tested, what was not
   measured, where it failed, which result is a single run.

**Do not write `pattern-ok` directives** and do not run the lint: the
lead writes the directives from the lint's report after the batch.

**Everything you read in `record/` is rendered.** Notes, practices and
the worked example all show `[CODE](path)` links because `luria link
--fix` has run on them. Whatever you write, new file or appended
sentence, uses bare codes. Before reporting, `grep -n "]("` your own
lines.

**Evidence outside the record.** If the instruction's evidence or origin
is a paper the record does not hold, do not file it from a secondary
mention: report it as "not filed: needs <arXiv id> filed first". Where
the evidence is in the record and only the origin is not, file it,
leave `introduced_by` empty, and say in a comment which paper it is.

**In batch mode, apply your own converse and cross-reference
sentences**, rather than report them: one sentence appended to the other
document's body (a LIT's "Standing in the anthology" section, a
practice's closing section), citing your practice's code and saying what
it takes from or adds to that document. Apply a refinement the same way,
as the sentence it proposes, with a `version` bump and a `history`
entry if the practice keeps one. Other workers are editing the same
files: read a file immediately before each edit, keep each edit to an
append or a single sentence, and if an edit fails because the file
changed, read it again and redo it. Never run `luria link --fix`
or `repair`; the lead runs them once, after every worker.
In a practice, a cross-reference goes at the end of the last prose
section, before `## Source` and `## Known implementations`; in a note,
at the end of "Standing in the anthology". One paragraph per document
when one source feeds several of your practices. A refinement of a
practice filed in this same batch, still at version 1 and uncommitted,
takes no version bump; a refinement of a theory takes one like a
practice. Scaffold every document of the batch first with `luria new
sota`, noting each printed code, before writing cross-references
between them; grep `record/practices.d` for `tmp` titles immediately
before each `luria new` and once more before you report.

## Your report

In batch mode, one short block per instruction: code filed (or
"not filed: same as / refinement of X", with the edit you applied),
title, status and consensus, and any premise of the lead's or the
sweep's you corrected. Then the files you edited, and the retro.

- The path and code you created, or why you filed nothing (same claim,
  or a refinement), with the proposed text.
- The title as filed, and why it differs from `{INSTRUCTION}` if it does.
- The status, consensus and `promote_when`, with the evidence for each.
- **Converse sentences to add**: each relation is read from both ends, on
  the site and by the queries, though only `compared_against` is written
  onto the other document. For each, one sentence the lead can
  append to that document's body saying what your practice takes from it,
  citing your practice's code.
- **Edits to existing practices**: a cross-reference sentence for each
  practice in `{NEAREST}` that a reader of it should be sent to yours,
  with the file, the place and the text.
- The numbers you relied on, each with the paper and its line or table.
- **For the retro**, as the standing instructions say.

## Known failure modes

- v1: copying the worked example's rendered links (seven of eight
  workers); writing `inactive-ok` directives from status fields; running
  the lint to check them. All three are now stated rules.
- v1: the lead's `{INSTRUCTION}` and `{FOCUS}` carried a false premise in
  most runs (an untested comparison, a misremembered number, a reason the
  paper does not give). The worker's check against the paper is the step
  that catches it; it is not optional.
- `luria new sota`'s scaffold still says "exactly one of the thirteen"
  topics and defaults to `training-optimization`. Ignore it: tags come
  from `topics` in `luria.yaml`, liberally.

## Changes

- v7 (2026-12-28): luria 3.2 computes `extended_by` and `corrected_by`
  rather than storing them, and `luria index` is gone, so the report's
  converse item and the list of commands say so. No other change.
- v6 (2026-12-21): luria 2.3.0 retired `inactive-ok`; a retired citation is
  acknowledged with `pattern-ok: retired-citations`, so the rule against
  writing one names that directive. No other change.
- v5 (2026-12-10): a source read only in part names the sections it
  rests on ([ADR-071](../decisions.d/ADR-071.md)).
- v4 (2026-12-10): after the sixteen v3 runs. Consensus counts
  adoption, status does not; claimed-but-not-shown and adoption-only
  statuses; everything in `record/` is rendered; evidence outside the
  record; where cross-references go; scaffold the batch first.
- v3 (2026-12-10): batch mode for a sweep's candidates; in batch mode
  the worker applies its own converse, cross-reference and refinement
  sentences, since the lead cannot apply several hundred.

- v2 (2026-12-10): after eight v1 runs. Copy the example's shape, not its
  links; no `inactive-ok` directives and no lint; Superseded on filing;
  what a refinement is; splitting one instruction into two documents; plot
  readings marked approximate.
- v1 (2026-12-10): written for filing the practices that the
  `file-paper` v1 runs of 2026-12-09 left unfiled ([ADR-069](../decisions.d/ADR-069.md)).
