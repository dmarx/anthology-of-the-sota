---
number: 425
status: Read
formerly:
- NOTE-tmp0ij08
paper: LIT-884
title: 'Do Transformers Need Three Projections? Systematic Study of QKV Variants'
version: 1
date: '2026-12-09'
summary: >-
  Keys reused as values halve the KV cache for +3.1% validation perplexity
  at 300M and +2.48% at 1.2B, in decoders with learned absolute positions
  at 2,048 context, 10B tokens, one run per arm. MQA in the same tables has
  a smaller cache and lower perplexity; K=V on top of GQA or MQA halves the
  cache again for about 3%. RoPE, long context and Gemma's global-layers-only
  use are untested. Read in full at arXiv v3, appendix included.
---

<!-- pattern-ok-file: retired-citations SOTA-023 — Superseded, named as the predecessor this paper is measured against -->
<!-- pattern-ok-file: retired-citations SOTA-024 — Superseded, named as the predecessor this paper is measured against -->
<!-- pattern-ok-file: retired-citations SOTA-179 — Proposed, named as a practice this paper bears on -->
<!-- pattern-ok-file: retired-citations SOTA-462 — Proposed, named as a practice this paper bears on -->
# NOTE-425: Do Transformers Need Three Projections? Systematic Study of QKV Variants

