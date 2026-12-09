---
status: Read
paper: LIT-tmp6ag2m
title: 'Gemma 4 Technical Report'
version: 1
date: '2026-12-09'
summary: >-
  A model report with no ablation. Five models (2.3B effective to 31B, one
  MoE) ship cross-layer KV sharing, keys tied to values, p-RoPE at
  p = 0.25, per-layer embeddings, an encoder-free 12B, an MTP drafter and
  QAT. Every quality number is a whole model against Gemma 3 27B in single
  evaluations. The drafter has no speedup figure and the quantized models
  no quality figure. The best-supported unadvertised result is in the
  appendix: at a 280-token image budget the encoder-free 12B loses far more
  on documents than the encoder models. Read in full at arXiv v2.
---

<!-- inactive-ok-file: SOTA-tmpuxqv3 — Proposed, named as a practice this paper bears on -->
<!-- inactive-ok-file: SOTA-179, SOTA-tmpih9oi, SOTA-tmpzl9pt, SOTA-326, SOTA-328, SOTA-229, SOTA-234, SOTA-293, SOTA-399, SOTA-160 — Proposed; named as practices this report bears on or does not move, not as support -->

# NOTE-tmp0u60d: Gemma 4 Technical Report

Read in full from the arXiv v2 PDF (24 July 2026) as extracted text: six
sections, references, contributor list and the appendix (Tables 10–12,
Figure 2, Algorithm 1). v1 is dated 2 July 2026 and was not compared.
Figure 1, the drafter diagram, was inspected as an image. Figure 2 is an
illustration of image resizing that its caption and Algorithm 1 describe
fully. The report is short, and much of what a reader would want from it is
not there: see Limitations.

## Contribution

An open model family with a set of inference-efficiency changes over
Gemma 3, and one architectural departure: a 12B that takes raw image
patches and raw audio frames through linear projections, with no encoder.
The report describes each change and reports the whole family's
benchmarks. It does not isolate any change, so what it contributes to the
record is a configuration that a large lab shipped, and the memory
footprints that configuration reaches.

## Key insight

**Spend the inference budget on the global layers' cache, because that is
what grows with context.** Local layers already hold only a window. The
changes the report groups as "long-context efficiency" all act on the
global layers: five local layers per global one, p-RoPE there, keys reused
as values there, and, in the two small models, caches shared across
layers. The paper never states this as a principle. It is the common
thread of §1's bullet and §2's paragraph.

## Assumptions

- Decoder-only, pre-norm and post-norm RMSNorm, QK-norm. 262k SentencePiece
  vocabulary shared with Gemini (§2, §2.4)
- Sizes (Table 1): E2B 1,870M transformer and 400M + 2,340M embedder; E4B
  3,940M and 670M + 2,820M; 12B 10,890M and 1,000M; 26B-A4B 24,500M total,
  2,800M active, and 740M; 31B 29,290M and 1,410M. The second embedder
  figure in E2B and E4B is per-layer embeddings
- E2B and E4B have a frozen 150M ViT and a frozen 305M conformer audio
  encoder. 26B-A4B and 31B have a frozen 550M ViT and no audio. 12B has
  neither encoder (Table 1, §2.1–2.3). Only E2B, E4B and 12B see audio in
  pretraining
- Pretraining data has a January 2025 cutoff. Training is on TPUv6e,
  except the 12B on 12,288 TPUv4 chips, the largest allocation in Table 2
- Not stated: tokens trained, learning rate or schedule, KV heads, window
  size, the MoE's expert count and routing, the context length trained,
  distillation, and the post-training algorithm. "Similar pre-training as
  Gemma 3" and "similar post-training approach as in Gemma 3" stand in for
  all of it
- Every evaluation is one run of one checkpoint. The Arena Elo carries a
  95% interval. Nothing else carries any variance

## Key results

- **Reasoning and knowledge** (Table 5, thinking unless stated, against
  Gemma 3 27B without thinking): 31B MMLU Pro 85.2 against 67.6, AIME 2026
  89.2 against 20.8, LiveCodeBench v6 80.0 against 29.1, GPQA Diamond 84.3
  against 42.4, Tau2 retail 86.4 against 6.6. E2B is behind Gemma 3 27B on
  MMLU Pro (60.0), MMMLU (67.4 against 70.7) and Tau2 airline (31.0
  against 39.0), and ahead on AIME (37.5) and LiveCodeBench (44.0)
