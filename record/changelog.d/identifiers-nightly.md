### Changed

- arXiv is asked about the record's identifiers by a workflow of its own,
  Identifiers, nightly and by hand, instead of on every merge
  ([ADR-075](record/decisions.d/ADR-075.md)). That lookup took up to 45 minutes and held back the pages and
  the site.
