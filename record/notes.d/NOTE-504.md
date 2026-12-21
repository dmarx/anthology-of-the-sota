---
number: 504
status: 'Read'
formerly:
- NOTE-tmpw841k
paper: 'LIT-937'
title: 'Speculative Diffusion is a Tale of Two Tradeoffs'
version: 1
date: '2026-12-09'
summary: >-
  Two knobs, the drafter's denoising steps and the verifier's acceptance
  leniency, with a proof that linear interpolation toward the draft is the
  TV-optimal relaxation per token and a proof that exact verification
  survives multi-step diffusion drafts. Measured on four drafter-verifier
  pairs, one H200, one sample per question, no repeats and no stated batch
  size. Every result is a plot. Multi-step drafting helps off-the-shelf
  diffusion LMs and did not help the one drafter trained for one step that
  could take more. Read in full at arXiv v1, appendix included.
---
<!-- pattern-ok-file: retired-citations SOTA-157, SOTA-229 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-504: Speculative Diffusion is a Tale of Two Tradeoffs

Read in full from the arXiv v1 PDF (22 October 2026) as extracted text:
six sections, references and Appendices A–H, including the qualitative
examples. The text reports no number for any main result. Figures 2b, 4,
5 and 6 were rendered from the PDF and read by eye. The figure values
below are the record's readings of log-scale plots, are approximate, and
are marked as such. Figures 3, 7–11 and 13 were rendered and not read
point by point. They are recorded as the text describes them.

## Contribution

An account of speculative decoding with a diffusion drafter as a
two-parameter speed-quality space, with two small proofs. Earlier
diffusion-drafter work mostly drafted in one step and verified exactly.
This paper relaxes both: the drafter may take K denoising steps per
round, and the verifier may accept leniently. It shows that the measured
speed-accuracy frontier is made up of several (K, leniency) settings
rather than one. It also contributes the first optimality statement, by
the authors' account, for the linear-interpolation acceptance rule that
several earlier papers used under other names.

## Key insight

**Diffusion and lossy speculative decoding have speed-quality tradeoffs at
opposite ends, so combining them covers a range neither covers alone.**
A diffusion model alone is fast and plateaus below the autoregressive
model's accuracy. Dream-7B tops out near 80% on GSM8K against Qwen2.5-32B's
95%. Speculative decoding with an AR drafter is accurate, but even full
leniency only reaches a narrow band of speeds. Put the diffusion model in
the drafter's seat and each knob covers a different part of the frontier:
few steps with strict acceptance near the accurate end, many steps with
lenient acceptance near the fast end. That is the paper's argument (§3.1),
and Figure 4 is its evidence.

## Assumptions

- **Per-token analysis.** Theorem 1 holds for one position, given a fixed
  prefix h, with a TV budget 0 ≤ ε ≤ D_TV(p, q) and a relaxed target chosen
  *before* the draft token is sampled. The authors say it is "not trivially
  extendable" to the joint distribution over a block (§2)
- **Quality proxy.** The throughput model measures quality as 1 − D_TV(p,
  p̃), a per-token distance. §3.3 says that "it is not obvious how quality
  measured by total variation translates to downstream metrics"
- **Throughput model** (Proposition 1, Appendix C). Acceptance indicators
  are independent and their probabilities i.i.d. with mean µ. Drafting
  cost c_d(K) ≈ a + bK, and verifier cost c_v is constant. Both hold
  approximately in Figure 6. The authors name i.i.d. acceptance as one
  reason the model and the measurements disagree
- **Proposition 2** assumes the drafted token was sampled from the
  probability vector it is checked against. For masked diffusion the
  paper says to use the "marginals". It does not say whether a token
  committed at an earlier step is checked against that step's vector or
  against the final step's. Only the first is covered by the proof
- **Serving setting.** One H200 and Hugging Face checkpoints. Batch size,
  serving framework, KV caching and kernel choices are not stated, so the
  regime is presumably a single stream. No thinking mode. Generation
  limits of 512 tokens (GSM8K, HumanEval) and 2,048 (GPQA). All verifiers
  sample at temperature 0.7 or 1.0 (Table 3). DFlash drafts greedily
