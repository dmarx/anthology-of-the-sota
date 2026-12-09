---
status: Active
title: 'MobileLLM: Optimizing Sub-billion Parameter Language Models for On-Device Use Cases'
version: 1
tags:
- tiny-models
- model-architecture
- attention-techniques
- representation-and-encoding
- inference-optimization
- systems-optimization
- numerics-and-precision
- training-optimization
- adaptation-and-tuning
date: '2026-12-09'
published: '2024-02-22'
arxiv: '2402.14905'
first_author: 'Liu'
keywords:
- 'sub-billion-parameter-llm'
- 'on-device-inference'
- 'deep-and-thin'
- 'depth-versus-width'
- 'embedding-sharing'
- 'tied-embeddings'
- 'grouped-query-attention'
- 'layer-sharing'
- 'immediate-block-wise-weight-sharing'
- 'swiglu'
- 'post-training-quantization'
- 'knowledge-distillation'
- 'api-calling'
implementations:
- github.com/facebookresearch/MobileLLM
summary: >-
  Liu et al. (2024), [ARXIV-2402.14905](https://arxiv.org/abs/2402.14905). Four design choices for 125M and 350M
  decoders (SwiGLU, deep and thin, tied input and output embeddings, GQA),
  each added in turn at 0.25T tokens and scored once on an eight-task
  zero-shot average, plus a repeated-block layer sharing. Tying saves 16.4M of
  135.0M at 125M for −0.2 points (44.8 → 44.6), and −0.6 at 350M. Spending the
  saving on two more layers gives 45.0 at 125M; no such arm is shown at 350M.
  The depth sweep holds the all-in parameter count fixed with untied 32k
  embeddings, so the 30-layer 125M model also carries about 20% more
  non-embedding parameters than the 12-layer one. The headline 2.7/4.3-point lead over earlier models compares a
  1T-token model with models trained on other data.
---

# LIT-tmpq7bt1: MobileLLM: Optimizing Sub-billion Parameter Language Models for On-Device Use Cases

Liu, Zhao, Iandola, Lai, Tian, Fedorov, Xiong, Chang, Shi, Krishnamoorthi,
Lai and Chandra (2024), Meta, [ARXIV-2402.14905](https://arxiv.org/abs/2402.14905), submitted 22 February 2024.
ICML 2024. Pretraining code on GitHub. Read in full at arXiv v2 (27 June
2024): [NOTE-tmpld4h3](../notes.d/NOTE-tmpld4h3.md).

## Key takeaways

- **The protocol** (§2.1, §3.1): 32 A100s, 32 sequences per GPU, Adam with
  weight decay 0.1, peak learning rate 2e-3, cosine decay. Every ablation is
  120k iterations on 0.25T tokens and one run per arm. The released models
  are 480k iterations on 1T tokens. The training data, the tokenizer and the
  sequence length are not stated. The vocabulary is 32k: the paper uses that
  figure in its example, and the parameter savings in Table 10 divide by the
  embedding width to 32,031. The metric throughout is the average of eight
  zero-shot commonsense tasks
- **The design roadmap** (Table 10, 125M / 350M, 0.25T tokens): a 12-layer
  baseline at 42.6 / 47.4. SwiGLU 43.9 / 48.7. Deep and thin, 30 layers at
  d = 512 and 32 at d = 896, 44.8 / 49.8. Tied embeddings 44.6 / 49.2. GQA
  with the width raised to hold size, 45.0 / 49.9. Training the same model on
  1T tokens instead of 0.25T adds 1.3 / 1.4, more than any single architecture
  step after SwiGLU
- **Tied input and output embeddings** (§2.2.3, Table 1): at 30 layers and
  d = 512, tying removes 16.4M parameters, 135.0M to 118.6M, and moves the
  average from 44.8 to 44.6. Adding two layers to reach 125M gives 45.0, so
  the tied model is 0.2 above the untied one with 10M fewer parameters. At
  350M, tying removes 28.7M (380.3M to 351.6M) and costs 0.6, 49.8 to 49.2
  (Table 10). The text calls the 350M result "similar" and shows no
  depth-reallocated arm there. Embedding parameters are counted in every
  total. The paper puts untied embeddings at over 20% of a 125M model and
  3.7% of LLaMA-7B, and gives that difference as the reason OPT tied and later
  large models did not
- **Depth against width** (§2.2.2, Tables 11 and 12): 9 shapes at about 125M
  (4 to 62 layers) and 10 at about 350M (5 to 66), head dimension 64
  throughout. At 125M, 12 layers score 43.9 and 24 or 30 layers 44.8; 42 and
  62 layers 44.5 and 44.7. At 350M, 12 layers 49.1, 24 layers 49.4, 28
  layers 48.9, 32 layers 49.8, 66 layers 49.5. The appendix puts the optimum
  "near 30 layers". The trend is real at the shallow end and flat past about
  24 layers. TQA and RACE show it more strongly, from low absolute scores
  (TQA F1 5–7 at 125M)
- **What the depth sweep holds fixed** (the record's arithmetic, not the
  paper's): total parameters with untied 32k embeddings. Embeddings are
  2 × 32k × d, so the wider models spend more of the same budget on them. At
  125M the 12-layer model has about 85M non-embedding parameters and the
  30-layer one about 102M. At 350M the 12-layer model has about 290M and
  the 32-layer one about 323M. Kaplan et al. fixed non-embedding parameters,
  so the paper's "contradictory to the scaling law" compares different
  quantities
- **GQA** (§2.2.4, Table 13): on 8-layer and 15-layer models, not the deep
  ones. 16 query heads with 4 KV heads against 16 with 16: 44.7 against 44.6
  at 125M (128.5M against 138.1M), 49.4 against 49.6 at 350M (349.8M against
  386.7M). Across the 15 configurations at 125M the averages span 43.0 to
  44.7, and neighbouring rows move by 0.5 without a trend. Added to the deep
  model with the width raised to hold size, GQA gives +0.4 and +0.7 (Table
  10). Width and KV heads change together in those two rows
- **Immediate block-wise layer sharing** (§2.3, Tables 2 and 14): run each
  block twice in a row, which doubles depth and compute at the same parameter
  count. The strategy comparison was on the shallow 8-layer and 15-layer
  models. Repeat-all-over scored highest at both sizes, 45.2 and 50.7,
  against 45.0 and 50.2 for the immediate repeat and 44.6 and 49.6 for no
  sharing. The immediate repeat was chosen for cache locality, an argument
  from SRAM size that no latency measurement compares. On MobileLLM it adds
  1.1 at 0.25T and 0.7 / 0.8 at 1T. The appendix says 3× and 4× repeats
  diminish the gain. Its own Table 14 has 4× best at both sizes, 45.3 and
  50.4
- **Latency** (Table 7, iPhone 13, ExecuTorch with the Metal backend, FP16,
  125M): execution 15.6 ms unshared, 16.0 ms shared at 2 × 30 layers, 29.0 ms
  for a 60-layer unshared model. What one execution covers (tokens, sequence
  length) is not stated. No accuracy is reported for the 60-layer unshared
  model
- **Headline** (Table 3, 1T tokens): MobileLLM-125M 46.3 and -LS 47.0,
  against RWKV-169M 43.6 and Pythia-160M 42.5. MobileLLM-350M 51.3 and -LS
  52.1, against RWKV-430M 47.0. The abstract's 2.7% and 4.3% are these points
  over RWKV, not percentages. The baselines are public checkpoints trained on
  other data and other token counts, evaluated by the authors
- **Downstream** (§3.3): after fine-tuning, MT-Bench 3.28 and AlpacaEval
  47.08% win rate against text-davinci-001 for MobileLLM-350M. On an
  LLM-generated API-calling set (5,000 training and 2,500 test samples),
  intent match 65.3 against LLaMA-2 7B's 62.8 and structure match 48.8
  against 50.9, with ROUGE-1 46.8 against 56.5
- **Quantization and distillation** (§3.4, §3.5, Tables 15 and 16): W8A8
  per-token min-max post-training quantization costs at most 0.4 points,
  layer sharing included. Distilling from LLaMA-2 7B logits on the 12-layer
  models gave 43.8 against 43.9 and 48.8 against 49.1, at 2.6–3.2× the
  training time

## Standing in the anthology

**Filed as the record's controlled measurement of tied embeddings at small
scale, and as a second depth-first result from a different group.** It ties
and unties input and output embeddings on one decoder with everything else
held, and then spends the saving on depth, which none of the papers the record
held before this filing does. The
evidence is thin in a specific way: one run per arm, an eight-task average,
and gaps of 0.2 to 0.6 points where neighbouring configurations in its own
tables move by 0.5. What it shows at 125M is that tying is close to free, and
at 350M that it costs 0.6 unless the saving is spent, which was not shown.

**The depth claim needs its denominator** ([DP-010](../../docs/design-principles.md#dp-10)). The paper sets its result
against Kaplan et al. ([LIT-028](LIT-028.md)), who found shape matters little once
*non-embedding* parameters are fixed. MobileLLM fixes all-in parameters with
untied embeddings, so a deeper, thinner model is also a model with more
non-embedding parameters, and the paper does not separate the two. The
direction agrees with Tay et al.'s DeepNarrow ([LIT-052](LIT-052.md)) and with Falcon-H1-Tiny
([LIT-119](LIT-119.md)). This sweep adds no throughput measurement, and its gains stop
around 24 to 32 layers.

**The abstract's sentences against the body.** "Contrary to prevailing belief
emphasizing the pivotal role of data and parameter quantity" is not tested:
data is never varied, and quadrupling the tokens gains as much as any
architecture step. "2.7%/4.3% accuracy boost over preceding 125M/350M
state-of-the-art models" compares models trained on different data. The
layer-sharing ablation that justifies the chosen variant ran on 8-layer and
15-layer models, and the variant chosen was not the most accurate.
