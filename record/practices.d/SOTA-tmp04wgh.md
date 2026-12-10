---
status: Proposed
promote_when: >-
  A second group training Soft-MTP against standard MTP under one recipe,
  with more than one seed per arm, either above 1.2B parameters or at the
  weights adopters use (λ about 0.3 to 0.1, K = 1), and reporting
  next-token loss and draft acceptance. What would not satisfy it: another
  single-run comparison from the method's author, more gradient-SNR
  diagnostics, or a Soft-MTP model compared only against a next-token
  baseline, which says nothing about which MTP gradient to keep.
consensus: unreplicated
consensus_note: >-
  One paper, one author, one run per arm (LIT-tmp0vi0r). The comparison is
  controlled (same data, steps, optimizer and heads, four dense sizes from
  167M to 1.2B) and every headline metric moves the same way, but most of
  the gaps are of a size a second seed could reverse. No adopter, and no
  outside replication, in the record.
title: 'With MTP heads that share the output head, train the heads and trunk on the self-distillation part of the MTP gradient only (Soft-MTP)'
version: 1
tags:
- training-optimization
- inference-optimization
date: '2026-12-10'
source:
# LIT-tmp0vi0r (Soft-MTP) holds the identity, the recovery trick, the
# four-scale comparison against standard MTP, the sweeps over the MTP weight
# and horizon, and the cost and quality comparison against explicit KL
# distillation of the heads (KL-MTP).
- LIT-tmp0vi0r
introduced_by:
# The same paper. Earlier self-distillation of MTP heads computed an
# explicit KL; the instruction to keep only that component through the
# cross-entropy gradients the model already computes is Soft-MTP's.
- LIT-tmp0vi0r
extends:
- SOTA-162
compared_against:
- SOTA-162
implementations:
- github.com/JaydenTeoh/Soft-MTP
summary: >-
  Teoh (2026), [LIT-tmp0vi0r](../literature.d/LIT-tmp0vi0r.md). With the output head shared, an MTP head's
  cross-entropy gradient is exactly a KL pull toward the model's own
  next-token prediction plus the next-token head's own error routed into
  the MTP head. One stop-gradient line cancels the second part for the heads
  and trunk at no measurable cost. Against standard sequential MTP at
  167M–1.2B, one run per arm: next-token loss 0.002–0.014 lower and draft
  acceptance about 2% longer. Explicit KL distillation buys the same signal
  for 5.6% of throughput and 21 GB.
---

# SOTA-tmp04wgh: With MTP heads that share the output head, train the heads and trunk on the self-distillation part of the MTP gradient only (Soft-MTP)

## What to do

If you train auxiliary multi-token-prediction heads as [SOTA-162](SOTA-162.md) recommends,
and the heads share the model's output matrix, change which gradient
reaches the heads and the trunk:

1. Keep the forward pass and both losses as they are: next-token
   cross-entropy plus λ/K times the K head cross-entropies.
2. Inside the head loop, add `s_k · (h_k.detach() − h_k)` to the
   next-token hidden state k positions on, with `s_k = λT/(K(T − k))` for
   mean-reduced losses. This adds zero to the forward pass.
3. In the backward pass the next-token loss then cancels the data term of
   each head's gradient. The heads and trunk receive only the gradient of
   KL(sg(q) ‖ p), where q is the next-token prediction of the same token.
   The shared output head is still trained by both cross-entropies.

Do this rather than distilling the heads with an explicit KL over the
vocabulary. The recovered gradient is the same at the heads and trunk, and
it costs nothing, where the explicit loss costs throughput and memory and
does not fit fused cross-entropy kernels.

## Why

**The MTP gradient has a part that is not about looking ahead.**
[LIT-tmp0vi0r](../literature.d/LIT-tmp0vi0r.md) shows that with a shared output head W, the k-th head's
cross-entropy gradient at its hidden state is Wᵀ(p − q) + Wᵀ(q − x): a
self-distillation pull toward the next-token head's prediction of the same
token, plus the next-token head's own error against the one-hot label. The
identity is exact (its Appendix B), and the stop-gradient routing recovers
the first term to machine precision in float64 (§5.1). Measured offline on
its checkpoints, the second term carries 77–80% of the MTP gradient reaching
the trunk at a gradient signal-to-noise about 4× below the first's (4.1× at
167M, 4.6× at 1.2B; Figure 3). The paper's account is that dropping it
trades a little bias toward the model's own prediction for a large cut in
label noise. That is an argument (§5.3); the training runs below are the
evidence.

