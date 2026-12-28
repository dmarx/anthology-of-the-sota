---
status: Proposed
title: 'The record runs luria 3.2.0, and mantle writes its pages'
version: 1
tags:
- migration
- mechanism
date: '2026-12-28'
summary: >-
  The record moves from luria 2.3.0 to 3.2.0, which renders no page. mantle writes the pages under docs/ from views.yaml, on main, and still builds the site; both run from its main branch, unpinned. The converse of a directed relation is computed and no longer stored; `compared_against` and `rivals` stay on both documents. Delegated briefs become BRIEF documents whose standing instructions are passages. The unbound-lineage and reference-status reports go, and the pending report stays. Rejected: staying on 2.3.0, pinning mantle, and storing each relation once on luria's default side.
---

# ADR-tmpm38ha: The record runs luria 3.2.0, and mantle writes its pages

## Context

luria 3 gave up rendering. `luria index`, `luria reports` and `luria site` are
gone, and a `luria.yaml` that still declares `views:`, `site:`, `code.globs` or
an `output` is refused. mantle, which has built this record's site since
[ADR-073](ADR-073.md), now writes markdown pages too. The owner asked for the anthology to
move to the current tools, with nucleation, which has already moved, as the
worked example. This record depended on what luria dropped in four places: the
pages under `docs/`, the reports, the briefs (Jinja templates that luria
rendered, [ADR-069](ADR-069.md)), and the converse of each relation, which was written into
both documents.

## Decision

- **luria 3.2.0 in every job, pinned to the release.** mantle runs from its
  `main`, unpinned, for the pages and the site, as nucleation does: the owner
  judged a pin an extra pull request for every change to mantle.
- **mantle writes the pages, on `main` only.** `views.yaml` `files:` binds each
  one, at the path it had. [ADR-018](ADR-018.md) stands: `docs-check` lays the pages out on a
  pull request and discards them, so a broken binding fails there.
  `docs/README.md` is now written by hand.
- **A directed relation is stated once, on the forward side.** `extended_by`,
  `corrected_by` and `explained_by` are marked `derived`: luria computes them,
  and `luria repair` moves one written by hand to the side that stores it. The
  repair for this change removed the 878 lines that repeated an edge.
- **A symmetric relation stays on both documents.** `compared_against` and
  `rivals` are marked `complete`, and `luria link --fix` writes the other side.
- **A brief is a BRIEF document** in `record/briefs.d/`, and standing
  instructions are SEC passages in `record/passages.d/`. This replaces the
  templates of [ADR-069](ADR-069.md); its rules about using and changing briefs stand. The
  bodies were carried over as they were, apart from what they said of
  `luria index` and stored converses.
- **`roles:` and `checks:` say which files are checked and for what**, in place
  of `code.globs`.
- **The pending report stays**, as a mantle page. The reference-status and
  unbound-lineage reports go: `luria lint` reports both findings.
- **The identifier check stays** as the luria-sources extension, still the one
  class that fails ([ADR-072](ADR-072.md)).

## Alternatives considered

- **Stay on 2.3.0.** It breaks the owner's rule that every project runs current
  tooling ([ADR-072](ADR-072.md)), and luria fixes land only on 3.x.
- **Pin mantle to a commit**, as [ADR-073](ADR-073.md) did. It protects this record from a bad
  mantle commit, at the cost of a bump for each good one. The unpinned form can
  fail every open pull request at once; the remedy is to fix mantle or put a
  commit in place of `main` in both workflows.
- **Let luria choose the stored side.** Without `derived`, its repair kept
  `extended_by` on the older paper and dropped `extends` from the newer one,
  which is the document whose author made the claim and whose body explains it
  ([ADR-063](ADR-063.md)). For `compared_against` it dropped the copy on the note that ran
  the comparison. Hence `derived` for the first and `complete` for the second.
- **Drop the identifier check from the lint**, as nucleation did because arXiv
  is sometimes unavailable. A wrong identifier is the one error this record
  fails on, and that reason has not changed.

## Consequences

- Comparing the relations before and after the repair, with converses folded
  together, gave 3,567 edges both times, none lost or gained.
- Publishing a copy of the tree and comparing it with the committed `docs/`,
  ignoring generation stamps and table syntax, left 182 pages identical. The
  briefs, the record description and the pending report differ, as intended.
- An older document's frontmatter no longer says what extends or corrects it.
  A reader finds that on the site or the lines pages.
- Rendering a brief from a branch needs a mantle checkout, which
  `render_brief.py` takes as `--mantle` or `MANTLE`.
- `make ready` is now `make check`, and writes no page.
