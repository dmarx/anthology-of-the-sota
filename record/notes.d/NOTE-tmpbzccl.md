---
status: 'Read'
paper: 'LIT-tmp78mbj'
title: 'IndexCache: Accelerating Sparse Attention via Cross-Layer Index Reuse'
version: 1
date: '2026-12-09'
summary: >-
  DSA layers can reuse an earlier layer's top-k instead of running their
  own indexer. On a 30B-A3B model, 1 indexer in 4 holds long-context
  quality if the kept layers are chosen by greedy LM-loss search (49.9
  against 50.2) or the indexers are trained for it (50.6 against 51.0).
  Uniform interleaving without training loses 7.2 points. Prefill 1.82× and
  decode 1.48× at 200K, measured end to end in SGLang. Single runs
  throughout. Each layer keeps its own KV cache.
---

<!-- inactive-ok-file: SOTA-tmp0qhqj — Proposed, named as a practice this document bears on or sits beside -->
<!-- inactive-ok-file: SOTA-tmp2gvcs — Proposed, named as a practice this document bears on or sits beside -->
<!-- inactive-ok-file: SOTA-tmpih9oi — Proposed, named as a practice this document bears on or sits beside -->
# NOTE-tmpbzccl: IndexCache: Accelerating Sparse Attention via Cross-Layer Index Reuse

Read in full from the arXiv v1 PDF text (12 March 2026): six sections,
references and Appendices A–D. The heatmap of Figure 4 and the loss curve
beside §3.1.2 were not inspected. The bar labels of Figure 1 did not
survive extraction, so the GLM-5 all-round comparison is recorded only as
the caption states it. The labels of the indexer-share figure in §1 and of
Figure 3 did survive. Figure 3's agree with Table 1.

## Contribution

DeepSeek Sparse Attention leaves an O(L²) indexer in every layer. This
paper shows that the indexer's selections are largely redundant across
adjacent layers, and that most layers can drop the indexer and reuse an
earlier layer's top-k with little loss on long-context benchmarks. It gives
two ways to choose or adapt the sharing pattern: a greedy search on
calibration loss for an existing model, and a distillation loss that trains
each kept indexer for all the layers it serves. It measures the speedup in
a serving engine. Earlier index-reuse methods, such as Kascade and HySparse,
took their indices from full-attention anchor layers. This one needs no
full attention anywhere.

## Key insight

**In a learned-indexer sparse attention, the selection is cheap to share
and the cache is not touched.** Layers differ in their keys and values,
but adjacent layers agree on which 2,048 positions matter 70–100% of the
time. So the expensive part that scales with N·L², the indexer, can run in
a quarter of the layers. Which quarter matters a great deal when the model
was not trained for it, and stops mattering once it was.

## Assumptions

- **A DSA model on MLA**: GLM-4.7-Flash, 30B total and 3B active
  parameters, 47 layers, converted to DSA by the two-stage procedure of
  [LIT-142](../literature.d/LIT-142.md). k = 2048 throughout (§2.1, §4.1)
- **Each layer keeps its own KV cache.** An S layer skips the indexer
  forward pass and nothing else. KV memory is unchanged; the saving is
  indexer compute in prefill and indexer reads in decode
- **S layers reuse the nearest preceding F layer**, never a later one and
  never a combination. Layer 1 is always F
- **Training-free search**: LM loss on cached SFT batches, batch size 768
  at 200K context, all candidates scored on the same batches. A full search
  costs N(N−1)/2 forward passes, divided by about P with P pipeline stages
- **Training-aware runs are a conversion, not pretraining**: GLM-4.7-Flash
  trained into DSA on SFT data at 200K, 1,000 dense warm-up steps then
  4,000 sparse steps. The baseline DSA is trained by the same short
  pipeline. That it "closely matches the performance of full DSA training"
  is asserted (§4.1). Its Long Avg is 51.0 against 50.2 for the fully
  trained DSA of Table 2
- **Evaluation**: temperature 1.0, top-p 0.95, top-k 40, a 200K window
  with 32K reserved for output, 64K output for reasoning tasks. RULER
  spans 4K–128K. MRCR and GraphWalks keep only inputs that fit in 168K;
  LongBench v2, RULER and AA-LCR are middle-truncated to 168K (Appendix
  D). The number of samples per benchmark item is not stated. LongBench v2
  is the first author's own benchmark
- **One run per configuration.** No seeds, error bars or significance
  tests anywhere

## Key results

- **Indexer share of latency** (§1 figure, 30B DSA model): prefill 27%,
  50%, 68% and 81% at 10K, 60K, 120K and 200K, by the plot's labels.
  Decode rises less, to about 41% at 200K. The pairing of decode labels to
  lengths is read from the extracted text and is not certain below 200K
