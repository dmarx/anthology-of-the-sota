---
number: 476
status: Read
formerly:
- NOTE-tmpbu9zk
paper: LIT-917
title: 'Speculative Diffusion Decoding: Accelerating Language Generation through Diffusion'
version: 1
date: '2026-12-09'
summary: >-
  A 110M masked-diffusion drafter proposes 15–20 tokens in 2 passes for the
  standard accept-reject rule. Greedy only, one measurement per cell over
  200 prompts, batch size unstated. 1.22–1.75× over a GPT-2 drafter on
  1.5B and 2.7B targets with autoregressive warm-up, 0.98–1.50× without it;
  0.86× of EAGLE-2 on Vicuna 33B. Exactness under sampling is not argued
  for a drafter that unmasks out of order. Read in full at arXiv v4,
  appendices included.
---
<!-- pattern-ok-file: retired-citations SOTA-157, SOTA-229 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-476: Speculative Diffusion Decoding: Accelerating Language Generation through Diffusion

Read in full from the arXiv v4 PDF (10 February 2025) as extracted text:
eight sections, references and Appendices A–E. Figures 1–4 were not
inspected: Figure 1 is a schematic, Figure 2 is the `γ`/`T` sensitivity
study, and Figures 3 and 4 are histograms of accepted draft lengths. Their
content is recorded only as the captions and text describe it. Earlier
arXiv versions were not compared.

## Contribution

Speculative decoding with a discrete diffusion model as the drafter. The
drafter fills all `γ` draft positions together over `T` denoising passes,
and the target verifies the draft under the rule of [LIT-376](../literature.d/LIT-376.md) and [LIT-375](../literature.d/LIT-375.md),
unchanged. Drafting cost then depends on `T` rather than `γ`, so the draft
can be long. Before this, the non-autoregressive drafter in the literature
was a masked language model needing extra training, with under 2× reported
(§2).

## Key insight

**A drafter that writes the whole draft at once makes draft length cheap,
so a lower acceptance rate can still pay.** The expected tokens per
iteration is `(1 − α^(γ+1)) / (1 − α)` (Eq. 2). An autoregressive drafter
pays `γ` passes for it, and a diffusion drafter pays `T`. At `α = 0.88`
and `γ = 20` that is about 7.8 tokens for 2 drafter passes; an
autoregressive drafter at `α = 0.85` and `γ = 7` gets about 4.8 for 7.
The paper's tables are consistent with that arithmetic, which is the
record's, not the paper's.

## Assumptions

- **Greedy decoding throughout** (§6.1: "temperature = 0"). Every speedup
  is a greedy speedup
- Long generations: 1,024 tokens on CNN/DM and OpenWebText, 512 on
  MT-Bench (Table 5). The authors say the method is weaker on short ones
  (§8)
- Small targets for the drafter comparison: GPT-2 XL (1.5B) and GPT-Neo
  (2.7B), in 32-bit. Vicuna 33B in 16-bit for the EAGLE comparison
- A shared tokenizer. The released MDLM uses GPT-2's, which GPT-2 XL and
  GPT-Neo share. For Vicuna a new MDLM was pretrained with the Llama 1
  tokenizer (§6.2, §8)
- Two A100 80GB GPUs, CUDA 12.2, FlashAttention. Batch size is not stated.
  How two GPUs were used for a 1.5B target is not stated
- One measurement per cell: 200 randomly selected samples per CNN/DM and
  OpenWebText cell, 160 for MT-Bench (Appendix C). No seeds, spread or
  error bars
- Hyperparameters "optimized empirically" (§6.2). It is not said whether
  the autoregressive baseline's `γ` was tuned the same way; its `γ` varies
  between 7 and 9 by cell, which suggests it was tuned

## Key results

- **Against an autoregressive drafter** (Table 2), wall-clock speedup over
  plain decoding, with the first 100 tokens drafted autoregressively:

  | task | target | GPT-2 drafter (`γ`, `α`, speedup) | MDLM drafter (`γ`, `α`, speedup) | ratio |
  |---|---|---|---|---|
  | CNN/DM | GPT-2 XL | 8, 0.92, 3.58× | 15, 0.87, 4.80× | 1.34 |
  | CNN/DM | GPT-Neo | 9, 0.95, 5.45× | 15, 0.88, 6.63× | 1.22 |
  | OWT | GPT-2 XL | 8, 0.93, 3.66× | 15, 0.89, 5.38× | 1.47 |
  | OWT | GPT-Neo | 7, 0.85, 4.12× | 20, 0.88, 7.23× | 1.75 |

  The ratio column is the record's. The paper states "1.45–1.75×"
