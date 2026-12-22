---
status: Proposed
title: 'The record runs luria 2.3.0, and its citation check reports only citations of retired documents'
version: 1
tags:
- migration
- mechanism
date: '2026-12-21'
summary: >-
  The record moves from luria 2.0.0 to 2.3.0, under the owner's rule that every project runs current tooling. The identifier check is the luria-sources extension, installed in CI from luria's tag. The citation check becomes a retired-citations pattern the record owns, in the shape luria's own record uses: a citation of a Superseded or Rejected document (Superseded alone on NOTE) from a file that does not also cite its successor. Citing Proposed or Deferred work, or a Skimmed note, is no longer a finding; the pending report tracks undecided work. 1,461 acknowledgements that answered for nothing were removed.
---

# ADR-tmpy9xyv: The record runs luria 2.3.0, and its citation check reports only citations of retired documents

## Context

The record was on luria 2.0.0, three releases behind. Since then luria has
taken two things out of core that this record leans on.

- **The identifier check** ([LU-ADR-164](https://github.com/dmarx/luria/blob/main/record/decisions.d/ADR-164.md), luria 2.1.0). Whether an `arxiv:`
  names the paper its note claims is this record's one `fail_on` class,
  `source-mismatch`. It is now the `luria-sources` extension, named under
  `extensions.sources` in `luria.yaml`, and luria refuses the old
  `remotes.ARXIV.title_re`.
- **Built-in status meanings** ([LU-ADR-167](https://github.com/dmarx/luria/blob/main/record/decisions.d/ADR-167.md), luria 2.2.0 and 2.3.0). luria
  read each scheme's `active` word as in force, `Proposed` and `Deferred` as
  undecided, and `retires_on` as the retiring word. No status word means
  anything to luria now. A record declares status groups, and the
  retired-citation check this record adopted luria to get is a pattern the
  record owns. luria 2.3.0 refuses `active:` and `retires_on:`.

The owner also set a standing rule: every one of their projects runs the
same, current luria and mantle, and the tools keep no behaviour for records
that have not moved. This record is the one that had not.

## Decision

The record runs luria 2.3.0 in every job, and says in its own
configuration what luria used to supply. The one meaning it changes is what
the citation check reports.

- **The check reports retired documents only.** Each scheme's status field
  declares a `retired` group: `Superseded` and `Rejected`, and `Superseded`
  alone on NOTE, whose statuses say how deeply a paper was read. The
  `retired-citations` pattern reports a citation of a retired document from
  any scanned file that does not also cite its successor. This is the
  pattern luria's own record uses.
- **Citing undecided work is not a finding.** luria 2.0.0 reported every
  citation of a document that was not `Active` (`Read` on NOTE), so citing a
  `Proposed` practice or a `Skimmed` note needed an acknowledgement. Those
  documents are where the record's current thinking lives, and the
  acknowledgements had become the bulk of what the check produced. Whether
  undecided work gets decided is the pending report's job.
- **`undecided`** holds `Proposed` and `Deferred` on SOTA, THEORY, LIT, ADR
  and DP, and `pending: undecided` points the pending report at it. NOTE has
  no undecided group.
- **The successor rule** is each `superseded_by`'s own
  `required_when: {status: [Superseded]}`, as before.
- **Shared declarations are a registry.** `luria upgrade relation-registry`
  declared 4 relations (`superseded_by`, `compared_against`,
  `contested_by` and `influenced_by`) once under `relations:`, and 5 fields
  (`status`, `tags`, `published`, `primary_topic` and `promote_when`) once
  under `fields:`. Each scheme keeps what is its own: the conditions on its
  `superseded_by`, its status vocabulary, and NOTE's status groups.
  `corrects`, `extends` and `explained_by` stay per scheme, because their
  converses are not declared alike on every target.
- **The identifier check** is `extensions.sources`, with arXiv's title URL
  and pattern moved there unchanged. CI installs `luria-sources` from
  luria's `2.3.0` tag, because it is not on PyPI.

This is what [ADR-002](ADR-002.md) and [ADR-004](ADR-004.md) say the check is for: a source
that was rejected, and a citation of retired work. It amends neither.

## Alternatives considered

- **Keep the old meaning** (`citable` = `Active`, and `Read` on NOTE). luria
  2.2.0's upgrade writes exactly that, and an earlier draft of this decision
  kept it, to change no finding during a tooling move. The owner asked for
  the narrowing in the same change.
- **Narrow without the successor exemption.** A file that cites both a
  retired document and its successor is pointing at history. luria's own
  record exempts it, and this record now does too.
- **Stay on 2.0.0.** This is ruled out by the owner's standing rule, and by
  mantle, which reads only current luria.

## Consequences

- **What the lint reports:**
  - 2 citations remain: [SOTA-109](../practices.d/SOTA-109.md) cites the Superseded practices [SOTA-023](../practices.d/SOTA-023.md)
    and [SOTA-024](../practices.d/SOTA-024.md) without their successor. Both were among 2.0.0's 7.
  - The other 5 drop out. Two citing files also cite the successor; the
    other three cite Proposed or Skimmed work.
  - There are 465 pending decisions, one of them this one.
  - The 1 stale directive is [LIT-655](../literature.d/LIT-655.md)'s `source-ok`, which predates this.
  - Exit 0.
- **Acknowledgements:**
  - All 1,636 `inactive-ok:` directives were rewritten as
    `pattern-ok: retired-citations`.
  - `luria repair --prune_stale` then removed 1,461 of them, which answer for
    nothing under the narrowed check, from 1,122 files.
  - 215 remain, each answering a citation of retired work.
  - A check that strips comments found no other text changed in any file.
- **Writing a document gets cheaper.** Citing a `Proposed` practice or a
  `Skimmed` note needs no directive. The four briefs that forbid workers to
  write acknowledgements were bumped to name `pattern-ok`, and CLAUDE.md says
  what the check reports.
- **A defect in luria 2.3.0's `relation-registry` upgrade.** It drops each
  comment that sat on a declaration it moves, and it reads a comment as
  belonging to the declaration *above* it. So it removed the rationale for
  three declarations that stay per scheme: SOTA's and LIT's `corrects` and
  SOTA's `consensus`. It also stranded the rationale for `promote_when` and
  `primary_topic` over unrelated keys. Every block was put back by hand.
  A check that every old comment's text is still present, above the key it
  describes, passes.
- **A defect in luria 2.2.0's `retired-citations` upgrade.** Run on a
  `luria.yaml` that itself holds `inactive-ok` comments (this one held
  four), it rewrites those comments from text read before its own config
  write. The pattern, the role and the status groups are lost, while it
  reports "wrote luria.yaml". Reproduced on a clean copy of `main`.
  Running it a second time writes them. The upgrade ships only in 2.2.0, so
  the report is for luria.
- **The record can now be published by mantle** (dmarx/mantle), which
  reads current luria only.
