### Changed

- The record runs luria 2.3.0, up from 2.0.0, in every CI job ([ADR-tmpy9xyv](record/decisions.d/ADR-tmpy9xyv.md)).
  The identifier check is the `luria-sources` extension now, named under
  `extensions.sources` and installed in CI from luria's `2.3.0` tag. Status
  meanings luria used to build in are declared in `luria.yaml`, as luria
  supplied them: `citable` and `undecided` status groups, `pending:
  undecided`, and a `retired-citations` pattern. Every `inactive-ok:` is now
  `pattern-ok: retired-citations`. The lint reports the same 7 citations
  and 464 pending decisions as before.