- **Benchmarks were chosen after the baselines were seen** (§4.1, Appendix
  F.1). A model pair is dropped on a benchmark where drafter and verifier
  score nearly the same or the drafter is below chance. So Dream and SDAR
  are run on GSM8K and HumanEval, and DiffusionGemma on GPQA. Appendix F.1
  says DiffusionGemma "is only run on GPQA Diamond", yet Figure 11 and
  Table 5 report it on HumanEval too
- **One completion per problem**, and no repeated runs. Table 1 gives
  standard errors for the standalone baselines only

## Key results

- **Theorem 1** (proved, Appendix A by the triangle inequality, Appendix B
  for any norm). p̃⋆ = (1−λ)p + λq, λ = ε / D_TV(p, q), achieves α⋆ = 1 −
  D_TV(p, q) + ε, the maximum under D_TV(p̃, p) ≤ ε. λ = 0 is lossless and
  λ = 1 samples the draft. *Holds when:* one position, target fixed before
  the draft is sampled
- **Proposition 2** (proved). If the drafted token is sampled from a random
  probability vector Q of unknown distribution, rejection sampling against
  Q still yields p̃ exactly. *Holds when:* the token is checked against the
  vector it was sampled from
- **Proposition 1.** Expected tokens per round = Σ_{n=0}^{B} µ^n, which is
  (1 − µ^{B+1})/(1 − µ) for µ ≠ 1, and the throughput is that divided by
  c_d(K) + c_v (Eq. 7). This is [SOTA-227](../practices.d/SOTA-227.md)'s expected-length formula with a
  drafting cost that depends on steps rather than on draft length
- **Calibration** (Appendix F.4, Dream-7B → Qwen2.5-32B, 50 GSM8K
  questions). d_K = 0.566, 0.517, 0.424 and 0.360 for K = 1 to 4, so
  lossless acceptance is 0.434, 0.483, 0.576 and 0.640. Read from Figure
  6: drafting takes about 36, 62, 88 and 112 ms per round, against a
  verifier round of about 38 ms. At K = 1 the 7B drafter's round already
  costs about as much as the 32B verifier's
- **Standalone baselines** (Table 1, one standard error). Dream-7B 79.8 ±
  1.8 on GSM8K, against Qwen2.5-32B at 95.0 ± 1.0. HumanEval 57.3 against
  84.8. SDAR-8B 85.0 against Qwen3-8B 92.2 on GSM8K, and 39.6 against 85.4
  on HumanEval. DiffusionGemma-26B-A4B 64.1 ± 3.4 against Gemma-4-31B 73.2 ±
  3.1 on GPQA Diamond. On GSM8K it is 96.4 against 96.6
- **Motivating example** (Figure 2b, read from the plot). AR speculative
  decoding with Qwen2.5-1.5B drafting for Qwen2.5-32B, swept over λ from 0
  to 1: about 72% to 95% accuracy at about 3.5 to 5.5 s completion time.
  Dream-7B alone, swept from 8 to 512 steps: about 15% to 80% at about 0.2
  to 12 s. The draft length γ of the AR baseline is not stated
- **Dream → Qwen2.5-32B, GSM8K** (Figure 4a, modified Cactus, read from the
  plot). Qwen2.5-32B alone is about 95% at about 9.5 s and 30 tokens/s. The
  frontier reaches about 95% at about 3 s and 90–100 tokens/s, using
  K = 1–2. That is roughly 3× in both units at the verifier's accuracy.
  Below about 1 s the frontier is Dream alone at about 15% accuracy
- **DiffusionGemma → Gemma-4-31B, GPQA** (Figure 4b, read from the plot).
  Gemma alone is about 73% at about 42 s. DiffusionGemma alone is about 67%
  at about 2.6 s, and is the frontier below about 12 s. Speculative points
  reach about 73–77% at 13–40 s. The ~4-point spread above the verifier is
  within Table 1's GPQA standard error of about 3 points
