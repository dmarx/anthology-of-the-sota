---
number: 455
status: 'Read'
formerly:
- NOTE-tmp0way2
paper: 'LIT-888'
title: 'SpecDiff-2: Scaling Diffusion Drafter Alignment For Faster Speculative Decoding'
version: 1
date: '2026-12-09'
summary: >-
  A 7B masked-diffusion drafter, fine-tuned to maximize the expected
  accepted streak, drafts 16–32 tokens in one denoising pass. Verification
  uses a rule that accepts with the target's probability alone, which is
  lossless. Mean speed-up at 70B is 3.93–4.39× against EAGLE-2's
  2.93–3.52×, at an unstated batch, presumably 1, in single runs, with a
  drafter about 7× EAGLE-2's. At LLaMA-2-13B it loses to EAGLE-2. Read in
  full at arXiv v2, appendix included, with the main figures read from
  the rendered PDF.
---
<!-- pattern-ok-file: retired-citations SOTA-157, SOTA-229, SOTA-232 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-455: SpecDiff-2: Scaling Diffusion Drafter Alignment For Faster Speculative Decoding

Read in full from the arXiv v2 PDF (4 November 2025) as extracted text:
ten sections and Appendices A–D. Figures 1, 5, 6 and 7 were read from
the rendered PDF, so their numbers here are read off plots. Figures 2,
8, 9, 10, 11 and 12 were read only as their captions and the text
describe them. Code is not linked from the paper and was not inspected.

## Contribution

The same group's Speculative Diffusion Decoding (arXiv 2408.05636) used a
pretrained diffusion LM as the drafter. This paper aligns that drafter to
the target in two ways. At training time, streak-distillation fine-tunes
the drafter on the expected number of accepted tokens across the whole
draft window, not on the next-token match alone. At test time,
self-selection samples K drafts from one denoising pass and lets the
target pick the one it expects to accept furthest. Together they raise
Math500 speed-up over the unaligned drafter by about 45% at Qwen2.5-14B
and 72B (Table 3).

## Key insight

**A parallel drafter's positions are not equally aligned, so align the
window, not the first token.** An AR drafter conditions each token on
the previous draft tokens. A one-step denoiser produces γ position-wise
marginals from the prefix alone, so the j-th marginal is not conditioned
on tokens 1…j−1. Because the accepted streak is a sum of products of
per-position acceptances (Eq. 3), a loss that weights every position the
same, or only the first, optimizes the wrong thing. The second insight
comes from the same fact: one forward pass yields the marginals, and
sampling K joint drafts from them costs almost nothing. Multi-draft
search is therefore cheap for a diffusion drafter in a way it is not for
an AR one.

## Assumptions

- **Shared tokenizer**: every pair shares one (Table 1). Cross-tokenizer
  drafting is claimed as enabled (§5.2) and listed as future work (§9).
  It is not tested
- **Drafter**: DiffuCoder-7B (Qwen2.5 tokenizer, 130B tokens of
  specialized pretraining) for Qwen2.5-14B/72B-Instruct, at γ = 32.
  DiffuLLaMA-7B (LLaMA-2 tokenizer, 60B tokens mostly SlimPajama,
  [LIT-381](../literature.d/LIT-381.md)) for LLaMA-2-13B/70B-chat, at γ = 16. One denoising step (T = 1)
- **Drafter size**: 7B, against EAGLE-2's ∼1B at 70B (§7.1, "∼7×"), and
  "over 20×" EAGLE's at 13–14B (Appendix A)
- **Alignment data** (Appendix B.7): for Qwen, verifier completions at
  temperature 1.0, up to 32 per prompt on 128 prompts from GSM8K, Alpaca
  and LiveCodeBench, so at most 4,096. Less than one epoch was used. For
  LLaMA-2-13B, filtered beemo and UltraFeedback rows. For LLaMA-2-70B,
  togethercomputer/llama-instruct. Appendix B.1 implies LoRA adapters
  merged into the drafter; rank and learning rate are not given
- **Hardware** (Appendix B.1): one A100-80GB at 13–14B and two at 70B+,
  inference only, with Hugging Face Transformers and PyTorch. This is not
  an optimized serving stack
