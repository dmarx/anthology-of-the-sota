---
status: Skimmed
paper: 'LIT-tmpdhoz7'
title: 'Training Foundation Models on a Full-Stack AMD Platform: Compute, Networking, and System Design'
version: 1
date: '2026-12-10'
summary: >-
  Skimmed for its architecture section only. §IV-A is where the ZAYA1 router (down-projection, Exponential Depth Averaging, three-layer MLP, top-1, no residual expert) and residual scaling first appear, both credited with gains in loss per parameter and with parameter- and FLOP-matched wins that the section reports without a single number.
---
<!-- inactive-ok-file: LIT-tmpdhoz7, SOTA-tmp9np00, SOTA-tmpcc84y — Deferred; cited as related work, its status noted where it bears -->

# NOTE-tmpty9sw: Training Foundation Models on a Full-Stack AMD Platform: Compute, Networking, and System Design

**What was read.** The abstract, the introduction's paragraph listing the
"MoE++" recipe, §IV-A (Architecture) in full with Eqs. 2–7 and the caption
of Fig. 8, the hyper-parameter table rows for top-k and router dimension,
the router rows of the GEMM table, and the opening of the conclusion. Read
as extracted text from the arXiv PDF (v1, 13 pages); no figure was looked
at as rendered. **Not read:** the systems sections (cluster and Pollara
collectives, MI300X microbenchmarks, sizing rules, training stack, fault
tolerance), §IV-B onward (training recipe), the evaluations, and the
appendices, including Appendix C on CCA.

## Contribution

Not assessed: the paper's main contribution is the AMD systems study, which
was not read. What the part read adds is the first description of ZAYA1's
router and residual scaling.

## Key insight

Not assessed from a reading of one section.

## Assumptions

Not read beyond the architecture section.

## Key results

None quantified in the part read. What §IV-A states, without numbers:

- **The ZAYA1 router** (§IV-A2, Eqs. 2–5): `r_l = W_down x_l` with
  R = 256; Exponential Depth Averaging `r_l = r_l + γ r_{l−1}` with a
  learned γ (presented as an improvement on Depth-Weighted Averaging,
  Pagliardini et al., 2024); `s_l = softmax(MLP(RMSNorm(r_l)))` with a
  three-layer GeLU MLP; `e_idx = topk(s_l + b_l)` with balancing biases
  learned by a PID-inspired controller that uses AdamW internally, enforced
  across a microbatch. The authors find the MLP and EDA "can significantly
  improve the performance of MoE models" and ease balancing and expert
  specialisation, and that "parameter-matched ablations show that the
  router is an extremely strong place to add marginal parameters compared
  to the experts themselves or inside attention". Its effect on iteration
  time is called negligible.
- **Routing configuration** (§IV-A): 16 experts, expansion factor 2, top-1,
  no residual expert. "Higher top-ks is less effective than top-1 in
  FLOP-matched experiments when using the ZAYA1 router"; the router's
  specialisation "makes using a residual expert unnecessary"; ZAYA1 has
  "significantly lower entropy routing probabilities than linear routers".
  Hypothesis offered: a more certain router makes extra experts less
  useful, and their contribution is scaled down by the routing probability.
- **Residual scaling** (§IV-A3, Eqs. 6–7):
  `x_{l+1} = Res-scale_α(x_l) + Layer(RMSNorm(Res-scale_β(x_l)))`, with
  `Res-scale_α(x) = α x + b`, separate per-channel coefficients and biases
  on the residual stream and on the layer's input. Stated to achieve "the
  same benefits as Qwen's proposed attention gating scheme (Qiu et al.,
  2025)" without the gating matrix's cost, and to help control residual
  norm growth with depth. Counted as 2 × L × D parameters.
- **Conclusion**: residual scaling and the router "significantly improve
  the loss per parameter of the model and outperform in FLOP and parameter
  matched baselines". No table for this was found in the sections read.

## Claims

Not filled: this is a `Skimmed` note, and the claims table is for a `Read`
one.

## Method

The router and residual scaling as given under Key results. Attention is
CCGQA with 2× query and 8× KV compression, RoPE on half of each head's
channels; Gemma3 tokenizer.

## Concepts

- **Exponential Depth Averaging (EDA)** — adding the previous layer's
  router representation, scaled by a learned γ, to the current layer's
  down-projected router input.
- **Residual expert** — the paper's term for an always-on shared expert.
- **MoE++** — Zyphra's name for the recipe of CCA, the ZAYA1 router and
  residual scaling.

## Connections

The ZAYA1-8B report ([LIT-867](../literature.d/LIT-867.md)) describes the same router and a residual
scaling of a different placement (a scale and shift on each branch's
output, 4 × L × D parameters) and is the later, fuller statement.

## Recommendations

Not drawn: no number in the part read supports one.

## Bearing on the record

- **Origin of [SOTA-tmp9np00](../practices.d/SOTA-tmp9np00.md)** (MLP router for top-1 without a shared
  expert): §IV-A states the same router and configuration, so [LIT-tmpdhoz7](../literature.d/LIT-tmpdhoz7.md)
  is that practice's `introduced_by`. It adds no evidence: the claims are
  the ones [LIT-867](../literature.d/LIT-867.md) repeats, with no numbers here either.
- **Earlier form of [SOTA-tmpcc84y](../practices.d/SOTA-tmpcc84y.md)** (residual scaling): here the second
  scale and shift are on the layer's input before RMSNorm, not on its
  output, so it is not the same instruction; `introduced_by` there stays
  [LIT-867](../literature.d/LIT-867.md). The claim of matching Qwen's gating ([SOTA-134](../practices.d/SOTA-134.md)) is made here
  first, again without a number.

## Limitations

In the part read, every architectural claim is unquantified: no model
size, token count, loss or table for the router, top-k, residual-expert or
residual-scaling comparisons.

## Open questions

- Do the unread sections (training recipe, evaluations, appendices) report
  any of the parameter- or FLOP-matched ablations §IV-A and the conclusion
  refer to? A full reading should check before either practice is
  revisited.
- Why did the residual scaling move from the layer input (here) to the
  branch output ([LIT-867](../literature.d/LIT-867.md)), and was the change measured?
