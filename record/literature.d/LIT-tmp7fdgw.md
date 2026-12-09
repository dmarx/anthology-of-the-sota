---
status: Active
title: 'ZAYA1-8B Technical Report'
version: 1
tags:
- adaptation-and-tuning
- model-architecture
- attention-techniques
- inference-optimization
- in-context-learning
- training-optimization
- numerics-and-precision
- data-pipeline
- systems-optimization
- analysis-and-evaluation
date: '2026-12-09'
published: '2026-05-06'
arxiv: '2605.05365'
first_author: 'Washbourne'
keywords:
- 'mixture-of-experts'
- 'top-1-routing'
- 'mlp-router'
- 'loss-free-load-balancing'
- 'compressed-convolutional-attention'
- 'residual-scaling'
- 'answer-preserving-trimming'
- 'reasoning-data-in-pretraining'
- 'rlvr'
- 'router-replay'
- 'momentum-free-muon'
- 'training-inference-mismatch'
- 'test-time-compute'
- 'recursive-self-aggregation'
- 'markovian-rsa'
- 'amd-mi300x'
compared_against:
- LIT-183
- LIT-130
- LIT-142
summary: >-
  Zyphra (2026), [ARXIV-2605.05365](https://arxiv.org/abs/2605.05365). A reasoning MoE with 0.76B active and 8.4B
  total parameters: 40 layers, 16 experts, top-1 routing with no shared
  expert and an MLP router, CCA attention, 13.9T tokens through pretraining,
  midtraining and SFT, then 1,480 verifiable-RL steps and 384 behavioral
  ones. Every architectural choice is credited to internal ablations whose
  numbers are not in the report. Measured: RL takes AIME'26 from 68.3 to
  89.1 over the SFT checkpoint (one run, no per-stage ablation). A test-time
  aggregation method, Markovian RSA, takes AIME'25 from 88.3 to 91.9 and
  HMMT'25 from 82.7 to 89.6, for about 740K generated tokens per problem.
  The DeepSeek-R1-0528 comparison uses numbers copied from another model
  card.
---

<!-- inactive-ok-file: SOTA-148 — Proposed, named as a practice this paper bears on -->
# LIT-tmp7fdgw: ZAYA1-8B Technical Report

Washbourne, Iyer, Figliolia et al. (2026), Zyphra, [ARXIV-2605.05365](https://arxiv.org/abs/2605.05365),
submitted 6 May 2026. The base model and its AMD training stack are
described in an earlier Zyphra report (arXiv 2511.17127). The attention
block is Compressed Convolutional Attention (arXiv 2510.04476). Neither
is in the record. Read in full: [NOTE-tmpfx5oc](../notes.d/NOTE-tmpfx5oc.md).

## Key takeaways

- **The model** (§II, Table I): 0.76B active and 8.4B total parameters,
  released as "0.7B/8B". 40 layers, d = 2048, 8 query heads and 2 KV
  heads of dimension 128, RoPE on half of each head. 16 experts per
  layer, top-1, no shared ("residual") expert. Each expert's FFN is 4096
  wide before the activation and 2048 after, so a gated FFN as wide as the
  model. Gemma3 tokenizer. Trained on AMD MI300X
- **The ZAYA1 router** (§II-A2): a down-projection to R = 256, a learned
  mix with the previous layer's router state (EDA), then a three-layer
  GeLU MLP and a softmax. Experts are picked by top-k over the scores
  plus a balancing bias, as in DeepSeek-V3 ([LIT-160](LIT-160.md)). The bias is updated
  by AdamW on the error p − 1/E between each expert's load and uniform,
  across the global batch. The authors call it a PID-inspired controller.
  It "improved the convergence speed and stability" over DeepSeek's
  fixed-step update. No number is given
- **Every architectural claim is stated and none is shown.** "In our
  ablations" the three changes improve per-parameter perplexity.
  "Parameter-matched ablations" show the router is a better use of
  marginal parameters than experts or attention. "FLOP-matched
  experiments also favored top-1 over higher top-k". The 16-expert
  configuration "improved performance at fixed parameter count". Residual
  scaling gives "similar benefits" to gated attention ([LIT-138](LIT-138.md)). CCA
  trains faster than GQA and MLA. The report has no table, model size,
  token count or loss value for any of these. The one plot, Figure 4,
  shows router-load entropy for a 1.8B experimental model
- **Expert redundancy** (Appendix D, Table XV): mean within-layer overlap
  of expert weight subspaces, against a random baseline of 0.0625. The
  first projection's ratio is 1.45× random for ZAYA1-8B, 1.48× for
  Qwen3-30B-A3B, 1.65× for OLMoE and 2.12× for LFM2-8B-A1B. The output
  projection is 1.58×, between the others' 1.36× and 1.88×. The authors
  read this as "evidence against obvious expert collapse" only
- **Data** (§III, Tables II–III): 8T then 4T tokens at 4K context, 1.2T
  at 32K, and an SFT stage of 660B tokens at 131K. Long-CoT traces are in
  every phase and are 86.1% of the 32K mix and 75.0% of the SFT mix.
  Traces longer than the context are trimmed from the tail of the
  reasoning, keeping the answer ("answer-preserving trimming"). That is
  not ablated: the authors "did not identify a truncation-specific failure
  mode". SFT packs by best-fit decreasing ([LIT-203](LIT-203.md))
- **RL recipe, adopted and not ablated** (§IV-B): PipelineRL with
  bounded staleness of 2 updates, a Binary-TV trust-region mask at
  δ = 0.1 in place of PPO clipping, Dr. GRPO loss aggregation ([LIT-167](LIT-167.md)),
  MaxRL advantages (normalized by the group mean, not the standard
  deviation), dynamic sampling ([LIT-168](LIT-168.md)), no KL term, and a
  difficulty-scaled length reward. 128 prompts × 16 rollouts, up to
  81,920 tokens. The authors report no per-stage ablation (§V-E)
- **Momentum-free Muon for RL** (§IV-E, §VII-B): matrix weights updated
  by Muon with momentum 0, embeddings and head by AdamW. "We did not
  include a controlled optimizer ablation". The pretraining optimizer was
  Muon with AdamW RMS matching ([LIT-122](LIT-122.md))
- **Router replay** (§IV-C, §VII-C): the trainer reuses the expert
  choices vLLM made during the rollout. The authors call it "the single
  most important MoE-specific change for RL stability" and say high
  learning rates that diverged without it became usable. Figure 6 shows
  engine-against-trainer token probabilities for three configurations.
  Only the last is quantified: KL 1.3 × 10⁻⁴ and Pearson r > 0.9996 on
  one 128 × 16 batch of 4K-token completions
- **Effect of post-training** (Table IX, one run each): SFT checkpoint
  against the final model. AIME'26 68.3 → 89.1, HMMT'26 39.2 → 71.6,
  LiveCodeBench-v6 54.8 → 64.8, GPQA-D 59.3 → 71.0, IFEval 66.6 → 85.6,
  τ² 32.9 → 36.3
- **Against models run in the same harness** (Tables VII–VIII, avg@64 for
  math, avg@16 for code): above Qwen3-4B-Thinking-2507 on AIME'26 (89.1
  against 79.0) and LiveCodeBench-v6 (64.8 against 54.9). Below
  Nemotron-3-Nano-30B-A3B ([LIT-183](LIT-183.md)) on five of six columns, e.g. AIME'26
  89.1 against 90.1 and IFEval 85.6 against 92.8, and level on
  LiveCodeBench-v6 (64.8 against 64.6). Above OLMo-3.1-32B-Think
  ([LIT-130](LIT-130.md)) on the four reasoning columns (AIME'26 89.1 against 78.9) and
  below it on IFEval and MMLU-Pro. Far below Qwen3.5-4B on τ² (36.3
  against 82.1)
- **Markovian RSA** (§VI): N candidates per round, each with a reasoning
  budget β. Only the last τ tokens of each are carried into the next
  round, where C of them are aggregated. The model is trained on such
  aggregation prompts in SFT and RL. Table XII, at N = 16, C = 4, T = 2:
  AIME'25 86.5, 88.8 and 91.9 at β = 8K, 16K and 40K with τ = 4K. HMMT'25
  80.8, 87.1 and 89.6. τ = 8K does not help (90.8 and 89.2). The 16K and
  40K configurations generate about 440K and 740K tokens per problem
- **The DeepSeek-R1-0528 comparison** (Table XI) is the single-rollout
  model at 88.3, 82.7 and 65.0 on AIME'25, HMMT'25 and LCB-v6, against
  87.5, 79.4 and 68.7 copied from the Qwen3-235B-Thinking model card. It
  is on the pre-behavioral checkpoint, not the released one.
  DeepSeek-V3.2's 93.1 and 92.5 ([LIT-142](LIT-142.md)) are copied from its report
- **Min-p against rare-token gibberish** (Appendix E): on the most
  degraded checkpoint available, 19.9% of responses were flagged for
  gibberish tokens. A min-p threshold of 10⁻⁵ cut that to 0.1%. The
  authors recommend replaying the min-p mask in the trainer, and do not
  say whether production RL used it

## Standing in the anthology

**Filed as a 2026 MoE that goes back to Switch's top-1 routing ([LIT-189](LIT-189.md))
against the fine-grained default, and as the record's only report of router
replay.** It
bears on the MoE family ([SOTA-150](../practices.d/SOTA-150.md), [SOTA-149](../practices.d/SOTA-149.md), [SOTA-148](../practices.d/SOTA-148.md)) as adoption and
dissent, not as evidence ([DP-005](../../docs/design-principles.md#dp-5)). It adopts the routing-score bias of
[SOTA-148](../practices.d/SOTA-148.md), after DeepSeek-V3 ([LIT-160](LIT-160.md)), with a new update rule. It
rejects both halves of [SOTA-149](../practices.d/SOTA-149.md): one expert per token from 16, so no
combination space, and no shared expert. It credits the router for making
both unnecessary. That would be the most interesting finding in the
paper, and it has no number behind it.

**Measured against three models in the record.** It ran Nemotron 3 Nano
([LIT-183](LIT-183.md)) and OLMo-3.1-32B-Think, the Olmo 3 line ([LIT-130](LIT-130.md)), through its
own harness at each model's recommended sampling settings (Table VIII). It
trails Nemotron 3 Nano on five of six columns at about a quarter of its
active parameters, and beats the 32B dense Olmo on math and code while trailing it
on instruction following. DeepSeek-V3.2 ([LIT-142](LIT-142.md)) appears only as numbers
copied from its report (Table XI), so its row is not a comparison run in
the same conditions.

**What the abstract omits** ([DP-010](../../docs/design-principles.md#dp-10)). "Matches or exceeds DeepSeek-R1-0528
on several challenging mathematics and coding benchmarks" rests on Table
XI. There ZAYA1-8B is ahead on two math benchmarks and behind on the one
coding benchmark (65.0 against 68.7). The comparator numbers come from
another lab's model card under an unknown protocol, and the checkpoint is
not the released one. The 91.9 on AIME'25 costs about 740K generated
tokens per problem, which the abstract does not say. At the 16K/4K setting
the authors recommend for deployment, AIME'25 is 88.8 against 88.3 for a
single rollout.

**The underreported sentence** is in Appendix E. Min-p at 10⁻⁵ cut flagged
gibberish from 19.9% to 0.1% of responses on one degraded checkpoint. It is
one of the few before-and-after numbers in the report about a training
intervention. It is measured with a detection heuristic the same appendix
calls imprecise, and no effect on accuracy is reported.

**What it does not move.** [SOTA-150](../practices.d/SOTA-150.md)'s condition, sparsity once the model
is compute-bound, is untouched: an MoE at 0.76B active is run with no dense
comparison. The momentum-free Muon does not bear on [SOTA-121](../practices.d/SOTA-121.md), which is
about pretraining. The authors say it is "not ... evidence that zero
momentum is generally optimal for RL".