- **Batch**: not stated. The protocol runs one benchmark example at a
  time (Appendix B.5), so batch 1 is the evident setting
- **Temperatures**: verifier temperature 0 or 1 (Table 2). Appendix B.3
  forces `do_sample=True` with "a small but positive temperature", so
  "temperature 0" may be near-greedy sampling. Drafter temperature is
  separate, said to be 1.5 (§6), and Figure 5 shows 0.1, 1.0 and 2.0
- **Runs**: no seeds, repeat counts, prompt counts (`--limit` is not
  given) or error bars anywhere

## Key results

- **Table 2** (70B, two A100s, wall-clock speed-up against plain
  decoding, with mean τ counting the verifier's bonus token):

  | target | temp | SpS | EAGLE | EAGLE-2 | SpecDiff-2 |
  |---|---|---|---|---|---|
  | Qwen2.5-72B | 0 | 1.70× | 2.24× | 2.94× | 4.29× (τ 5.98) |
  | LLaMA-2-70B | 0 | 1.29× | 2.86× | 3.48× | 3.93× (τ 5.49) |
  | Qwen2.5-72B | 1 | 1.66× | 2.01× | 2.93× | 4.39× (τ 6.14) |
  | LLaMA-2-70B | 1 | 1.34× | 2.86× | 3.52× | 4.27× (τ 5.98) |

  The best cell is 5.51× (Qwen2.5-72B, HumanEval, temperature 1).
  SpecDiff-2 is ahead of EAGLE-2 in all 12 cells. The narrowest margins
  are LLaMA-2-70B on Math500 at temperature 0, 3.61× against 3.48×, and
  Qwen2.5-72B on GPQA at temperature 1, 2.65× against 2.52×. On math and code the average is 4.71× against 3.43×, and
  on QA 3.24× against 2.80× (§7.1)
- **Table 4** (13–14B, one A100), mean speed-up: Qwen2.5-14B 3.98×
  against EAGLE-2's 2.73× at temperature 0, and 3.41× against 2.86× at 1.
  LLaMA-2-13B 3.22× against 3.48× at 0, and 2.92× against 3.47× at 1. The
  Qwen2.5-14B temperature-0 mean includes HumanEval at 6.17× (τ 10.8),
  which falls to 3.83× at temperature 1
- **Table 3** (Math500, greedy): SpecDiff → SpecDiff-2 is 3.19× → 4.62×
  at 72B and 2.51× → 3.65× at 14B
- **Figure 7** (plot): streak-distillation alone, Math500. Qwen2.5-14B
  goes 2.55× → about 3.15× by 10k steps, then 3.1–3.27× to 60k. Qwen2.5-72B
  goes 3.15× → 3.94× by 5k steps, then 3.94–4.18×. EAGLE-2 reference
  lines sit at about 2.87× and 3.13×. ≤ 75 GPU-hours (§7.3)
- **Figure 5** (plot), speed-up against K at three drafter temperatures:

  | target | temp | K = 1 | K = 8 |
  |---|---|---|---|
  | Qwen2.5-72B | 0.1 | 4.35× | 4.34× |
  | Qwen2.5-72B | 1.0 | 4.23× | 4.45× |
  | Qwen2.5-72B | 2.0 | 3.98× | 4.61× |
  | Qwen2.5-14B | 0.1 | 3.35× | 3.35× |
  | Qwen2.5-14B | 1.0 | 3.37× | 3.58× |
  | Qwen2.5-14B | 2.0 | 3.07× | 3.58× |

  The "+20% at K = 8" of §7.3 is measured against the temperature-2.0
  single draft. Against the best single draft it is about +6% at both
  sizes
- **Figure 6** (plot), a 15 s budget on Math500 at Qwen2.5-72B: accuracy
  0.55 plain, 0.81 with SpecDiff, 0.86 at 30k and at 60k distillation
  steps without self-selection, and 0.90 with SpecDiff-2
- **Figure 12**: τ over the base drafter is +65% for streak-distillation
  against +48% for DistillSpec at Qwen2.5-14B, with 40k steps each,
  distilled on Math500 prompts
- **Figure 2**: later positions are accepted about 3.2× as often under
  streak-distillation as under AR distillation. Qwen2.5-14B, 20k steps,
  evaluated on Alpaca

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | SpecDiff-2 is faster than EAGLE-2 at 70B | moderate | Table 2: all 4 means and all 12 cells, the narrowest LLaMA-2-70B Math500 at temperature 0 (3.61× against 3.48×). Single runs, batch 1, HF stack, 7B drafter against ∼1B, differently trained |
| C2 | SpecDiff-2 is "a new state of the art" for lossless acceleration | weak | Fails at LLaMA-2-13B (Table 4). EAGLE-3 not run. No Medusa, MTP or matched-size distilled AR drafter |
| C3 | "+55% over previous baselines" (abstract, §10) | unsupported | No number in the paper computes to it. The table maxima are +49.8% over EAGLE-2 and +45.5% over SpecDiff |
| C4 | Streak-distillation aligns better than DistillSpec-style distillation | weak | Figure 12 and Figure 2: one verifier, single runs, plots only, training prompts overlapping evaluation in Figure 12 |
| C5 | Streak-distillation adds about +30% speed-up at ≤ 75 GPU-hours | moderate | Figure 7: two verifiers, one benchmark. Most of the gain comes in the first 5–10k steps |
| C6 | Self-selection adds about +15% | weak | Figure 5: about +16% against a temperature-2.0 single draft, about +6% against the best single-draft temperature |
| C7 | The deployed acceptance rule is lossless | strong | Not proved in the paper, which proves the Leviathan rule (C.1). The record's one-line check: P(out = y) = p(y) for any proposal independent of the acceptance draws |
| C8 | All evaluations are out of distribution | contradicted | Appendix B.7 and Figure 12 put GSM8K, Alpaca, LiveCodeBench and Math500 prompts in distillation. Benchmark names conflict between Table 2's header and caption |
| C9 | Diffusion drafters "excel when the target distribution is more structurally constrained" | weak | §7.1: code > math > QA. Confounded with the Qwen drafter being a code model, which the paper itself notes ("when the drafter specialize") |
| C10 | "Acceleration-compute" is "a unique and novel scaling paradigm" | unsupported | §7.2: a fixed-wall-clock accuracy gain that follows arithmetically from any speed-up. Accuracy without a budget is unchanged by construction |
| C11 | Self-selection's verifier overhead is "negligible" | weak | Asserted for K × γ up to 256 tokens per pass. Measured only at what appears to be batch 1, and the timers in Appendix B.8 are not reported |

## Method

1. **Draft**: append γ [MASK] tokens to the prefix and run one denoising
   step of the 7B DLM, which gives marginals q_1…q_γ. The paper notes
   that the drafter has no KV cache support (§9), so each draft presumably
   re-encodes the prefix
2. **Sample K drafts** independently per position from the marginals, at
   drafter temperature T
3. **Score**: build a token tree from the K drafts and run the verifier
   once with a tree attention mask. For each draft, compute the expected
   streak, the sum over m of the product of p(x_j | prefix, x_<j) for
   j ≤ m (Eq. 7). Pick the argmax
4. **Verify**: walk the chosen draft. Accept x_i with probability
   p(x_i | ·). On rejection, sample from p with x_i zeroed and
   renormalized. Algorithm 1 as printed continues the loop after a
   replacement, while Appendix B.4 reports per-pass streaks. Either
   reading is lossless if the verifier's distribution is recomputed
   after a replacement
5. **Train-time**: streak-distillation maximizes, over prefixes s and
   verifier-sampled continuations x ∼ P, the sum over m of the product of
   q_j(x_j | s; θ) for j ≤ m (Eq. 6). The verifier is frozen throughout

## Concepts

- **Greedy acceptance** — the paper's name for accepting a drafted token
  with probability p(x), ignoring q. Introduced as an "analytical device"
  for deriving the loss (§5.1), then deployed as the verification rule
  (§5.2). It is not greedy decoding
- **Accepted streak, Tokens_Draft** — the expected number of tokens
  committed from a draft of length γ: the sum over m of products of
  position-wise acceptances. Reported in tables as τ with the bonus token
- **Self-selection** — the verifier chooses among K drafts before
  verification, by expected streak
- **Acceleration-compute scaling** — the paper's name for more alignment
  or drafting compute buying more accuracy under a fixed wall-clock
  budget

## Connections

The draft-then-verify arrangement and the SpS baseline's rule are
Leviathan et al. ([LIT-376](../literature.d/LIT-376.md)), whose proof is reprinted as Theorem C.1. Chen
et al. ([LIT-375](../literature.d/LIT-375.md)) is the other origin the paper cites. The diffusion
formulation is MDLM's ([LIT-702](../literature.d/LIT-702.md)) and Shi et al.'s, the latter not in the
record. DiffuLLaMA comes from converting LLaMA-2 to diffusion ([LIT-381](../literature.d/LIT-381.md)).
DiffuCoder (arXiv 2506.20639) is not in the record. The direct
predecessor is arXiv 2408.05636, filed concurrently. EAGLE ([LIT-939](../literature.d/LIT-939.md)) and EAGLE-2 ([LIT-936](../literature.d/LIT-936.md)) are baselines. EAGLE-3 ([LIT-185](../literature.d/LIT-185.md)) was attempted and
dropped as not reproducible, with no detail. DistillSpec ([LIT-911](../literature.d/LIT-911.md)) is the alignment baseline in Appendix A.5. Targets are Qwen2.5 ([LIT-406](../literature.d/LIT-406.md)) and LLaMA-2. The benchmarks are
MATH ([LIT-411](../literature.d/LIT-411.md)), HumanEval ([LIT-388](../literature.d/LIT-388.md)) and GPQA ([LIT-416](../literature.d/LIT-416.md)).

## Recommendations

- **R1** — When the drafter is a one-step parallel (diffusion) model,
  align it on the expected accepted streak over the whole window, not
  on next-token agreement. *Topic:* inference-optimization. *Status:*
  experimental. *Strength:* weak to moderate (C4, C5). One group, two
  drafters, Qwen verifiers for the ablations, single runs.
  *Applies when:* you are fine-tuning a parallel drafter to a fixed target
- **R2** — If your drafter produces per-position marginals in one pass,
  sample several drafts and let the target choose before verifying.
  Tune drafter temperature jointly with K. *Strength:* weak (C6). About
  +6% over a well-chosen single draft, at batch 1 only
- **R3** — A lossless verification rule exists that needs only the
  target's probability of the drafted token: accept with p(x), else
  resample from p without x. Use it when the drafter has no calibrated
  probabilities. *Strength:* strong for losslessness (C7). For acceptance
  it is no better than the standard rule on a single sampled draft, and
  untested against it
- **R4** — Report speculative-decoding speed-ups with the batch size, the
  drafter size relative to the baseline's, and whether the evaluation
  prompts were in the drafter's alignment data. *Strength:* not from this
  paper. It is what C1 and C8 lack

## Bearing on the record

**[SOTA-227](../practices.d/SOTA-227.md)** (decode with a draft and an accept-reject rule). This paper
is adoption of that arrangement with a new drafter. It is not new
evidence for [SOTA-227](../practices.d/SOTA-227.md)'s claims, and it is not a contradiction. Two of
[SOTA-227](../practices.d/SOTA-227.md)'s sentences are incomplete in the light of it:

- "Any model that exposes logits over the same vocabulary is admissible
  as the draft. The accept-reject rule — not the draft's quality — is
  what carries the guarantee." The second sentence holds. The first is a
  property of the Leviathan–Chen rule, not of lossless verification in
  general. The rule here needs no drafter logits at all: any proposer of
  tokens in the target's vocabulary is admissible. The cost is that, for
  one draft sampled from q, it accepts Σ q·p ≤ Σ min(p, q), so it buys
  calibration-freedom with acceptance
- The condition "Draft and target must share a tokenizer and vocabulary.
  The rule compares per-token probabilities from both models at the
  same positions." Shared vocabulary still binds, since the target must
  score the drafted tokens. The reason given is the Leviathan rule's,
  and it does not bind the rule here. The paper's cross-tokenizer claim
  is untested
- [SOTA-227](../practices.d/SOTA-227.md)'s batch-size condition gains nothing. Batch is not stated,
  the evident setting is 1, and self-selection spends more verifier
  compute per step, which is exactly what [SOTA-227](../practices.d/SOTA-227.md) says erodes as batch
  grows

**[SOTA-229](../practices.d/SOTA-229.md)** (scale the draft's training data). This paper does not test
it and does not contradict it. Its "train-time scaling" (Figure 7) is
optimizer steps on a fixed corpus of at most 4,096 completions, not a
data range. The curve jumps in the first 5–10k steps and then flattens,
which is the shape [SOTA-229](../practices.d/SOTA-229.md) says EAGLE's had, but on a different axis. It
also leaves [LIT-185](../literature.d/LIT-185.md) out as "not reproducible in our environment". That
sentence is not evidence against [LIT-185](../literature.d/LIT-185.md), because no configuration,
numbers or error are given.

**[SOTA-157](../practices.d/SOTA-157.md)** (train the LM as masked diffusion). It does not move it. The
drafters are AR models converted to diffusion ([LIT-381](../literature.d/LIT-381.md); [SOTA-232](../practices.d/SOTA-232.md) is the
practice that recommends conversion), used as proposers for an AR
target. The paper's interest in diffusion is drafting latency, and it
says nothing about diffusion as a training objective for the served
model. DiffuLLaMA being the weaker drafter (Appendix A) is a small,
confounded data point for [SOTA-232](../practices.d/SOTA-232.md)'s converted models. DiffuCoder had
more than twice the pretraining tokens, 130B against 60B.

**[SOTA-162](../practices.d/SOTA-162.md)** (MTP heads, drafts as a by-product). It does not move it. No
MTP or Medusa drafter is compared.

**[LIT-376](../literature.d/LIT-376.md) and [LIT-375](../literature.d/LIT-375.md)**. SpS with a same-family 7B AR drafter reaches
only 1.29–1.70× mean speed-up at 70B, τ 1.70–1.94 (Table 2), with draft
length unreported and no alignment. Read with care. It is the paper's
weakest-looking baseline and the only one at matched drafter size, so it
is where an unfair comparison would show, and the paper gives no means
to rule one out.

## Limitations

- Single runs, no variance, no prompt counts
- Batch size unstated, and evidently 1. Hugging Face and PyTorch on
  A100s, not a serving engine. EAGLE baselines run in their own
  implementations, hardware presumably the same
- Unmatched comparison: a 7B drafter, aligned per verifier, against
  ∼1B EAGLE heads. The same-size AR drafter (SpS) is not aligned
- Train/evaluation overlap: Figure 12 is distilled on Math500 prompts,
  and the Qwen corpus includes GSM8K, Alpaca and LiveCodeBench. This
  contradicts §6's "all tested benchmarks lie outside the
  training/fine-tuning distribution"
- Internal inconsistencies:
  - Table 2's caption (Math-500, LiveCodeBench, MT-Bench; "four base
    models") disagrees with its columns (Math-500, HumanEval, GPQA) and
    with its two models
  - The stated drafter temperature of 1.5 has no curve in Figure 5
  - "∼7×" and "over 20×" are both given for the drafter-size ratio
  - Algorithm 1's loop disagrees with B.4's per-pass streaks
  - The abstract's "+55%" matches no table
- No KV cache for the drafter (§9), so draft cost grows with prefix
  length. Generation was capped at 3,096 tokens in Appendix D, and long
  contexts are not tested
- No proof of the deployed rule's losslessness, and no comparison of its
  acceptance with the standard rule's
- Of this note: Figures 2, 8–12 not read as plots. Plot readings in
  Figures 5–7 are approximate to about ±0.03×

## Open questions

- Does a 7B AR drafter, distilled for the same GPU-hours (DistillSpec, or
  streak-distillation adapted to AR), match the diffusion drafter? That
  isolates the factorization from size and alignment
- What does the speed-up do at batch 8, 32 and 64 in a serving engine,
  where self-selection's K × γ verifier tokens compete with real work?
- How much acceptance does the p(x) rule give up against min(1, p/q) on
  a single draft? Would Leviathan verification of the selected draft be
  better, given that the drafter's q is available?
- Does the result hold on prompts with no overlap with the distillation
  corpus, and with a drafter that is not a code model on non-code tasks?
