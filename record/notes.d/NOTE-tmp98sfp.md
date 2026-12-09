---
status: 'Read'
paper: 'LIT-tmprbw04'
title: 'Reducing Transformer Key-Value Cache Size with Cross-Layer Attention'
version: 1
date: '2026-12-09'
summary: >-
  Adjacent layers share one KV cache (CLA2), stacked on MQA, in dense
  Llama-like models at 1B/30B and 3B/100B tokens, 2K context, one run per
  configuration. Tuned, it halves the cache for +0.04 to +0.05 perplexity.
  The cache saving is computed, and §2.3 says CLA does not reduce the KV
  read per decoding step. The record's only controlled test of layer-axis
  KV sharing, and it is dense-attention only.
---

<!-- inactive-ok-file: SOTA-403 — Proposed, named as a practice this paper bears on -->
<!-- inactive-ok-file: SOTA-tmpih9oi — Proposed, named as a practice this paper bears on -->
<!-- inactive-ok-file: SOTA-023, SOTA-024 — Superseded by SOTA-109; named in Bearing on the record because the paper's recipe is MQA, the design they recommended. SOTA-tmpih9oi, SOTA-403 — Proposed; named as documents this reading bears on or does not bear on -->

# NOTE-tmp98sfp: Reducing Transformer Key-Value Cache Size with Cross-Layer Attention