- **Long context** (Table 9, without thinking): RULER 128k 31B 96.4, 12B
  91.2, E4B 86.6, E2B 70.4, against 66.0 for Gemma 3 27B. LOFT retrieval at
  128k 79.5 against 8.6. MTOB eng→kgv at half a book, E4B 37.8 against
  Gemma 3's 41.0. MRCR v2 8-needle at 128k (Table 5, thinking) 66.4 for
  31B against 13.5. 12B and larger are evaluated to ~256k (MTOB, full
  book); E2B and E4B are not
- **Vision** (Table 6 at 1,120 tokens, Table 12 at 280): 31B MMMU Pro 76.9
  and 75.8. InfographicVQA at the two budgets: 31B 92.0 and 82.8, 26B-A4B
  89.3 and 77.8, **12B 88.4 and 58.7**, E4B 70.0 and 54.8, E2B 63.9 and
  44.6. OmniDocBench edit distance (lower is better): 31B 0.131 and 0.201,
  **12B 0.164 and 0.408**, E4B 0.181 and 0.307. Gemma 3 27B, non-thinking
  with Pan & Scan, has InfographicVQA 70.6
- **Audio** (Tables 7–8): against Gemma 3n at the same size, CoVoST average
  BLEU 35.4 against 31.6 (E2B) and 38.2 against 34.7 (E4B). FLEURS WER
  0.090 against 0.108 and 0.075 against 0.085. Gemma 4 is worse on FLEURS
  Arabic at both sizes (0.143 against 0.131, 0.162 against 0.101). The
  encoder-free 12B (Table 8) is close to the encoder E4B on the languages
  both report, for example FLEURS English 0.063 against 0.065 and CoVoST
  ja→en 26.4 against 25.5. That comparison is the record's. The report
  presents Table 8 alone as showing that "competitive audio-text
  performance can be achieved without a dedicated audio encoder"
- **Human preference** (Table 4, Arena Text, 19 June 2026): 31B Elo 1451 ±
  8 at rank 43, 26B-A4B 1438 ± 8 at rank 61, Gemma 3 27B 1366 ± 4. The
  nearest open MoE above 31B, DeepSeek V4 Pro at 1456 ± 5, is inside the
  interval
- **Memory** (Table 3, text only, units given as Gb): bf16 to quantized,
  E2B 4.6 → 0.8, E4B 9.0 → 2.3 (mobile scheme), 12B 24.0 → 7.65, 26B-A4B
  52.0 → 16.2, 31B 64.0 → 19.2 (Q4_0). An int8 KV cache at 32k adds 0.05,
  0.14, 0.28, 0.28 and 1.10. E2B and E4B's bf16 figures are twice their
  effective parameter counts, so the per-layer embedding table is not in
  them
- **Encoder QAT** (§2.5): the 150M vision encoder at W8A8 goes from 400 MB
  to 200 MB of forward-pass memory, with 44% lower latency than Gemma 3n
  "on newer hardware". The audio encoder goes from 390 MB (Gemma 3n) to 87
  MB, through a 55% parameter cut (680M to 305M) and quantization
  together

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | p-RoPE, keys reused as values and KV sharing reduce the global KV cache "by up to 37.5%" | weak | Stated in §1 and §2, with no arithmetic and no measurement. The record reconstructs 37.5% from tying values to keys when a quarter of each key is rotated: 1.25 stored vectors per token instead of 2. That accounts for K = V and p-RoPE only, not cross-layer sharing |
| C2 | These changes cost little or no quality | unsupported | No model without them is trained. The comparison is with Gemma 3 27B |
| C3 | An encoder-free 12B, with linear patch and audio-frame projections, is competitive on vision and audio | weak | Tables 6, 8 and 12: one model, no encoder-equipped 12B. Close to E4B on audio, between E4B and 26B on vision at full budget, and the worst document scores of any model at 280 tokens |
| C4 | Dropping the encoders reduces "memory fragmentation" | unsupported | §1. Not measured |
| C5 | The MTP drafter improves decoding speed | unsupported | §2.6. No acceptance rate, draft length or speedup. Its design is shown in Figure 1 |
| C6 | Clustered top-k output projection in the E2B and E4B drafters keeps "a similar acceptance rate" | unsupported | §2.6. No number |
| C7 | QAT reduces memory "with minimal impact on quality" | memory strong, quality unsupported | Table 3 measures memory. No quantized model is evaluated anywhere in the report |
| C8 | The new audio encoder improves on Gemma 3n's despite being 78% smaller on disk | weak | Table 7 compares whole models. The backbone changed too. Gemma 4 is worse on FLEURS Arabic |
| C9 | E2B "roughly matches" Gemma 3 27B "with 10x less parameters" | weak | Table 5. Thinking against non-thinking. Behind on MMLU Pro, MMMLU and Tau2 airline. The 10× counts effective parameters; all-in, E2B is about 5B |
| C10 | Gemma 4 31B is the top dense open model on Arena Text | strong, as of 19 June 2026 | Table 4, with intervals |
| C11 | Adding data for attribution, hedging and refusal improves factuality without hurting other metrics | unsupported | §3. No number |