**Against standard MTP, it was better on every headline metric, by small
margins.** [LIT-tmp0vi0r](../literature.d/LIT-tmp0vi0r.md) trained LLaMA-style 36-layer models at four widths
(167M, 332M, 689M and 1.2B on the next-token path) on 31.5B FineWeb-Edu
tokens with DeepSeek-style sequential heads, K = 3 and λ = 1.0, the same
recipe for both arms and one run per arm. Final next-token validation loss
was lower by 0.002, 0.004, 0.009 and 0.014 (Figure 4b, the figure's printed
labels). Self-speculative decoding with the heads as drafters accepted
1.8–2.2% more tokens on average over five domains and ran 1.4–1.5% faster
(Table 2): at 1.2B, 1.70 against 1.67 accepted tokens and 1.76× against
1.74× on FineWeb-Edu. The zero-shot average over eight tasks rose by 0.07,
0.08, 0.54 and 0.51 (Table 3). After next-token fine-tuning at 1.2B, with
the heads discarded, it led in 7 of 8 math and code cells: HumanEval
pass@64 43.90 against 40.85, GSM8K 49.66 against 48.60, MATH-500 25.00
against 23.20 (Table 4, one fine-tune each). At 332M on 7.3B tokens it had
lower next-token and MTP loss at each of λ ∈ {0.25, 0.5, 0.75, 1.0} and
K = 3 to 8 (Figure 5, one run per point).

**It is free; explicit distillation is not.** On one H200 at 1.2B,
Soft-MTP's matmul FLOPs (10.28 GFLOP per token), MFU and fused-CE peak
memory (107.0 GB) equal standard MTP's, and its throughput is 49,748
against 49,783 tokens/s ([LIT-tmp0vi0r](../literature.d/LIT-tmp0vi0r.md), Table 5). KL-MTP, which minimises
the explicit KL with full logits, ran at 46,990 tokens/s, 5.6% slower, and
peaked at 128.1 GB with fused cross-entropy, 21 GB more, because it must
materialise both distributions.

**On quality, explicit KL is level, and ahead on math.** In the same
paper's one 1.2B comparison (Table 6), Soft-MTP and KL-MTP draft equally
well (1.70 against 1.71 accepted tokens, both 1.76×) and tie on FineWeb-Edu
perplexity (10.74). Soft-MTP is ahead on every code metric (HumanEval
pass@64 43.90 against 41.46) and behind on math (GSM8K 49.66 against
50.34, MATH-500 25.00 against 26.00). The paper attributes the difference
to KL-MTP training the output head on the self-distillation target too,
citing a lower effective rank of the logit map (321 against 437; Figure 6,
scale not stated). That is one measurement. So the preference over
explicit KL rests on cost, not on quality: if math after fine-tuning is
the target and the memory is available, the paper's own table does not
rule KL-MTP out.

## Conditions

**It needs a shared output head.** The identity and the trick both rest on
the MTP heads and the next-token head projecting through the same W. The
heads in [LIT-tmp0vi0r](../literature.d/LIT-tmp0vi0r.md) also had their own final RMSNorm each. Heads with
their own unembedding are not covered.

**The evidence is one run per arm, from one author, at up to 1.2B dense.**
The two smaller next-token loss gaps (0.002, 0.004) and zero-shot gains
(+0.07, +0.08) are within what a second seed could reverse. At 167M and
332M the MTP loss itself was *higher* than standard MTP's (+0.009, +0.006),
and lower only from 689M (−0.001, −0.007). "Increasingly so with scale"
rests on four points per curve. No MoE was trained, and code pass@k is the
best over ten sampling temperatures chosen on the test benchmark, for every
arm.

**It does not make MTP beat next-token training at this scale.** The
paper's next-token baseline had the lowest FineWeb-Edu perplexity at every
size (10.572 at 1.2B, against 10.741 for Soft-MTP and 10.891 for standard
MTP; Table 3), and is not compute-matched: the MTP arms ran 26% more matmul
FLOPs per token. Soft-MTP passed the baseline's zero-shot average only at
689M and 1.2B. This practice says which MTP gradient to keep once you have
chosen MTP; [SOTA-162](SOTA-162.md)'s Conditions say when to expect MTP itself to help.

**The main runs weight MTP heavily.** λ = 1.0 with K = 3, against
DeepSeek-V4's 0.3 then 0.1 with one head. The λ sweep is at 332M and has
no next-token arm.

**Parallel heads have one pair of curves.** For Meta-style parallel heads
the paper argues the same identity and runs one 332M comparison, next-token
loss −0.0045 and MTP loss −0.0001 at the end of training (Appendix C).

**Sequence sharding needs an extra exchange.** The trick needs the
next-token hidden state at t + k and the head's state at t on one device.
Under context or sequence parallelism that is up to K hidden-state
gradients per shard boundary (§7), argued, not run.

## Source

Teoh (2026), [LIT-tmp0vi0r](../literature.d/LIT-tmp0vi0r.md) — Soft-MTP.

## Known implementations

- github.com/JaydenTeoh/Soft-MTP (the author's code)