- **Overlap** (Appendix A, Figure 4): adjacent layers' top-k sets overlap
  0.7–1.0, averaged over 768 samples of 200K. Clusters of layers (3–5,
  6–8, 17–30, 31–36) overlap highly within themselves. Early and late
  layers overlap at most 0.4
- **Training-free, 30B** (Table 2), Long Avg / G&R Avg, against 50.2 /
  74.6 for DSA:

  | retention | uniform | searched |
  |---|---|---|
  | 1/2 | 47.4 / 74.3 | 50.3 / 74.4 |
  | 1/4 | 43.0 / 73.8 | 49.9 / 74.9 |
  | 1/8 | 35.3 / 70.0 | 46.1 / 73.7 |

  The long-context losses of uniform 1/4 are large on MRCR (24.5 → 17.7)
  and GraphWalks (49.6 → 37.2). Searched 1/4 still loses on GraphWalks
  (47.4) and LiveCodeBench (71.4 → 70.0), and gains on AIME (91.0 → 92.6)
  and GPQA (77.6 → 78.6)
- **The searched patterns** (Appendix B): at "1/4" the 30B model keeps
  12 of 47 indexers, at layers 1, 3, 5, 10, 14, 17, 18, 21, 24, 29, 33 and
  38. The last nine layers all reuse layer 38. At "1/8" it keeps 7 of 47,
  and at "1/2" 24 of 47. Kept indexers cluster early, as §3.1.1 says the
  sensitive layers do. GLM-5's "1/4" keeps 22 of 78
- **Training-aware, 30B** (Table 3), Long / G&R, against 51.0 / 74.2:
  uniform 1/2 51.6 / 74.5; with the searched pattern instead 50.6 / 73.6;
  without the cross-layer loss 49.8 / 74.5, with AA-LCR 49.8 → 44.0;
  uniform 1/4 50.6 / 74.1. The cross-layer-loss and pattern ablations are
  at 1/2 only. 1/8 was not trained
- **Pattern search by similarity fails** (Appendix C, Table 5): a pattern
  maximizing per-layer attention-output cosine similarity by dynamic
  programming scores 49.8 on a three-benchmark average, against 50.7 for
  uniform and 54.0 for DSA, at 1/2
- **Speed** (§4.2, Table 1, SGLang, one H100 node, dp-attention over 8
  GPUs):

  | | 10K | 60K | 120K | 200K |
  |---|---|---|---|---|
  | prefill s, DSA | 0.57 | 3.38 | 8.57 | 19.5 |
  | prefill s, 1/4 | 0.45 | 2.59 | 5.66 | 10.7 |
  | decode tok/s per request, DSA | 73.5 | 67.0 | 63.0 | 58.0 |
  | decode tok/s per request, 1/4 | 91.0 | 89.5 | 88.0 | 86.0 |
  | decode tok/s full cache, DSA | 2700 | 613 | 341 | 197 |
  | decode tok/s full cache, 1/4 | 3310 | 840 | 498 | 297 |

  1/2 retention sits between (prefill 1.42× at 200K). These are
  end-to-end serving measurements and depend only on the number of
  indexers kept, not on how the pattern was chosen or trained. The
  "full cache" rows hold about 800K tokens of KV per GPU
- **GLM-5** (§4.5, Table 4, 744B-A40B, training-free, five long-context
  benchmarks): DSA 78.4; uniform 1/2 78.1, searched 1/2 78.7; uniform 1/4
  72.7, searched 1/4 78.0. Speed: "at least 1.3×" in prefill and decode
  beyond 100K, in text only. Figure 1's caption claims about 1.2× end to
  end at 1/2 with comparable scores on the Artificial Analysis suite

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Adjacent layers' DSA selections are largely the same tokens | strong | Appendix A: overlap 0.7–1.0 over 768 samples at 200K, one model. Read from the text; the heatmap was not inspected |
| C2 | Without retraining, which layers keep their indexer matters more than how many | moderate | Table 2: at 1/4, uniform 43.0 against searched 49.9 Long Avg, and the same direction at 744B (72.7 against 78.0). Single runs, but the gaps are large |
| C3 | A greedy LM-loss search keeps quality at 1/4 retention without training | moderate | Tables 2 and 4: within 0.3 and 0.4 Long Avg points at 30B and 744B. Single runs; one benchmark loses 2.2 points |
| C4 | Trained with multi-layer distillation, uniform interleaving matches per-layer indexers at 1/2 and 1/4 | moderate | Table 3: 51.6 and 50.6 against 51.0. Same data and steps for every arm, single runs. The baselines of Tables 2 and 3 differ by 0.8 |
| C5 | The multi-layer distillation loss helps | weak | Table 3: 1.8 Long Avg points at 1/2, mostly from one benchmark (AA-LCR −5.8). One ablation, one run |
| C6 | With training, the pattern stops mattering | weak | Table 3: searched 50.6 against uniform 51.6, at 1/2 only. Not tested at 1/4 or 1/8, where pattern mattered most without training |
| C7 | IndexCache speeds up prefill by up to 1.82× and decode by up to 1.48× at 200K | strong for this setup | Table 1: end-to-end SGLang on H100, one 30B model, single measurements |
| C8 | IndexCache removes 75% of indexer computation "without any performance degradation" | weak | §6. It holds for the averages only with search or training. Uniform 1/4 without training loses 7.2 Long Avg points at 30B and 5.7 at 744B, and the searched patterns still lose up to 2.2 points on single benchmarks |
| C9 | The searched ranking is stable across calibration sets, and LM loss predicts task performance | unsupported | §3.1.2 properties (3). Stated; no data shown |
| C10 | Removing redundant indexers may act as a mild regularizer | unsupported | §4.3, from AIME +1.6 and GPQA +1.0 in single runs at temperature 1.0 |
| C11 | Local similarity metrics cannot choose the pattern | moderate | Appendix C, Table 5: the similarity-optimal pattern is no better than uniform at 1/2. One ratio, three benchmarks |
| C12 | Speedups grow beyond 200K | unsupported | §4.2, "extrapolating". Nothing was measured past 200K |

