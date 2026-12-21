---
number: 581
status: Proposed
formerly:
- SOTA-tmppqpsv
promote_when: >-
  A comparison above 1.5B parameters, ideally by a group other than the
  proposers, of compressed-latent attention with grouped key-value heads
  against GQA and MLA at matched parameters, matched KV cache and matched
  data and tokens, with more than one seed, reporting loss, downstream
  scores, long-context retrieval at the trained length, and measured
  prefill and decode latency end to end. The authors name scale as the
  test (§V). What would not satisfy it: a model that ships the design,
  such as ZAYA1-8B (LIT-867), without an ablation against an alternative
  attention; or kernel timings of the attention operation alone.
consensus: unreplicated
consensus_note: >-
  One group, one paper (LIT-878), one run per arm, at 1B dense and 1.5B
  MoE. Its MoE comparison with baselines is plots without numbers, and
  saved attention parameters went to larger experts. The same group ships
  it in ZAYA1-8B (LIT-867), which is adoption (DP-005).
title: 'Run attention inside a compressed latent: down-project queries, keys and values, convolve queries and keys along the sequence, and share key-value heads within the latent'
version: 1
tags:
- attention-techniques
- model-architecture
- inference-optimization
- systems-optimization
date: '2026-12-10'
source:
# LIT-878 (Compressed Convolutional Attention) holds the comparison with
# MHA, GQA and MLA at 1B (Table III), the ablation of the convolutions
# (Tables IV and V) and the kernel timings (§IV, Appendix D).
- LIT-878
introduced_by:
- LIT-878
compared_against:
# The two existing answers to shrinking the KV cache: share key-value heads
# (SOTA-109) or cache one low-rank latent (SOTA-147). LIT-878 trains both
# beside its own design at matched parameters and cache.
- SOTA-109
- SOTA-147
implementations:
- ZAYA1-8B (CCGQA, 8 query heads and 2 KV heads)
summary: >-
  Figliolia et al. (2025), [LIT-878](../literature.d/LIT-878.md). Project queries, keys and values down
  to a latent of width E/C and attend there, so attention FLOPs, KV cache
  and attention parameters all fall by C; two short causal convolutions
  on the latent queries and keys recover most of the quality compression
  costs, and grouped key-value heads inside the latent (CCGQA) add more
  cache saving. At 1B dense, 300B tokens, cache at 1/4 of MHA's: loss
  2.286 against 2.297 for GQA and MHA and 2.321 for MLA. Plain latent
  attention without the head-sharing beat only MLA. One run per arm.
---
<!-- pattern-ok-file: retired-citations SOTA-462 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-581: Run attention inside a compressed latent: down-project queries, keys and values, convolve queries and keys along the sequence, and share key-value heads within the latent

## What to do

The recipe is [LIT-878](../literature.d/LIT-878.md)'s CCGQA (§II.B, Eqs. 7–11):

1. Project the hidden state x of width E down to latents for queries,
   keys and values, of width E/C1 for queries and E/C2 for keys and
   values, with C1 ≤ C2. Never project back up before attention.
2. Concatenate the latent queries and keys and pass them through a
   depth-wise **causal convolution along the sequence**, then a grouped
   convolution mixing sequence and channels within each head.
3. Add the mean of the pre-convolution queries and keys back to both
   ("q-k-mean"), and build half the value heads from the previous token
   ("value-shift").
4. L2-normalize queries and keys, scale keys by a learnable temperature,
   apply RoPE inside the latent, and run ordinary attention there, with
   key-value heads shared in groups as in GQA.
5. Project the attention output back to width E.

## Why

**It is the only design in the record that shrinks attention compute as
well as the cache.** GQA ([SOTA-109](SOTA-109.md)) shares key-value heads and MLA
([SOTA-147](SOTA-147.md)) caches one low-rank latent, but both attend at full width, so
their training and prefill attention FLOPs are about MHA's; [LIT-878](../literature.d/LIT-878.md)'s
Table II counts MLA's as slightly higher because of its up-projections.
Attending in a latent of width E/C divides attention FLOPs, cache and
attention parameters by C. Those reductions are counted, not measured.

**At matched parameters and cache it beat both.** [LIT-878](../literature.d/LIT-878.md)'s Table III
trains five 1B dense models on 300B tokens of Zyda-2, all but MHA with a
KV cache 1/4 of MHA's, one run each:

| attention | validation loss | five-benchmark average |
|---|---|---|
| MHA (full cache) | 2.297 | 58.2 |
| GQA | 2.297 | 57.2 |
| MLA | 2.321 | 58.2 |
| CCA (latent, no head sharing) | 2.307 | 57.0 |
| CCGQA | 2.286 | 58.6 |