Read in full from the arXiv v1 PDF text (21 May 2024, marked "Preprint.
Under review"): five sections, references, and Appendix A. The NeurIPS
2024 camera-ready was not compared with v1. Figures 3, 4 and 5 are plots
and were not inspected. Figure 3 restates Table 1, which was read. Figures
4 and 5, the learning-rate sweeps, exist only as plots, so the perplexity
at each swept rate is not recorded here; only the optima in Tables 3 and 5
are.

## Contribution

A fourth way to shrink a KV cache, along depth rather than heads, entry
size or tokens: let groups of adjacent layers share one cache. Earlier
work shared KV heads within a layer (MQA, GQA) or compressed, quantized or
evicted entries. The paper measures the layer axis in a controlled sweep
of 20 configurations at 1B and two tuned comparisons at 3B, all trained
from scratch on the same data.

## Key insight

**Sharing across layers is MQA turned sideways, and it buys cache capacity,
not decode bandwidth.** MQA lets query heads in one layer share a KV head.
CLA lets the next layer reuse that KV too. Each layer keeps its own query,
so it can still ask different things of the same keys and values. Because
every layer still reads the shared cache separately, the per-step memory
traffic of attention is unchanged (§2.3). What shrinks is the footprint,
and the footprint limits batch size, context length and how long a cache
can stay resident.

## Assumptions

- Dense, causal, Llama-like decoders: pre-norm, SwiGLU, RoPE, no dropout,
  learnable affine norms, with separate norm parameters for the KV and Q
  projections in CLA models (§3.1)
- n_query · d_head = d_model throughout, so changing the head dimension
  changes the number of query heads. H512-MQA-CLA2 has 4 query heads;
  H32-MQA has 64. The Pareto comparisons therefore vary head count along
  with cache size
- 1B: d_model 2048, FFN 5472, 20 layers, 30B tokens. 3B: d_model 3072, FFN
  8192, 32 layers, 100B tokens. Sequence length 2048 throughout (Table 2).
  No context longer than 2K is trained or evaluated
- AdamW, β = (0.9, 0.95), weight decay 0.1, clip 1.0, 5% warmup, cosine to
  10%, batch about 4M tokens, init std 0.01275, BF16 mixed precision
- One training run per configuration. No seeds, error bars or significance
  tests. Validation perplexity is on about 4M held-out SlimPajama tokens
- CLA models have slightly fewer parameters and FLOPs than their baselines,
  since they drop KV projections (§2.3). The comparisons are at equal
  architecture otherwise, not parameter-matched, and the difference is
  against CLA
- KV bytes per token are computed as 2 × KV heads × d_head × KV layers ×
  2 bytes. Nothing is measured in a serving system

## Key results

- **1B design sweep** (§3.2.1, Table 1; all at LR 3 × 10⁻⁴, which the
  authors call "conservative"). Plain baselines run from H128-MHA at
  163,840 bytes per token and 13.15 perplexity to H32-MQA at 2,560 and
  14.37, monotone in cache size. At equal cache:
  - H64-MQA-CLA2 13.89 against H32-MQA 14.37 (2,560 bytes)
  - H90-MQA-CLA2 13.73 against H46-MQA 13.96 (3,600 against 3,680)
  - H128-MQA-CLA2 13.60 against H64-MQA 13.81 (5,120)
  - H256-MQA-CLA2 13.51 against H128-MQA 13.54 (10,240)
  - H512-MQA-CLA2 13.49 against H128-GQA2 13.52 (20,480)
- **Sharing factor** (Table 1): H128-MQA-CLA3 13.77 at 3,584 bytes and
  H128-MQA-CLA4 13.95 at 2,560. Both beat plain MQA at the same cache
  (H46-MQA 13.96, H32-MQA 14.37) and lose to CLA2 (H90-MQA-CLA2 13.73,
  H64-MQA-CLA2 13.89)
- **GQA with CLA2** (Table 1): H128-GQA4-CLA2 13.48 at 20,480, against
  H128-GQA2 13.52; H256-GQA4-CLA2 13.38 at 40,960, against H128-GQA4
  13.36; H128-GQA2-CLA2 13.59 at 10,240, against H128-MQA 13.54
- **Non-uniform sharing** (Table 1, all 11 KV layers, 5,632 bytes):
  KeepEnds 13.62, DenseFront 13.75, DenseBack 14.03, against uniform
  H128-MQA-CLA2 at 13.60 with 5,120 bytes
- **1B with tuned learning rates** (§3.2.2, Table 3; sweep upward from
  3 × 10⁻⁴ in steps of 1.5×, stopped when perplexity stopped improving):
  H128-MQA 12.39 at 1.5 × 10⁻³; H128-MQA-CLA2 12.43 at 2.25 × 10⁻³;
  H64-MQA 12.74 at 2.25 × 10⁻³. Wikitext 19.30, 19.29, 20.00. Tuning moved
  H128-MQA by 1.15 perplexity, more than any architecture difference in
  the sweep
- **3B, first set** (§3.3, Table 5, tuned): H128-MQA 9.52 at 6.75 × 10⁻⁴,
  H128-MQA-CLA2 9.34 at 2.25 × 10⁻³, H64-MQA 9.48 at 10⁻³. Wikitext 13.63,
  13.25, 13.49. "A result different than we had expected": the larger-head
  baseline lost to the half-cache one
- **3B, second set** (Table 7; different cluster, software stack and data
  order; LR 10⁻³ for all, with 6.75 × 10⁻⁴ and 1.5 × 10⁻³ also tried for
  the CLA2 and H32 models only): Wikitext H64-MQA 12.94, H64-MQA-CLA2
  12.99, H32-MQA 13.34. No validation perplexity is reported for this set
- **Downstream** (Tables 4, 6, 8; seven zero-shot tasks): "none of our
  three models consistently wins or loses", all within 1 to 5 points. The
  largest gaps against the larger-cache baseline: 1B BoolQ 53.21 against
  57.40, 3B second set WinoGrande 57.46 against 60.46 and BoolQ 61.62
  against 57.25

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | MQA-CLA2 halves the KV cache of an MQA model for a small perplexity cost | moderate | Tables 3 and 7: +0.04 (1B) and +0.05 Wikitext (3B), tuned, single runs. Holds at 1B and 3B on 2K context |
| C2 | At a fixed cache, MQA-CLA2 beats plain MQA with a smaller head, advancing the Pareto frontier | moderate | Table 1 at 0.21–0.48 untuned; Table 3 at 0.31 tuned; Table 7 at 0.35 Wikitext. Head count changes with head dimension in every pair |
| C3 | A sharing factor of 2 is better than 3 or 4 at the same cache | weak | Table 1 only, untuned, one run each, gaps of 0.04 and 0.06 |
| C4 | CLA works best with MQA; with GQA it is less consistent | weak | Table 1, untuned. The text's account of which GQA variant beat its baseline disagrees with the table (Limitations) |
| C5 | Uniform pairs beat non-uniform sharing patterns | weak | Table 1, three models, untuned, single runs |
| C6 | CLA models prefer a higher learning rate | weak | Called "preliminary" by the authors (§3). True at 1B against H128-MQA, but H64-MQA at the same cache had the same optimum, 2.25 × 10⁻³ |
| C7 | At 3B, MQA-CLA2 "substantially" beats both MQA baselines | weak | Table 5, one run each. The H128 baseline lost to H64 with half the cache, so the comparison point is anomalous. The second set, built to control for this, shows the 1B pattern instead |
| C8 | CLA does not reduce the memory bandwidth of attention per decoding step | strong (by construction) | §2.3: each layer still reads the shared cache. An argument from the access pattern, not a measurement, and correct for an unfused kernel |
| C9 | CLA enables longer sequences and larger batches in inference | unsupported in this paper | Abstract and §2.3. Follows from the computed footprint. No serving experiment; §4 leaves it to future work |

## Method

Pick a sharing factor s. Partition the layers into groups of s adjacent
layers. The first layer of each group computes K and V from its own
normed hidden state, as usual, and they are cached. The other s − 1
layers have no K or V projection: they compute a query from their own
hidden state and attend over the group's cached K and V (§2.2, Figure 2).
When s does not divide the layer count, one group is shorter; in their
CLA3 example layer 0 keeps its own cache. Cache size falls by a factor of
s, or slightly less. In pipeline parallelism, layers that share a cache
must sit in one stage or the KV must be sent across stages (§2.3).

## Concepts

- **Cross-Layer Attention (CLA)** — some layers attend over KV activations
  produced by an earlier layer instead of computing their own
- **Sharing factor** — the number of layers that share one KV projection's
  output; CLA2, CLA3, CLA4
- **KV layers** — the layers that produce a cache. Table 1's column; 20 for
  the 1B baselines, 10 for CLA2
- **H⟨d_head⟩ naming** — H128-MQA-CLA2 is MQA with head dimension 128 and
  sharing factor 2

## Connections

CLA is MQA ([LIT-024](../literature.d/LIT-024.md)) applied across depth, and is tested against GQA
([LIT-100](../literature.d/LIT-100.md)) baselines. The paper's related work names DeepSeek-V2's MLA
([LIT-174](../literature.d/LIT-174.md)) and YOCO ([LIT-tmplw6hm](../literature.d/LIT-tmplw6hm.md)) as concurrent work. YOCO shares one cache
across the whole upper half of the network, near the far end of the axis
CLA samples at 2, 3 and 4, but its cache is a dedicated projection of the
lower half's output, and its lower half holds no global cache. Sliding-window
attention (Child et al., [LIT-225](../literature.d/LIT-225.md)) is cited as a sequence-axis
alternative. Linformer ([LIT-529](../literature.d/LIT-529.md)) also shares key and value projection
parameters across layers, but shares the compression weights, not the
cached activations. DeepSeek-V4.1-Flash ([LIT-tmpqqtcd](../literature.d/LIT-tmpqqtcd.md)) cites this paper
as prior work for its layer-shared sparse attention. Gemma 4 ([LIT-tmp6ag2m](../literature.d/LIT-tmp6ag2m.md)) ships
cross-layer KV sharing in its two smallest models, at ratios it gives as
20/35 and 18/42, and, as filed, without an ablation. The filing reads the
denominators as layer counts and the report does not say how the
sharing is grouped, so whether it falls inside the sharing factors of 2
to 4 measured here cannot be told.

## Recommendations

- **R1** — To halve the KV cache of an MQA model, share each layer's KV
  with the next (CLA2), and retune the learning rate. *Topic:*
  attention-techniques. *Status:* experimental. *Strength:* moderate (C1),
  at 1–3B and 2K context. *Applies when:* the cache footprint, not the
  per-step read, is the constraint: batch size, context length, or
  resident caches
- **R2** — Given a fixed cache budget, spend it on a larger head with CLA2
  rather than a smaller head without it. *Strength:* moderate (C2), with
  head count confounded
- **R3** — Prefer a sharing factor of 2 and uniform adjacent pairs.
  *Strength:* weak (C3, C5)
- **R4** — Do not expect CLA to speed up the attention kernel at decode.
  *Strength:* strong as an access-pattern argument (C8)

## Bearing on the record

- **[SOTA-tmpih9oi](../practices.d/SOTA-tmpih9oi.md)** (share the global KV cache across groups of layers in
  a sparse-attention model): **evidence for the ingredient, none for the
  practice.** Its `introduced_by:` comment and consensus note say Cross-
  Layer Attention is "not in the record"; it now is. Its Conditions say
  that in a dense-attention model the practice "reduces to plain
  cross-layer KV sharing, which the paper does not test". This paper is
  that test, in dense attention: sharing between two adjacent layers costs
  +0.04 to +0.05 perplexity at 1–3B and 2K. It does not reach what
  [SOTA-tmpih9oi](../practices.d/SOTA-tmpih9oi.md) recommends. V4.1-Flash shares across groups of six and
  twenty layers; here sharing factors 3 and 4 were already worse than 2
  at equal cache (C3), and nothing larger was tried. No sparse attention,
  no indexer, so nothing about Reindex against Reuse. No long context, so
  nothing about the retrieval cost its `promote_when:` asks for. Each
  layer in V4.1 also keeps its own sliding-window KV, which CLA has no
  analogue of. And §2.3's bandwidth point applies to it: a Reuse layer
  that re-reads the shared cache saves footprint, not reads, though a
  sparse layer reads only its top-k anyway. Its promotion condition is
  unchanged
- **[SOTA-109](../practices.d/SOTA-109.md)** (prefer GQA to MQA or MHA): **a qualification, not a
  contradiction.** The paper's recommended recipe is MQA plus CLA2, and
  its GQA-plus-CLA2 rows were at best level with MQA-plus-CLA2 at the same
  cache (C4). So once layer sharing is on the table, the paper's best
  point at a fixed cache is an MQA model. It never compares plain GQA with
  plain MQA at equal cache, which is the comparison [SOTA-109](../practices.d/SOTA-109.md) rests on, and
  in Table 1 GQA2 and GQA4 sit between MQA and MHA in both cache and
  perplexity, as [SOTA-109](../practices.d/SOTA-109.md) says. [SOTA-109](../practices.d/SOTA-109.md)'s long-context condition ([LIT-801](../literature.d/LIT-801.md):
  fewer KV heads extended worse) names the risk CLA would add to, and this
  paper never trains past 2K