- **Without the autoregressive warm-up** (Table 4): 3.82× (`γ` 10, `α`
  0.75), 5.32× (15, 0.77), 4.06× (15, 0.78), 6.19× (15, 0.82) in the same
  order. Against the GPT-2 drafter that is 1.07, 0.98, 1.11 and 1.50. The
  warm-up adds 17–33%, with `γ` changed at the same time in two cells
- **Against EAGLE and EAGLE-2** (Table 3, Vicuna 33B, MT-Bench): speedup
  2.73×, 3.03× and 2.61× for SpecDiff; acceptance 0.80, 0.84, 0.76; `γ` ≈5,
  ≈6, 15; FLOPs per draft 2.01e10, 8.35e10, 5.53e10; drafter 990M, 990M,
  141M. The baselines are marked as "collected using Spec-Bench". Whether
  they ran on the same hardware is not said
- **SEDD as drafter** (Table 6, OpenWebText, fine-tuned): 2.13× (GPT-2 XL,
  `α` 0.70) and 2.96× (GPT-Neo, 0.77), both below the GPT-2 drafter.
  Unfine-tuned acceptance below 0.2
- **Settings** (Table 5): `T = 2` diffusion steps everywhere, "ddpm cache"
  sampling. Appendix A states the optimum is `T ≤ 5`. The text says `γ`
  between 10 and 20 "worked well" and speed is more sensitive to `T`
  (§6.2, Figure 2, one setting)
- **Tokens per draft** are not tabulated. Figures 3 and 4 show their
  distribution and were not inspected

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | A diffusion drafter verified by the standard rule beats a size-matched autoregressive drafter on long greedy generations | moderate | Table 2: four cells, 1.22–1.75×, one measurement each, small targets. Partly from the autoregressive warm-up (Table 4: 0.98–1.50×) |
| C2 | The output is the target's, so quality is unchanged | strong at temperature 0, not shown otherwise | Greedy verification returns the target's argmax whatever the drafter proposes. No sampled run. See Method on exactness under sampling |
| C3 | SpecDiff is "up to 1.75x" faster than "existing speculative decoding approaches" | weak | One cell against a GPT-2 drafter. Against EAGLE-2 it is 0.86× (Table 3) |
| C4 | SpecDiff reaches "70–85%" of EAGLE and EAGLE-2 with 33% fewer FLOPs per draft | weak | Table 3 gives 96% and 86%. FLOPs are 34% below EAGLE-2 and 2.75× EAGLE. Drafter sizes and training differ |
| C5 | Pretrained diffusion models can be used as drafters "requiring no additional training" | weak | True for MDLM on GPT-2-tokenizer targets. Vicuna needed a new MDLM and distillation. SEDD needed fine-tuning (α < 0.2 without) |
| C6 | Speed is robust to `γ` in 10–20 and sensitive to `T` | weak | §6.2 and Figure 2, one task and one target. The figure was not inspected |
| C7 | SpecDiff's speedups are "at least as significant as" standard speculative decoding | contradicted | §4.1. Table 4's CNN/DM GPT-Neo cell is 5.32× against 5.45× |
| C8 | Acceptance has a lower bound increasing in `T` | weak | Appendix A. A continuous probability-flow-ODE convergence theorem applied to a discrete masked diffusion, with an unknown constant. Not evaluated |
| C9 | Drafter over-confidence lowers acceptance at temperature above zero | unmeasured | §8 and Appendix E give the mechanism and no numbers |

## Method

Algorithm 1, for one iteration from prefix `x_{0:i}`:

1. **Draft.** Run the diffusion model `T` times over the prefix
   concatenated with `γ` noised positions, giving per-position
   distributions `q_{i+1..i+γ}`. Sample the draft from the final step and
   keep `q`. The algorithm writes the initial state as Gaussian noise
   `N(0, σ_T I)`; for MDLM it is the all-mask sequence