CCGQA is best on both columns, by 0.011 loss over GQA and 0.035 over MLA.
Plain CCA, the paper's title method, beats only MLA on loss and has the
lowest benchmark average, which is why this practice takes the grouped
form. In the MoE (1.5B total, about 300–350M active, 50B tokens) the text
says CCA at 4× and CCGQA at 8× KV compression reach lower loss than GQA
and MLA at 4×; the values exist only in Figures 4 and 9.

**The convolutions are what make the compression work.** The ablation
holds the latent attention fixed and varies what is done to it ([LIT-878](../literature.d/LIT-878.md),
Tables IV and V, one run each):

| setting | dense loss / average | MoE loss |
|---|---|---|
| no convolution | 2.330 / 56.1 | 2.280 |
| one convolution | 2.327 / 55.4 | 2.264 |
| two convolutions | 2.319 / 56.6 | 2.252 |
| + value-shift | 2.317 / 56.1 | 2.248 |
| + q-k-mean | 2.315 / 57.0 | 2.241 |

Two convolutions take 0.011 off the dense loss and 0.028 off the MoE
loss; the two smaller additions take a further 0.004 and 0.011. One
convolution alone lowers the dense benchmark average, and so does
value-shift alone. Nothing tests the convolutions on attention that is not
compressed, so the instruction to convolve compressed queries and keys is
part of this recipe, not a separate one.

**It is faster where the arithmetic says it should be.** On one H100,
the attention operation at 16K tokens with C = 4 ran prefill 1.6–1.7×
faster than MHA, 1.3–1.4× faster than GQA-8 and 1.3–1.5× faster than MLA
([LIT-878](../literature.d/LIT-878.md), §IV, Appendix D); backward 1.2–1.3× faster than MHA. The
theoretical factor is 4; the authors put the gap down to fixed overheads
that shrink with sequence length.

## Conditions

- **Small and single-run.** Every quality number is at 1.5B parameters or
  below, one run per arm. The dense gaps (0.011 loss, 1–2 benchmark
  points) are the size seed noise often is at this scale. The authors'
  own hypothesis is that the convolutions' inductive bias "may mean that
  CCA outperforms at small scales while the benefits lessen at larger
  scales" (§V).
- **The dense CCGQA configuration is stated three ways**: cache matched
  at 4× (§III.A), cache at 8× (Figure 9 caption) and FLOPs matched to GQA
  and MHA (Figure 3 caption). Its query compression is not given. The
  full CCA configuration's loss is 2.307 in Table III and 2.315 in Table
  IV, with identical benchmark scores.
- **The MoE comparison is confounded.** Comparisons are parameter-matched
  by design (§II.C), and in the MoE the attention parameters CCA saves go
  to larger experts (§III.B).
- **Decode is not measured.** Neither decode latency nor the cache in use
  is measured; the paper defers both to follow-up work. CCGQA's
  arithmetic intensity at decode is GQA's, where MLA's in its MQA mode is
  about twice the head count (Appendix B), so the decode trade against MLA
  is an open question, not a win.
- **Kernel timings only.** One attention operation on one GPU against MHA,
  GQA and MLA implementations the paper does not describe; no end-to-end
  training or serving throughput.
- **No long context.** The training context length is not stated and
  nothing is evaluated at length, where [SOTA-109](SOTA-109.md)'s long-context condition
  (fewer key-value heads extend worse) would apply to the grouped heads
  here too.

## Relation to the record

[SOTA-109](SOTA-109.md) and [SOTA-147](SOTA-147.md) are the two answers this one is set beside.
[LIT-878](../literature.d/LIT-878.md)'s Table III is also the record's only comparison of MLA with GQA
at matched parameters and cache, and there MLA had the higher loss and
the higher benchmark average; that bears on [SOTA-147](SOTA-147.md) at small scale. The
cross-layer axis ([SOTA-462](SOTA-462.md)) and sequence-axis sparsity ([SOTA-138](SOTA-138.md)) are
orthogonal to this, and [LIT-878](../literature.d/LIT-878.md) combines with neither.

## Source

Figliolia, Alonso, Iyer, Anthony and Millidge (2025), [LIT-878](../literature.d/LIT-878.md) —
Compressed Convolutional Attention: Efficient Attention in a Compressed
Latent Space, §II–IV, Tables II–V, Appendices B and D. Read as [NOTE-432](../notes.d/NOTE-432.md).

## Known implementations

- ZAYA1-8B ([LIT-867](../literature.d/LIT-867.md)): CCGQA with 2 KV heads for 8 query heads
