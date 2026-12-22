### Changed

- The record runs luria 2.3.0, up from 2.0.0, in every CI job ([ADR-tmpy9xyv](record/decisions.d/ADR-tmpy9xyv.md)).
  The identifier check is the `luria-sources` extension now, installed in CI
  from luria's `2.3.0` tag.
- The citation check reports only citations of retired documents
  (`Superseded` or `Rejected`, and `Superseded` alone on NOTE) from a file
  that does not also cite the successor. Citing `Proposed` or `Deferred`
  work, or a `Skimmed` note, needs no acknowledgement any more. 1,461
  directives that answered for nothing were removed; 2 citations remain
  reported ([ADR-tmpy9xyv](record/decisions.d/ADR-tmpy9xyv.md)).
- Relations and fields that several schemes declared alike are declared once,
  under `relations:` and `fields:` in `luria.yaml`, by `luria upgrade
  relation-registry` ([ADR-tmpy9xyv](record/decisions.d/ADR-tmpy9xyv.md)). `luria.yaml` is 33 lines shorter, and
  nothing the lint reports changed.
