---
status: Read
paper: 'LIT-tmplw6hm'
title: 'You Only Cache Once: Decoder-Decoder Architectures for Language Models'
version: 1
date: '2026-12-09'
summary: >-
  The lower half of the network uses gated retention or a sliding window.
  One global KV cache is projected from its output, and the whole upper
  half cross-attends to that cache, so prefill can skip the upper half.
  Loss is "comparable" to a Transformer from 160M to 13B, with one run per
  size at 10B tokens and 2K context, shown in a plot only. The design is
  never compared with the same lower half under per-layer upper caches,
  so the cost of sharing is unmeasured. 9.38× memory and 71.8× prefill
  at 1M are profiled against a 3B Transformer, but the 1M baseline does
  not fit the stated GPU and its prefill time is inconsistent with the
  512K point. 80× at 65B is the layer count. Read in full at arXiv v2,
  appendix included.
---

<!-- inactive-ok-file: SOTA-tmp0qhqj — Proposed, named as a practice this document bears on or sits beside -->
<!-- inactive-ok-file: SOTA-tmpih9oi — Proposed, named as a practice this document bears on or sits beside -->
<!-- inactive-ok-file: THEORY-129 — Proposed, named as a practice this document bears on or sits beside -->
# NOTE-tmpayf4v: You Only Cache Once: Decoder-Decoder Architectures for Language Models

Read in full from the arXiv v2 PDF (9 May 2024) as extracted text: five
sections, references and Appendices A–G. v2 is the latest arXiv version,
and no conference version was compared. Figures 4, 5, 7, 8, 9, 10 and 12
were looked at as rendered pages. Their values were read from labels
where the figure prints them, and otherwise only roughly. Figures 1, 2,
3, 6 and 11 were read only through their captions and text. The scaling
curves have no table, so no loss value from §4.2 is recorded here.

## Contribution

An architecture in which only one layer's worth of global KV cache
exists. The lower half of the network uses an attention with constant
memory. Its output is projected once into keys and values, and every
upper layer attends to them by causal cross-attention. Cross-layer
sharing in the record before this goes no further than adjacent pairs
([LIT-tmprbw04](../literature.d/LIT-tmprbw04.md)). YOCO shares across half the depth. Because the upper
half reads only the cache, the prompt never needs to pass through it,
and that turns the sharing into a prefill saving as well as a memory
saving.

## Key insight

**If the upper half reads only a cache, prefill only has to build the
cache.** The cache is a function of the self-decoder's output alone. So
for every prompt position except the last, the upper half's computation
is dead work, and the prompt can exit at the middle of the network
without changing any output. Everything else in the paper follows from
two choices that make this pay. The cache is built once rather than per
layer. The lower half is made cheap enough, linear in time and constant
in memory, that it no longer dominates.

## Assumptions

- A split at exactly L/2 (§2). It is never varied
- The self-decoder needs O(1) inference memory (§2.1). Gated retention
  is the default, with a head-wise data-dependent decay, temperature τ
  and head dimension 256 in the scaling runs (Appendix D). The other
  option is sliding-window attention with a 1,024-token window
- The cross-decoder has no self-attention. Each upper layer has only
  cross-attention to the shared cache, then a SwiGLU MLP (Eq. 3). The
  current token reaches the upper half through the cache entry projected
  from its own self-decoder output, and through the residual stream
- Pre-RMSNorm, SwiGLU and GQA throughout. The 3B model has 24 query and 8
  KV heads (§4.1)
- Scaling runs: 160M to 13B, 10B tokens, 2,048-token sequences,
  0.25M-token batches, the same data for all. Parameters are matched by
  setting the FFN width to 3d for YOCO and 8d/3 for the Transformer
  (Appendix D). One run per configuration
- The 3B model: 26 layers, d = 3072, 4K context, 4M-token batch, AdamW
  with learning rate 3.2 × 10⁻⁴ on a 5T-token linear schedule, stopped at
  1.6T (Appendix C). One run. No Transformer trained on the same data
- Profiling: a 3B YOCO-gRet against a 3B Transformer with GQA,
  Flash-Decoding and kernel fusion, on H100-80GB, with a Triton gRet
  kernel at chunk size 256. The last 1,024 tokens are generated (§4.4).
  GPU count is not stated

## Key results