- **[SOTA-023](../practices.d/SOTA-023.md), [SOTA-024](../practices.d/SOTA-024.md)** (multi-query attention, both Superseded by
  [SOTA-109](../practices.d/SOTA-109.md)): the paper builds on the design they recommended and does not
  bear on their retirement
- **[SOTA-147](../practices.d/SOTA-147.md)** (MLA): no comparison. MLA is named only as concurrent work.
  The paper says CLA is orthogonal to MHA, GQA and MQA; it does not test
  CLA on a latent cache, though V4.1-Flash ships that combination. Like
  [NOTE-tmpnk0r0](NOTE-tmpnk0r0.md), this paper adds an axis [SOTA-147](../practices.d/SOTA-147.md)'s "two answers"
  paragraph does not have
- **[SOTA-228](../practices.d/SOTA-228.md)** (partition for where the bottleneck is): consistent. That
  practice says decode at large batch and long context is dominated by
  loading the KV cache. CLA leaves that per-step load unchanged (C8) and
  helps by letting more of it fit
- **[SOTA-403](../practices.d/SOTA-403.md)** (share attention parameters across layers, not FFN ones):
  no bearing. That is weight sharing for parameter count; CLA shares
  activations to shrink a cache, and its sharing layers have no KV
  weights at all. Neither result says anything about the other

