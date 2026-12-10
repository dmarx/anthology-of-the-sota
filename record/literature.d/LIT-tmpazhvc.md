---
status: Active
title: 'Linear Transformers Are Secretly Fast Weight Programmers'
version: 1
tags:
- attention-techniques
- model-architecture
- inference-optimization
- representation-and-encoding
date: '2026-12-09'
published: '2021-02-22'
arxiv: '2102.11174'
first_author: 'Schlag'
keywords:
- 'linear-attention'
- 'fast-weight-programmers'
- 'delta-rule'
- 'associative-memory'
- 'memory-capacity'
- 'kernel-feature-map'
- 'dpfp'
- 'deltanet'
implementations:
- 'github.com/ischlag/fast-weight-transformers'
# The update rule is a replacement for the additive write of the Linear
# Transformer, run on its CUDA kernel, with its ELU+1 map as the default phi.
extends:
- LIT-428
# The Linear Transformer is the baseline in Tables 1, 2 and 4; the standard
# Transformer is the reference in Tables 1 and 2.
compared_against:
- LIT-428
- LIT-008
summary: >-
  Schlag, Irie and Schmidhuber (2021), [ARXIV-2102.11174](https://arxiv.org/abs/2102.11174). Linear attention is
  an outer-product fast-weight memory, so with d_dot-dimensional keys it can
  store at most d_dot associations without crosstalk. The paper replaces the
  additive write with a delta rule: read the value stored under the key and
  write back a correction scaled by a learned sigmoid β. On WikiText-103,
  single runs at 40M and 90M parameters, it takes a Linear Transformer's test
  perplexity from 38.3 to 35.5 and from 33.0 to 31.5, against 34.1 and 29.6
  for a softmax Transformer. Capacity is the stated motivation, but the gain
  also appears where capacity is not exceeded. The new feature map (DPFP)
  helps at small d_dot and is no better than the Performer at d_dot = 512.
extended_by:
- LIT-Peng-2025-173
- LIT-Yang-2024-195
---
<!-- inactive-ok-file: SOTA-tmp2hhe0, SOTA-tmpbi3m6, SOTA-tmphph47, SOTA-tmphpn4b — Deferred/Proposed/Superseded; cited as related work, its status noted where it bears -->

# LIT-tmpazhvc: Linear Transformers Are Secretly Fast Weight Programmers

Schlag, Irie and Schmidhuber, IDSIA (2021; ICML 2021), [ARXIV-2102.11174](https://arxiv.org/abs/2102.11174),
submitted 22 February 2021. Read at v3 (9 June 2021), appendix included.

## Key takeaways

- **The equivalence** (§3). Drop the softmax, or replace it with a kernel
  φ(k)ᵀφ(q), and self-attention becomes W⁽ⁱ⁾ = W⁽ⁱ⁻¹⁾ + v⁽ⁱ⁾ ⊗ φ(k⁽ⁱ⁾),
  y⁽ⁱ⁾ = W⁽ⁱ⁾φ(q⁽ⁱ⁾): a fast-weight matrix written by outer products, the
  Fast Weight Programmer of Schmidhuber (1991–1993), up to the normalising
  denominator. This is a derivation, not a result. The RNN form was already
  in the Linear Transformer paper, and the paper says Ba et al. (2016) had
  pointed out the relation to attention
- **The capacity limit** (§4.1). Retrieval by matrix product is clean only
  for orthogonal keys, and a d_dot-dimensional space holds at most d_dot of
  them. A sequence longer than d_dot therefore puts the memory in
  "overcapacity". The argument is informal, with a pointer to Smolensky's
  tensor-product theorems
- **The delta rule** (§4.2, Eqs. 20–25). Read v̄ = W⁽ⁱ⁻¹⁾φ(k), compute
  β = σ(W_β x), write W⁽ⁱ⁾ = W⁽ⁱ⁻¹⁾ + β(v − v̄) ⊗ φ(k). The model corrects the
  value stored under the current key instead of adding a second one. β is
  the "dynamic learning rate", with one extra row of weights per layer.
  Keys and queries are divided by the sum of their components (*sum
  normalisation*), and without it the language models "diverged"
- **What the delta rule leaves alone** (Appendix B). With two orthonormal
  keys and an update along the second, the delta rule changes only the
  second association. Peng et al.'s gated rule, W ← (1 − β)W + βv ⊗ k,
  shrinks the first by (1 − β) too. This is a two-association illustration
  with φ omitted. No experiment compares the two rules
- **Capacity on a toy task** (§6.1.1, Figure 2). Retrieve one of S one-hot
  values after S key-value pairs, d_key = 64. The Linear Transformer starts
  to fail near 60 associations, DPFP-1, -2 and -3 near their capacities of
  128, 256 and 384, and FAVOR+ never reaches zero loss at 64, 128 or 512
  random features. Softmax struggles past about 500. One model per point
- **Update rules on a toy task** (§6.1.2, Figure 3, Appendix D.2). Keys
  re-assigned within a sequence of 40 with 20 keys, inside DPFP-1's
  capacity. The delta rule reaches near-zero loss, the sum rule fails, and
  two variants of the authors' earlier rule plateau above it. FAVOR+ with
  the delta rule gave NaN
- **Language modelling** (§6.3, Table 2). WikiText-103, 16 layers, 8 heads,
  context 256 (small, D = 128, 40M) or 384 (medium, D = 256, 90M). Test
  perplexity, sum rule against delta rule: Linear Transformer 38.3 → 35.5
  and 33.0 → 31.5, Performer 39.6 → 37.2 and 33.8 → 31.8. The softmax
  Transformer is 34.1 and 29.6. The delta rule adds 16K and 33K parameters.
  At medium the delta rule closes about half the gap to softmax and does not
  close it
- **Not only an overcapacity effect** (Appendix D.3, Table 5). At d_dot =
  256, which the paper says is not overcapacity, the delta rule still
  improves the Performer (38.8 → 37.0) and DPFP (38.8 → 35.0). Doubling
  d_dot "was not beneficial". The authors suggest language modelling "might
  be less affected by the capacity issue" than exact retrieval
- **Two normalisations** (Table 3, medium, delta rule). Removing the
  attention denominator and the absolute positional encoding gives the best
  test perplexity, 31.1, against 32.1 with both. The four cells span one
  point, one run each
- **Unbounded context** (Table 4). Carry the fast weights across training
  segments and evaluate without truncation. The Delta Net reaches 29.4 test
  with a 0.13M-float state. The Linear Transformer with the sum rule
  exceeds 260, and over 1600 if its denominator is removed as well. A
  Transformer-XL reaches 65.5 at the same state size, 30.1 at 1.05M and 27.4
  at 2.10M
- **Cost** (§6.3). 63K words/s and 14 GB with the delta rule, against 66K
  and 13 GB without, in the small setting with custom CUDA kernels. The
  sequential kernel is why the method stayed at this scale
- **DPFP** (§5.4, Table 1). A deterministic, parameter-free map that
  multiplies pairs of rectified components, giving d_dot = 2·d_key·ν. On
  WMT14 En–De, Transformer "big", one run per cell, test BLEU: Linear
  Transformer 26.8 (d_dot = 64), DPFP 26.9 and 27.1 (256, 512), Performer
  25.3 and 27.7, standard Transformer 27.7. DPFP leads only at d_dot = 256.
  The delta rule is not tested on translation

## Standing in the anthology

**Filed as the origin of the record's delta-rule line, which until now
began one step later.** The update rule that DeltaNet names is introduced
here. [LIT-195](LIT-195.md) made it parallel over sequence length and trained it at 1.3B.
[LIT-137](LIT-137.md) added Mamba2's decay gate, and that gated delta rule is [SOTA-135](../practices.d/SOTA-135.md).
KDA ([LIT-133](LIT-133.md)), Gated DeltaNet-2 ([LIT-802](LIT-802.md)), Erase-then-Delta ([LIT-177](LIT-177.md)) and
RWKV-7's generalised rule ([LIT-173](LIT-173.md)) change how it forgets or where it erases.
Each keeps a read-then-correct write descended from Eq. 24. The record
described the lineage as starting at "DeltaNet". It is the [DP-007](../../docs/design-principles.md#dp-7) gap that
[LIT-428](LIT-428.md) was filed to close, one step further on: agreement has no author,
so the step everybody assumes went unfiled. Read in full: [NOTE-tmppxydu](../notes.d/NOTE-tmppxydu.md).

**It extends [LIT-428](LIT-428.md) and measures against it.** It extends [LIT-428](LIT-428.md) because
it keeps the Linear Transformer's architecture, its ELU+1 map and its CUDA
kernel, and changes only how the state is written. The comparison with
[LIT-428](LIT-428.md) is the paper's main one. Its Linear Transformer is the sum-rule
baseline in Table 2 (38.3 and 33.0 test perplexity, against 35.5 and 31.5 with
the delta rule) and the model that breaks above 260 when its state is
carried across segments in Table 4. The softmax Transformer of [LIT-008](LIT-008.md) is
the reference it compares with in Tables 1 and 2. In the "big"
configuration on WMT14 it scores 27.7 BLEU, which only the Performer at
d_dot = 512 matches. On WikiText-103 it stays ahead of every linear model,
29.6 at 90M against the Delta Net's 31.5.

**The evidence is small and single** ([DP-005](../../docs/design-principles.md#dp-5), [DP-010](../../docs/design-principles.md#dp-10)). Two model sizes,
40M and 90M, one dataset, one run per cell, no seeds or error bars. Within
that, the delta-rule comparison is controlled: same architecture, recipe and
parameter count up to the 16K or 33K of β. Every later claim about the delta
rule at scale rests on [LIT-195](LIT-195.md), [LIT-137](LIT-137.md) and [LIT-799](LIT-799.md), not on this paper.

**The motivation and the evidence point different ways** ([DP-010](../../docs/design-principles.md#dp-10)). The
abstract and §4.1 motivate the delta rule by overcapacity. Appendix D.3
then shows the gain where capacity is not exceeded, and that more capacity
does not help on language modelling. What the experiments support is that
the delta rule beats the additive write at this scale. They do not support
the claim that it does so because of capacity.

**Appendix B argues against the gate the record recommends.** It shows a
global decay damaging an unrelated association, which is the mechanism
[SOTA-135](../practices.d/SOTA-135.md) adds back. This is not a contradiction. The argument is two
orthonormal keys and no experiment, and [LIT-137](LIT-137.md) later measured the gated
rule beating the ungated one at 1.3B. It is, however, the source of the
sentence the record repeats, that the delta rule overwrites one association
"without disturbing the others". That holds for keys orthogonal to the
current one, which is the case Appendix B assumes.

**Its normalisation choices are filed as [SOTA-tmp2hhe0](../practices.d/SOTA-tmp2hhe0.md)**, which takes from
§4.2 and §6.3 that the keys must be normalised (the language models
diverged otherwise) and from Tables 3 and 4 that the output denominator
can go, and replaces its sum normalisation with [LIT-195](LIT-195.md)'s L2 form.

**Its unbounded-context run is the source of [SOTA-tmphph47](../practices.d/SOTA-tmphph47.md)**, filed
`Deferred`: carry a recurrent state across training segments when it will
be carried at inference. The paper states the principle and follows it in
Table 4, but its one run changes training and evaluation together.

**Its capacity experiment and DPFP map are filed as [SOTA-tmphpn4b](../practices.d/SOTA-tmphpn4b.md)**,
`Deferred` and scoped to exact retrieval, because Figure 2's failures at
each map's feature dimension are not matched by any perplexity gain in
Table 5.

**Its Appendix B is filed as [SOTA-tmpbi3m6](../practices.d/SOTA-tmpbi3m6.md), `Superseded` by [SOTA-135](../practices.d/SOTA-135.md)**:
the plain delta rule preferred to a decay gate, an argument from two
orthonormal keys that [LIT-137](LIT-137.md) later outweighed at 1.3B, though its pass-key
results bear out the retention cost the appendix describes.
