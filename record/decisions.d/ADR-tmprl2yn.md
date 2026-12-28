---
status: Proposed
title: 'arXiv is asked about identifiers nightly, not on every merge'
version: 1
tags:
- ci
- mechanism
date: '2026-12-28'
summary: >-
  `luria-sources resolve` moves out of the push to `main` into its own workflow, Identifiers, run nightly and by hand. It re-asked arXiv about all 813 identifiers on every merge, three seconds apart, which took up to 45 minutes and held back the pages and the site. A pull request still checks the identifiers it adds. Rejected: skipping recorded identifiers, asking only about new ones on a push, and dropping the check.
---

# ADR-tmprl2yn: arXiv is asked about identifiers nightly, not on every merge

## Context

A merge took up to 47 minutes to reach the site, where nucleation, a larger
record, takes about five. One step was the difference. On the run for `#416`,
`docs-generate` took 1,799 seconds, and the action that runs `luria-sources
resolve` took 1,773 of them. The same work without that step takes about 20
seconds.

The step asks arXiv for the title of every identifier the record cites, with a
three-second pause after each answer, whether or not `remotes.lock.json` already
has it. All 813 were recorded, so none of the last five runs learned anything. The
runs that finished in two minutes were the ones arXiv refused at once. The pages,
the lint and the Pages build all waited for it.

The lookup does two jobs. It records the title of a new identifier, so the lint
can compare it offline, and it notices when a recorded title changes. The second
has happened once in the lockfile's history.

## Decision

- **The Identifiers workflow runs `luria-sources resolve`**, nightly and by hand,
  in a concurrency group of its own. `only` narrows a run by hand to the
  identifiers named. Nothing waits for it.
- **The push to `main` no longer asks arXiv** to record titles.
- **It stays the lockfile's one writer**, on `main`. A pull request never writes
  the file ([LU-ADR-112](https://github.com/dmarx/luria/blob/main/record/decisions.d/ADR-112.md)).
- **The run lints after it commits**, so a title that changed upstream fails there
  first. Committing first is needed: a note is corrected against the recorded title.

The check itself is unchanged. The lint compares recorded titles offline, asks
about an identifier the lockfile lacks, and fails on `source-mismatch` ([ADR-072](ADR-072.md)),
so a wrong identifier is still caught on the pull request that adds it.

## Alternatives considered

- **Skip recorded identifiers.** luria considered this and refused it ([LU-ADR-096](https://github.com/dmarx/luria/blob/main/record/decisions.d/ADR-096.md)):
  asking again is how a changed title is noticed. Moving the run keeps that.
- **Ask only about new identifiers on a push.** It is fast on most merges and slow
  on the ones that file fifty papers, and it needs a script to name the new ones.
- **Weekly.** Until a new identifier is recorded, every lint asks arXiv about it
  again. A batch here can be fifty papers, so a week of that invites the refusals
  this avoids.
- **Drop the check**, as nucleation did. The reason to keep it is in [ADR-074](ADR-074.md).

## Consequences

- A merge should reach the site in about four minutes.
- For up to a day after a batch is filed, lints ask arXiv about its identifiers,
  as they already did on its pull request. When arXiv refuses, those are reported
  `source-unchecked`, a warning.
- A nightly run makes some 800 requests at the pace arXiv asks for. If it is
  refused often, the schedule is one line to change; new identifiers go first
  either way.
