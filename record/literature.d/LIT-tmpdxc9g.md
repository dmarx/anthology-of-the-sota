---
status: Active
title: 'Gemma: Open Models Based on Gemini Research and Technology'
version: 1
tags:
- model-architecture
- attention-techniques
- representation-and-encoding
- analysis-and-evaluation
- adaptation-and-tuning
- data-pipeline
- deployment-and-society
date: '2026-12-09'
published: '2024-03-13'
arxiv: '2403.08295'
first_author: 'Gemma Team'
keywords:
- 'open-weights'
- 'multi-query-attention'
- 'rope'
- 'geglu'
- 'rmsnorm'
- 'tied-embeddings'
- 'large-vocabulary'
- 'rlhf'
- 'memorization'
- 'responsible-release'
implementations:
- Gemma 2B and 7B (1.0 and 1.1)
extends:
- LIT-510
compared_against:
- LIT-069
- LIT-099
summary: >-
  Gemma Team, Google DeepMind (2024), [ARXIV-2403.08295](https://arxiv.org/abs/2403.08295). Two dense decoders
  at 8k context. 2B uses multi-query attention and has 2.51B parameters
  all-in, 0.52B of them in a tied 256k-token embedding. 7B uses multi-head
  attention and has 8.54B. They are trained on 3T and 6T mostly English
  tokens. Every architectural choice is listed and none is ablated. The
  "ablations" behind the MQA/MHA split are not shown, and no optimizer,
  learning rate or batch size is given. Gemma 7B averages 56.9 on 18
  benchmarks against Mistral 7B's 54.5, single evaluations, with LLaMA-2
  numbers copied from its paper. The abstract's "11 out of 18" is 10 wins
  and a tie. In HuggingFace's independent harness the Gemma–Mistral
  ordering reverses on three of the five benchmarks the two tables share.
extended_by:
- LIT-tmpycr7b
---

# LIT-tmpdxc9g: Gemma: Open Models Based on Gemini Research and Technology

Gemma Team, Google DeepMind (2024), first listed core contributor Thomas
Mesnard, [ARXIV-2403.08295](https://arxiv.org/abs/2403.08295). v1 submitted 13 March 2024. The version read
is v4 (16 April 2024), whose body reports the Gemma 1.1 instruction-tuned
models and moves the 1.0 results to an appendix. Pretrained and
instruction-tuned weights are released at both sizes; the paper points to
Kaggle for where.

## Key takeaways

- **The models** (Table 1, Table 2): 2B is 18 layers at d_model 2048, 8
  query heads and **1 KV head** (MQA). 7B is 28 layers at d_model 3072, 16
  query heads and **16 KV heads** (MHA). Both use head size 256, so the
  7B's attention width (4,096) is wider than its residual stream (3,072),
  which the paper does not remark on. RoPE in every layer, approximate
  GeGLU, pre-norm RMSNorm, input and output embeddings tied "to reduce
  model size". Vocabulary 256,128
- **Parameter counts, both conventions** (Table 2): embedding 524,550,144
  and non-embedding 1,981,884,416 for 2B; 786,825,216 and 7,751,248,896
  for 7B. All-in that is 2.51B and 8.54B. The embedding is **21% of the
  2B** and 9% of the 7B. The record checked the non-embedding counts
  against Table 1 and they match exactly if Table 1's "feedforward hidden
  dims" (32,768 and 49,152) is the gate and up branches together, so each
  GeGLU branch is 8 × d_model wide
- **Tokenizer** (Pretraining): a subset of Gemini's SentencePiece
  vocabulary, kept "for compatibility". It splits digits, keeps
  whitespace and falls back to bytes. The Table 2 caption justifies the
  256k size by Gemini's many languages, while the training data is
  "primarily-English" and the models "are not ... trained for
  state-of-the-art performance on multilingual tasks"
- **MQA at 2B, MHA at 7B**, "based on ablations that showed that
  multi-query attention works well at small scales (Shazeer, 2019)". The
  ablations are not shown, and the citation is to the 2019 paper that
  introduced MQA. Neither size uses grouped-query attention
- **Training** (Training Infrastructure, Pretraining): 3T tokens for 2B on
  512 TPUv5e, 6T for 7B on 4,096. About 1,200 and 700 tokens per all-in
  parameter. The mixture was "determined through a series of ablations on
  both the 2B and 7B models", not shown, and is staged to raise the weight
  of "relevant, high-quality data towards the end of training", with no
  schedule given. **Optimizer, learning rate, schedule and batch size are
  not reported.** Carbon is estimated at about 131 tCO2eq
- **Decontamination is asserted, not reported.** All evaluation sets were
  filtered from the pretraining mixture and "targeted contamination
  analyses" were run. No result of those analyses appears
- **Post-training**: SFT on synthetic and human prompt-response pairs,
  then RLHF with a Bradley–Terry reward model on English preference data
  and "a novel reinforcement learning algorithm" that is not named or
  described. SFT mixtures and RLHF hyperparameters were chosen by
  side-by-side comparisons judged by a larger model. "Both stages are
  important" and the hedging and refusal data "improves performance on
  factuality metrics" are stated without numbers
- **Base models** (Table 6, one evaluation each): Gemma 7B MMLU 64.3
  against Mistral 7B's 62.5 and LLaMA-2 13B's 54.8; GSM8K 46.4 against
  35.4; MATH 24.3 against 12.7; HumanEval 32.3 against 26.2. Average 56.9
  against 54.5. Behind Mistral 7B on PIQA, Winogrande, OBQA, ARC-c, NQ and
  BBH, and behind LLaMA-2 13B on TriviaQA (63.4 against 79.6). Gemma 2B
  averages 45.0, below LLaMA-2 7B's 46.9
- **Independent harness** (Table 7, run by HuggingFace): Gemma 7B 63.8
  against Mistral 7B 61.0 on six benchmarks. Against Table 6 the ordering
  reverses on ARC-c, HellaSwag and Winogrande, and the MMLU margin falls
  from 1.8 to 0.4. The caption's explanation: "the performance of small
  models are sensitive to small modifications in prompts"
- **Human preference** (Table 5, against Mistral 7B v0.2 Instruct, ties
  split evenly, raters and their number not given): Gemma 1.1 7B IT
  61.2% [59.3, 63.0] on about 1,000 instruction-following prompts and
  63.5% [60.7, 66.1] on about 400 safety prompts. Gemma 1.1 2B IT 45.0%
  and 60.1%. Gemma 1.0 7B IT was 51.7% and 58.0% (Table 9). What changed
  between 1.0 and 1.1 is not stated
- **Memorization** (Figures 2–4): 10,000 documents per corpus, a 50-token
  prompt, memorized if the next 50 tokens match exactly. Approximate
  memorization at 10% edit distance finds "roughly 50% more". No
  memorized output contained data classed as sensitive. The rates are
  given only on log-scale plots
- **Safety benchmarks** (Table 8): ten benchmarks against Mistral 7B v0.2,
  with no direction of improvement stated for any of them. The
  conclusion's "outperform competitors on 6 standard safety benchmarks"
  cannot be checked from the table

## Standing in the anthology

**Filed as the first Gemma report.** The record holds the Gemma 4 report
([LIT-tmp6ag2m](LIT-tmp6ag2m.md)) and Gemma 3n's documentation ([LIT-545](LIT-545.md)). Gemma 2 (arXiv
2408.00118) and Gemma 3 (arXiv 2503.19786) are being filed alongside.
Gemma 1 extends the Gemini report ([LIT-510](LIT-510.md)), and the title says so. Gemma
uses a subset of Gemini's tokenizer, "the same evaluation methodology as
in Gemini" for most automated benchmarks, Gemini's staged data mixture
and Gemini's Bradley–Terry reward modelling. [LIT-510](LIT-510.md) is in the record for
its evaluation appendices. Gemma inherits the methodology and not the
sweeps. It is also the model the record's main RoPE analysis took apart:
[LIT-210](LIT-210.md) studies the frequencies of a trained Gemma 7B.

**Adoption throughout, evidence almost nowhere** ([DP-005](../../docs/design-principles.md#dp-5)). The report
lists MQA or MHA, RoPE, GeGLU, RMSNorm, tied embeddings and a 256k
vocabulary as choices and measures none of them. The one choice it says
was ablated, MQA at the small size, has its ablations described in a
clause and not shown. Read in full: [NOTE-tmpsdu92](../notes.d/NOTE-tmpsdu92.md).

**What the abstract omits** ([DP-010](../../docs/design-principles.md#dp-10)). "Outperforms similarly sized open
models on 11 out of 18 text-based tasks" is 10 strict wins and a tie on
BoolQ, at 83.2 each, where Mistral's figure is the Gemma team's own run.
Several wins are inside a point: HellaSwag 81.2 against 81.0, AGIEval 41.7
against 41.2, ARC-e 81.5 against 80.5. The comparison is not parameter-matched.
Gemma "7B" is 8.54B parameters all-in, and its 6T training tokens are
three times the 2T of LLaMA-2's own report, which the record does not
hold. The underreported sentence is the Table 7 caption. Run
in someone else's harness, three of the five shared orderings against
Mistral reverse.

**Compared against PaLM and PaLM 2 on memorization.** The memorization
method is PaLM 2's ([LIT-099](LIT-099.md)), and Figure 2 places Gemma 2B and 7B beside
the closest-sized PaLM ([LIT-069](LIT-069.md)) and PaLM 2 models. On the shared-subset
measure PaLM 2 used, Gemma shows "much lower" rates, which the paper puts
down to less overlap with PaLM's data. On a "total memorization" estimate
over the whole pretraining set, whose computation is not described, Gemma
"memorizes training data at a comparable rate to PaLM".

**What it does not move.** The record's measurements of the choices Gemma
lists stay where they were: GQA against MQA and MHA ([SOTA-109](../practices.d/SOTA-109.md)), RoPE
([SOTA-063](../practices.d/SOTA-063.md)), GLU activations ([SOTA-034](../practices.d/SOTA-034.md)), RMSNorm ([SOTA-182](../practices.d/SOTA-182.md)) and pre-norm
placement ([SOTA-032](../practices.d/SOTA-032.md)). None of them gains or loses evidence here. The
paper gives the record a counter-adopter of GQA, one more adopter for each
of the others and nothing to weigh.