## Method

For a pattern c ∈ {F, S}^N with c₁ = F:

1. **F layer**: run the lightning indexer, take the top-2048 index set,
   store it in a buffer that the next F layer overwrites, attend sparsely
2. **S layer**: skip the indexer, attend sparsely over the buffered
   indices with this layer's own query and its own KV cache
3. **Training-free pattern**: start all-F. K times, try flipping each
   remaining F layer (not layer 1) to S, score calibration LM loss, commit
   the best flip (Algorithm 1). With P pipeline stages, search one flip
   per stage per step
4. **Training-aware**: for an F layer ℓ serving S layers ℓ+1 … ℓ+m, the
   indexer loss is Σ_j (1/(m+1)) Σ_t KL(p_t^(ℓ+j) ‖ q_t^(ℓ)) (Eq. 1), where
   p is the head-averaged attention of each served layer. Its gradient
   equals that of KL against their average (Proposition 1). It replaces
   DSA's per-layer loss in both the warm-up and the sparse stage, where
   it is computed over the selected tokens only

## Concepts

- **F (Full) layer** — a layer that keeps its indexer and computes a
  fresh top-k
- **S (Shared) layer** — a layer with no indexer, which reuses the top-k
  of the nearest preceding F layer. It keeps its own KV cache. This is
  what DeepSeek-V4.1-Flash calls a *Reuse* layer, minus the shared cache
- **Retention ratio** — the fraction of layers that keep an indexer. The
  searched patterns round it up: "1/4" at 47 layers is 12, "1/8" is 7
- **Multi-layer distillation** — training one indexer against the
  attention of every layer that will reuse its selection

## Connections

DeepSeek Sparse Attention ([LIT-142](../literature.d/LIT-142.md)) is the mechanism changed here: its
indexer, objective, warm-up and k. The backbones use MLA, from DeepSeek-V2
([LIT-174](../literature.d/LIT-174.md)). The prior index-reuse methods (TidalDecode, OmniKV, DELTA,
Kascade, HySparse) all take indices from full-attention anchor layers and
are not in the record. Cross-layer KV sharing, which this paper cites and
does not do, is Cross-Layer Attention ([LIT-tmprbw04](../literature.d/LIT-tmprbw04.md)) among others. The
paper suggests the same reuse for block selection in NSA ([LIT-143](../literature.d/LIT-143.md)) and
MoBA, untested. DeepSeek-V4.1-Flash ([LIT-tmpqqtcd](../literature.d/LIT-tmpqqtcd.md)), six months later,
ships index reuse in its Reuse layers alongside a cache shared across the
group, and adds Reindex layers that rescore the shared keys.

## Recommendations

- **R1** — In a learned-indexer sparse attention, run the indexer in a
  minority of layers and let the rest reuse the nearest earlier layer's
  top-k. *Topic:* inference. *Status:* experimental. *Strength:*
  moderate at 1/2 and 1/4 retention, given R2 or R3 (C2–C4, C7).
  *Applies when:* long context, where the indexer is a large share of
  latency
- **R2** — Retrofitting without training: choose the kept layers by greedy
  search on calibration LM loss, not by uniform spacing and not by
  per-layer similarity or overlap. *Strength:* moderate (C2, C3, C11)
- **R3** — Training or converting a model for reuse: distill each kept
  indexer against the average attention of the layers it serves; uniform
  spacing is then enough. *Strength:* weak (C4–C6, one ratio for each
  ablation)
