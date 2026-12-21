---
number: 443
status: Read
formerly:
- NOTE-tmpnk0r0
paper: LIT-877
title: 'DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression'
version: 1
date: '2026-12-09'
summary: >-
  V4's attention with the per-layer cache replaced by sharing: 38 global
  layers read 4 caches, the decoder's projected from the encoder (CED), all
  in FP4. The result is 890 bytes per token, a quarter of V4-Flash. More
  than a dozen changes ship together, and none is ablated with a number.
  Compared only with V4-Flash and V4-Pro, which were trained on different
  data. Long context at the base model barely moves (LongBench-V2 44.7 →
  45.2). Engram ships at 196B, with no table-versus-expert comparison.
---

<!-- pattern-ok-file: retired-citations SOTA-141, SOTA-148, SOTA-136, SOTA-169, SOTA-326, SOTA-471, SOTA-473, SOTA-479, SOTA-474, THEORY-136 — Proposed; named in Recommendations and Bearing on the record as documents this reading bears on, does not bear on, or files -->

# NOTE-443: DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression

Read in full from the arXiv v1 PDF text (17 September 2026): six
sections, references, and Appendices A–C. The plots in Figures 1, 2, 6–12
were not inspected. Where a number exists only in a figure (the BPB
comparison of Figure 6, the decode-FLOPs curves of Figure 2, the per-effort
curves), it is recorded here as the text states it or not at all. Tables
1–5 were read from the extracted text and their columns checked against the
prose that quotes them.

## Contribution

A 552B-backbone multimodal MoE whose global KV cache is 890 bytes per
token, a quarter of DeepSeek-V4-Flash's. What is new is mostly in how the
cache is built. CSA2 shares main KV and indexer keys across groups of
layers and decouples that from sharing the top-k selection. A Causal
Encoder-Decoder takes the decoder's global KV from the encoder. The main KV
cache is stored in FP4. A deployment scheme stops persisting sliding-window
KV and rebuilds it approximately. The report also integrates Engram at
196B, revises mHC for kernel fusion, replaces MTP with a separately trained
speculative drafter, and trains reasoning effort as a prompt-level scalar.

## Key insight

**Once attention is sparse, the cache costs more than the compute, and the
cheapest axis left to compress is depth.** V4 compressed along the sequence
(4:1 in CSA, 128:1 in HCA). V4.1 relaxes that to 2:1 in the encoder and 1:1
in the decoder, and instead lets one layer's cache serve five or nineteen
others. The bet is that layers need different *selections* from a shared
cache more than they need different caches. Reindex Mode is the design
expression of that bet.

## Assumptions

- **Everything is compared across model generations.** The only
  comparisons are with DeepSeek-V4-Flash (284B/13B, 32T text tokens) and
  V4-Pro (1.6T/49B, 33T) in Table 1, and with them and other labs' models
  in Table 3. Data, size, modality, schedule and post-training all differ.
  No row isolates an architectural change
- The KV figures are **computed footprints** at equal sequence length (bytes
  per token, Figure 1b; §3.2.1). The decode-FLOPs claim (Figure 2) is an
  estimate weighting BF16, FP8 and FP4 operations 1, 0.5 and 0.25. Neither
  is a measured serving throughput
- The SWA window is 128 tokens in every layer. Bounded replay's adequacy
  rests on the effective receptive field of SWA being much smaller than
  L × n_win, cited to prior work (Chen et al. 2025, not in the record) and
  not measured here
- The FP4 bound assumes RMSNorm weights near 1 and RoPE preserving the
  norm. It is argued analytically, plus "around 10" observed in training
- Every claim about quality is one run of one model. No seeds or error bars.
  Table 1 treats gaps of 0.3 or less as ties

## Key results