2. **Verify.** Run the target once on all `γ + 1` prefixes for `p`
3. **Accept.** Left to right, accept `x_j` with probability
   `min(1, p_j(x_j)/q_j(x_j))`. At the first rejection resample from
   `norm(max(0, p − q))`. If none are rejected take one more token from `p`
4. **Warm-up** (§4.1, §6.2). With a drafter not aligned to the target,
   draft the first 100 tokens with an autoregressive drafter instead

**On exactness.** Steps 2–4 are [LIT-376](../literature.d/LIT-376.md)'s rule, so the paper inherits its
guarantee by citation and does not argue it again. That guarantee assumes
each draft token was drawn from the recorded `q_j` given the tokens to its
left. A masked-diffusion drafter at `T = 2` unmasks some positions in the
first pass and fills the rest in the second, conditioned on the first.
A token can therefore be drawn conditioned on tokens to its right, and a
left token on a right one. Whether the recorded `q` then still makes the
composite sampler exact is not addressed. At temperature 0 it does not
matter: the target's distribution is one-hot, a draft token is accepted
only if it is the target's argmax, and any rejection resamples the argmax.
Every reported result is in that regime. This is the record's reading,
not a claim of the paper.

## Concepts

- **SpecDiff** — the paper's name for speculative decoding with a discrete
  diffusion drafter
- **`T`** — the number of diffusion (denoising) passes per draft. It
  takes the role `γ` plays in drafting cost for an autoregressive drafter
- **Sequence initialization** — drafting the first 100 tokens of a
  generation with standard speculative decoding, then switching to the
  diffusion drafter
- **`α`** — per-token acceptance rate, `1 − E(D_LK(p, q))` after
  [LIT-376](../literature.d/LIT-376.md), which the paper shows equals the total variation distance

## Connections

The algorithm is [LIT-376](../literature.d/LIT-376.md)'s, with [LIT-375](../literature.d/LIT-375.md) as the independent statement of
the same rule; both are the paper's baseline. The drafters are MDLM
([LIT-702](../literature.d/LIT-702.md)) and SEDD ([LIT-701](../literature.d/LIT-701.md)). The paper repeats SEDD's "32× fewer function
evaluations" for comparable perplexity as a motivation. It cites
multi-token prediction ([LIT-163](../literature.d/LIT-163.md)) as a related way to sample blocks and does
not compare against it. Medusa ([LIT-912](../literature.d/LIT-912.md)), EAGLE ([LIT-939](../literature.d/LIT-939.md)) and EAGLE-2 ([LIT-936](../literature.d/LIT-936.md)) are cited; Hydra, lookahead decoding, prompt-lookup decoding, SpecInfer and the Spec-Bench suite are cited and not in the record. EAGLE-3 ([LIT-185](../literature.d/LIT-185.md)) postdates v1 and is not cited. The
Vicuna drafter is aligned by distillation after Zhou et al. (DistillSpec, [LIT-911](../literature.d/LIT-911.md)). It is the first of several papers on diffusion drafters
filed together; the others are 2510.02358, 2602.06036, 2511.00606,
2511.08923, 2610.31819 and 2607.12422, each read separately.

## Recommendations

- **R1** — For long greedy generations where the draft model can be
  chosen freely, consider a diffusion language model as the drafter and
  draft longer than an autoregressive drafter would (`γ` 10–20). Tune the
  number of denoising passes, which sets the drafting cost, rather than
  `γ`. *Topic:* inference-optimization. *Status:* experimental.
  *Strength:* weak to moderate (C1, C6). *Applies when:* greedy,
  generations around 1,000 tokens, a drafter sharing the target's
  tokenizer
- **R2** — If the diffusion drafter is not aligned to the target, draft
  the start of the generation with an autoregressive drafter. *Strength:*
  weak. Tables 2 and 4 differ in `γ` as well
- **R3** — Do not expect a diffusion drafter to help under sampling until
  its calibration is addressed. *Strength:* an authors' statement with no
  measurement (C9)

## Bearing on the record

