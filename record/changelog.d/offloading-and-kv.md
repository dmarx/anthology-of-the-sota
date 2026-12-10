### Added

- FlexGen ([LIT-885](record/literature.d/LIT-885.md), `Read` as [NOTE-445](record/notes.d/NOTE-445.md)), with [SOTA-477](record/practices.d/SOTA-477.md)
  (`Proposed`): for latency-insensitive batch generation with a model larger
  than the GPU, keep the KV cache in host memory and reuse each loaded layer
  across a block of batches.
- EdgeMoE ([LIT-874](record/literature.d/LIT-874.md), `Read` as [NOTE-426](record/notes.d/NOTE-426.md)), with [SOTA-475](record/practices.d/SOTA-475.md)
  (`Proposed`, extends [SOTA-150](record/practices.d/SOTA-150.md)): page an MoE's experts from storage,
  quantized per expert, cached and prefetched from earlier routing. And
  [THEORY-135](record/theory.d/THEORY-135.md) (`Proposed`): routing is predictable because token paths
  are concentrated.
- DeepSeek-V4.1-Flash ([LIT-877](record/literature.d/LIT-877.md), `Read` as [NOTE-443](record/notes.d/NOTE-443.md), extends
  [LIT-139](record/literature.d/LIT-139.md), [LIT-140](record/literature.d/LIT-140.md) and [LIT-869](record/literature.d/LIT-869.md)), with three `Proposed` practices, none
  ablated in the source: cross-layer KV sharing with re-selection
  ([SOTA-473](record/practices.d/SOTA-473.md)), an FP4 QAT main KV cache ([SOTA-479](record/practices.d/SOTA-479.md)), and trained
  reasoning-effort control ([SOTA-474](record/practices.d/SOTA-474.md)).
- [SOTA-465](record/practices.d/SOTA-465.md) (`Proposed`, extends [SOTA-138](record/practices.d/SOTA-138.md)): train sparse attention
  from scratch without a dense warm-up, and keep the warm-up for
  retrofitting an indexer onto a trained dense model. No paper compares the
  two; promoted when one does.
- Read notes for DeepSeek-V3.2 ([NOTE-444](record/notes.d/NOTE-444.md)) and NSA ([NOTE-434](record/notes.d/NOTE-434.md)).

### Changed

- [SOTA-138](record/practices.d/SOTA-138.md) (v3) records that V4.1-Flash trained sparse attention from
  scratch with no dense warm-up. Its title and status are unchanged.
- [SOTA-326](record/practices.d/SOTA-326.md) records V4.1's optimizer change on the Engram table and its
  stated reason for placement. [SOTA-147](record/practices.d/SOTA-147.md) and [SOTA-162](record/practices.d/SOTA-162.md) record V4.1 as an
  adopter of MLA and the first to drop MTP from pretraining. [SOTA-471](record/practices.d/SOTA-471.md)
  records that V4.1 adopts neither allocation. [LIT-139](record/literature.d/LIT-139.md) records which of its
  choices the successor dropped.
- [SOTA-340](record/practices.d/SOTA-340.md) gains a condition for offloaded weights. [SOTA-228](record/practices.d/SOTA-228.md) lists the
  offloading and expert-paging practices as answers outside its regime.
- On reading [LIT-142](record/literature.d/LIT-142.md) and [LIT-143](record/literature.d/LIT-143.md) in full: [SOTA-138](record/practices.d/SOTA-138.md) no longer claims an
  uninitialised indexer selects noise (unsourced), scopes its context range
  to what each paper evaluated, and records that DSA's parity evidence has
  no matched dense control. [LIT-143](record/literature.d/LIT-143.md) gives NSA's speedups as kernel and
  computed figures and its quality as single-run averages. [LIT-142](record/literature.d/LIT-142.md) gains
  its post-training takeaways and two tags. [LIT-174](record/literature.d/LIT-174.md) no longer puts NSA on
  MLA.