- **Scaling curves** (§4.2, Figure 4): YOCO-SWA and YOCO-gRet lie on or
  below the Transformer from 160M to 13B, with YOCO-gRet lowest. Values
  are in the plot only. The fitted scaling laws are drawn and their
  coefficients not given
- **160M breakdown** (Appendix G, Table 8, training tokens not stated):
  validation perplexity is 3.530 for YOCO-gRet, 3.553 for YOCO-SWA and
  3.564 for the Transformer. All-gRet gRetNet scores 3.600, hybrid H3
  3.591, RetNet 3.633 and Mamba 3.645. On the AR-Hit split the three
  models score 1.199, 1.202 and 1.219, and on First-Occur 4.067, 4.094
  and 4.104
- **160M at 16K** (Appendix G.2, Figure 12): 2B more tokens at 16,384.
  On Qasper, GovReport, QMSum and NarrativeQA, YOCO-gRet and the
  Transformer improve with input length and are close. A 2,048-window
  sparse Transformer and Mamba stay flat. YOCO-SWA is not shown
- **3B against external models** (Table 3): Harness average 0.634 at 1T
  and 0.636 at 1.6T. OpenLLaMA-3B-v2 scores 0.619 and
  StableLM-base-alpha-3B-v2 0.612, both at 1T. StableLM-3B-4E1T, at its
  own 1.6T, reports 4 of the 8 tasks: ARC-E 0.688, PIQA 0.762,
  Winogrande 0.627, SciQ 0.913. YOCO scores 0.733, 0.764, 0.631 and
  0.921 on them. After the 1M extension the average is 0.645
- **1M extension** (§4.3, Table 7): 64K, 256K and 1M stages on 6B, 4B and
  1.5B tokens, with RoPE θ 640K, 5M and 80M and learning rate 8, 4 and
  2 × 10⁻⁵. Single-needle retrieval is near perfect from 128K to 1M, with
  10 trials per cell and a few cells below 1.0 by colour (Figure 5).
  Multi-needle at 128K (Table 4), N = 1, 2, 4, 8: YOCO-3B-1M 0.98, 0.98,
  0.84, 0.56. LWM-1M-text 7B 1.00, 0.90, 0.76, 0.62. MiniCPM-128K 2.4B
  1.00, 1.00, 0.54, 0.56. ChatGLM3-128K 6B 0.94, 0.72, 0.52, 0.44
- **Memory** (Figure 7a): 1.95×, 2.32×, 3.01×, 4.16×, 6.39× and 9.38× lower
  at 32K, 64K, 128K, 256K, 512K and 1M. YOCO uses 12.4 GB at 1M, so the
  Transformer is drawn at about 116 GB, more than one H100-80GB holds
- **KV per token by model size** (Figure 8): 24×, 32×, 40×, 64× and 80× at
  1.2B, 6.4B, 13B, 30B and 65B. That is L, the layer count, at each size.
  "128K tokens in 1 GB against 1.6K" at 65B is the same arithmetic
- **Prefill** (Figure 9): 2.87×, 5.05×, 8.36×, 15.55×, 30.3× and 71.82×
  faster from 32K to 1M. The Transformer takes about 180 s at 512K and
  300 s at 1M (§4.4)
