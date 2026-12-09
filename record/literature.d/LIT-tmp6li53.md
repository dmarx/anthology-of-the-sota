---
status: Active
title: 'OpenELM: An Efficient Language Model Family with Open Training and Inference Framework'
version: 1
tags:
- model-architecture
- tiny-models
- analysis-and-evaluation
- data-pipeline
- systems-optimization
- inference-optimization
- adaptation-and-tuning
- training-optimization
date: '2026-12-09'
published: '2024-04-22'
arxiv: '2404.14619'
first_author: 'Mehta'
keywords:
- 'layer-wise-scaling'
- 'block-wise-scaling'
- 'non-uniform-parameter-allocation'
- 'small-language-models'
- 'open-release'
- 'reproducibility'
- 'public-pretraining-data'
- 'checkpoint-averaging'
- 'rmsnorm-throughput'
- 'mlx'
- 'instruction-tuning'
- 'peft'
implementations:
- huggingface.co/apple/OpenELM
- github.com/apple/corenet
summary: >-
  Mehta et al. (2024), [ARXIV-2404.14619](https://arxiv.org/abs/2404.14619), Apple. Decoder-only models at 270M,
  450M, 1.1B and 3B, trained on about 1.5T tokens of a 1.8T public mixture,
  that vary heads and FFN width linearly with depth (narrow near the input,
  wide near the output). The layer-wise scaling is never compared with a
  uniform model: the accuracy claim rests on single runs against OLMo and
  MobiLlama, which differ in data, tokens, depth and tokenizer, and only
  OpenELM is scored as an average of its last five checkpoints. The
  headline "2.36% over OLMo" is 2.36 points of a five-task average, 45.93
  against 43.57, with MMLU at chance for both. OpenELM-1.1B generates 2.2×
  slower than OLMo-1.2B on the same GPU.
---

# LIT-tmp6li53: OpenELM: An Efficient Language Model Family with Open Training and Inference Framework

Mehta et al. (2024), Apple, [ARXIV-2404.14619](https://arxiv.org/abs/2404.14619), submitted 22 April 2024.
Code in CoreNet, weights on Hugging Face. The first author is also the
first author of DeLighT, the paper the layer-wise scaling is taken from
("also referred as block-wise scaling in [30]").

## Key takeaways

- **Layer-wise scaling** (§2.1, Eq. 1): for layer i of N, the head count
  is α_i · d_model / d_h and the FFN multiplier is β_i, both ramped
  linearly from a minimum at the first layer to a maximum at the last.
  Every size uses α from 0.5 to 1.0 and β from 0.5 to 4.0 (Table 9). At
  1.1B (28 layers, d_model 2048, d_h 64) that is 16 heads rising to 32,
  and an FFN of 1,024 rising to 8,192. The paper notes that
  α_min = α_max = 1 with a constant m gives the uniform transformer, and
  never trains that model
- **No ablation of the one architectural idea.** No table, figure or
  sentence compares layer-wise scaling with a uniform allocation at equal
  parameters, data or tokens. The α and β ranges are given without a
  search. The abstract's "leading to enhanced accuracy" and the
  conclusion's "resulting in improved accuracy compared to existing
  models" attribute to the allocation a gap that the paper only measures
  between different models
- **The comparison that stands in for it** (Table 4): OpenELM-1.08B
  against OLMo-1.18B is +1.28 points on seven zero-shot tasks (63.44
  against 62.16; +0.89 without SciQ), +2.36 on the OpenLLM five (45.93
  against 43.57) and +1.72 on LLM360's eight (51.68 against 49.96). The
  abstract calls this "a 2.36% improvement"; it is points, not percent.
  Of the 2.36, TruthfulQA contributes 4.04 points on one task (36.98
  against 32.94). MMLU sits at four-way chance for every model in the
  table (25 to 27)
- **What differs besides the allocation.** OpenELM trains on about 1.5T
  tokens (350k steps at about 4M) against OLMo's 3.0T, on a different
  mixture, with the LLaMA tokenizer, 28 layers to OLMo's 16 (by the
  record's arithmetic from the norm counts in Table 8), and is evaluated
  as the average of its last five checkpoints, taken 5k steps apart,
  while the baselines are scored as released. Some baseline rows in
  Tables 4a and 4b are copied from other repositories and the OpenLLM
  leaderboard rather than re-run. Every arm is one run, with no seeds or
  error bars
- **"2× fewer pre-training tokens" is true and cuts both ways**: OpenELM
  is compared with a model trained longer on different data, so the token
  saving cannot be credited to the architecture either
- **Scaling oddities the text passes over**: the 3B model is below the
  1.08B on MMLU (26.76 against 27.05) and on TruthfulQA (34.98 against
  36.98)
- **Open release** (abstract, §1, §5): code, weights, pre-training
  configurations, training logs, multiple checkpoints, data preparation
  and evaluation code, and MLX conversion. The paper describes the release
  and does not demonstrate it: no run is reproduced from it. The data is
  public sources, not a released corpus. RefinedWeb, deduplicated PILE, a
  subset of RedPajama and a subset of Dolma v1.6 come to about 1.8T tokens
  (Table 2), of which about 1.5T are trained on. How the mixture is
  sampled, and which 1.5T, are not stated in the paper. Text is filtered
  and tokenized on the fly, skipping sequences under 200 characters or
  256 tokens
- **Instruction tuning** (Table 5, Appendix B): UltraFeedback (60k
  prompts) with rejection sampling or DPO raises every average, by 0.74 to
  4.01 points, not the "1-2%" the text gives. MMLU falls at 0.45B, 1.1B
  and 3B. The learning rate and epoch count were chosen by grid search
  (5 × 4) on the average accuracy of the same tasks the table reports
- **PEFT** (Table 6): LoRA and DoRA are within about 1 point of each
  other. At 270M and 450M both leave the models at chance on HellaSwag,
  PIQA and WinoGrande (about 25, 50 and 50), below their zero-shot
  scores. The paper does not comment
- **Throughput** (Tables 7 and 8, one RTX 4090, one 35-token prompt,
  1,024 generated tokens): OpenELM-1.08B generates 92.15 tokens/s against
  OLMo-1.18B's 203.40, and prefills 3,682 against 7,152. The authors
  attribute this to a naive RMSNorm called 113 times per token against
  OLMo's 33 LayerNorms. Apex's RMSNorm lifts OpenELM to 113.42; OLMo with
  a naive RMSNorm drops to 171.41. So the norm explains part of the gap,
  not all of it, and the effect of the non-uniform layers on speed is not
  measured. 113 norms over 28 layers is four per layer, which the
  architecture section does not account for
- **Checkpoint averaging** (Figure 1, §3): the average of the last five
  checkpoints is described as "comparable or slightly better" than the
  final one. The comparison is plotted, not tabulated

## Standing in the anthology

**Filed as the precedent cited for varying capacity layer by layer, and
filed to say what kind of precedent it is.** It is adoption, not evidence
([DP-005](../../docs/design-principles.md#dp-5)). The model ships layer-wise scaling and reports that the model
beats others; it does not test the allocation against the uniform
transformer it defines in the same paragraph. The allocation also comes
from the first author's own earlier paper, so the adoption is not
independent of the proposal. A reader who wants to know whether
narrow-early, wide-late allocation helps a language model will not find
the answer here. Read in full: [NOTE-tmp2ycq7](../notes.d/NOTE-tmp2ycq7.md).

**What the abstract omits** ([DP-010](../../docs/design-principles.md#dp-10)). "2.36% improvement in accuracy
compared to OLMo" is percentage points of a five-task average with one
task at chance and one task supplying most of the gap. It is measured
across models that differ in tokens, data, depth and tokenizer, with only
OpenELM's score averaged over checkpoints. "State-of-the-art" is the
abstract's word for a 1.1B model compared with 1B-class models of early
2024. The efficiency in the title is parameter and token efficiency: the
model is the slowest of its size class at inference by the paper's own
measurement.

**What it does carry.** A fully specified small-model recipe (Table 9),
public-source data with stated filters, and released checkpoints and logs,
which is the open-release half of the title and the part that holds up as
described. And one controlled measurement: Table 8 swaps the
normalization inside the same model on the same hardware and shows an
unfused RMSNorm costing OLMo about 16% of its generation throughput.