## Method

**Architecture** (§2). Local sliding-window and global attention at 5:1,
4:1 in E2B. Local layers: RoPE, base 10k. Global layers: p-RoPE with
p = 0.25 (a quarter of the rotary frequencies kept), base 1M. In the
global layers of 12B, 26B-A4B and 31B, "values = keys": no separate value
projection or value cache. In E2B and E4B, the KV cache is shared across
layers at 20/35 and 18/42. Neither the sharing pattern nor which layers
compute their own cache is given.

**Per-layer embeddings** (§2). E2B and E4B use Gemma 3n's design. The
report gives the parameter counts and nothing else about it.

**Encoder-free 12B** (§2.3). Images: 48 × 48 × 3 RGB patches, one 35M
linear map, 2D coordinate positional embeddings added, then LayerNorm.
Audio: 16kHz audio cut into 40ms frames of 640 samples, each projected to
the embedding width. No positional encoding is added to audio. Trained from
scratch, not converted from an encoder model.

**Encoder models' vision** (§2.1, Appendix). ViTs at patch 16 with axial 2D
RoPE and 2D absolute embeddings, variable aspect ratio, outputs pooled
3 × 3. The image budget is 70, 140, 280, 560 or 1,120 soft tokens, and
Algorithm 1 resizes the image to the largest grid of 48-pixel cells that
fits it.

**MTP drafter** (§2.6, Figure 1). At each step, the main model's last-layer
activation is concatenated with the next token's embedding and
down-projected. Four Transformer layers follow, three local and one global,
at width 256 (E2B, E4B) or 1,024 (26B-A4B, 31B). They cross-attend to the
main model's cached keys and values. The figure draws the attention from
the last prefilled local and global layers. The output is up-projected and
fed back for the next draft token, so the drafter is autoregressive and
needs no prefill of its own. E2B and E4B drafters score 4,096 token
clusters and take top-k from them instead of a 262k-way projection. The
paper calls this a "multi-token prediction" drafter and cites EAGLE for it.
It does not say whether the drafter trains with the backbone or after it.

**QAT** (§2.5). Two targets, chosen for llama.cpp and similar engines:
per-channel int2/int4 weights with int8 activations for mobile, and
blockwise Q4_0. A per-block scalar scale bounds activations so inference
fits fp16. The method of QAT itself (when it starts, for how long, with
what loss) is not described.

## Concepts

- **Effective parameters (E2B, E4B)** — the count without the per-layer
  embedding table (and without the encoders). 2.3B and 4.5B, against 5B
  and 8B all-in
- **values = keys** — in a global layer, the value vectors are the key
  vectors. The report's term is "re-using keys as values"
- **KV cache sharing ratio** — written 20/35 and 18/42. The record reads
  the denominator as the layer count, from the per-layer embedding widths
- **MTP drafter** — here, an autoregressive 4-layer draft model reading the
  main model's cache, not parallel multi-token heads trained as an
  auxiliary loss
- **Mobile quantization** — int2/int4 per-channel weights with int8
  activations, distinct from Q4_0

## Connections

The family's predecessors are Gemma ([LIT-tmpdxc9g](../literature.d/LIT-tmpdxc9g.md)), Gemma 2
([LIT-tmpycr7b](../literature.d/LIT-tmpycr7b.md)) and Gemma 3 ([LIT-tmp8r12e](../literature.d/LIT-tmp8r12e.md)). The local:global ratio, the
1,024-token window and the two RoPE bases are Gemma 3's. Gemma 3n ([LIT-545](../literature.d/LIT-545.md)) is
the source of the per-layer embeddings, which the report credits to it.
p-RoPE is [LIT-210](../literature.d/LIT-210.md), three of whose authors are Gemma 4 contributors.

