---
status: Read
paper: LIT-tmpjaeqc
title: 'DistillSpec: Improving Speculative Decoding via Knowledge Distillation'
version: 1
date: '2026-12-09'
summary: >-
  Distils a separate autoregressive drafter on the target's logits, so that
  speculative decoding accepts more of its tokens and stays exactly
  lossless. T5-Small (77M) for T5-XL (3B), one TPUv4, batch 1: the
  distilled drafter is 2–24% faster in wall clock than the same drafter
  fine-tuned on ground truth. The recipe grid holds drafter, target and
  steps fixed and finds model-generated data better than a fixed dataset
  everywhere. Training on target outputs with one-hot labels gets most of
  the gain. No divergence wins consistently. Single runs. Read in full at
  arXiv v2, appendix included, with Figures 1, 2, 5 and 6 read from the
  rendered PDF.
---
<!-- inactive-ok-file: SOTA-157, SOTA-229, SOTA-420, SOTA-tmpo8yhr — Proposed; cited as related work, its status noted where it bears -->

# NOTE-tmplwwrm: DistillSpec: Improving Speculative Decoding via Knowledge Distillation

Read in full from the arXiv v2 PDF (31 March 2024, the ICLR 2024 camera
ready) as extracted text: six sections, Appendix A (divergences, the proof
of Theorem 4.1, algorithms), B (data, models, distillation, evaluation)
and C (all additional results). v1 (12 October 2023) was not compared.
Figures 1, 2, 5 and 6 were read from the rendered pages. The appendix
figures C.1–C.30 were not, so the per-task BIG-Bench Hard bars, the
training curves and the model-garden curves under sampling are recorded
only as their captions describe them.

## Contribution