- **Shared Qwen3-8B verifier** (Figure 5, linear acceptance λ ∈ {0, 0.2,
  …, 1}, read from the plot):
  - Qwen3-8B alone: GSM8K about 93% at 5.7 s and 42 tokens/s. HumanEval
    about 85% at 5.2 s and 40 tokens/s
  - DFlash at λ = 0: GSM8K about 90% at 1.45 s and 165 tokens/s, roughly
    4×. HumanEval about 84% at 0.8 s and 300 tokens/s, roughly 6–7×. This
    is the fastest point at full accuracy on HumanEval in both units
  - DSpark at λ = 0: about 90% at about 1.45 s on GSM8K, and about 84% at
    about 1.2 s and 180 tokens/s on HumanEval
  - SDAR-8B, joint variation: GSM8K about 93% at 4.4 s, about 85% at
    1.25 s and 150 tokens/s, and about 75% at 1.0 s. This is the only
    panel where SDAR reaches a region the trained drafters do not, and
    that region is below their lossless accuracy. HumanEval: its best
    point, about 85%, is at about 1.9 s, against DFlash's 0.8 s
  - SDAR at K = 1 alone collapses toward zero accuracy on both benchmarks
    at all but the strictest acceptance. Joint variation is a large gain
    over that, and that is the comparison the paper's "significantly
    extends" refers to
  - Uno is the slowest drafter on both benchmarks: about 2.7 s and 70
    tokens/s at about 84% on HumanEval
- **Uno at K = 1, 2, 4** (Appendix G.5, Figure 13). K = 1 holds the whole
  latency frontier on both benchmarks. One low-accuracy K = 2 point joins
  the GSM8K throughput frontier. K = 4 contributes nothing. The GSM8K K = 4
  sweep lacks λ ∈ {0.8, 1}
- **Block size** (Appendix G.2, Figure 9). B ∈ {32, 64, 128} against the
  remaining canvas (up to 512), with K = 1–4. Several K values still share
  each frontier. Block size moves latency and throughput, and the text
  gives no number
- **Qualitative failures** (Appendix H, selected examples, Dream → Qwen2.5-32B,
  linear acceptance). GSM8K 1116 is correct at K = 1, λ = 0. At λ = 0.4
  the working is right and the answer is "\boxed{600}". At λ = 0.6 the
  output degenerates into a repeated "in". K = 2 at λ = 0.4 and K = 4 at
  λ = 0.6 are correct. HumanEval/152 follows the same pattern: it fails at
  K = 1, λ = 0.4 and passes at K = 3, λ = 0.4

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Under a per-token TV budget, linear interpolation between verifier and drafter maximizes acceptance | strong (proved) | Theorem 1, Appendices A and B. Per position, with the target fixed before sampling |
| C2 | Exact accept-reject remains lossless for multi-step diffusion drafts, using the vector each token was sampled from | strong (proved) for one position | Proposition 2. Proof by the law of total expectation. The block-level case and the masked-diffusion detail are not spelled out |
| C3 | No single diffusion effort captures the whole speed-accuracy frontier, for off-the-shelf diffusion drafters | moderate | Figures 4, 7–11, 9: two pairs, three benchmarks, two acceptance rules, block-size ablation. One sample per problem, no error bars, frontier taken over many noisy points |
| C4 | Joint variation "significantly extends" SDAR's frontier | moderate against SDAR at K = 1, which is a weak baseline | Figure 5. SDAR was not trained for one-step drafting. No test of significance despite the word |
| C5 | Joint variation "places SDAR on the frontier" among purpose-trained drafters | weak | Figure 5: true only on the GSM8K latency panel, in a region below the trained drafters' lossless accuracy. On HumanEval lossless DFlash dominates every SDAR point, read from the plot |
| C6 | Multi-step diffusion with lenient acceptance gives "faster generation at comparable accuracy" (§1) | weak | No number. Shown by plot only, against what baseline is not stated in the sentence |
| C7 | The throughput model captures the qualitative shape: acceptance and agreement trade linearly, and no single K holds the frontier | moderate for the shape, none for the values | Figure 3: one pair, 50 questions. The authors name two reasons the numbers differ |
| C8 | More steps do not help a drafter distilled for one step | weak | Appendix G.5: one model (Uno), two benchmarks, an incomplete K = 4 sweep. The cause offered, Uno's one-step distillation objective, is "consistent with" the result and untested |
| C9 | Diffusion alone and speculative decoding alone are each "Pareto optimal independently", so combining them may help | argued | §3.1, from Figure 2b. The AR-drafter baseline is one pair with an unstated draft length |
| C10 | Leniency on a purpose-trained one-step drafter trades much accuracy for little speed | moderate, not claimed by the paper | Figure 5, DFlash and DSpark curves, read from the plot |

