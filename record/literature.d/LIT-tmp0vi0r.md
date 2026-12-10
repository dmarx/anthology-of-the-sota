---
status: Active
title: 'Multi-Token Prediction Done Right'
version: 1
tags:
- training-optimization
- inference-optimization
- model-architecture
- systems-optimization
- analysis-and-evaluation
- tiny-models
date: '2026-12-09'
published: '2026-10-28'
arxiv: '2610.38331'
first_author: 'Teoh'
keywords:
- 'multi-token-prediction'
- 'soft-mtp'
- 'self-distillation'
- 'kl-gradient-recovery'
- 'straight-through-gradient-routing'
- 'gradient-signal-to-noise'
- 'speculative-decoding'
- 'fused-cross-entropy'
implementations:
- github.com/JaydenTeoh/Soft-MTP
extends:
- LIT-160
- LIT-163
compared_against:
- LIT-160
- LIT-163
summary: >-
  Teoh (2026), [ARXIV-2610.38331](https://arxiv.org/abs/2610.38331). The MTP cross-entropy gradient at a head
  splits exactly into a KL term toward the model's own next-token
  distribution and a residual. Soft-MTP drops the residual from the heads
  and trunk with a stop-gradient trick that costs nothing measurable. On
  dense 167M–1.2B models with DeepSeek-style sequential heads (K = 3,
  weight 1.0, 31.5B tokens), one run per arm, it beats standard MTP by small
  margins: NTP loss 0.002 to 0.014 lower, acceptance length about 2%
  longer, zero-shot average +0.07 to +0.54. The paper's own NTP baseline
  has lower FineWeb-Edu perplexity than either MTP variant at every scale,
  and beats standard MTP's zero-shot average at the three smaller scales.
---
<!-- inactive-ok-file: SOTA-tmp04wgh — Proposed; cited as related work, its status noted where it bears -->

# LIT-tmp0vi0r: Multi-Token Prediction Done Right

Jayden Teoh, MIT (2026), single author, [ARXIV-2610.38331](https://arxiv.org/abs/2610.38331), submitted 28
October 2026, v2 23 November 2026. Code at github.com/JaydenTeoh/Soft-MTP.

## Key takeaways

- **The decomposition** (§4, Appendix B): with the output head W shared
  between the NTP and MTP heads, the gradient of the k-th head's
  cross-entropy at its hidden state is Wᵀ(p − x) = Wᵀ(p − q) + Wᵀ(q − x).
  Here q is the NTP distribution at the position that predicts the same
  token. The first term is exactly the gradient of KL(sg(q) ‖ p), a
  self-distillation toward the model's own next-token prediction. The second
  is the NTP cross-entropy gradient against the data, routed into the MTP
  head. The identity is exact and holds for parallel and sequential heads
- **The trick** (§5.1, Algorithm 1): add `s_k · (h_k.detach() − h_k)` to the
  NTP hidden state k positions on. The forward pass is unchanged, and the
  NTP loss's backward then injects −(residual) into the MTP hidden state, so
  the heads and trunk receive only the KL gradient. The shared output head
  is still trained by cross-entropy. The author checks the recovered
  gradient against an explicit KL in float64
- **Setup** (§6, Appendix D, Table 7): LLaMA-style, 36 layers, width varied
  (167M, 332M, 689M, 1.2B next-token path), untied embeddings, Muon for
  hidden matrices and AdamW for the rest. DeepSeek-style sequential MTP with
  K = 3 one-layer heads, each 3.2% of trunk non-embedding parameters (99.1M
  of heads at 1.2B), λ = 1.0. FineWeb-Edu, 60,000 steps of 0.5M tokens,
  31.5B tokens at every scale. **One run per arm throughout.** No seeds,
  error bars or significance tests
- **Against standard MTP, at four scales** (Figure 4, Tables 2 and 3):
  final NTP validation loss lower by 0.002, 0.004, 0.009 and 0.014, read
  from the figure's labels. MTP loss is *higher* at 167M and 332M (+0.009,
  +0.006) and lower from 689M (−0.001, −0.007). Self-speculative decoding
  (Leviathan sampling, 256 prompts per domain, five domains): acceptance
  length 1.8–2.2% longer and speedup 1.4–1.5% higher on average. At 1.2B,
  1.70 against 1.67 accepted tokens and 1.76× against 1.74×. Zero-shot
  average over eight tasks: +0.07, +0.08, +0.54, +0.51
- **Against the paper's NTP baseline** (Table 3), which the paper shows
  "only for reference": the NTP model has the lowest FineWeb-Edu
  perplexity at every scale (10.572 at 1.2B, against 10.891 for MTP and
  10.741 for Soft-MTP). Standard MTP's zero-shot average is below NTP's by
  0.58, 0.41 and 0.32 at the three smaller scales and level at 1.2B
  (56.80 against 56.75). Soft-MTP passes NTP at 689M (+0.22) and 1.2B
  (+0.56)
- **Fine-tuning at 1.2B only** (Table 4): heads discarded, then NTP
  fine-tuning on 4.2B math tokens or 21.0B Python tokens. Soft-MTP leads
  standard MTP in 7 of 8 cells: HumanEval pass@64 43.90 against 40.85,
  GSM8K 49.66 against 48.60, MATH-500 25.00 against 23.20. Code pass@k is
  the best over a sweep of ten temperatures, chosen on the test benchmark.
  Standard MTP beats NTP on code and GSM8K and falls below it on MATH-500
  (23.20 against 24.80)
- **Robustness sweeps at 332M, 7.3B tokens** (Figure 5): Soft-MTP has lower
  NTP and MTP loss than standard MTP at each of λ ∈ {0.25, 0.5, 0.75, 1.0}
  and K = 3 to 8. One run per point. Meta-style parallel heads (Appendix C,
  Figure 7): one pair at 332M, NTP loss −0.0045 and MTP loss −0.0001 at the
  end of training
- **Against explicit KL distillation** (KL-MTP, Table 6, 1.2B): level or
  better on perplexity and code, worse on math (GSM8K 49.66 against 50.34,
  MATH-500 25.00 against 26.00), level on drafting. KL-MTP costs 5.6%
  throughput and 21 GB of peak memory over standard MTP (Table 5)
- **Cost** (Table 5, 1.2B, one H200): Soft-MTP's FLOPs, MFU and fused-CE
  memory equal standard MTP's, and throughput is within 0.07%. Standard MTP
  itself, with these heads, costs 26% more matmul FLOPs per token than NTP
  (10.28 against 8.16 GFLOP) and 21% of throughput (49,783 against 62,851
  tokens/s)
- **Diagnostics** (§6.1, Appendix E, offline on frozen checkpoints): the
  residual's gradient SNR is about 4× below the KL term's, 4.1× at 167M and
  4.6× at 1.2B, and it carries 77–80% of the MTP gradient reaching the
  trunk (Figure 3c). A unit step of the trunk's hidden state along the
  residual raises NTP loss, and along the KL term lowers it (Figure 4a).
  The author calls that step a proxy, not what training does. The effective
  rank of the logit map is 496 for NTP, 131 for standard MTP, 321 for KL-MTP
  and 437 for Soft-MTP (Figure 6, scale not stated)

## Standing in the anthology

**Filed as a change to the MTP objective, and as the record's second
controlled MTP-versus-NTP measurement, which it was not trying to be.** It
extends DeepSeek-V3's sequential MTP ([LIT-160](LIT-160.md)): every main-body run uses
that module and its shared output head, Algorithm 1 is written for it, and
Soft-MTP changes only which gradient reaches it. It also extends Gloeckle
et al. ([LIT-163](LIT-163.md)), whose auxiliary MTP objective, and K = 3 choice, the
decomposition starts from. The paper says the analysis applies to parallel
heads as well. Both are also what it measured itself against. Standard
DeepSeek-style MTP is the baseline at all four scales. Gloeckle's parallel
heads are compared once, in one 332M pair of loss curves (Appendix C).
Read in full: [NOTE-tmpppds0](../notes.d/NOTE-tmpppds0.md).

**The comparison against standard MTP is controlled and small** ([DP-005](../../docs/design-principles.md#dp-5),
[DP-010](../../docs/design-principles.md#dp-10)). Same data, steps, optimizer and parameters, so the method is
ablated, not just adopted. But every arm is one run, and most of the gaps
are of a size seed variance could produce. At the two smaller scales that
covers the zero-shot gains (+0.07, +0.08) and the NTP loss gains (0.002,
0.004). The abstract's "higher zero-shot accuracy at every scale" and
"lower MTP perplexity from 689M onward" are true of the tables. At 689M the
MTP-loss gap is 0.001, and LAMBADA perplexity is worse than standard MTP's
at 167M and 332M. "Increasingly so with scale" rests on four points per
curve. The SNR gap goes from 4.1× to 4.6×, and the NTP-loss gain from
0.002 to 0.014.

**What the NTP column says, which the paper does not stress.** Standard MTP
at λ = 1.0 gave worse NTP perplexity than plain next-token training at every
scale from 167M to 1.2B. It gave worse zero-shot accuracy below 1.2B, and
it cost 26% more FLOPs per token. The paper reads this as "consistent with
Gloeckle et al.", and the trend does fit [LIT-163](LIT-163.md)'s claim that the benefit
grows with size: standard MTP's zero-shot gap to NTP is −0.58, −0.41, −0.32
and +0.05. It also fits the Over-Tokenized Transformer's null at 260M
active ([LIT-872](LIT-872.md)). It is not compute-matched, since the MTP arms run
more FLOPs on the same tokens. The weight of 1.0 is heavier than
DeepSeek-V4's 0.3 then 0.1 ([NOTE-361](../notes.d/NOTE-361.md)). The λ sweep in Figure 5 has no NTP
arm, so whether a lighter weight closes the perplexity gap is not shown.

**The future of MTP is raised and left open** (§7). The paper notes that
DeepSeek-V4.1-Flash ([LIT-877](LIT-877.md)) dropped MTP for a separately trained
drafter, and asks whether post-trained drafters such as EAGLE-3 ([LIT-185](LIT-185.md))
work as well on a model never trained to predict ahead. It runs no such
comparison.

**Its instruction is filed as [SOTA-tmp04wgh](../practices.d/SOTA-tmp04wgh.md)**, which takes from it the
gradient identity, the stop-gradient recovery, the four-scale comparison
against standard MTP and the cost and quality comparison against explicit
KL distillation, at `Proposed` because every arm is one run.
