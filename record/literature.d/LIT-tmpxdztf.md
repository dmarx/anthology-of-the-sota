---
status: Active
title: 'EAGLE: Speculative Sampling Requires Rethinking Feature Uncertainty'
version: 1
tags:
- inference-optimization
- model-architecture
date: '2026-12-09'
published: '2024-01-26'
arxiv: '2401.15077'
first_author: 'Li'
keywords:
- 'speculative-sampling'
- 'speculative-decoding'
- 'draft-model'
- 'feature-level-autoregression'
- 'shifted-token'
- 'tree-attention'
- 'multi-round-speculative-sampling'
- 'lossless-acceleration'
implementations:
- github.com/SafeAILab/EAGLE
extends:
- LIT-376
- LIT-375
compared_against:
- LIT-376
- LIT-tmpltvjx
- LIT-tmpjs8q8
- LIT-tmp3f6sn
summary: >-
  Li et al. (2024), [ARXIV-2401.15077](https://arxiv.org/abs/2401.15077). The draft is one decoder layer of
  0.24–0.99B trainable parameters, for 7B–70B targets. It reads the target's
  last hidden state together with the token sampled one step later, and it
  reuses the target's frozen embedding and LM head. It is trained on 68K
  fixed ShareGPT dialogues and verified exactly by speculative sampling over
  a tree. At batch 1 on MT-bench the speedup over vanilla decoding is
  2.78–3.07× at temperature 0 and 2.13–2.68× at temperature 1, for Vicuna
  and LLaMA2-Chat targets. All of it is single runs, and the hardware for
  the main tables is not stated. The Medusa and Lookahead figures are copied
  from their reports. The shifted token is the ablated contribution, taking
  Vicuna 7B from 1.9× to 2.8×. Over a compiled gpt-fast baseline the gain is
  1.82×.
extended_by:
- LIT-Li-2025-185
---
<!-- inactive-ok-file: SOTA-229, SOTA-tmpb295u, SOTA-tmpbhwv4, SOTA-tmpdco7u, SOTA-tmpkjk9x, SOTA-tmpqcpjv, SOTA-tmprdsf8 — Deferred/Proposed/Superseded; cited as related work, its status noted where it bears -->

# LIT-tmpxdztf: EAGLE: Speculative Sampling Requires Rethinking Feature Uncertainty

Li, Wei, Zhang and Zhang (2024), Peking University, Microsoft Research and
University of Waterloo, [ARXIV-2401.15077](https://arxiv.org/abs/2401.15077), submitted 26 January 2024, read at
v3 (4 March 2025). Code at SafeAILab/EAGLE. The first of the EAGLE line,
whose third version is [LIT-185](LIT-185.md).

## Key takeaways

- **The draft is a feature-level autoregressive head** (§3.1). One FC layer
  takes the concatenation of the target's last hidden state (the paper calls
  it the "second-to-top-layer" feature, the one before the LM head) and the
  next token's embedding down to hidden size. One decoder layer then
  predicts the next feature, and the target's own frozen LM head reads a
  token off it. The embedding and head are the target's and are not
  trained. Trainable parameters are 0.24B, 0.37B, 0.56B and 0.99B for 7B,
  13B, 33B and 70B targets, about 1.4–3.4% of the target, and 0.28B for
  Mixtral 8x7B (§4)
- **The token sampled one step ahead is the ablated idea** (§1, §4.3.2,
  Figures 4 and 8; Vicuna 7B, MT-bench). A feature does not say which token
  was sampled from it, so the next feature is ambiguous under sampling. Giving the head the
  sampled token removes the ambiguity. The figures are read from Figure 4
  as the text quotes them: token-only drafting 1.5×, feature-only 1.9×,
  feature plus shifted token 2.8×. The comparison is at fixed draft size,
  for one target, single runs. The intro says feature regression "is
  simpler" than token regression. The ablation's own wording is narrower:
  "when the number of parameters of the draft model is limited, utilizing
  features yields slightly better results than tokens"
- **Training is cheap and is not distillation from target outputs** (§3.2,
  §4). The data is 68K ShareGPT dialogues with their original answers,
  2–4B tokens by the introduction's count. The loss is Smooth L1 on the
  next feature plus 0.1 × cross-entropy between the target's and the
  draft's token distributions. Uniform U(−0.1, 0.1) noise is added to the
  input features against error accumulation. AdamW at 3e-5. Training takes
  1–2 days on 4×A100 40G for 70B. Regenerating answers with the target
  gives 2.88× against 2.78× on LLaMA2-Chat 7B (Table 6, one comparison)
- **Exact under sampling, by construction** (§2, §3.3, Appendix A.2). The
  draft is a fixed, hand-chosen tree of depth 5. It is verified in one
  target pass with tree attention, using multi-round speculative sampling
  as in SpecInfer, a recursion of [LIT-376](LIT-376.md)'s rule over a node's k children.
  "EAGLE does not employ any relaxations and maintains the output
  distribution of the LLM unchanged." No output quality is measured, which
  the paper calls "unnecessary and meaningless" (§4)
- **Speedup at batch 1 against vanilla decoding** (Figures 1 and 2,
  Tables 1–2). On MT-bench at temperature 0: Vicuna 7B, 13B and 33B 2.90×,
  3.07× and 2.95×, and LLaMA2-Chat 7B, 13B and 70B 2.78×, 3.03× and 3.01×.
  At temperature 1 the same targets reach 2.13–2.68×. Across HumanEval,
  GSM8K and Alpaca the range is 2.78–3.76× at temperature 0 and 2.21–2.92×
  at 1, with HumanEval highest. Average acceptance length τ is 3.62–3.98 on
  MT-bench at temperature 0 and 3.17–3.46 at 1. On Mixtral 8x7B the result
  is 1.50× with τ 3.25 (Table 3)
- **Against the trunk, run by the authors.** [LIT-376](LIT-376.md)'s speculative sampling
  used the 7B model of each family as the drafter, with the best draft
  length from 2 to 10. It gave no gain on 13B, 1.12× on Vicuna 33B and
  1.88× on LLaMA2-Chat 70B, against EAGLE's 3.01× on the same 70B. The
  authors say the 7B drafter's overhead is the bottleneck. DistillSpec,
  trained on EAGLE's data, read from Figure 1 at about 2.1× on 70B
- **Against Medusa and Lookahead, not run.** Their numbers "are copied from
  their original technical reports". EAGLE is stated as 1.47–1.60× faster
  than Medusa and 1.70–2.08× faster than Lookahead. Medusa is left out at
  temperature 1 because its sampling "does not guarantee lossless
  performance"
- **Tree against chain** (Table 5, Figure 7): the tree adds 0.62–0.75 to τ
  and about 0.3–0.5 to the speedup. A chain alone gives 2.3–2.7×
- **Batch above 1 and throughput** (Table 7, MT-bench, temperature 0,
  FP16). Vicuna 7B goes 2.90×, 2.87×, 2.65× and 2.76× at batch 1–4.
  LLaMA2-Chat 70B goes 3.01×, 2.81×, 2.50× and 2.40×. Throughput is 1.97×
  and 1.99×, each method at its own maximum batch: 8 against 7 on one RTX
  3090, and 5 against 4 on 4×A100 40G. At batch 7 the tree is dropped for a
  chain. Sampling at batch above 1 is not measured
- **Against a compiled baseline the gain shrinks** (Table 4, LLaMA2-Chat 7B,
  one RTX 3090). Hugging Face decoding runs at 24.5 tokens/s, gpt-fast at
  55.1 in FP16 and 106.9 in int4, and EAGLE with gpt-fast at 100.2 and
  160.4. That is 1.82× and 1.50× over gpt-fast, against 2.78× over the
  Hugging Face baseline the main tables imply

## Standing in the anthology

**Filed as the missing middle of the speculative-decoding line.** It extends
[LIT-376](LIT-376.md) and [LIT-375](LIT-375.md). It keeps their accept-reject rule unchanged on each
path, generalizes it to a tree of candidates by recursion, and replaces
their separate small language model with a one-layer head that reads the
target's own features. It also measures [LIT-376](LIT-376.md)'s arrangement as a
baseline: with the only drafter the LLaMA2 family offers, 7B, plain
speculative sampling gave nothing on a 13B target and 1.88× on 70B. [LIT-185](LIT-185.md)
(EAGLE-3) is the same group's third version. It keeps this paper's
single-layer head on frozen embeddings and output head, and drops the
feature-regression loss that this paper introduced. The record held
EAGLE-3 and its practice, [SOTA-229](../practices.d/SOTA-229.md), before it held the design they refine.
That is [DP-007](../../docs/design-principles.md#dp-7)'s second shape again. Read in full: [NOTE-tmpbte08](../notes.d/NOTE-tmpbte08.md).

**The contribution that is ablated is the shifted token, not the
features.** The title's claim, that feature uncertainty is the obstacle,
rests on one ablation on Vicuna 7B, run once, read from plots. There
feature-only drafting reaches about 1.9× and feature plus sampled token
2.8×. The feature-over-token claim is the weaker half. The body limits it
to a draft of fixed small size, and the gain there is 1.5× to 1.9×. The
data-source result (Table 6) is a single comparison of 2.78× against 2.88×.
It is evidence that regenerating answers with the target bought little
*for this drafter*. It is not evidence about the volume of data, which this
paper never varies. That volume is what [LIT-185](LIT-185.md) later found EAGLE could not
use.

**What the abstract omits** ([DP-010](../../docs/design-principles.md#dp-10)). The "2.7x–3.5x" for LLaMA2-Chat 70B
spans four benchmarks and both temperatures. Its MT-bench figure is 3.01×
greedy and 2.67× sampled. The conclusion's "On MT-bench, EAGLE is
2.1x–3.8x faster" does not match the MT-bench numbers, which run
2.13–3.07×. The 3.8 is HumanEval on LLaMA2-Chat 13B. "Doubled throughput"
compares each method at its own memory-limited maximum batch, greedy, on
MT-bench only. Every speedup in the main tables is against a vanilla
baseline that Table 4 identifies as Hugging Face. Over a compiled baseline
the gain is 1.82× in FP16. No table reports the hardware of the main
experiments, the number of prompts, the output length or more than one run.

**Comparisons other papers make against it.** Three diffusion-drafter
papers in the record put EAGLE in their tables, and none of the comparisons
is matched. SpecDiff ([LIT-tmpltvjx](LIT-tmpltvjx.md)) collects EAGLE's 2.73× on Vicuna 33B
MT-Bench from Spec-Bench, against its own 2.61×. Its "990M EAGLE head"
includes the target's frozen embedding and output head. This paper counts
0.56B trainable at 33B. DiffuSpec ([LIT-tmpjs8q8](LIT-tmpjs8q8.md)) lists EAGLE at 2.76× on
Vicuna-33B from published numbers, beside its own result on a different
target. SpecDiff-2 ([LIT-tmp3f6sn](LIT-tmp3f6sn.md)) runs EAGLE from its implementation on two
A100s at 2.24× and 2.86× (Qwen2.5-72B and LLaMA-2-70B, temperature 0),
against its own 7B drafter. EAGLE's own 70B MT-bench figure, 3.01×, is in
the range those reproductions find, on different hardware and benchmarks.

[SOTA-tmpbhwv4](../practices.d/SOTA-tmpbhwv4.md) takes from it the static-tree baseline and the gain of a tree over a chain (Table 5, τ up 0.62–0.75), which a per-context tree then builds on. Its argument that Medusa's heads cannot see the sampled token, with draft accuracy about 0.6 against 0.8, is one of the two grounds on which [SOTA-tmpdco7u](../practices.d/SOTA-tmpdco7u.md) is contested.

Three practices are filed from its drafter. [SOTA-tmpqcpjv](../practices.d/SOTA-tmpqcpjv.md) takes the input ablation (Figures 4 and 8), the sampled token beside the feature. [SOTA-tmpb295u](../practices.d/SOTA-tmpb295u.md) files its feature-regression objective (§3.2) at Superseded, with the flat 1-α to 4-α of Tables 2, 3 and 8 as what the objective bought. [SOTA-tmpkjk9x](../practices.d/SOTA-tmpkjk9x.md) takes its frozen, shared embedding and LM head and the trainable-parameter counts (§3.1, §4), filed Deferred because the paper never ablates the choice.

Its Table 5 is the main evidence for [SOTA-tmp4ix89](../practices.d/SOTA-tmp4ix89.md) (a tree over a chain at batch 1), its Appendix A and its choice of a chain at batch 7 are the first statement of [SOTA-tmprdsf8](../practices.d/SOTA-tmprdsf8.md), and its Table 4, 4.1× over Hugging Face decoding against 1.8× over gpt-fast for the same decoder, opens [SOTA-tmpcv828](../practices.d/SOTA-tmpcv828.md)'s case for an optimized baseline.
