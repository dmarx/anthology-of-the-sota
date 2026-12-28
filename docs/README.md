# Docs

The generated pages. This directory is for *reading*; filing happens in
`record/`, whose `.d`-suffixed containers hold the sources.

**The anthology**

- [Practices](practices/README.md) — what to do and why, one document per
  recommendation, each citing its source.
- [Literature](literature/README.md) — the evidence base, one note per paper,
  including the attic.
- [Lines of practice](practice-lines.md) — the same shape one level up: what
  a *recommendation* replaced, and where the record's recommendations fork.
- [Lines of work](lineage.md) — the sequences: what replaced what, and which
  designs have been measured against each other. Walked from the `extends:`
  and `compared_against:` fields, so it cannot go stale the way the
  paragraphs it replaces did.
- [Lines of explanation](theory-lines.md) — the same walk over the theories:
  which account refined another (`extends:`) and which replaced one whose
  reasoning broke (`corrects:`). A corrected explanation beside a practice
  still in force is the normal case, and this is the page that shows it.

**How the anthology is built**

- [Decisions](decisions/README.md) — why the record is shaped this way.
- [Design principles](design-principles.md) — the values those decisions cite.
- [Curation log](curation/README.md) — dated entries on what entered the
  anthology and what left.
- [Record](record.md) — the shape this project gave Luria: its schemes,
  journals and remotes, generated from `luria.yaml`.
- [Pending decisions](reports/pending-decisions.md) — every document at a
  status that waits on something, oldest first, with what cites it. Citations
  of retired documents and lines that share no topic are `luria lint`'s output.
- [Briefs](briefs/README.md) — what delegated workers are sent, each with the
  standing instructions of its kind of worker.

Each page listed is **generated**: `mantle publish` writes the files that
`views.yaml` binds, on `main` only. Never edit one; edit the sources, or the
`README.stub` beside them. This list is the exception: it is written by hand,
and a page newly bound in `views.yaml` is not here until someone adds it.