- **R4** — Do not go to 1/8 without training. *Strength:* moderate for
  the training-free loss (46.1 against 50.2); untested with training

## Bearing on the record

- **[SOTA-tmpih9oi](../practices.d/SOTA-tmpih9oi.md)** (share the global KV cache across groups of layers,
  some re-selecting): **evidence for one half, none for the other.** The
  practice bundles two kinds of sharing. This paper tests only selection
  reuse, with every layer's cache kept. For that half it is controlled
  evidence in the sense the practice's `promote_when` asks for: same model,
  data and steps, per-layer selection against reuse, RULER to 128K and
  MRCR to 168K. It does not meet the rest of the condition. It shares no
  cache, has no Reindex arm, reports no run-to-run variance, and its
  training-aware arms are a 5,000-step conversion rather than pretraining.
  It also bears on the practice's "It does not say how many layers can
  share". For the selection alone, 1 indexer in 4 holds with search or
  training and 1 in 8 does not without training. V4.1's decoder groups
  reuse one selection across four layers, and its encoder across six,
  between those two points. The practice's `introduced_by` comment and
  `consensus_note` say IndexCache is not in the record, which is now wrong
- **[NOTE-tmpnk0r0](NOTE-tmpnk0r0.md)** (V4.1-Flash): its Connections list IndexCache as
  prior work not in the record. It is this paper. V4.1's Reuse layers are
  adoption of IndexCache's S layers. V4.1 adds the shared cache and Reindex
  and measures neither
- **[SOTA-138](../practices.d/SOTA-138.md)** (learned indexer, warmed up under dense attention): adoption
  and extension, not a test. The paper converts GLM-4.7-Flash to DSA with
  the dense warm-up (1,000 steps), as [SOTA-138](../practices.d/SOTA-138.md) recommends for a retrofit,
  and does not vary it. Its measurements quantify the cost [SOTA-138](../practices.d/SOTA-138.md) does
  not: on a 30B DSA model the indexer is about 81% of prefill latency at
  200K, which is what makes this paper's saving large. The Sequence in
  [SOTA-138](../practices.d/SOTA-138.md) runs from DSA to CSA2 without this step
- **[SOTA-tmp2gvcs](../practices.d/SOTA-tmp2gvcs.md)** (from scratch without the warm-up): no bearing. Every
  run here is a retrofit with a warm-up
- **[SOTA-tmp0qhqj](../practices.d/SOTA-tmp0qhqj.md)** (Cross-Layer Attention, pairs of layers): no bearing
  on its claim. This paper shares no KV. It is evidence that what CLA
  shares (the cache) and what this paper shares (the selection) are
  separable, which [SOTA-tmpih9oi](../practices.d/SOTA-tmpih9oi.md)'s "decouple sharing the cache from sharing
  the selection" assumes
- **[NOTE-tmpp1b0w](NOTE-tmpp1b0w.md)** (DSA's reading): records the indexer's cost as
  "much less computation", unquantified. This paper quantifies it on a
  different DSA model: 27% of prefill latency at 10K, 81% at 200K
- **A practice to file.** R1 with R2 and R3 is not covered by any SOTA.
  [SOTA-tmpih9oi](../practices.d/SOTA-tmpih9oi.md) recommends the combined design and is sourced to a model
  report; index reuse with per-layer caches is a narrower recommendation
  with its own controlled evidence

## Limitations

- One run per configuration, sampled at temperature 1.0. The two DSA
  baselines differ by 0.8 Long Avg, as large as most parity gaps claimed
- One model family. The 744B result is training-free, long-context only,
  "preliminary", and its speed is stated without a table
- The training-aware result is a short conversion on SFT data. The
  pattern and loss ablations are at 1/2 only, and 1/8 was not trained
- Two properties of the search (stability across calibration sets, LM loss
  predicting task scores) are stated without data
- Speed is measured on one hardware setup and one engine, at one
  parallelism configuration, without repeats
- The conclusion's "without any performance degradation" goes beyond the
  tables
- Of this note: Figure 4's heatmap and the §3.1.2 loss curve were not
  inspected, and Figure 1's numbers did not survive extraction

## Open questions

- Does training-aware reuse hold at 1/8, or at V4.1's one-in-six encoder
  groups, where training-free search failed?
- Would a Reindex layer (shared keys, own query) beat a Reuse layer at the
  same indexer budget? Neither this paper nor [LIT-tmpqqtcd](../literature.d/LIT-tmpqqtcd.md) compares them
- Does reuse still cost nothing when the cache is shared too, as in V4.1?
- How large is run-to-run variance on these benchmarks at temperature 1.0?
  Without it, the 0.3–1.0-point parity gaps cannot be read
- Does the reuse transfer to block selection in NSA, as §5.2 suggests?
