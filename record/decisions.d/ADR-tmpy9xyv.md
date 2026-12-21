---
status: Proposed
title: 'The record runs luria 2.3.0 and declares the status meanings luria used to supply, as luria supplied them'
version: 1
tags:
- migration
- mechanism
date: '2026-12-21'
summary: >-
  The record moves from luria 2.0.0 to 2.3.0, under the owner's rule that every project runs current tooling. The identifier check is the luria-sources extension, installed in CI from luria's tag. Status meanings that luria built in are declared: a citable group holding the old active word (Active; Read on NOTE), read by a retired-citations pattern the record owns; an undecided group of Proposed and Deferred with pending: undecided; and the successor rule on superseded_by. They are written as luria supplied them, so the lint reports what it did before. Narrowing citable is left to its own decision.
---

# ADR-tmpy9xyv: The record runs luria 2.3.0 and declares the status meanings luria used to supply, as luria supplied them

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
configuration what luria used to supply. The meanings are written as luria
supplied them, so this move changes no finding.

- **`citable`** on each scheme's status field holds the old `active` word:
  `Active`, and `Read` on NOTE. The `retired-citations` pattern reports a
  citation, from any scanned file, of a document whose status is not
  `citable`. Every `inactive-ok:` became `pattern-ok: retired-citations`.
- **`undecided`** holds `Proposed` and `Deferred` on SOTA, THEORY, LIT, ADR
  and DP, and `pending: undecided` points the pending report at it. NOTE's
  statuses say how deeply a paper was read, so NOTE has no undecided group.
- **The successor rule** is each `superseded_by`'s own
  `required_when: {status: [Superseded]}`, as before.
- **The identifier check** is `extensions.sources`, with arXiv's title URL
  and pattern moved there unchanged. CI installs `luria-sources` from
  luria's `2.3.0` tag, because it is not on PyPI.

## Alternatives considered

- **Narrow `citable` to what retires a document.** luria's own record now
  reports only citations of `Superseded` and `Rejected` documents, and
  leaves `Proposed` and `Deferred` to the pending report. That would change
  what the check this record was built around reports. It is the record's
  call, so it belongs in its own decision, not in a tooling move.
- **Stay on 2.0.0.** This is ruled out by the owner's standing rule, and by
  mantle, which reads only current luria.
- **Write the declarations by hand.** luria 2.2.0's upgrades write them
  from the old keys, and their output is checkable against the old lint.
  The 2.1.0 key move has no upgrade, so it was made by hand, following
  `luria-sources`' table.

## Consequences

- **The lint says what it said under 2.0.0.**
  - The same 7 citation pairs, now the pattern's rows.
  - The same 464 pending decisions.
  - One stale `source-ok` directive, in [LIT-655](../literature.d/LIT-655.md), which predates this.
  - Exit 0.
  - `luria index --verify` renders 192 views clean.
- **1,636 directives in 1,202 files were rewritten.**
  - `luria repair --prune_stale` dropped 7 codes that answered for no
    match. luria 2.0.0 could not tell when one code in a directive answered
    for nothing.
  - [NOTE-086](../notes.d/NOTE-086.md) had a directive whose stray words were never read as codes;
    it now names only the practice its reason is about.
- **Four briefs were bumped**: `file-practice`, `record-reading`,
  `apply-refinements` and `register-origin`. Their rule against writing
  acknowledgements now names `pattern-ok`. CLAUDE.md says how to
  acknowledge one.
- **A defect in luria 2.2.0's `retired-citations` upgrade.** Run on a
  `luria.yaml` that itself holds `inactive-ok` comments (this one held
  four), it rewrites those comments from text read before its own config
  write, so the pattern, the role and the `citable` groups are lost while
  it reports "wrote luria.yaml". Reproduced on a clean copy of `main`.
  Running it a second time writes them, which is how this record got them.
  The upgrade ships only in 2.2.0, so the report is for luria.
- **The record can now be published by mantle** (dmarx/mantle), which
  reads current luria only.