## Method

Algorithm 1 is block speculative decoding with a diffusion drafter:

1. The drafter denoises a block of B tokens in K steps, conditioned on
   the accepted prefix h, and records each token's proposal vector q_i.
   For Dream the block is the whole remaining canvas, up to 512 tokens.
   For SDAR, Uno and DFlash it is 16, and for DSpark 7. SDAR's K is set
   indirectly by a confidence threshold τ ∈ {0.3, 0.5, 0.7, 0.9}
2. The verifier scores all B + 1 positions in one pass
3. A relaxation turns p_i into p̃_i. Linear acceptance uses (1−λ)p_i +
   λq_i. Modified Cactus raises the drafted token's probability to the
   largest γ with KL(p̃ ‖ p) ≤ δ, solving exactly by Newton steps across
   the block rather than with Cactus's second-order approximation, which
   breaks at large δ (Appendix E)
4. Left to right, accept y_i with probability min(1, p̃_i(y_i)/q_i(y_i)).
   At the first rejection, resample from normalize([p̃_i − q_i]+). If
   the whole block is accepted, take a bonus token from p

Sweeps: K ∈ {1, 2, 3, 4} for Dream and K ∈ {1, 2, 4, 8} (6 and 10 on
HumanEval) for DiffusionGemma. Linear λ in steps of 0.1, and Cactus δ
grids up to 20 (Table 5). The frontier is the non-dominated set over all
measured (K, leniency) points, in latency (time to finish the problem) and
in throughput (tokens per second). The paper reports both because either
alone can be gamed by output length (§4.2).

## Concepts

- **Speculative diffusion** — speculative decoding of an autoregressive
  verifier with a diffusion-LM drafter
- **Diffusion effort K** — denoising steps the drafter spends per drafting
  round, set directly or through a confidence threshold. The paper
  compares it to reasoning effort
- **Acceptance leniency** — how far the accept-reject target is moved from
  the verifier toward the drafter: λ for linear acceptance, δ (a KL
  budget) for Cactus. λ = 0 is the lossless rule of [LIT-376](../literature.d/LIT-376.md)
- **Linear acceptance** — target (1−λ)p + λq, chosen before the draft token
  is seen. Published earlier as collaborative decoding, linear
  interpolation and dynamic ensemble verification
- **Verifier agreement** — 1 − D_TV(p, p̃), the paper's per-token proxy for
  quality

## Connections

The accept-reject rule and the lenience idea are Leviathan et al.
([LIT-376](../literature.d/LIT-376.md), Appendix A.5) and Chen et al. ([LIT-375](../literature.d/LIT-375.md)). Theorem 1 answers a
question [LIT-376](../literature.d/LIT-376.md) raised without answering: which relaxation to use. The
drafter checkpoints are standalone diffusion LMs in the line of MDLM
([LIT-702](../literature.d/LIT-702.md)) and LLaDA ([LIT-217](../literature.d/LIT-217.md)). The paper cites LLaDA's confidence-threshold
sampling as one way to set diffusion effort, and that is how SDAR's effort
is set here. The verifiers are Qwen2.5 ([LIT-406](../literature.d/LIT-406.md)), Qwen3 ([LIT-182](../literature.d/LIT-182.md))
and Gemma 4 ([LIT-864](../literature.d/LIT-864.md)). The benchmarks are GSM8K ([LIT-389](../literature.d/LIT-389.md)), HumanEval
([LIT-388](../literature.d/LIT-388.md)) and GPQA ([LIT-416](../literature.d/LIT-416.md)). Of the other diffusion-drafter papers,
it evaluates DFlash (arXiv 2602.06036) as a released checkpoint, and cites
Speculative Diffusion Decoding (arXiv 2408.05636), DiffuSpec (arXiv
2510.02358), SpecDiff-2 (arXiv 2511.00606) and TiDAR (arXiv 2511.08923)
without running them. SpecDiff-2's appendix is cited for the claim that
multi-step drafting "does not typically yield benefit". This paper's
Appendix G.5 agrees for a one-step-trained drafter and disagrees for
standalone diffusion models. DSpark, the drafter DeepSeek-V4.1-Flash
ships ([LIT-877](../literature.d/LIT-877.md)), is evaluated here as a Qwen3-8B checkpoint
(block 7). Tree-based verification, from SpecInfer, is declared
orthogonal and out of scope. EAGLE-3 ([LIT-185](../literature.d/LIT-185.md)), Medusa and AR-drafter
speculative decoding beyond Figure 2b's single pair are not compared.