A controlled study of how to train the drafter for speculative decoding.
[LIT-376](../literature.d/LIT-376.md) had made any logit-exposing model a valid drafter and tied its
value to one quantity, the acceptance rate. This paper trains a small
drafter to raise that rate by knowledge distillation from the target,
and varies the training data (fixed set, drafter-generated,
target-generated, mixed) and the divergence (FKL, JSD, RKL, TVD) with the
drafter, target and training budget held fixed. It also proves that
on-policy training (on the drafter's own samples) bounds the acceptance
rate, which is measured on the target's samples.

## Key insight

**A drafter is a student graded on agreement with its teacher, not on the
task.** The token acceptance rate is one minus the total variation
distance between the two next-token distributions ([LIT-376](../literature.d/LIT-376.md)'s Corollary
3.6). So the drafter's job is distributional alignment along the
sequences that will actually be verified. The paper concludes two things
from that. A fixed dataset is the wrong place to measure alignment,
because neither model's outputs look like it. And a better student is not
a better drafter: across recipes, draft-task accuracy and speedup are only
weakly correlated (Figure 5a).

## Assumptions

- Exact speculative sampling, one draft chain of fixed length γ ∈ {3, 5,
  7}, no tree. Verification at the target's temperature, greedy (T = 0)
  or T = 1 (§3, Algorithm A.1)
- White-box access to the target's next-token distribution during
  training. None at inference: the drafter is a stand-alone model and
  reads no target features (§4)
- Task-specialised models. T5 v1.1 encoder-decoders (LM-adapted, then
  fine-tuned per task: XSum, CNN/DM, WMT EnDe, GSM8K) and a decoder-only
  pair trained on LM1B. Draft 77M T5-Small, target 3B T5-XL, about 1/39 of
  its size, with T5-XXL (11B) as a second target in transfer only. LM1B
  draft 33M for a 234M target (§5.1, B.2)
- The undistilled baseline is the same T5-Small fine-tuned on the task's
  ground truth, and every distilled drafter starts from it (B.2). On
  GSM8K, "ground truth" is itself PaLM-540B chain-of-thought text
- The efficiency argument (§3) treats per-token acceptances as i.i.d.,
  giving τ = (1 − α^(γ+1))/(1 − α), and speedup τ/(cγ + 1). Figure 3c
  checks it against measurement on several drafters
- Teacher and student temperatures fixed at 1 in the KD loss, which the
  authors call pivotal for SD. Not ablated. The temperature for sampling
  the training data is ablated (C.1.3: high is better)
- Draft training: Adafactor, 300K steps at batch 32, LR 3 × 10⁻⁴ with
  warm-up and cosine cooldown (Table B.1). For SeqKD and f-Distill the
  teacher generates online, which the authors call "computationally
  expensive". Training hardware is not stated

## Key results

- **Speedup** (Table C.1, wall clock, one TPUv4, batch 1, 500 examples,
  mean of three repeats, "minimal variance" asserted without numbers).
  Greedy, γ = 7, undistilled → distilled: XSum 1.36× → 1.57×, CNN/DM
  2.07× → 2.53×, WMT 2.36× → 2.46×, GSM8K 1.36× → 1.60×, LM1B (γ = 3)
  3.66× → 3.97×. Over all 36 rows the relative gain is 2.4–24.0%. The
  smallest is WMT greedy, where the undistilled drafter already reaches τ
  of 4.83 at γ = 7. Each row reports the best of five KD methods:
  f-Distill in 30, GKD in 6
- **Figure 1's labels** are differences of speedup multiples in percentage
  points, with γ chosen per bar: CNN/DM greedy "+46%" is 2.07× → 2.53×, a
  22% wall-clock gain. That is where the abstract's "10–45%" comes from
- **BIG-Bench Hard transfer** (§5.1): a GSM8K-distilled drafter on 23 BBH
  tasks with zero-shot CoT, 1.93× → 2.21× greedy and 1.78× → 2.02×
  sampled. That is 13–15%, reported as "26%". With T5-XXL as the target,
  the same XL-distilled drafter is 7–37% better in Figure C.1's percentage
  points
- **Five KD algorithms** (Figure 2, greedy, γ = 7, read from the plot,
  block efficiency τ). XSum: undistilled 2.69, SupervisedKD 2.70, SeqKD
  2.99, ImitKD 3.30, f-Distill 3.31, GKD 3.29. CNN/DM: 3.85, 4.05, 4.62,
  4.78, 4.83, 4.81. WMT: 4.83, 4.99, 5.01, 5.02, 5.06, 5.05. GSM8K: 3.27,
  3.59, 3.91, 3.78, 3.83, 4.13. The §5.1 text labels this figure T = 1.
  The values are Table C.1's T = 0 rows
- **Recipe grids** (Figure 4, C.20, C.22, improvement in τ over
  undistilled, γ not stated). XSum greedy: fixed data 0.01–0.17,
  drafter-generated 0.45–0.49, mixed 0.50–0.53, target-generated
  0.50–0.53. XSum sampled: fixed 0.11–0.27, drafter 0.48–0.59, target
  0.52–0.63. GSM8K greedy: fixed 0.23–0.29, drafter 0.38–0.61 (FKL 0.61
  the best cell), mixed 0.41–0.49, target 0.35–0.46. GSM8K sampled: fixed
  0.22–0.32, drafter 0.41–0.45, mixed 0.36–0.47, target 0.33–0.49 (RKL the
  best cell). TVD is best in none of the four grids
- **Training curves** (Figure 3a, C.12–C.14, XSum and others). Acceptance
  under SupervisedKD on the fixed dataset plateaus early and declines after
  about 40K steps on XSum and CNN/DM. Under the generated-data methods it
  keeps rising. GKD reaches the best acceptance per wall-clock hour,
  because it needs no teacher generation
- **Per example** (Figure 3b, C.16): the distilled drafter's τ
  distribution first-order stochastically dominates the undistilled one's
  on all four T5 tasks
- **Lossy SD** (§5.3, Figure 5b, C.25–C.28): lenience interpolates between
  the target's quality and the drafter's latency. On GSM8K, f_lin stays
  near full quality and full latency even at ε = 10⁻⁵, f_exp interpolates
  but on a worse frontier. A distilled drafter gives a better frontier on
  XSum and CNN/DM and about the same frontier at lower latency on WMT and
  GSM8K
- **Model garden** (§5.3, Figure 6): raw T5-XXL at relative latency 17.3
  (XSum) and 15.0 (GSM8K) against DistillSpec at 2.7 and 1.4, Rouge-2 23.1
  → 23.0 and accuracy 33.1 → 34.8. The DistillSpec arm serves a target
  distilled from XXL, read from the figure as XL, so its output is not
  XXL's. The figure's raw-XL point sits near relative latency 5 on XSum,
  so most of the 6.4× is the smaller target and not the drafter. Under
  sampling the distilled target falls well short of its teacher (Figure
  C.30a, caption only)

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Distilling the drafter on the target raises the wall-clock speedup of exact speculative decoding | strong at this scale | Table C.1: 36 matched rows, every one positive, 2.4–24.0% relative. Same target, γ and hardware. Latency is averaged over three repeats. τ comes from one trained drafter per cell |
| C2 | "10–45% speedups over standard SD" | overstated | The figure is percentage points of speedup at the best method and γ per bar. In wall-clock ratio, 4–24% at those bars |
| C3 | Model-generated distillation data beats a fixed dataset | strong at this scale | Figure 4, C.20, C.22: lowest row in every grid, at both temperatures, on two tasks. Figure 2 on four. Training curves show the fixed set plateauing and declining |
| C4 | The drafter's own on-policy samples are as good as the target's, and much cheaper | moderate | Figure 4: comparable rows, each best on some cells. Figure 3a for cost. Single runs, two tasks for the grid |
| C5 | White-box supervision (the target's logits) is "vital" | moderate | Figure 2: SeqKD, one-hot on target outputs, is clearly below white-box methods on XSum and CNN/DM, about level on WMT, and second on GSM8K. It is the evidence for one-hot being worse under sampling (§2), but the figure is greedy |
| C6 | The best divergence is task- and temperature-dependent, and TVD is not it | weak | Four grids, single runs. TVD is never the best cell, but within the generated-data rows the spread is often 0.01–0.05 τ with no variance reported |
| C7 | On-policy TVD loss ε guarantees acceptance ≥ 1 − T·E[T/L_p]·ε | proved, with a constant mismatch | Theorem 4.1. The appendix proof ends at 1 − 2T²ε/L_p, twice the stated constant. Vacuous unless ε < L_p/(2T²) |
| C8 | Draft-task quality and draft usefulness are only weakly correlated | weak | Figure 5a: one task, 16 recipe points, no correlation statistic |
| C9 | KD then DistillSpec cuts latency 6–10× "with minimal performance drop" | weak as stated | Figure 6: compared against raw XXL, served by a distilled smaller target, so it is model replacement plus SD. Two tasks, greedy. Under sampling the distilled target loses quality (C.30a) |
| C10 | A drafter distilled on one task transfers | moderate | BBH, 23 tasks, 13–15% in wall clock. And to a larger target (XXL) on all five datasets (Figure C.1) |

## Method

1. Start from a drafter M_q^θ and a target M_p, both fine-tuned on the
   task (B.2).
2. Each step, with probability λ₁ take a batch from the fixed dataset.
   Otherwise sample prompts and generate outputs from the drafter (with
   probability λ₂) or the target, at temperature 1 (Algorithm A.2).
3. Minimize the token-averaged divergence D(p(·|x, y<t) ‖ q^θ(·|x, y<t))
   along the batch's sequences (Eq. 2), with D one of FKL, JSD[β], RKL or
   TVD. The five named recipes are points in this space (Table 1):
   SupervisedKD (fixed, FKL), SeqKD (target outputs, one-hot), ImitKD
   (fixed + drafter, FKL), f-Distill (drafter + target, TVD) and
   on-policy GKD (drafter only, FKL or JSD).
4. Serve with standard speculative sampling (Algorithm A.1), or with a
   lenience f(p, ε) replacing p in the acceptance ratio for lossy decoding.

## Concepts

- **Alignment** — closeness of the drafter's next-token distribution to
  the target's, measured by acceptance rate or block efficiency, not task
  score
- **Block efficiency τ** — expected tokens emitted per target call at
  draft length γ, at most γ + 1
- **On-policy data** — training sequences sampled from the drafter
  itself, as in GKD
- **White-box / black-box KD** — training against the teacher's full
  distribution, or only against its sampled tokens (SeqKD)
- **Lenience** — a function f(p, ε) that inflates the target probability in
  the acceptance ratio, trading exactness for acceptance
- **Model garden** — a family of model sizes from which both target and
  drafter may be chosen and distilled

## Connections

The algorithm and the acceptance-equals-1-minus-TVD identity are [LIT-376](../literature.d/LIT-376.md)'s;
Chen et al. ([LIT-375](../literature.d/LIT-375.md)) is cited as the concurrent origin. The KD framing is
Hinton et al.'s ([LIT-680](../literature.d/LIT-680.md)), but with the opposite goal for the temperature:
student and teacher are both fixed at 1, because the drafter has to match
the distribution the target actually samples from. The recipes come from
sequence-level KD (Kim and Rush), ImitKD, f-Distill and on-policy GKD
(Agarwal et al., arXiv 2306.13649, same senior author), none of which is in
the record. Medusa, SpecTr and SpecInfer are cited as complementary
changes to the verification side. Online speculative decoding (arXiv
2310.07177) is the concurrent work on distilling drafters under a moving
query distribution.

Later work in the record uses it. SpecDiff ([LIT-tmpltvjx](../literature.d/LIT-tmpltvjx.md)) aligns its
Vicuna-33B diffusion drafter by distillation after this paper. SpecDiff-2
([LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md)) runs a DistillSpec-style objective as its alignment
baseline (its Figure 12, Qwen2.5-14B, 40K steps), +48% τ against +65% for
its own streak-distillation, single runs, with distillation prompts from
the evaluation benchmark. Its argument against this objective, that a
one-step loss aligns only the first position of a parallel draft, does not
apply to the autoregressive drafters here, whose loss covers every
position along the drafter's own sequence. Of the concurrent filings, EAGLE
(arXiv 2401.15077) and Medusa (arXiv 2401.10774) attach drafters to the
target's features instead of distilling a separate model.

## Recommendations

- **R1** — When you train a separate drafter, distil it on generated
  sequences, not on the fixed dataset the target was fine-tuned on. Use
  the drafter's own samples if teacher generation is costly. *Topic:*
  inference-optimization. *Status:* standard. *Strength:* strong at
  ≤ 11B task-specialised T5 (C3, C4). *Applies when:* the drafter is an
  autoregressive model with its own weights
- **R2** — Supervise the drafter with the target's full next-token
  distribution where you have it, rather than only its sampled tokens.
  *Strength:* moderate (C5). One-hot training on target outputs already
  gets 48–79% of the gain
- **R3** — Choose a drafter by measured acceptance or block efficiency on
  your prompts, not by its benchmark score. *Strength:* weak (C8), but
  it follows from the acceptance identity
- **R4** — Treat the distillation divergence as a hyperparameter; do not
  assume TVD is best because it is the quantity acceptance depends on.
  *Strength:* weak (C6)
- **R5** — Quote drafter gains as wall-clock ratios against the same
  drafter undistilled, not as percentage points of speedup. *Strength:* not
  from this paper. It is what C2 lacks

## Bearing on the record

**[SOTA-227](../practices.d/SOTA-227.md): evidence, for a condition it does not state.** [SOTA-227](../practices.d/SOTA-227.md) says the
drafter is "evaluated on measured `alpha` and `c` rather than on its
benchmark scores". This paper's Figure 5a is the record's one measurement
of why: drafters with better GSM8K accuracy are not reliably the better
drafters. [SOTA-227](../practices.d/SOTA-227.md) also says alpha "drifts" with a target that keeps being
post-trained. It does not yet say that the drafter itself can be trained
for alpha, at 2–24% wall-clock gain and no cost to exactness. That belongs
in its conditions or in a practice of its own. It is the first paper in the
record to measure drafter training with everything else held fixed.

**[SOTA-229](../practices.d/SOTA-229.md): evidence for the data half, nothing on the feature half.**
[SOTA-229](../practices.d/SOTA-229.md) attributes EAGLE's flat returns to data to its feature-prediction
objective. DistillSpec's drafter predicts tokens and reads no target
features, so it cannot test that account. It does show that a token-level
drafter can plateau for a different reason: under SupervisedKD on a fixed
dataset, acceptance flattens and then declines after about 40K steps,
while the same drafter on fresh generated text keeps improving for 300K
steps (Figure C.12, C.14). That is evidence that fresh data keeps paying,
the practice's instruction, at 77M. It is also a second, unexamined cause
of a plateau. A comparison of feature-prediction and token-prediction
drafters is only an attribution to the objective if the data source is
the same in both arms. [SOTA-229](../practices.d/SOTA-229.md)'s account does not say whether it was.

**[SOTA-162](../practices.d/SOTA-162.md): no direct bearing, one implication to record.** [SOTA-162](../practices.d/SOTA-162.md) sells
multi-token-prediction heads as "a draft model ... you did not have to
train separately". Heads trained on the pretraining corpus are, in this
paper's taxonomy, drafters fitted on a fixed dataset with hard labels, the
arm that ranks last here. Whether heads trained jointly with the target
need alignment the way a separate drafter does is not tested here or
anywhere in the record. "Free" holds for the training run. It is not shown
to hold for alignment.

**[SOTA-tmpo8yhr](../practices.d/SOTA-tmpo8yhr.md): controlled evidence for the confound its promote_when
names, and a qualification of one instruction.** The practice requires the
same training data in both arms before a drafter comparison counts, and
says the comparisons against EAGLE-family checkpoints "trained on other
data" do not. This paper measures the size of that confound with the
drafter held fixed. At γ = 7 the training recipe alone moves τ by 0.2–1.0
tokens per block over the undistilled drafter (Figure 2), and the data
source alone, divergence fixed, by up to 0.5 (Figure 4, γ not
stated). That is the same
order, on other models, as the 0.6-token gap in the practice's one matched
architecture comparison (4.2 against 4.8). Three of the practice's
corroborating comparisons have an autoregressive arm that was not aligned
to its target: [LIT-tmpltvjx](../literature.d/LIT-tmpltvjx.md)'s GPT-2 drafter, [LIT-tmpjs8q8](../literature.d/LIT-tmpjs8q8.md)'s Qwen2.5-7B
drafter and [LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md)'s SpS. This paper is the evidence that such an
arm is handicapped: by 2–24% in wall clock at T5 scale, against a
baseline that was at least fine-tuned on the task, which theirs were
not. The practice also says to
"train it on the target's own regenerated responses", as DFlash
([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md)) does with per-position cross-entropy. That is SeqKD here:
better than a fixed set, and below white-box distillation on two of four
tasks. Since DFlash's drafter shares the target's output head, training
against the target's logits costs little. The practice's instruction is
supported by this paper's control in its direction and not in its choice
of labels.

**Whether this supplies the controlled evidence the diffusion drafters
lack.** In part. [LIT-tmpltvjx](../literature.d/LIT-tmpltvjx.md) distils its Vicuna drafter on target
outputs and never ablates the step. [LIT-tmpeien5](../literature.d/LIT-tmpeien5.md) trains on
target-regenerated responses and does not ablate the source. [LIT-tmpjs8q8](../literature.d/LIT-tmpjs8q8.md)
trains nothing: Dream-7B is used unchanged, so it has no alignment to
ablate. [LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md) does ablate alignment against none (its Table 3 and
Figure 7) and runs this paper's objective as a baseline. What it does not
vary is the data source or the labels. DistillSpec holds drafter, target,
steps and γ fixed and varies exactly those, so it is controlled evidence
that aligning a drafter on model-generated text helps, and that target
logits add to target text. But all of it is from autoregressive drafters
of 33M and 77M, for task-specialised targets of at most 11B, at batch 1,
with one trained drafter per cell. Its Theorem 4.1 uses the drafter's
autoregressive factorization, which a one-pass diffusion drafter does not
have. It supports the direction of those papers' alignment step. It does
not measure it for them.

**[SOTA-420](../practices.d/SOTA-420.md): different method, consistent with its scope note.** [SOTA-420](../practices.d/SOTA-420.md)
covers classifier distillation at a raised temperature and says it covers
nothing sequence-level. This paper keeps both temperatures at 1 on
purpose, unablated, because a drafter must match the distribution the
target samples from. It is not evidence about [SOTA-420](../practices.d/SOTA-420.md)'s temperature
advice. It is a case where raising the temperature would have been wrong
for a different objective.

**[SOTA-157](../practices.d/SOTA-157.md): no bearing.** It is about training the served model as a
masked diffusion LM.

## Limitations

- One trained drafter per configuration. Latency is averaged over three
  timing repeats; τ, acceptance and the recipe grids have no variance
- Headline numbers are the best of five KD methods per row and best γ per
  bar, chosen on the evaluation sets
- Batch 1 only, one TPUv4, no model parallelism. Throughput under load is
  not measured, nor is anything at batch above 1
- Task-specialised T5 at ≤ 11B, plus a 234M LM1B model. No chat,
  instruction-following or open-ended generation target. No
  decoder-only target above 234M
- The undistilled baseline is a fine-tuned drafter, not an off-the-shelf
  one, so the gain is over a drafter already specialised to the task
- Training cost is given in steps and one plot of hours, not in hardware
  or FLOPs, and the cost of teacher generation for f-Distill, which wins
  most rows, is not reported
- Figure 2 is labelled T = 1 and is greedy. Theorem 4.1's constant differs
  by a factor of 2 between §4 and Appendix A.2
- The model-garden result is lossy against the model it compares with
- Of this note: the appendix figures were not read from the PDF, so
  values in C.1–C.30 other than those printed in the text are not recorded

## Open questions

- Does drafter distillation still pay at batch above 1, where [SOTA-227](../practices.d/SOTA-227.md)'s
  premise of idle compute weakens?
- Does it pay for a drafter that reads the target's features (the EAGLE
  line), or for a one-pass diffusion drafter, where Theorem 4.1 does not
  apply?
- Is the divergence ranking more than seed noise? Three seeds per cell of
  Figure 4 would decide it
- How much of the alignment gain survives when the target is a chat model
  and the prompts are open-ended rather than one task's?