The report cites Shazeer's multi-query attention ([LIT-024](../literature.d/LIT-024.md)) for "KV cache
sharing". Multi-query attention shares one key-value head across the
heads of a layer; what E2B and E4B do, by their ratios, is share caches
across layers. That is Cross-Layer Attention (Brandon et al., 2024,
[LIT-tmprbw04](../literature.d/LIT-tmprbw04.md)), which the report does not cite. DeepSeek-V4.1-Flash
([LIT-tmpqqtcd](../literature.d/LIT-tmpqqtcd.md)) shares the global cache across layers too, in a sparse-attention
model, and is the source of [SOTA-tmpih9oi](../practices.d/SOTA-tmpih9oi.md).

Keys reused as values are measured in Kayyam, Gopal and Lewis
([LIT-tmpzewrk](../literature.d/LIT-tmpzewrk.md)), which Gemma cites; [SOTA-tmpuxqv3](../practices.d/SOTA-tmpuxqv3.md) files the practice.

The drafter cites speculative decoding ([LIT-376](../literature.d/LIT-376.md)) and EAGLE ([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md)). It is EAGLE-shaped, taking the target's last
hidden state with the token embedding, and EAGLE-3 ([LIT-185](../literature.d/LIT-185.md)) is the
record's nearest relative. Reading the target's KV cache, rather than only
its features, is the report's own addition. It shares the name, and not
the training objective, with Gloeckle et al.'s multi-token prediction
([LIT-163](../literature.d/LIT-163.md)).

QAT cites Jacob et al. (2018), not in the record. The vision encoders are
ViTs ([LIT-587](../literature.d/LIT-587.md)). Long-context evaluation uses RULER, LOFT, GraphWalks,
MTOB and MRCR.

## Recommendations

- **R1** — In the global layers of a local–global model, tie values to
  keys. *Topic:* attention-techniques. *Status:* experimental. *Strength:*
  none from this paper. Kayyam et al. ([LIT-tmpzewrk](../literature.d/LIT-tmpzewrk.md)) measure the tying
  in every layer of 300M and 1.2B decoders with learned absolute positions
  at 2,048 context: +3.1% and +2.48% perplexity for half the cache, single
  runs. Neither the global-layer restriction nor the interaction with
  p-RoPE is tested anywhere.
  *Applies when:* the global layers dominate the cache
- **R2** — In small on-device models, share the KV cache across layers.
  *Strength:* none from this paper. The ratio is given and the pattern is
  not
- **R3** — Give the speculative drafter cross-attention to the target's KV
  cache, so it needs no prefill and can draft any length. *Strength:* none.
  A design, with no measured speedup
- **R4** — For a drafter with a large vocabulary, score token clusters
  rather than the full vocabulary. *Strength:* none. "Similar acceptance
  rate" is unquantified
- **R5** — Ship QAT checkpoints in the formats inference engines use
  (Q4_0, int4/int2 mobile). *Strength:* memory measured, quality not
- **R6** — For a multimodal model at moderate scale, consider dropping the
  vision and audio encoders for linear projections of raw patches and
  frames. *Strength:* weak, and with a measured cost at low image budgets
  (Table 12) that the report does not mention

## Bearing on the record