## Limitations

- One run per configuration, with differences down to 0.01–0.05
  perplexity on a 4M-token validation set
- The 20-model design sweep, and every conclusion about sharing factor,
  GQA and non-uniform patterns, is at one learning rate that sat about a
  full perplexity point from each model's tuned value. Only three
  configurations were tuned at each scale
- At most 3B parameters, 100B tokens, 2K context. Nothing about long
  context, where a smaller cache matters most
- Downstream benchmarks are mixed, and the authors say so
- The 3B second set reports Wikitext perplexity only, on a different
  stack, with the baseline's learning rate carried over
- §3.2.1 says "only the GQA2-CLA2 configuration was able to achieve a
  perplexity better than the corresponding baseline" and that it matched
  MQA-CLA2 "within 0.01 points". Table 1 shows the reverse: GQA4-CLA2
  (13.48) beats GQA2 (13.52) at 20,480 bytes and is within 0.01 of
  H512-MQA-CLA2 (13.49); GQA2-CLA2 (13.59) loses to H128-MQA (13.54) at
  10,240 and is 0.08 behind H256-MQA-CLA2. The text appears to swap the
  two labels. The table was read from extracted text, so a column error
  in extraction is possible; the rows are internally consistent with the
  computed bytes
- No inference measurement of any kind; the capacity benefit is computed
- Of this note: Figures 4 and 5 not inspected; NeurIPS version not
  compared

## Open questions

- What does CLA cost at long context, on retrieval rather than
  perplexity? The cache savings matter most there and the paper stops at
  2K
- Does the CLA2 advantage over CLA3 and CLA4 survive learning-rate tuning?
  That decides whether the larger groups V4.1-Flash uses are expected to
  cost more
- Does CLA stack with a latent cache (MLA) or with sequence compression
  without compounding loss, as the three-axis framing of [LIT-tmpqqtcd](../literature.d/LIT-tmpqqtcd.md)
  assumes?