## Recommendations

- **R1** — When the drafter is a general-purpose diffusion LM rather than one
  trained to draft for this verifier, sweep its denoising steps and the
  acceptance leniency together, and choose from the joint frontier. No
  single step count is best across speeds. *Topic:* inference-optimization.
  *Status:* experimental. *Strength:* moderate within the paper (C3),
  single runs, single stream, 7B–32B. *Applies when:* the drafter can take
  more than one step and was trained as a standalone model
- **R2** — If you relax speculative acceptance at all, interpolate the
  target toward the draft linearly. That is the TV-optimal relaxation per
  token. *Status:* experimental. *Strength:* strong for the per-token
  optimality (C1). Untested against Cactus or other rules on accuracy at
  matched speed: the paper calls them "qualitatively similar"
- **R3** — With a drafter trained for one-step drafting on this verifier
  (DFlash, DSpark), verify exactly. Leniency bought little speed and cost
  most of the accuracy. *Strength:* weak (C10). One verifier, two
  benchmarks, read from a plot, not a claim the paper makes
- **R4** — Do not add denoising steps to a drafter distilled for one step.
  *Strength:* weak (C8)
- **R5** — Report a speculative-decoding speedup as a speed-accuracy
  frontier, in both latency and throughput, because each can be
  flattered by output length. *Topic:* analysis-and-evaluation.
  *Strength:* argued (§4.2), not tested

## Bearing on the record

**[SOTA-227](../practices.d/SOTA-227.md) (exact accept-reject decoding).** This is *evidence extending
it*, not contradicting it. Proposition 2 widens its admissible drafts: a
drafter that samples several positions in parallel through a stochastic
denoising trajectory keeps the exactness guarantee, as long as each token is
checked against the vector it was drawn from. [SOTA-227](../practices.d/SOTA-227.md)'s step 1, "running
the small model autoregressively", is therefore one case and not the rule.
Its speedup formula charges the draft γ·c, cost proportional to draft length.
For a diffusion drafter the round costs a + bK whatever the block length
(Eq. 7, Figure 6). On Dream-7B → Qwen2.5-32B a K = 1 round already costs
about as much as a verifier round. The paper also bears on [SOTA-227](../practices.d/SOTA-227.md)'s
summary claim "nothing traded away". That claim is true of the rule
[SOTA-227](../practices.d/SOTA-227.md) states. This paper is the record's first account of deliberately
trading it away, and its own Figure 5 suggests that with a well-trained
drafter the trade is a bad one (C10). [SOTA-227](../practices.d/SOTA-227.md)'s batch-size condition gets
nothing here: batch size is never stated or varied.