**[SOTA-227](../practices.d/SOTA-227.md): evidence that widens step 1, from one group at small scale.**
[SOTA-227](../practices.d/SOTA-227.md) says "any model that exposes logits over the same vocabulary is
admissible as the draft" and then tells the reader to draft "by running
the small model autoregressively". This paper is the record's first
measurement of a drafter that is not autoregressive, verified by the same
rule. It also changes [SOTA-227](../practices.d/SOTA-227.md)'s cost formula. The `γ·c` term in the
denominator is the autoregressive drafter's; for a drafter that writes the
draft in `T` passes it is `T·c` (Appendix A, Eq. 3). It confirms
[SOTA-227](../practices.d/SOTA-227.md)'s tokenizer condition the hard way: the authors pretrained a new
MDLM to share Vicuna's vocabulary. It says nothing about [SOTA-227](../practices.d/SOTA-227.md)'s batch
size condition, since batch size is not stated, and nothing about its
exactness beyond the greedy case.

**[SOTA-229](../practices.d/SOTA-229.md): no bearing on its claim, and a rival that loses.** [SOTA-229](../practices.d/SOTA-229.md) is
about the returns to an EAGLE-style drafter's training data. This paper's
one comparison with that line has SpecDiff below EAGLE-2 (2.61× against
3.03×) with a drafter a seventh the size, trained on unstated distillation
data. It does not test data scaling for either drafter.

**[SOTA-162](../practices.d/SOTA-162.md): not compared.** The paper names multi-token prediction
([LIT-163](../literature.d/LIT-163.md)) as related and runs nothing against it. MTP heads and a diffusion
drafter are alternative ways to get a draft without a separate
autoregressive model; the record has no comparison between them.

**[SOTA-157](../practices.d/SOTA-157.md): incomplete in one line.** Its cost sort lists speculative
decoding among what "does not carry over" under a masked-diffusion
decoder. That is about a diffusion model as the served model. This paper
is the other direction, where a diffusion model enters an autoregressive
stack as the drafter. That is no evidence for [SOTA-157](../practices.d/SOTA-157.md)'s recommendation.

**[LIT-702](../literature.d/LIT-702.md) and [LIT-701](../literature.d/LIT-701.md): a use, with one sentence reversed.** The MDLM
drafter is [LIT-702](../literature.d/LIT-702.md)'s released 110M model, trained on OpenWebText. The best
cell, 7.23×, is measured on that corpus, and the paper does not say so.
Appendix D explains SEDD's weaker drafting by SEDD "exhibit[ing] lower
perplexity compared to MDLM, resulting in a lower acceptance rate". Lower
perplexity is better, and [LIT-702](../literature.d/LIT-702.md) reports MDLM's as lower than SEDD's, so
the sentence is reversed as written. The likely intended reading is that
SEDD's perplexity is higher.

**[LIT-217](../literature.d/LIT-217.md): not touched.** The drafters here are 110M and 141M. Nothing
tests a drafter at LLaDA's 8B scale.

**No theory in the record bears on it.** Appendix A's bound is not filed
as one; see C8.

## Limitations

- Greedy decoding only. No sampled run, though the algorithm is written
  for sampling
- Batch size not stated; the setting reads as one sequence at a time
- One measurement per cell over 200 or 160 prompts, with no spread
- The drafter comparison is on 1.5B and 2.7B targets in 32-bit. Only one
  33B target, on one benchmark, compared with EAGLE and EAGLE-2
- Table 2's results include 100 autoregressively drafted tokens, and the
  ablation without them changes `γ` as well
- The best result is on the drafter's training corpus
- The EAGLE numbers come from Spec-Bench and the "Overall" column compares
  different task sets
- Appendix A's bound is not evaluated and rests on a continuous-time
  theorem
- Of this note: Figures 1–4 were not inspected, so the `γ`/`T` sensitivity
  and the accepted-length histograms are recorded from captions and text.
  Earlier arXiv versions were not compared with v4

## Open questions

- Is the accept-reject rule exact under sampling for a drafter that
  unmasks out of order, and if not, what `q` restores it?
- What happens at batch sizes above 1, where a 15–20-token draft costs
  target compute that is no longer idle ([SOTA-227](../practices.d/SOTA-227.md)'s condition)?
- Against EAGLE-3 ([LIT-185](../literature.d/LIT-185.md)), or against an EAGLE-2 head of matched size,
  where does a diffusion drafter stand?
- Does the advantage over an autoregressive drafter hold on corpora the
  diffusion drafter was not trained on, without the warm-up?
