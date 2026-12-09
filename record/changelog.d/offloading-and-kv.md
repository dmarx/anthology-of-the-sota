### Added

- FlexGen ([LIT-tmpzq3z5](record/literature.d/LIT-tmpzq3z5.md), `Read` as [NOTE-tmppgo9u](record/notes.d/NOTE-tmppgo9u.md)), with [SOTA-tmpqgh9n](record/practices.d/SOTA-tmpqgh9n.md)
  (`Proposed`): for latency-insensitive batch generation with a model larger
  than the GPU, keep the KV cache in host memory and reuse each loaded layer
  across a block of batches.
- EdgeMoE ([LIT-tmpo985u](record/literature.d/LIT-tmpo985u.md), `Read` as [NOTE-tmp0j1iw](record/notes.d/NOTE-tmp0j1iw.md)), with [SOTA-tmpnevio](record/practices.d/SOTA-tmpnevio.md)
  (`Proposed`, extends [SOTA-150](record/practices.d/SOTA-150.md)): page an MoE's experts from storage,
  quantized per expert, cached and prefetched from earlier routing. And
  [THEORY-tmpxasm3](record/theory.d/THEORY-tmpxasm3.md) (`Proposed`): routing is predictable because token paths
  are concentrated.
- DeepSeek-V4.1-Flash ([LIT-tmpqqtcd](record/literature.d/LIT-tmpqqtcd.md), `Read` as [NOTE-tmpnk0r0](record/notes.d/NOTE-tmpnk0r0.md), extends
  [LIT-139](record/literature.d/LIT-139.md), [LIT-140](record/literature.d/LIT-140.md) and [LIT-tmpco7id](record/literature.d/LIT-tmpco7id.md)), with three `Proposed` practices, none
  ablated in the source: cross-layer KV sharing with re-selection
  ([SOTA-tmpih9oi](record/practices.d/SOTA-tmpih9oi.md)), an FP4 QAT main KV cache ([SOTA-tmpzl9pt](record/practices.d/SOTA-tmpzl9pt.md)), and trained
  reasoning-effort control ([SOTA-tmple5w7](record/practices.d/SOTA-tmple5w7.md)).
- [SOTA-tmp2gvcs](record/practices.d/SOTA-tmp2gvcs.md) (`Proposed`, extends [SOTA-138](record/practices.d/SOTA-138.md)): train sparse attention
  from scratch without a dense warm-up, and keep the warm-up for
  retrofitting an indexer onto a trained dense model. No paper compares the
  two; promoted when one does.
- Read notes for DeepSeek-V3.2 ([NOTE-tmpp1b0w](record/notes.d/NOTE-tmpp1b0w.md)) and NSA ([NOTE-tmp5ju11](record/notes.d/NOTE-tmp5ju11.md)).

### Changed

- [SOTA-138](record/practices.d/SOTA-138.md) (v3) records that V4.1-Flash trained sparse attention from
  scratch with no dense warm-up. Its title and status are unchanged.
- [SOTA-326](record/practices.d/SOTA-326.md) records V4.1's optimizer change on the Engram table and its
  stated reason for placement. [SOTA-147](record/practices.d/SOTA-147.md) and [SOTA-162](record/practices.d/SOTA-162.md) record V4.1 as an
  adopter of MLA and the first to drop MTP from pretraining. [SOTA-tmpeitjy](record/practices.d/SOTA-tmpeitjy.md)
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
