---
number: 3
status: Active
title: Record a reading already done
short_label: "Record a past reading"
slug: record-reading
summary: >-
  filing, as a Read or Skimmed NOTE, the reading a worker did of a paper
  while checking something else, so it is not repeated
revision: 4
date: '2026-12-28'
preface:
- SEC-005
purpose: >-
  Record, as a NOTE, the reading a worker did of a paper in the course of other work (checking a premise, settling an origin, finding a number), so that the reading is kept and not repeated.
used:
- date: '2026-12-10'
  pr: https://github.com/dmarx/anthology-of-the-sota/pull/412
  outcome: >-
    v1, ten resumed workers from the practice batch and the origin
    registrations. About thirty new Skimmed notes and a dozen existing
    notes extended; none Read. Four papers were refused because the
    worker had only seen the record entry or keyword-searched the text,
    twice against the invoking message's premise. Workers found the
    paper grep missed quoted codes, step 4 assumed a Deferred LIT where
    most were Active, and step 2 contradicted the template on Claims;
    v2 fixes these and says where appends go.
---

# BRIEF-003: Record a reading already done

## Why this exists

Workers filing practices and registering origins read papers, often
whole sections and rendered figures, to check one claim. That reading
used to end in a sentence in somebody else's document and be lost: the
paper's LIT stayed "Unread" or `Deferred`, and the next worker to need it
read it again. A paper is filed `Deferred` to defer the cost of reading
it; once the cost has been paid, the reading belongs in the record.

## Parameters

- `{PAPERS}`: the LIT codes of papers you read part or all of in your
  earlier task, built from what you downloaded or opened, not from the
  codes your report cites. A paper you knew only from its record entry
  was not read: say so and file nothing for it, whatever the invoking
  message assumes.

## The brief

For each paper:

1. **Check for an existing NOTE**: grep `record/notes.d` for
   the code quoted or not (`grep -lE "paper: '?<code>'?$"`). If one exists, append what you read that it lacks to
   its sections instead (a dated bullet in Key results for numbers,
   Bearing on the record for practices), bump its `version` with a
   `history` entry, and skip to step 4. A `Read` note stays `Read`.
2. **`luria new note`**, `paper:` the LIT code, the title identical to
   the LIT's. The `_template.md` beside the notes shows the sections.
   - **`status`** says how deeply you read, honestly: `Read` only if you
     read the paper through; `Skimmed` for the abstract, figures and
     selected sections, which is the usual case here. A `Skimmed` note
     can source a practice on what its sections show ([ADR-071](../decisions.d/ADR-071.md)), so
     the list of what you read is what makes it usable.
   - **Say exactly what you read**, near the top: which sections,
     tables, figures (rendered or not), and which you did not.
   - Fill the sections you can from what you read: Key results with
     numbers and their table or figure, Claims, Method as far as you
     saw it, Bearing on the record (the practices and theories you
     wired or checked it against, and how: evidence, adoption,
     contradiction, origin). Leave a section you cannot fill with one
     line saying it was not read; do not fill it from the abstract and
     call it reading. **Claims is filled only in a `Read` note**, as the
     template says; a `Skimmed` note leaves its placeholder.
   - A reading of a single table still earns a `Skimmed` note if it
     yields numbers someone would otherwise re-read for; say how narrow
     it is.
   - **Open questions**: what a full reading should settle, from what
     you saw.
3. Work from your own memory of the reading and the downloaded text in
   the scratchpad. **Do not re-read to pad the note.** Re-open the text
   only to check a number you are about to write.
4. In the LIT note: if its "Standing" section says it is unread or
   points to no NOTE, add a sentence there naming the new NOTE and its
   status. An `Active` LIT keeps its status and needs no `status_note`.
   A LIT seeded from its abstract keeps `status: Deferred` unless your
   note is `Read`; update its `status_note` to say a skim is now on
   record.

Do not change any practice's `source`, `status` or `consensus`: that
is a filing decision, not a reading. If what you read is evidence that
would change one, say so in your report. Do not write `pattern-ok`
directives or run the lint, `link` or `repair`; others are
editing the tree. Bare codes only: `grep -n "]("` your own lines.

## Your report

- Each NOTE created or extended, with its status and what was read.
- Each LIT updated.
- Anything you read that is evidence for or against a practice, with the
  number and where it is.
- **For the retro**, as the standing instructions say.

## Changes

- v4 (2026-12-21): luria 2.3.0 retired `inactive-ok`; a retired citation is
  acknowledged with `pattern-ok: retired-citations`, so the rule against
  writing one names that directive. No other change.
- v1 (2026-12-10): written at the owner's word, after the workers of the
  batch filing and the origin registrations had read parts of some
  thirty papers and recorded none of it as a reading ([ADR-069](../decisions.d/ADR-069.md)).
- v2 (2026-12-10): `{PAPERS}` comes from what was opened; quoted-code
  grep; extending a note bumps it, and where appends go; Claims is for
  `Read` notes only; the `Active` LIT case; a one-table reading still
  earns a note.
- v3 (2026-12-10): a `Skimmed` note can source a practice on what it
  read ([ADR-071](../decisions.d/ADR-071.md)); the prohibition is gone.