**[SOTA-179](../practices.d/SOTA-179.md) (truncate RoPE's low frequencies).** Its `promote_when`
asks for "a pretraining report above 2B that truncates the rotary
frequencies and says so". This report does, at 31B, with p = 0.25 on every
global layer, and the practice's "Known implementations: None" is now
wrong. Two things qualify it as evidence. It is adoption with no
comparison, and three of [LIT-210](../literature.d/LIT-210.md)'s authors are on this report. And Gemma 4
does not truncate *rather than* rescale the base: its global layers have
both p = 0.25 and base 1M. It is adoption of p-RoPE, and not of the
practice's title.

**[SOTA-153](../practices.d/SOTA-153.md) (drop positional encoding from the global layers of a
hybrid).** Gemma 4's local layers carry full RoPE and its global layers
keep a quarter of the frequencies. That is a point on the dial [SOTA-179](../practices.d/SOTA-179.md)
describes between this practice and plain RoPE. It is not an adopter of
NoPE globals, and does not change that practice's consensus count.

**[SOTA-tmpih9oi](../practices.d/SOTA-tmpih9oi.md) (share the global KV cache across groups of layers in a
sparse-attention model).** Gemma 4 E2B and E4B are a second adopter of
cross-layer KV sharing, from a second lab, in dense-attention models. That
is the case the practice's Conditions say reduces "to plain cross-layer KV
sharing, which the paper does not test". This report does not test it
either. It is adoption, it falsifies the consensus note's "no other report
that ships it", and it is no evidence for the practice's sparse-attention
specifics.

**[SOTA-109](../practices.d/SOTA-109.md) (prefer GQA) and [SOTA-147](../practices.d/SOTA-147.md) (shared latent).** Tying values to
keys is a fourth point on the entry-size axis, beside MQA, GQA and MLA.
This report gives no evidence about it. Kayyam et al. ([LIT-tmpzewrk](../literature.d/LIT-tmpzewrk.md)),
now filed, measure it at short context and find it dearer per byte of
cache than fewer key-value heads.

**[SOTA-227](../practices.d/SOTA-227.md) (draft model with accept-reject).** Adoption, one more lab
shipping drafters. [SOTA-162](../practices.d/SOTA-162.md) (auxiliary MTP heads in training): not an
adopter as far as the report says, despite the name. Its drafter is a
separate autoregressive model fed the target's state, and the report does
not say it trains as an auxiliary objective. [SOTA-229](../practices.d/SOTA-229.md) is not moved.

**[SOTA-234](../practices.d/SOTA-234.md), [SOTA-399](../practices.d/SOTA-399.md), [SOTA-160](../practices.d/SOTA-160.md) (plan quantization into training).**
Gemma 4 ships QAT checkpoints, which is adoption of quantizing with
training in the loop. But the report gives no quality figure for them and
says nothing about pretraining choices made for quantization, so it does
not meet the `promote_when` of [SOTA-399](../practices.d/SOTA-399.md) ("reporting the quantized result")
or [SOTA-160](../practices.d/SOTA-160.md). [SOTA-tmpzl9pt](../practices.d/SOTA-tmpzl9pt.md) (FP4 KV cache from QAT) is not moved:
Gemma 4's KV cache in Table 3 is int8 and nothing says it was trained for.

**[SOTA-326](../practices.d/SOTA-326.md) (n-gram embedding memory).** Its consensus note already counts
Gemma 4 E2B/E4B as adopters of token-keyed tables, and that is correct:
the report confirms per-layer embeddings in both, at 2,340M and 2,820M. It
gives no comparison, as [LIT-545](../literature.d/LIT-545.md) gave none.

**[SOTA-328](../practices.d/SOTA-328.md) (nested MatFormer models).** Not moved. The report does not
mention MatFormer or nesting. Its implementations list should not gain
Gemma 4 on the strength of this report.

**[SOTA-293](../practices.d/SOTA-293.md) (count embedding parameters).** The report is a case for it
above the tiny range. The abstract's "ranging from 2.3B" and §4.2's "10x
less parameters" use the count without the per-layer table, which is more
than half of E2B. Table 1 gives both counts, so the report does disclose
them.

**[SOTA-192](../practices.d/SOTA-192.md) (QK-norm).** One more adopter, stated without comparison.

## Limitations

- No ablation of any component, and no comparison with a model that lacks
  it. Every quality claim compares the whole model with Gemma 3 27B or
  Gemma 3n
- Thinking-mode Gemma 4 against non-thinking Gemma 3 in Tables 5 and 6.
  Table 9 is non-thinking for both
- No training token counts, optimizer settings, window size, KV head
  count or MoE configuration. "Similar to Gemma 3" substitutes for them
- The drafter has no acceptance rate, speedup or draft length
- The quantized models have no quality evaluation
- The 37.5% has no arithmetic in the paper, and §1 and §2 attribute it
  differently
- The KV sharing ratios are not explained
- The audio-encoder comparison with Gemma 3n changes encoder and backbone
  at once
- The conclusion swaps which of QAT and the drafter gives compute and
  which memory efficiency, and calls a local:global ratio inherited from
  Gemma 3 "better"
- Of this note: the extracted text interleaves columns, and §2.6's
  sentence ending "thus eliminating the need for" continues on the next
  page as "MTP prefill and supporting any draft length", read that way
  here. v1 was not compared with v2

## Open questions

- What do K = V and cross-layer sharing cost, each at matched parameters
  and tokens, on RULER and MRCR at 128k? Gemma 4 applies them to disjoint
  models, so not even the family separates them
- Why K = V in the large models and cross-layer sharing in the small ones,
  and not both?
- What speedup does the drafter give, at what acceptance rate, and how
  much of it comes from reading the target's cache?
- Is the encoder-free 12B's collapse at low image budgets a property of
  linear patch embedding (no encoder to summarize a cell), or of this
  model? An encoder-equipped 12B on the same data would settle it
- What do the QAT checkpoints score, against the bf16 models and against
  post-training quantization of the same weights?