Read in full from the arXiv v3 PDF (12 August 2026) as extracted text:
six sections, references and Appendices A.1 to A.6. The language-model
sections of v1 (1 June 2026), the version Gemma 4 could have cited, were
compared against v3 and carry the same numbers, setup and explanation.
v3 adds a sentence to the limitations ("we do not claim that K=V is
universally optimal") and softens the abstract's "We show" to "Results
indicate"; its synthetic and vision tables differ from v1's, which were
images in v1 and were not compared value by value. The plots in Figures
1, 7 to 11 were not inspected; their captions are recorded where they
carry numbers.

## Contribution

A side-by-side test of the three ways to tie attention's projections,
across synthetic sequence tasks, small vision tasks and language-model
pretraining at 300M and 1.2B, with GQA and MQA trained beside them and
stacked with the tying. What is new for language models is a measured
price for reusing keys as values: about 2.5–3% validation perplexity for
half the KV cache, at short context.

## Key insight

**Values can be the keys, but queries cannot be the keys.** Tying K to V
leaves the score matrix QKᵀ asymmetric and costs a few percent of
perplexity. Tying Q to K makes the scores symmetric, saves no cache, and
costs more. The paper's own tables add the part it does not stress: in
its setting, giving up key-value heads is a cheaper way to shrink the
cache than giving up the value projection, and the tying is worth having
only once heads are already as few as the model can afford.

## Assumptions

- Decoder-only GPT-style models: 300M (20 layers, d = 1024, 16 heads of
  64) and 1.2B (22 layers, d = 2048, 32 heads of 64), GELU MLPs, pre-norm
  LayerNorm, tied embeddings, GPT-2 tokenizer, residual dropout 0.1
  (Appendix A.5)
- **Learned absolute position embeddings, maximum length 2,048.** There is
  no RoPE, partial or otherwise, so a key used as a value carries no
  rotation. Evaluation stops at 2,048
- About 10B SlimPajama tokens for both sizes: 4,238 steps at 300M and
  8,475 at 1.2B, so the batch differs between scales. AdamW (0.9, 0.95),
  weight decay 0.1, 1,000-step warm-up to a peak of 6 × 10⁻⁵, cosine to
  6 × 10⁻⁶, the same for every arm and not tuned per arm
- K=V is applied in every layer. No layer is exempt, and there is no
  local–global or sliding-window layout
- Arms are not parameter-matched: tying removes a quarter of the attention
  parameters (305.5M → 284.5M at 300M, 1,215M → 1,123M at 1.2B)
- One number per arm in every language-model table. No seeds, variance or
  significance tests are reported. Synthetic tasks average three runs per
  configuration across a configuration grid; TinyImageNet is one run each

## Key results

- **300M** (Table 4, validation perplexity): QKV 5.11; K=V 5.27 (+3.1%,
  cache −50%); Q=K≠V 5.36 (+4.9%, cache unchanged); Q=K=V 6.41 (+25.4%);
  GQA-4 5.15 (+0.7%, −75%); MQA 5.19 (+1.5%, −93.8%); K=V on GQA-4 5.32
  (−87.5%); K=V on MQA 5.36 (−96.9%). The paper prints +3.9% and +4.8% for
  the last two; 5.32/5.11 and 5.36/5.11 give 4.1% and 4.9%
- **1.2B** (Table 9): QKV 5.004; K=V 5.128 (+2.48%); GQA-8 5.030 (+0.52%);
  MQA 5.057 (+1.06%); K=V on GQA-8 5.158 (+3.08%); K=V on MQA 5.212
  (+4.16%). Cache at 32k per sequence 5,900 MB for QKV, 2,950 for K=V, 176
  for MQA, 88 for K=V on MQA
- **Downstream** (Table 11, 1.2B, 5-shot): averages 36.40 QKV, 35.99 K=V,
  35.86 GQA-8, 36.37 MQA, 36.72 K=V on GQA-8, 34.38 K=V on MQA. All rows
  are near chance on every task (HellaSwag 25–26, WinoGrande 48–51)
- **Length** (Table 16, 1.2B, truncated inputs): K=V +5.4%, +3.7%, +2.2% at
  512, 1,024, 2,048. MQA comes out better than QKV here (−1.1% at 2,048)
  against +1.06% in Table 9, which the paper puts down to the truncation
  method. K=V on MQA "was unstable on this evaluation subset" and is
  omitted
- **Inference** (Tables 14, 15, one A100, bf16, 1.2B): K=V −6.5% to −6.9%
  peak memory and +4.4% to +5.3% decode tokens per second against QKV;
  K=V on MQA −12.8% to −13.6% and +11.7% to +13.2%. At 128 + 128 tokens
  the cache is a small part of memory, as the paper says
- **Throughput in training** (Table 4): 423k tokens/s for QKV, 427k for
  K=V
- **Projection similarity** (§5): in trained QKV models, W_K and W_V have
  cosine similarity 0.73, W_Q 0.42 with W_K and 0.31 with W_V, and
  effective ranks 687 (K) and 702 (V) of 1,024. Which model, which layers
  and how the cosine is taken are not given
- **Vision** (Table 3): average over MNIST, FashionMNIST, CIFAR-10,
  CIFAR-100 and set anomaly detection 0.758 QKV, 0.759 K=V, 0.766 Q=K≠V.
  TinyImageNet, one run per arm: QKV 0.331, K=V 0.334, Q=K=V 0.381
- **Synthetic** (Table 2): average accuracy 0.758 QKV, 0.751 K=V, 0.724
  Q=K≠V, 0.651 Q=K=V, 0.761 Q=K≠V with the 2D encoding. The gaps are on
  Reverse and Swap

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Reusing keys as values halves the KV cache for about 3% perplexity in language modelling | moderate at this scale | Tables 4 and 9: one run per arm at 300M and 1.2B, 10B tokens, 2,048 context, learned absolute positions. The halving is by construction |
| C2 | K=V is the "default replacement for QKV" (Table 17) | contradicted by its own data | MQA and GQA have smaller caches for less perplexity at both scales (Tables 4, 9) |
| C3 | Projection sharing and head sharing are "strictly complementary" | moderate that they stack, weak that stacking is worth it | K=V on GQA or MQA halves the cache again for about 3% (Tables 4, 9). K=V on GQA-4 is beaten by MQA alone on both axes |
| C4 | The perplexity gap does not reach downstream tasks | unsupported | Table 11: every model is at or near chance, so no gap could show |
| C5 | K=V's quality cost shrinks with scale | weak | Two points, +3.1% then +2.48%, single runs, with the batch also changing |
| C6 | The quality cost does not grow with sequence length | weak | Table 16 stops at the training length of 2,048, on truncated inputs the paper calls not comparable |
| C7 | K=V works because keys and values share a representational space and attention is low-rank | weak | §5: one cosine and two effective ranks from trained QKV models, method unstated. The paper calls its explanation "empirical rather than formal" (§6) |
| C8 | Q=K fails in language modelling because it breaks attention directionality | weak | §5. §3.1 says the causal mask "already enforces asymmetry", the reason the 2D encoding was not tried there. The +4.9% is measured; the reason is not |
| C9 | The cache saving gives 2× context, 2× throughput and 40–50% lower serving cost | computed, not measured | §3.3, §4.3.3. Measured on one A100 at 256 tokens: 6.5–6.9% peak memory and 4.4–5.3% throughput (Tables 14, 15). "Fully realized" in vLLM is asserted |
| C10 | Shared-projection attention suits non-causal tasks such as image classification | moderate for small images | Table 3, averaged over a small grid. TinyImageNet is one run per arm |

## Concepts

- **Projection sharing** — tying two or three of W_Q, W_K, W_V to one
  matrix, as opposed to head sharing, which reduces the number of
  key-value heads
- **Q≠K=V** — the value projection is removed and attention returns a
  weighted sum of keys: A = softmax(αQKᵀ)K. Only K is cached. Gemma 4's
  "values = keys"
- **Q=K≠V** — the query projection is removed; scores are KKᵀ, symmetric
  before masking. The first author's 2023 "KV transformer"
- **Q-GQA-g, Q-MQA** — K=V applied within each of g key-value groups, or
  to MQA's single key-value head. Cache reduction 1 − g/2H
- **(X)+** — a fixed 2D sinusoidal encoding P ∈ ℝ^{n×n×m} added to the
  broadcast score map and reduced by a 1×1 convolution, to break the
  symmetry of Q=K. Used on vision and synthetic tasks only

## Connections

The comparison arms are GQA ([LIT-100](../literature.d/LIT-100.md)) and MQA ([LIT-024](../literature.d/LIT-024.md)), trained from
scratch beside the tied variants and stacked with them. Multi-head latent
attention (DeepSeek-V2, [LIT-174](../literature.d/LIT-174.md)) is discussed as the other way to make one
cached object serve as key and value, and not trained. Cross-Layer
Attention ([LIT-880](../literature.d/LIT-880.md)) shrinks the cache along depth and is not cited;
it is the record's nearest study in design, and the one that ran the
equal-cache comparison against fewer heads that this paper's tables only
allow a reader to reconstruct. The paper frames K=V as weight tying after
Press and Wolf, not in the record. He and Hofmann's simplified transformer
blocks, which remove the value and output projections, are cited for the
claim that V matters less than assumed, and are not in the record either.
Gemma 4 ([LIT-864](../literature.d/LIT-864.md)) cites this paper for its global-layer key-value
tying. p-RoPE ([LIT-210](../literature.d/LIT-210.md)), which Gemma pairs with the tying, is not
discussed.

## Recommendations

- **R1** — Where a model already has as few key-value heads as it can
  afford, tie values to keys to halve the cache again. *Topic:*
  attention-techniques. *Status:* experimental. *Strength:* moderate at
  300M–1.2B, 2,048 context, learned positions (C1, C3). *Applies when:*
  head reduction is exhausted, and the cost is about 3% perplexity
- **R2** — Before tying values to keys, reduce key-value heads. *Strength:*
  moderate, from the paper's own tables against its own recommendation
  (C2)
- **R3** — Do not tie queries to keys in a causal language model; it costs
  more than K=V and saves no cache. *Strength:* moderate (Table 4, +4.9%)
- **R4** — Measure a cache-reduction claim at a context where the cache
  dominates memory. *Strength:* not from this paper; it is what C9 lacks

## Bearing on the record

**[LIT-864](../literature.d/LIT-864.md) (Gemma 4) and its reading [NOTE-427](NOTE-427.md).** The reading's
R1 says the evidence for tying values to keys in global layers, "if any,
is in Kayyam et al." It is here, and it is evidence for a different
configuration: all layers, no rotary encoding, 2,048 tokens, single runs
at up to 1.2B. Nothing in the paper speaks to the three things that make
Gemma's use distinctive. With RoPE applied to keys, a key cannot be reused
as a value without either rotating the values or caching the unrotated
key, and the record's reconstruction of Gemma's 37.5% ([NOTE-427](NOTE-427.md) C1)
depends on exactly that; the paper has no RoPE and no 37.5%. The paper
applies the tying in every layer and never tests a subset; the nearest it
comes is a sentence suggesting projection sharing for self-attention but
not cross-attention in encoder-decoders (§3.4), untested. And it stops at
2,048 tokens, where Gemma's global layers exist for long context. So a
practice "reuse keys as values in global attention layers" can cite this
paper for the price of the tying in a short-context dense decoder, and
must cite Gemma for the global-layer restriction as adoption, not evidence
([DP-005](../../docs/design-principles.md#dp-5)).

**[SOTA-109](../practices.d/SOTA-109.md) (Prefer GQA to MQA or MHA).** Evidence, consistent. GQA costs
+0.7% (300M, GQA-4) and +0.52% (1.2B, GQA-8) against multi-head attention
from scratch, MQA +1.5% and +1.06%. Single runs, learned positions. It
does not touch [SOTA-109](../practices.d/SOTA-109.md)'s long-context condition ([LIT-801](../literature.d/LIT-801.md)), since nothing
here exceeds 2,048. It does sharpen the order of operations for any
practice built on K=V: in this paper's data, K=V comes after GQA, not
instead of it.

**[SOTA-147](../practices.d/SOTA-147.md) (MLA) and [SOTA-462](../practices.d/SOTA-462.md) (Cross-Layer Attention).** Neither is
moved. MLA is discussed and not trained. CLA is a third axis, and its
source ([LIT-880](../literature.d/LIT-880.md)) compares at equal cache against a smaller-head MQA,
which is the comparison this paper would need to support Table 17. A
reader can assemble it from Tables 4 and 9 and K=V loses it.

**[SOTA-179](../practices.d/SOTA-179.md) and [LIT-210](../literature.d/LIT-210.md) (p-RoPE).** Not moved. The paper has no rotary
encoding, so it says nothing about how tying interacts with which
frequencies are rotated.

**[SOTA-023](../practices.d/SOTA-023.md), [SOTA-024](../practices.d/SOTA-024.md).** Superseded practices recommending MQA. This
paper's MQA at 1.2B is within about 1% of MHA perplexity, which is not a
reason to revisit them: [SOTA-109](../practices.d/SOTA-109.md)'s preference for GQA stands on the same
tables.

## Limitations

- One run per language-model arm, no variance, no seeds
- Two scales, both at about 10B tokens; the step count doubles between
  them, so scale and batch change together
- Learned absolute positions only. No RoPE, no long context, no length
  extrapolation (the authors say so in §6)
- Every layer tied alike; no selective or local–global use
- One learning rate for every arm, and an unusually low peak (6 × 10⁻⁵).
  CLA ([LIT-880](../literature.d/LIT-880.md)) found that cache-reducing arms needed their own
  learning rate
- Not parameter-matched
- Downstream evaluation is at chance and cannot separate the arms
- The absolute perplexities (5.0–5.3) are far below what the record's
  other SlimPajama decoders report at 1B (12–13 in [LIT-880](../literature.d/LIT-880.md)). The
  paper does not explain the evaluation that produces them
- Small arithmetic and labelling slips: the +3.9% and +4.8% for the
  stacked 300M arms, and Table 11 labelling 1.2B MQA with the 300M cache
  reduction (93.8% rather than 96.9%)
- Of this note: the plots were not inspected, and v1's synthetic and
  vision tables were not compared with v3's

## Open questions

- With RoPE on the keys, what does K=V cost, and does it matter whether
  the cached key is rotated before reuse as a value?
- Does tying values to keys in global layers only, under a local–global
  layout at long context, cost less than tying everywhere?
- At equal cache, does K=V on GQA-2g beat GQA-g? This paper's 300M arms
  say no at g = 4 (5.32 against MQA's 5.19 at a smaller cache), but the
  equal-cache arm was not trained
- Does K=V help where fewer key-value heads hurt, in long-context
  extension ([LIT-801](../literature.d/LIT-801.md))? It halves the cache without removing heads
