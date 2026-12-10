---
status: Active
title: 'Speculative Diffusion is a Tale of Two Tradeoffs'
version: 1
tags:
- inference-optimization
- generative-modeling
- analysis-and-evaluation
- few-step-generation
date: '2026-12-09'
published: '2026-10-22'
arxiv: '2610.31819'
first_author: 'Zorel'
keywords:
- 'speculative-decoding'
- 'speculative-diffusion'
- 'diffusion-language-models'
- 'diffusion-drafter'
- 'lossy-speculative-decoding'
- 'acceptance-leniency'
- 'linear-acceptance'
- 'total-variation'
- 'diffusion-effort'
- 'pareto-frontier'
implementations: []
extends:
- LIT-376
- LIT-375
summary: >-
  Zorel, Van den Broeck, Grover and Israel (2026), [ARXIV-2610.31819](https://arxiv.org/abs/2610.31819). An
  analysis of speculative decoding with a diffusion drafter as two speed-quality
  knobs: the drafter's denoising steps K per round, and how leniently the
  verifier accepts. It proves that interpolating the target toward the draft,
  (1−λ)p + λq, maximizes per-token acceptance under a total-variation budget.
  On four drafter-verifier pairs at 7B–32B, on one H200, with one sample per
  question and no repeated runs, several K values share the measured speed-accuracy
  frontier. The extension is shown only for off-the-shelf diffusion models.
  The one drafter trained for one-step drafting that was swept in K gained
  nothing from more steps. No speedup number appears in the text. Every
  result is a plot.
---
<!-- inactive-ok-file: SOTA-tmp4f8ed, SOTA-tmpbo4ly — Proposed; cited as related work, its status noted where it bears -->

# LIT-tmpu956o: Speculative Diffusion is a Tale of Two Tradeoffs

Aaron Zorel (independent), Guy Van den Broeck, Aditya Grover and Daniel
Israel (UCLA), [ARXIV-2610.31819](https://arxiv.org/abs/2610.31819), submitted 22 October 2026. No code release is
named.

## Key takeaways

- **The two tradeoffs** (§1, Figure 1). *Diffusion effort*: the number of
  denoising steps K the drafter spends on each block before the verifier
  is called. More steps give a better draft and a slower round. *Acceptance
  leniency*: how far the verifier's accept-reject rule is relaxed toward
  the draft, from exact (λ = 0) to accepting every draft token (λ = 1). The
  paper's claim is that the best speed-quality points need both knobs
  turned together, so tuning either one alone misses part of the frontier
- **Linear acceptance is optimal per token** (Theorem 1, Appendix A and B, a
  proof). Suppose the relaxed target p̃ must stay within total-variation
  distance ε of the verifier p and is chosen before the draft token is
  seen. Then p̃ = (1−λ)p + λq with λ = ε / D_TV(p, q) gives the highest
  acceptance, 1 − D_TV(p, q) + ε. The authors say the rule itself is not
  new (collaborative decoding, linear interpolation, dynamic ensemble
  verification), only this optimality result. The proof holds for one
  position and is "not trivially extendable" to the whole sequence (§2)
- **The exact rule still holds for multi-step diffusion drafts**
  (Proposition 2, a proof). A token produced by an unknown denoising
  trajectory can be accepted or rejected against the probability vector
  it was finally sampled from, and the output is still exactly the target
  distribution. So at λ = 0 a multi-step diffusion drafter is lossless
- **A throughput model, which matches the measurements only qualitatively**
  (§3.3, Figure 3). Throughput = Σ_{j=0}^{B} ᾱ^j / (c_d(K) + c_v), which
  assumes i.i.d. acceptance per position. It was calibrated on 50 GSM8K
  questions with Dream-7B drafting for Qwen2.5-32B. The measured
  drafter-verifier distance d_K fell from 0.566 at K = 1 to 0.360 at K = 4,
  so lossless acceptance rose from 0.434 to 0.640. Drafting cost grows
  linearly in K (Figure 6). The authors say the quantitative gap is real,
  because leniency changes which prefixes are visited
- **Measured frontiers** (§4.2, Figure 4, Appendix G). Dream-7B → Qwen2.5-32B on
  GSM8K and HumanEval, and DiffusionGemma-26B-A4B → Gemma-4-31B on GPQA
  Diamond and HumanEval. The main figures use a modified Cactus rule, a
  KL-budget relaxation that the authors solve with Newton's method rather than the
  original Taylor approximation. Linear acceptance is in the appendix and
  described as "qualitatively similar". In every pair several K values
  share the frontier. Low effort with strict acceptance holds the accurate
  end and high effort with lenient acceptance holds the fast end. A
  block-size ablation (B = 32, 64, 128 and the remaining canvas, Dream–Qwen,
  GSM8K) keeps that pattern
- **Purpose-trained drafters on one verifier** (§4.3, Figure 5). With
  Qwen3-8B as verifier, SDAR-1.7B and SDAR-8B (standalone block-diffusion
  models) are compared with three released drafters trained for one-step
  drafting: Uno, DFlash (arXiv 2602.06036) and DSpark. DFlash and DSpark
  condition on the verifier's features, so they cannot take more than one
  step per round. Uno can, and Appendix G.5 finds that K = 2 and 4 add
  nothing to its frontier. SDAR's joint frontier is far above its K = 1
  frontier. The paper's words for the trained drafters are "remain strong,
  especially in throughput"
- **The setup** (Appendix F). One H200. One completion per problem. 500
  random GSM8K questions, all 164 HumanEval and all 198 GPQA Diamond. No
  thinking mode, 512-token limits (2,048 on GPQA), sampled verifiers
  (temperature 0.7 or 1.0). Batch size, serving framework and seeds are
  not stated. Model-benchmark pairs were dropped where drafter and
  verifier scored almost the same or the drafter was below chance (§4.1,
  Table 1)

## Standing in the anthology

**Filed as the record's first paper on lossy speculative decoding, and on
diffusion models as drafters.** It extends Leviathan et al. ([LIT-376](LIT-376.md)) twice.
[LIT-376](LIT-376.md)'s appendix only tried a lenience parameter. Theorem 1 says which
relaxation is best per token under a total-variation budget. Proposition 2
then shows [LIT-376](LIT-376.md)'s accept-reject rule stays exact when the proposal
vector is random, which is the case for a multi-step diffusion draft. It
extends Chen et al. ([LIT-375](LIT-375.md)) the same way: the paper's proof of Proposition
2 starts from the rejection-sampling guarantee [LIT-375](LIT-375.md) and [LIT-376](LIT-376.md) both
establish, and conditions it on the unknown trajectory. Read in full: [NOTE-tmpw841k](../notes.d/NOTE-tmpw841k.md).

**The contribution is a map, and the map is a set of plots** ([DP-010](../../docs/design-principles.md#dp-10)). The
text never states a speedup, an acceptance length for the main runs, or
how far the joint frontier moves. Every point is one sample per question
on 164 to 500 problems, where Table 1's standard errors are 0.8 to 3.9
points. No frontier carries an error bar. A frontier drawn through the best
of many noisy points is biased upward, and nothing here measures by how
much.

**What the abstract compresses.** "Jointly varying diffusion effort and
acceptance leniency can extend the speed–quality Pareto frontier over
single step diffusion drafting." That is shown for models trained as
standalone diffusion LMs (Dream, DiffusionGemma, SDAR), whose one-step
drafts are poor. For Uno, the one drafter trained for one-step drafting that
was swept in K, more steps did not help (Appendix G.5). DFlash and DSpark
cannot take more steps. Read off the plot, lossless DFlash on HumanEval sits
above and to the left of every SDAR configuration ([NOTE-tmpw841k](../notes.d/NOTE-tmpw841k.md) gives the
readings). So the result tells you how to run a general-purpose diffusion
model as a drafter. It does not say that multi-step drafting beats a drafter
trained for one step.

**The underreported result.** Figure 5 shows that leniency on DFlash and
DSpark buys little speed. On the latency panels their curves are
near-vertical. On GSM8K, DFlash's accuracy falls from about 90% to near
zero while its latency moves by about 0.2 s. On HumanEval throughput it
gains about a third while accuracy falls from about 84% to under 10%. These
are the record's readings of log-scale plots. The text does not comment on
this. Read with [SOTA-227](../practices.d/SOTA-227.md), it is weak evidence that
a well-trained drafter should be verified exactly. Appendix H's examples
show what leniency costs at K = 1: at λ = 0.4 a correct derivation ends
"\boxed{600}", and at λ = 0.6 it degenerates into "in in in". More steps at
the same leniency repair both.

Two practices are filed from it. [SOTA-tmp4f8ed](../practices.d/SOTA-tmp4f8ed.md) takes the joint frontiers (Figures 4, 5, 7–11, Appendix G.2) as the case for sweeping denoising steps and leniency together, scoped to general-purpose diffusion drafters by Appendix G.5. [SOTA-tmpbo4ly](../practices.d/SOTA-tmpbo4ly.md) takes Theorem 1 as the relaxation to use, with the paper's own "qualitatively similar" as the only empirical check.