- **Throughput** (Figure 10, prefill plus generation): 2.72×, 2.57×,
  2.77×, 4.37× and 9.56× from 32K to 512K. At 512K that is 4.5 against
  43.1 tokens per second. Part of the gain is the larger batch that the
  freed memory allows (§4.4)

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | YOCO matches a Llama-style Transformer in LM loss from 160M to 13B | weak | §4.2, Figure 4. One run per size, plot only, 10B tokens, which is undertrained from 400M up, at 2K context. Lower half and sharing change together |
| C2 | YOCO-gRet beats both the Transformer and YOCO-SWA | weak | Figure 4. Table 8 at 160M: 3.530 against 3.564 and 3.553. Single runs, no variance |
| C3 | The gRet gain comes from complementary inductive biases of attention and retention, and a 1:3 interleave gives "similar gains" | unsupported | §4.2, one sentence each. No number, no interleave run reported |
| C4 | The global cache is about L times smaller than a Transformer's: 80× at 65B | strong as arithmetic | Table 1, Figure 8. Computed. No YOCO above 13B was trained |
| C5 | Inference memory is 2× lower at 32K and 9.38× lower at 1M for a 3B model | moderate | Figure 7, profiled up to 512K. The 1M Transformer point exceeds one H100-80GB, and how it was obtained is not stated |
| C6 | Prefill is 2.87× faster at 32K and 71.8× faster at 1M | moderate to 512K, doubtful at 1M | Figure 9. 180/30.3 ≈ 5.9 s at 512K but 300/71.82 ≈ 4.2 s at 1M. Every ratio combines the early exit with gRet's linear prefill |
| C7 | Early exit alone gives "at least" 2× prefill | argument only | §2.3, from the layer count. No run isolates it. Cross-decoder cost for the last position and the projection are ignored |
| C8 | YOCO scales with training tokens like well-tuned Transformers | weak | Table 3. Other groups' models, with different data, tokenizer and context. StableLM-3B-4E1T reports 4 of 8 tasks |
| C9 | YOCO-3B-1M retrieves near perfectly at 1M and beats MiniCPM-128K and ChatGLM3-128K on multi-needle | moderate for single-needle, overstated for multi-needle | Figure 5, 10 trials per cell. Table 4 beats MiniCPM only at N = 4. No same-data Transformer |
| C10 | Throughput is 9.6× higher at 512K | moderate | Figure 10, measured. Includes a larger batch and the prefill speedup |
| C11 | Chunk parallelism cuts communication for long-sequence training | unsupported | Appendix A. A design description with no measurement |

## Method

1. **Self-decoder** (Eq. 1). For layers 1 to L/2: Y = ESA(LN(X)) + X,
   then X = SwiGLU(LN(Y)) + Y. ESA is causal gated retention or
   sliding-window attention
2. **Global cache** (Eq. 2). K̂ = LN(X^{L/2})W_K and V̂ = LN(X^{L/2})W_V,
   one projection for the whole upper half, using GQA heads in the 3B
   model
3. **Cross-decoder** (Eq. 3). For layers L/2 + 1 to L: Q = LN(X)W_Q^l,
   Y = Attention(Q, K̂, V̂) + X with a causal mask, then X = SwiGLU(LN(Y))
   + Y
4. **Gated retention** (Eqs. 4–7). S_n = γ_n S_{n−1} + K_nᵀV_n, output
   Q_n S_n, with γ = sigmoid(XW_γ)^(1/τ), a scalar per head. Q and K carry
   a rotation Θ. The chunkwise form (Eq. 6, Appendix B) is used for
   training and prefill, and the recurrent form for decoding. GroupNorm
   per head, then a swish output gate
5. **Inference.** Prefill runs the self-decoder over the prompt and
   writes K̂ and V̂. Only the positions that produce output pass through
   the cross-decoder
6. **Chunk parallelism** (Appendix A). Split the sequence across devices.
   The self-decoder exchanges only boundary state, and the cross-decoder
   all-gathers K̂ and V̂ once rather than once per layer

## Concepts

- **Self-decoder / cross-decoder** — the lower and upper halves. The
  names say what each layer attends to: its own sequence through
  efficient attention, or the shared cache through cross-attention.
  Both are causal
- **"Cache once"** — once for the *global* cache. Footnote 2 says the
  self-decoder also caches, a window or a recurrent state, and treats
  that as negligible at long length
- **Gated retention (gRet, gRetNet, RetNet-3)** — retention with a
  data-dependent scalar decay per head, chosen over GLA's per-element
  decay so that tensor cores stay usable. There is no delta update
- **Prefill early exit** — skipping the cross-decoder for prompt
  positions, which changes no output because the cache does not depend
  on the cross-decoder

## Connections

Gated retention extends retention (RetNet, Sun et al. 2023, not in the
record). It borrows its decay temperature from Gated Linear Attention
([LIT-194](../literature.d/LIT-194.md)) and keeps the decay scalar per head, as GateLoop did (not in
the record). The sliding window follows Child et al. ([LIT-225](../literature.d/LIT-225.md)). GQA is
[LIT-100](../literature.d/LIT-100.md), and the scaling-law fits follow Kaplan et al. ([LIT-028](../literature.d/LIT-028.md)).
Appendix G compares against Mamba ([LIT-161](../literature.d/LIT-161.md)), H3 and RetNet at 160M. The
long-context stage raises RoPE θ ([LIT-045](../literature.d/LIT-045.md)) per stage rather than using
YaRN ([LIT-193](../literature.d/LIT-193.md)), whose Mistral-128K model Table 4 uses as a baseline. Table
4 also compares against MiniCPM-128K from [LIT-144](../literature.d/LIT-144.md). The paper cites Jamba
for its claim that hybrids help. Griffin ([LIT-204](../literature.d/LIT-204.md)), a recurrence
interleaved with local attention, is not cited.

