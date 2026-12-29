### Added

- `short_label`, a name of 24 characters at most, which the graph on a document's
  page shows in place of the code ([ADR-076](record/decisions.d/ADR-076.md)). 96 documents have one so far;
  the rest still show their code.
- A brief for writing short labels ([BRIEF-007](record/briefs.d/BRIEF-007.md)), and
  `src/scripts/labels/short_labels.py` to list, check and apply them.