**[SOTA-229](../practices.d/SOTA-229.md) (scale the draft model's training data, EAGLE-3).** Not
evidence for or against. No drafter is trained, and EAGLE-3 ([LIT-185](../literature.d/LIT-185.md)) is
not compared. The one indirect bearing is that the two drafters trained
on the verifier's features, DFlash and DSpark, were the fastest at full
accuracy. Speed from training a drafter for its target is [SOTA-229](../practices.d/SOTA-229.md)'s
premise, not its claim.

**[SOTA-157](../practices.d/SOTA-157.md) (train as masked diffusion).** Its section on what would not carry
over lists "speculative decoding" among techniques that are "unnecessary"
or "incoherent" under a masked-diffusion decoder. This paper is the
inverse arrangement: masked-diffusion models (Dream, SDAR) used *inside*
speculative decoding as drafters for an AR verifier. It also argues that
diffusion LMs need an AR verifier because their accuracy "plateaus" below
AR models (§3.1, Table 1). That is *adoption-shaped evidence about the
role a diffusion model plays*, not evidence for or against [SOTA-157](../practices.d/SOTA-157.md)'s
training recommendation. [SOTA-157](../practices.d/SOTA-157.md)'s sentence holds for a model served on
its own and is incomplete as a statement about diffusion models and
speculative decoding.

**[SOTA-162](../practices.d/SOTA-162.md) (MTP heads, drafts as a by-product).** No bearing. Nothing
here uses a multi-token-prediction head.

**[LIT-217](../literature.d/LIT-217.md) (LLaDA).** Cited for confidence-threshold decoding only. Table 1's
standalone gaps are another data point for diffusion LMs at 7–8B trailing
AR models of similar or larger size on GSM8K and HumanEval. They are not
a controlled comparison, since the models differ in data and size.

**[LIT-877](../literature.d/LIT-877.md) (DeepSeek-V4.1-Flash).** That report ships DSpark as its
drafter without measuring it. This paper is a third-party measurement of
a DSpark checkpoint, on Qwen3-8B, not on DeepSeek's model. It is about
4× faster than Qwen3-8B at near-full accuracy on GSM8K, read from Figure
5. That is evidence that the DSpark method works on another target. It is
not evidence about V4.1-Flash.

No existing practice cites anything this paper shows to be wrong.

## Limitations

- Every main result is a plot. The text gives no speedup, no acceptance
  length for the measured runs, and no measure of how far the frontier
  moves
- One sample per problem, no seeds, no error bars on any frontier. A
  frontier built from the maximum over many noisy points is optimistic.
  GPQA has 198 questions, where one standard error is about 3 points
- Batch size and serving stack are unstated. Speed is Hugging Face
  inference on one H200, presumably one stream. Nothing transfers to
  batched serving without a measurement
- The AR-drafter baseline is a single motivating pair (Figure 2b) with an
  unstated draft length. EAGLE-style and Medusa-style drafters are absent.
  The trained diffusion drafters are run with their released procedures,
  and DFlash drafts greedily while the others sample
- Table 2 lists "Qwen3 verifier / Uno" against one checkpoint,
  s-sahoo/uno-qwen3-8B. Whether the shared verifier in Figure 5 is stock
  Qwen3-8B or the Uno checkpoint is not stated. It matters for DFlash and
  DSpark, which were trained on a particular verifier's features
- Benchmarks were chosen per pair after standalone scores were seen, and
  Appendix F.1 contradicts Figure 11 on whether DiffusionGemma ran on
  HumanEval
- The main figures use modified Cactus. The theorem is about linear
  acceptance, whose results are relegated to the appendix as
  "qualitatively similar"
- Theorem 1 and Proposition 2 are per-token. The authors flag the
  joint-distribution gap for Theorem 1
- Of this note: the figure values are read by eye from log-scale axes and
  could be off by 10–20%. Figures 3, 7, 8, 10, 11 and 13 were not read
  point by point

## Open questions

- At batch sizes above one, does the multi-step drafter's extra compute
  stay hidden behind the verifier's memory-bound pass? That decides whether
  diffusion effort is a free knob in serving
- Would a drafter trained for multi-step refinement on the verifier's
  features beat DFlash's lossless point? The paper's closing sentence asks
  for one and does not build it
- How does accuracy at matched speed compare between linear acceptance,
  Cactus and other relaxations, with error bars? The theorem's optimality
  is per-token TV, not downstream accuracy
- Does the exactness of Proposition 2 survive at block level for masked
  diffusion when a token committed at an early step is checked against the
  final-step marginals?
- How much of the joint frontier's advantage survives repeated sampling
  and a significance test?