Cross-Layer Attention ([LIT-tmprbw04](../literature.d/LIT-tmprbw04.md), [NOTE-tmp98sfp](NOTE-tmp98sfp.md)) appeared thirteen
days later and names YOCO as concurrent work. CLA shares among two to
four adjacent layers, each of which keeps its own attention. YOCO shares
across half the network and changes the lower half's attention at the
same time. DeepSeek-V4.1-Flash ([LIT-tmpqqtcd](../literature.d/LIT-tmpqqtcd.md), [NOTE-tmpnk0r0](NOTE-tmpnk0r0.md)) takes the
projection into a sparse-attention MoE as its Causal Encoder-Decoder. It
keeps a per-layer sliding window in the decoder, which YOCO's
cross-decoder does not have.

## Recommendations

- **R1** — Compute the global KV cache once, from the output of the lower
  half, and let every upper layer cross-attend to it. *Topic:*
  model-architecture. *Status:* experimental. *Strength:* strong for
  cache size, as arithmetic (C4). Weak for quality (C1), because no run
  compares it with the same lower half under per-layer upper caches.
  *Applies when:* the lower half has its own constant-memory token
  mixing, and long-context memory or prefill latency is the constraint
- **R2** — In such a model, exit prefill at the cache and run the upper
  half only for the positions that produce output. *Strength:* exact by
  construction. The latency gain is measured only together with a
  linear-time lower half (C6, C7)
- **R3** — Gate retention's decay with the data. *Strength:* weak. At
  160M, gRetNet 3.600 against RetNet 3.633 (Table 8), one run
- **R4** — When a baseline exceeds device memory at the longest length,
  say how its number was produced. *Strength:* not from this paper. It
  is what C5 and C6 lack

## Bearing on the record

**[SOTA-tmp0qhqj](../practices.d/SOTA-tmp0qhqj.md)** (adjacent pairs share one cache, from [LIT-tmprbw04](../literature.d/LIT-tmprbw04.md)).
Neither evidence nor contradiction. That practice says groups larger than
two were worse than pairs at equal cache in CLA's untuned sweep. YOCO
shares one cache across 6 to 20 layers and reports loss comparable to a
Transformer. It reaches that with a different design, though. The
shared cache is a dedicated projection of the middle representation, no
upper layer has its own attention, and the lower half has no global
cache at all. So the result does not say that CLA-style groups can be
widened. It belongs in a separate practice, not an extension of this
one (R1).

**[SOTA-tmpih9oi](../practices.d/SOTA-tmpih9oi.md)** (grouped sharing with re-selection, from
DeepSeek-V4.1-Flash). Its Conditions say "No measurement in the record
covers groups that large without an indexer". YOCO is a measurement of
dense, unindexed sharing across 6 to 20 layers, at 160M to 13B and 2K
context. It is confounded and gives no number, but it is a measurement,
so that sentence is now incomplete. The practice's comment and
consensus_note list YOCO as not in the record. It is now [LIT-tmplw6hm](../literature.d/LIT-tmplw6hm.md).
On the Causal Encoder-Decoder bullet, YOCO's prefill saving is measured
only together with a linear-time lower half. The "roughly halves" that
[LIT-tmpqqtcd](../literature.d/LIT-tmpqqtcd.md) and [NOTE-tmpnk0r0](NOTE-tmpnk0r0.md) report for V4.1 is the same layer-count
argument as YOCO's C7, and no paper in the record isolates it.