- **Architecture** (§4.2.1): encoder layers 1–2 SWA only. Layers 3–20 are
  CSA2 at m = 2, in three groups of six, each one Full and five Reuse.
  Decoder layers are CSA2 at m = 1, in five groups of four. The first group
  is Full + 3 Reuse, the other four Reindex + 3 Reuse. 32 indexer heads of
  dimension 128, top-k 512. 64 query heads of dimension 512. Candidate pool
  of 2,048 blocks × 8 = 16,384 positions. Window 128. 384 routed experts of
  intermediate dimension 2304, 6 active, plus one shared. SwiGLU clamped at
  10
- **KV footprint** (abstract, §1, §3.2.1, Figure 1b): global KV 890
  bytes per token, "roughly 1/4" of V4-Flash, 437× smaller than DeepSeek-V1.
  Persistent KV about 1/8 of V4-Flash, from two factors: SWA KV no longer
  persisted (it was "nearly half" of V4's persistent cache) and global KV at
  1/4. The record's arithmetic reproduces 890 exactly. There are 4 caches:
  3 in the encoder at m = 2 and 1 in the decoder at m = 1. Each entry is
  288 bytes (512 FP4 values plus 32 E4M3 scales) of main KV, plus 68 bytes
  of indexer key if that key is 128-dimensional MXFP4. 1.5 + 1 entries per
  token × 356 = 890
- **Decode FLOPs** (§1, Figure 2): 4K → 1M raises single-token decode
  FLOPs "by only 1/4". Precision-weighted estimate, read from the text
- **CED** (§2.2): prefill complexity from O(NL) to about O(NL/2). "Maintaining
  performance comparable to the baseline", no number and no named
  baseline
- **SWA Bounded Replay** (§3.2.2): replay the last n_win tokens instead of
  L × n_win. Encoder replay "barely compromises response quality". Decoder
  replay has "only a negligible impact", and is simulated in post-training
  "for added safety". No number. SWA KV moves to a pool of 10% of host DRAM
  with a TTL of minutes. Global KV is kept at least 72 hours
- **Single-Pass mHC** (§2.4.1): "negligible performance degradation", no
  number. Activation traffic from (4n+4)d (V4's three kernels) to
  (2n+2)d (one fused kernel), by count
- **FP4 main KV** (§2.4.4): "only marginal performance degradation" (§1).
  Omitting the second-level scale "causes no measurable decrease in
  accuracy". Quantizing before RoPE gives "only a marginal accuracy
  improvement". MXFP4 was kept for the indexer path "despite the higher
  accuracy of alternative formats in our experiments". No numbers for any
  of these
- **Engram** (§2.4.2, §3.1.3): 196B in two 98B modules at zero-indexed
  layers 1 and 14. The record's arithmetic agrees: 3 orders × 8 heads × 16M
  rows × 256 dimensions = 98B per module. Convolution omitted. Prefetch of
  the first module overlaps the first block. During RL rollouts the tables
  stay in GPU memory to avoid host-memory fragmentation
- **Optimizers** (§2.5, §4.2.2): head-wise Muon on query and key weights
  "outperforms vanilla Muon", and is cited as also validated in GLM-5 and
  Kimi K3. A Sinkhorn-balanced update (Algorithm 1, K = 11) on embeddings,
  output head and Engram tables "empirically outperform[s] Adam" with only a
  momentum buffer. Its RMS factor is 0.18, as for Muon. Engram learning rate
  5×. Neither comparison has a number
- **Schedule** (§4.2.2): warm-up 2,000 steps, 2.6e-4 to 28T tokens, cosine
  to 2.6e-5 by 40T, held there to 45T. Sparse attention from scratch at 64K,
  1M from 34T. Bias update 0.001 per modality, plus a sequence-wise balance
  loss at 0.0001. "With no instability"
- **Base evaluation** (Table 1): V4.1-Flash-Base against V4-Flash-Base and
  V4-Pro-Base. MMLU-Pro 74.1 / 68.3 / 73.5. SimpleQA-Verified 42.3 / 30.1 /
  55.2. MultiLoKo 45.5 / 42.6 / 50.9. HumanEval 79.4 / 69.5 / 76.8. MATH
  61.1 / 57.4 / 64.5. MGSM 80.2 / 85.7 / 84.4. BBH 86.1 / 86.9 / 87.5.
  LongBench-V2 45.2 / 44.7 / 51.5. Multimodal rows only for V4.1 (MMMU-Pro
  56.5, DocVQA 95.6)
- **Chat evaluation** (Table 3, max effort): GPQA Diamond 90.9 (V4-Flash
  89.9), HLE 36.8, Codeforces 3471 (V4-Pro 3348), Terminal-Bench 2.1 90.6
  (V4-Flash 82.7, Opus-5 89.1), Terminal-Bench 4.0 31.2 (Opus-5 51.8),
  DeepSWE v1.1 74.2 (V4-Flash 54.4), AutomationBench 54.8
- **Scaffolds** (Table 4): DeepSWE v1.1 from 65.5 (OpenCode) to 74.2
  (mini-SWE). Terminal-Bench 2.1 from 84.1 (Codex) to 90.6 (DeepSeek
  Harness, Minimal). Four Claude Code versions agree within 1.4 points
  (Table 5)
- **Effort** (§5.3.2, Appendix B.3): effort 25 → 100 takes the
  eight-benchmark average from 67.1 to 76.3, DeepSWE from 66.0 to 74.2 and
  Terminal-Bench 2.1 from 82.4 to 90.6, at about 2.5× the output tokens.
  The last step to 100 lengthens agent trajectories 1.6–1.8× "for only
  marginal improvements". Per benchmark, lengths grow 2.0–3.1×. MathArena
  Apex rises 25.3 → 65.6
- **Multi-agent** (§5.3.5, Figure 10): ProgramBench (172 filtered tasks)
  Almost@1 at 8 hours is 30.04% multi-agent against 20.39% single-agent.
  FrontierSWE v2 Mean@5 at 20 hours is 32.90% against 28.20%. These are
  the strongest observed configurations of each, as the paper says
- **Sandbox density** (§5.1.3): sub-NUMA partitioning raises live containers
  per node from about 1,000 to more than 2,500
- **Added 2026-12-10 from a second reading** of §2.3.2, §2.5 with
  Algorithm 1, §3.2, §4.2.2, §5.2 and §6, done while filing practices from
  this paper. The other sections were not re-read.
  - **Sinkhorn-balanced update** (Algorithm 1): Nesterov momentum. Rows
    whose norm is at most τ = 10⁻³ of the mean row norm are zeroed. Then
    rows and columns are ℓ2-normalized in turn, K = 11 times (odd, so the
    last step is a row step), and the result is scaled by √n for unit row
    RMS. The learning rate is scaled by γ = 0.18 and the momentum is
    Muon's (0.95). No weight decay. The paper's stated reason is optimizer
    memory for the Engram tables. It leaves comparison with Adafactor and
    Adam-mini "as a future direction"
  - **Head-wise Muon scope is inconsistent**: §2.5 says Query weights are
    split by head, and the configuration paragraph says "Query and Key
    weights"
  - **Bounded replay** (§3.2.1–3.2.2): an exact decoder rebuild needs the
    last L/2 × n_win prompt tokens. Decoder replay is said to nearly halve
    total prefill. Because the replayed state is approximate, suffix KV
    depends on the cache-hit position
  - **Rollout dispatch** (§5.2.1–5.2.2): batch-level top-up "caused severe
    oscillations in training metrics", and prompt-level dispatch "stalled
    easily on long-tail samples". Sample-level dispatch sends the next
    prompt once a GRPO group's worth of samples has completed. Length bias
    is handled by per-dataset concurrency caps and by discarding early
    short returns. Staleness is handled by a bound on the off-policy ratio
    and a loss mask on stale tokens. No numbers for any of it
  - **Hierarchical Sparse Indexer** (§2.3.2): the first Full layer
    max-pools its token scores per block of 8 positions and keeps 2,048
    blocks. Later Reindex layers score only that pool. It was introduced in
    post-training and applied identically in training and inference.
    Unlike HISA, which scores pooled block representations within a layer,
    the pool here is built from a shallower layer's scores

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | CSA2, CED and FP4 bring global KV to 890 bytes per token, about 1/4 of V4-Flash | strong as arithmetic | §4.2.1 configuration; the record reproduces 890 from it |
| C2 | The compression costs little quality | weak | Only cross-generation comparisons. LongBench-V2 +0.5 over V4-Flash-Base with 13T more tokens. No matched model with per-layer caches |
| C3 | CED halves prefill compute while keeping quality comparable to the baseline | weak | Compute by complexity count. Quality asserted, no number, baseline unnamed |
| C4 | SWA Bounded Replay degrades quality negligibly | weak | "Experimental evidence" mentioned, not shown. The conclusion lists it as an untested boundary |
| C5 | FP4 main KV via QAT costs marginal quality; dropping NVFP4's global scale costs none | weak to moderate | Magnitude bound argued (22.6 against 2688), no accuracy numbers |
| C6 | Single-Pass mHC halves activation memory traffic at negligible quality cost | moderate for traffic, weak for quality | Traffic by count; quality asserted |
| C7 | Head-wise Muon beats vanilla Muon; Sinkhorn-balanced updates beat Adam on embeddings, head and Engram tables | weak | Asserted; no curves or numbers |
| C8 | Sparse attention can be trained from scratch at 64K without a dense warm-up | moderate as an existence proof | One 45T-token run "with no instability". Nothing on what the warm-up would have bought |
| C9 | V4.1-Flash-Base matches V4-Pro-Base on knowledge, reasoning and code with 1/3 the parameters | weak to moderate | Table 1. Wins MMLU-Pro and code; loses SimpleQA by 12.9, MultiLoKo by 5.4, LongBench-V2 by 6.3 |
| C10 | A scalar effort level trained with an exponentially decaying length penalty gives smooth control of cost and accuracy | moderate | Figures 9, 12: lengths monotone in effort. Accuracy monotone on reasoning benchmarks, "not monotone" across coding scaffolds (B.2) |
| C11 | Post-training gains come "essentially all" from data and environments, not algorithms | unsupported | No algorithmic comparison is run; the algorithm was held fixed |
| C12 | Multi-agent configurations beat single-agent at every deadline | weak | Preliminary; best-of each, up to three rollouts per task |
| C13 | The model completes "over 95% of real-world tasks" | unsupported | No measurement in the report |

## Concepts

- **Global KV / SWA KV** — the cache of the compressed sparse branch, which
  grows with context, and the cache of the 128-token window, which does not
- **Runtime vs persistent KV cache** — the cache in HBM while a request
  runs, and the prefix cache kept on SSD or host memory for reuse across
  requests
- **Full / Reindex / Reuse Mode** — whether a CSA2 layer computes its own
  main KV and selection, reuses the KV but reselects, or reuses both
- **Causal Encoder-Decoder (CED)** — the decoder's global KV projected from
  the encoder's final hidden state, after YOCO ([LIT-873](../literature.d/LIT-873.md)); local KV stays per layer
- **SWA Bounded Replay** — approximate rebuild of the window cache from only
  the last n_win tokens, with attention truncated to the replay segment
- **Hierarchical Sparse Indexer** — the decoder's first indexer picks blocks
  by maximum score to form a candidate pool; later indexers score only that
  pool

## Connections

The predecessor is DeepSeek-V4 ([LIT-139](../literature.d/LIT-139.md), [NOTE-361](NOTE-361.md)), whose CSA, sliding
window branch, mHC and Muon recipe V4.1 carries over. DSA ([LIT-142](../literature.d/LIT-142.md)) and NSA
([LIT-143](../literature.d/LIT-143.md)) are the line its indexer comes from. MLA ([LIT-174](../literature.d/LIT-174.md)) is the
entry-size axis the paper names first. mHC is [LIT-140](../literature.d/LIT-140.md), and Engram is
[LIT-869](../literature.d/LIT-869.md). Of the layer-axis prior work the paper cites, Cross-Layer
Attention is [LIT-880](../literature.d/LIT-880.md), YOCO is [LIT-873](../literature.d/LIT-873.md) and IndexCache is
[LIT-866](../literature.d/LIT-866.md), whose reusing layers are V4.1's Reuse layers without the
shared cache. YOIO (Sun et al., 2026) and HySparse (Gao et al., 2026) are
not in the record. Nor are DSpark (Cheng et al., 2026a, arXiv 2607.05147),
SinkGD (Scetbon et al., 2025) and HISA (Xu et al., 2026b), the source of
the block-level indexer pruning.
Asynchronous rollouts (§5.2) are credited to GLM-5 and Kimi K2.5 (arXiv
2602.02276), neither in the record. Head-wise Muon is credited to GLM-5
and Kimi K3. Kimi K3 is in the record as [LIT-131](../literature.d/LIT-131.md), whose §2.5 "Per-Head
Muon" this note's R5 did not connect.

## Recommendations

- **R1** — In a sparse-attention model, compute the compressed KV cache
  once per group of layers and share it. Let some sharing layers rescore
  the shared keys for their own top-k. *Topic:* attention.
  *Status:* experimental. *Strength:* weak (C1, C2). Filed as
  [SOTA-473](../practices.d/SOTA-473.md)
- **R2** — Store the main KV cache in FP4, learned by QAT, quantized after
  RoPE, and keep the sliding-window cache at FP8. *Topic:* numerics.
  *Status:* experimental. *Strength:* weak (C5). Filed as [SOTA-479](../practices.d/SOTA-479.md)
- **R3** — Train a scalar effort level into RL with an effort-dependent
  length penalty, normalizing advantages within each (prompt, effort)
  subgroup. *Topic:* post-training. *Status:* experimental.
  *Strength:* moderate for controllability (C10). Filed as [SOTA-474](../practices.d/SOTA-474.md)
- **R4** — Do not persist sliding-window KV for prefix reuse; rebuild it
  approximately from the last window. *Status:* experimental.
  *Strength:* weak (C4). Not filed: the only evidence is "barely
  compromises", and the authors list it as an untested failure boundary.
  A candidate once anyone reports a number
- **R5** — Use head-wise Muon for query and key weights; use a
  Sinkhorn-balanced momentum update instead of Adam for embeddings, output
  head and n-gram tables. *Strength:* weak (C7). Not filed from this paper
  alone. Head-wise Muon is attributed to GLM-5 and Kimi K3 as well, so it
  belongs with whichever of those measured it
- **R6** — Keep separate load-balancing biases per modality in a
  multimodal MoE. *Strength:* none beyond assertion. Not filed
- **R7** — Dispatch asynchronous RL rollouts at sample level, not batch or
  prompt level. *Strength:* weak (two failed alternatives described
  qualitatively). Not filed

## Bearing on the record

- **[SOTA-147](../practices.d/SOTA-147.md)** (compress KV into one shared latent): adoption continues.
  CSA2's main KV is still a single 512-channel latent shared by 64 query
  heads. The paper's three-axis framing (entry, sequence, layer) adds an
  axis the practice's "two answers" paragraph does not have, and is the
  context for [SOTA-473](../practices.d/SOTA-473.md)
- **[SOTA-138](../practices.d/SOTA-138.md)** (indexer, warmed up under dense attention): the lab that
  introduced the warm-up trained V4.1's sparse attention from scratch at
  64K "without any dense attention warmup stages", over 45T tokens and
  "with no instability" (C8). That is not a comparison, but it is a working
  counterexample to the warm-up being required in pretraining
- **[SOTA-139](../practices.d/SOTA-139.md)** (staged context extension): two stages, 64K then 1M at 34T,
  where V4 used four starting at 4K. Adoption of a shorter ladder, not a
  test
- **[SOTA-162](../practices.d/SOTA-162.md)** (MTP heads): DeepSeek dropped MTP from backbone pretraining.
  Drafting is now a separately trained module (DSpark) with no gradient
  into the backbone. The record's most consistent MTP adopter has
  separated the two motives [SOTA-162](../practices.d/SOTA-162.md) says nobody had separated, and kept
  neither as a training objective. No reason or ablation is given
- **[SOTA-227](../practices.d/SOTA-227.md)** (speculative decoding): V4.1 is an adopter of record, unlike
  V4 ([NOTE-361](NOTE-361.md)). DSpark drafts five positions semi-autoregressively, and
  the verification length is chosen per request from predicted acceptance
- **[SOTA-148](../practices.d/SOTA-148.md)** (bias-based balancing): kept at 0.001 with the 0.0001
  sequence-wise loss, and extended to a bias per modality
- **[SOTA-136](../practices.d/SOTA-136.md), [SOTA-169](../practices.d/SOTA-169.md)** (mHC): shipped again at 552B with n = 4 and 20
  Sinkhorn-Knopp iterations, and modified (Single-Pass mHC). Nothing here
  measures stream homogenization, so [SOTA-136](../practices.d/SOTA-136.md)'s promotion condition is
  unmet again
- **[SOTA-121](../practices.d/SOTA-121.md)** (Muon): adopter, update RMS 0.18. The AdamW exception for
  embeddings and head is replaced by a Sinkhorn-balanced update
- **[SOTA-140](../practices.d/SOTA-140.md), [SOTA-141](../practices.d/SOTA-141.md)** (schedule): WSD-shaped again, decaying to 10% of
  peak and then holding there for the last 5T tokens. Like V4, it uses the
  floor [SOTA-141](../practices.d/SOTA-141.md) argues against without testing it
- **[SOTA-326](../practices.d/SOTA-326.md), [SOTA-471](../practices.d/SOTA-471.md)** (Engram): no bearing on the contest. There is
  no Engram ablation and no expert-versus-table comparison. Two details bear
  on [SOTA-326](../practices.d/SOTA-326.md)'s conditions. The table no longer trains with Adam: a
  Sinkhorn-balanced momentum update replaced it, keeping the 5× learning
  rate and the absence of weight decay. And the first module is placed for
  pipeline memory balance, with its prefetch overlapping the first block,
  which agrees that the placement reason is systems, not quality
- **[THEORY-136](../theory.d/THEORY-136.md)**: no bearing

## Limitations

- No ablation with a number for any architectural or optimizer change. The
  report's own conclusion names CSA2 selection errors and approximate SWA
  replay as uncharacterized robustness boundaries
- Every comparison crosses generations, and the base comparison crosses
  training data (45T multimodal against 32–33T text)
- The KV and FLOPs figures are computed, not measured in serving
- The held-out BPB comparison (Figure 6, "5%–10% improvements") is given
  only as a figure, and the unit of the percentage is not stated
- §5.3.3 calls accuracy monotone in effort. Appendix B.2 and Figure 11's
  caption say effort "correlates only weakly with accuracy across coding
  scaffolds", with dips
- The conclusion compares with Fable-5 and GPT-6 Astra. Neither appears in
  Table 3, which uses Opus-5 and GPT-5.6 Sol
- Of this note: figures were not inspected

## Open questions

- At matched data and parameters, what does layer sharing cost on
  long-context retrieval (RULER, MRCR at 1M) against per-layer caches? That
  is the result C2 needs
- How much of the 1/4 comes from layer sharing and how much from FP4? FP8 →
  FP4 is about 2× by itself, so sharing nets about 2× after giving back the
  sequence compression V4 had
- Does training sparse attention from scratch without a dense warm-up cost
  anything measurable against a warmed-up run?
- What does bounded replay do to quality after a cache miss deep in a long
  agent session?