**[SOTA-132](../practices.d/SOTA-132.md)** (interleave linear attention with global at about 3:1).
Weak, consistent evidence, from a different layout. YOCO-gRet is a 1:1
hybrid of gated retention and global attention. It puts all the global
layers on top rather than interleaving them, and they share one cache.
It beat a Transformer at every size from 160M to 13B (C2). The one
sentence on the 3:1 direction, "similar gains by interleaving the
attention and retention modules (1:3)", has no number. It cannot be
counted as a fifth laboratory's comparison of the ratio. The top-block
placement is also the opposite of Olmo Hybrid's finding ([LIT-799](../literature.d/LIT-799.md)) that
spreading the attention layers evenly beat concentrating them, and
YOCO compares no placements. [THEORY-129](../theory.d/THEORY-129.md)'s mechanism needs a
negative-eigenvalue delta rule, which gRet does not have, so YOCO does
not bear on it. YOCO's own explanation ("complementary inductive
biases") is asserted, not tested (C3).

**[SOTA-135](../practices.d/SOTA-135.md)** (gated delta rule). No bearing on the delta update, which
gRet lacks. On the gate, Table 8 has a small point in the same
direction: a data-dependent decay (gRetNet 3.600) beat fixed decay
(RetNet 3.633) at 160M, one run each. Mamba scored 3.645 in the same
table. This is evidence for a data-dependent decay, the half of
[SOTA-135](../practices.d/SOTA-135.md) that [LIT-799](../literature.d/LIT-799.md) also supports. It is not evidence for the
recurrence [SOTA-135](../practices.d/SOTA-135.md) recommends.

**Sliding-window and global attention.** YOCO-SWA is the record's only
comparison of a sliding-window lower half with a shared global upper
half. It matches the Transformer in the scaling curves (C1), but the
window is 1,024 at a training length of 2,048, so most of each training
sequence is inside the window. It is not run at 16K (Appendix G.2) or
profiled. It is weak evidence that half of the layers can be local,
and none about long context. It bears on [SOTA-109](../practices.d/SOTA-109.md)'s warning that GQA
and sliding-window layers together cost long context more than their
sum. YOCO-SWA uses GQA, but nothing long-context is measured for it.
The 1M model, which is measured, uses gRet.

**[SOTA-139](../practices.d/SOTA-139.md)** (extend context in stages). Adoption, not evidence. The
1M extension is three continued-training stages at 64K, 256K and 1M,
after 4K pretraining, with no single-stage comparison.

**[LIT-tmprbw04](../literature.d/LIT-tmprbw04.md) and [NOTE-tmp98sfp](NOTE-tmp98sfp.md).** The note's summary calls CLA "the
record's only controlled test of layer-axis KV sharing". That holds for
sharing alone. YOCO's comparison is controlled in data and settings, but
the lower half changes at the same time. [NOTE-tmp98sfp](NOTE-tmp98sfp.md)'s Connections
lists YOCO as not in the record.

**[LIT-tmpqqtcd](../literature.d/LIT-tmpqqtcd.md).** Its standing calls it "the first report in the record
to compress the KV cache along the layer axis". YOCO (2024) and CLA
(2024) are both in the record and both do that. V4.1 is the first in the
record to share caches across layers in sparse attention.

## Limitations

- Nothing isolates the shared cache from the efficient lower half. All
  of the quality and every profiling ratio compare YOCO with a full
  Transformer
- One run per configuration throughout, and no variance reported. The
  scaling-curve losses are given only in a plot
- The scaling runs are at 10B tokens and 2K context. YOCO-SWA's window
  is half the training length
- The 3B and 1M results have no same-data Transformer. Table 3's
  baselines are other groups' models, partly copied from their reports
- The 1M profiling baseline exceeds the memory of the stated GPU, and
  its prefill time is inconsistent with the 512K point. The text calls
  the Transformer's prefill quadratic, but its plotted times grow
  roughly linearly from 256K to 1M
- The 80× figure is the layer count of a model that was never trained
- The introduction says prefill exits "before entering the self-decoder"
  (§1). §2.3 and §4.4 say the cross-decoder, which is what Figure 3
  shows
- Of this note: Figure 6 has no baseline and was read only from its
  caption. Values read from plots are approximate. No conference version
  was compared

## Open questions

- At matched parameters, data and tokens, what does sharing one cache
  across the upper half cost against per-layer caches over the same
  efficient lower half, on long-context retrieval at the trained length?
- Does the result survive a lower half with no global reach, such as a
  short window at long training lengths, rather than a 1,024 window at
  2K?
- Is L/2 the right split? A higher split gives a better cache but a
  costlier prefill
- How was the 1M Transformer point measured, and what is the early
  exit's prefill saving with a softmax-attention lower half?
