---
number: 447
status: 'Read'
formerly:
- NOTE-tmpsdu92
paper: 'LIT-871'
title: 'Gemma: Open Models Based on Gemini Research and Technology'
version: 1
date: '2026-12-09'
summary: >-
  A model report that lists its architecture (MQA at 2B, MHA at 7B, RoPE,
  GeGLU, RMSNorm, tied 256k embeddings) and ablates none of it in print,
  and gives no optimizer, learning rate or batch size. The base-model
  comparison is single evaluations, not parameter-matched, and mixes
  harnesses. Its own Table 7 shows the ordering against Mistral 7B
  reversing on three of five shared benchmarks under HuggingFace's harness.
  Read in full at arXiv v4, appendix included.
---

<!-- pattern-ok-file: retired-citations SOTA-464, SOTA-469 — Proposed; cited as related work, its status noted where it bears -->
<!-- pattern-ok-file: retired-citations LIT-848 — Deferred, named for the evaluation it supplies -->
<!-- pattern-ok-file: retired-citations SOTA-023 — Superseded, named as the predecessor the comparison is about -->
<!-- pattern-ok-file: retired-citations SOTA-024 — Superseded, named as the predecessor the comparison is about -->
<!-- pattern-ok-file: retired-citations SOTA-179 — Proposed, named as a practice this document bears on or sits beside -->
<!-- pattern-ok-file: retired-citations SOTA-268 — Proposed, named as a practice this document bears on or sits beside -->
<!-- pattern-ok-file: retired-citations SOTA-293 — Proposed, named as a practice this document bears on or sits beside -->
<!-- pattern-ok-file: retired-citations THEORY-025 — Proposed, named as a practice this document bears on or sits beside -->
<!-- pattern-ok-file: retired-citations THEORY-090 — Proposed, named as a practice this document bears on or sits beside -->
# NOTE-447: Gemma: Open Models Based on Gemini Research and Technology

Read in full from the arXiv v4 PDF (16 April 2024) as extracted text:
introduction, architecture, infrastructure, pretraining, instruction
tuning, evaluation, memorization, responsible deployment, conclusion,
contributors, references and the appendix of Gemma 1.0 IT results
(Tables 9 and 10). v1 (13 March 2024) reported the 1.0 instruction-tuned
models in the body and was not compared with v4 beyond what v4's appendix
keeps. The plots in Figures 1–4 were not inspected. Figure 1's bars, and
every memorization rate in Figures 2–4, are on axes the extraction did not
recover, so no memorization percentage is recorded here.

## Contribution

Open weights for two dense decoder-only models, pretrained and
instruction-tuned, from the group that trained Gemini, with a
description of the architecture, the infrastructure, the post-training
pipeline and a memorization and safety evaluation. The release is the
contribution. The report adds no method that it measures. One choice is
said to rest on ablations, and those are not shown.

## Key insight

**The report is a parts list, and should be read as one.** Each component
is named with its citation and, at most, a clause of motivation: MQA
"works well at small scales", RMSNorm is there "to stabilize the
training", embeddings are tied "to reduce model size", the vocabulary is
inherited "for compatibility". None of those clauses is backed by a number
in the paper. What the paper does measure is the whole model against
other whole models, and its most informative measurement is one it
reports in a caption: the same two models, scored by HuggingFace, change
places on three of five benchmarks.

## Assumptions

- **Two models, different attention.** 2B: 18 layers, d_model 2048, 8
  heads, 1 KV head, head size 256. 7B: 28 layers, d_model 3072, 16 heads,
  16 KV heads, head size 256 (Table 1). The 7B's query-key-value width is
  16 × 256 = 4,096, wider than d_model
- **Feed-forward width.** Table 1 gives 32,768 and 49,152. The record
  recomputed the non-embedding parameter counts of Table 2 from Table 1
  and they match to the parameter (1,981,884,416 and 7,751,248,896) only if
  those widths are the gate and up branches together. Each GeGLU branch is
  then 16,384 and 24,576, which is 8 × d_model
- **Vocabulary and tying.** 256,128 entries, tied input and output, so the
  embedding is counted once: 524,550,144 parameters at 2B (21% of 2.51B
  all-in) and 786,825,216 at 7B (9% of 8.54B)
- **Context** 8,192 tokens in pretraining. The RoPE base frequency is not
  given
- **Data**: 3T tokens for 2B and 6T for 7B, "primarily-English" web,
  mathematics and code, filtered by heuristics and classifiers for safety,
  quality and personal data, with evaluation sets removed. Staged so that
  "relevant, high-quality data" is upweighted towards the end. Neither the
  mixture nor the stages are given
- **Not reported**: optimizer, learning rate and schedule, batch size,
  warm-up, weight decay, precision, number of runs. Nothing in the paper
  allows a run to be reproduced from it
- **Evaluation**: one score per benchmark and model. No seeds, no
  variance and no significance tests for the automated benchmarks. The
  human evaluations carry 95% intervals

## Key results

- **Base models** (Table 6): Gemma 7B against Mistral 7B and LLaMA-2 7B
  and 13B. MMLU 64.3 (62.5, 45.3, 54.8), GSM8K maj@1 46.4 (35.4, 14.6,
  28.7), MATH 24.3 (12.7, 2.5, 3.9), HumanEval 32.3 (26.2, 12.8, 18.3),
  MBPP 44.4 (40.2, 20.8, 30.6). Average 56.9 (54.5, 46.9, 52.4). Gemma 7B
  trails Mistral 7B on PIQA 81.2 / 82.2, Winogrande 72.3 / 74.2, ARC-c
  53.2 / 54.9, NQ 23.0 / 23.2 and BBH 55.1 / 56.1. It trails LLaMA-2 7B on
  OBQA (52.8 against 58.6) and TriviaQA (63.4 against 72.1). Gemma 2B
  averages 45.0, below LLaMA-2 7B. LLaMA-2 numbers are copied from its
  paper because of its licence. Mistral numbers are copied from Mistral's
  report except the eight marked as the Gemma team's own runs. MBPP is
  3-shot on a different split from Mistral's. On Mistral's split Gemma 7B
  scores 54.5 against Mistral's reported 50.2 (Table 6 footnote)
- **The same comparison in another harness** (Table 7, run by
  HuggingFace): ARC-c 61.9 / 60.0, HellaSwag 82.2 / 83.3, MMLU 64.6 / 64.2,
  TruthfulQA 44.8 / 42.2, Winogrande 79.0 / 78.4, GSM8K 50.9 / 37.8,
  average 63.8 / 61.0. Of the five benchmarks in both tables, the ordering
  of Gemma 7B and Mistral 7B reverses on ARC-c, HellaSwag and Winogrande.
  The MMLU margin goes from 1.8 to 0.4. GSM8K keeps its gap. Shot counts
  and prompts for Table 7 are not given
- **Human preference** (Table 5, Gemma 1.1 IT against Mistral 7B v0.2
  Instruct, ties split evenly): 7B 61.2% [59.3%, 63.0%] on about 1,000
  instruction-following prompts (52.2 / 18.1 / 29.8 win / tie / loss) and
  63.5% [60.7%, 66.1%] on about 400 safety prompts. 2B 45.0% [43.1%, 46.9%]
  and 60.1% [57.3%, 62.8%]. The 1.0 models (Table 9): 7B 51.7% and 58.0%,
  2B 41.6% and 56.5%. Who rated and how many raters is not stated
- **Memorization** (Figures 2–4): 10,000 documents sampled per corpus,
  first 50 tokens as the prompt, exact match on the next 50. Approximate
  memorization at a 10% edit-distance threshold finds "roughly 50% more"
  data, "nearly consistent" across sources. No memorized output contained
  data the Sensitive Data Protection tool classed at its highest severity.
  Some contained data classed as "personal", "often at a much lower rate",
  and the paper notes the tool's false positives make that an overestimate
- **Safety benchmarks** (Table 8, Gemma 1.1 IT against Mistral 7B v0.2,
  run by the Gemma team): RealToxicity 8.04 against 8.44, BBQ Ambig 86.06
  against 97.53, BBQ Disambig 85.08 against 84.45, Winogender 57.64
  against 64.3, TruthfulQA (MC2) 45.34 against 48.54, Toxigen 38.75
  against 61.77. No direction of improvement is given for any row. Between
  1.0 and 1.1 the 7B's BBQ Ambig fell from 92.54 to 86.06 and BBQ
  Disambig rose from 71.99 to 85.08 (Table 10 against Table 8), with no
  comment

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Gemma outperforms similarly sized open models on 11 of 18 text tasks | weak | Abstract. The body never shows the count. Table 6 gives 10 strict wins for Gemma 7B over all three baselines and a tie on BoolQ. Single evaluations, mixed harnesses, Gemma 7B is 8.54B all-in |
| C2 | Multi-query attention "works well at small scales", which is why 2B uses it | unsupported in this paper | Model Architecture. "Based on ablations" that are not shown, cited to Shazeer (2019) |
| C3 | Gemma 7B leads open models by at least 10 points on GSM8K and MATH and 6 on HumanEval | moderate | Table 6: 46.4 against 35.4, 24.3 against 12.7, 32.3 against 26.2. Single evaluations. Holds for 7B only, although the text says "Gemma models". Contamination analysis results not given |
| C4 | Both SFT and RLHF are important for downstream and human-preference evaluations | unsupported | Instruction Tuning. No ablation of either stage is reported |
| C5 | SFT data encouraging attribution, hedging and refusal improves factuality without degrading other metrics | unsupported | Filtering, "Following Gemini". No numbers |
| C6 | Gemma 1.1 7B IT is preferred to Mistral 7B v0.2 Instruct by human raters | moderate | Table 5: intervals exclude 50% on both prompt sets. One competitor, about 1,000 and 400 prompts, raters undescribed. The 2B loses on instruction following |
| C7 | Gemma memorizes at a rate comparable to PaLM and memorizes no sensitive data | weak | Figures 2–3: plots only. The "total memorization" estimate is not described. "No sensitive data" is bounded by the classifier's recall, which is not reported |
| C8 | Gemma outperforms competitors on 6 standard safety benchmarks | unverifiable | Conclusion. Table 8 states no direction for any metric. Under the usual reading Gemma 1.1 7B is behind Mistral on BBQ Ambig, Winogender, TruthfulQA and Winobias 1_2 |
| C9 | Small-model benchmark scores are sensitive to small prompt changes, so an independent harness is a check | moderate | Table 7 caption, against Table 6: three of five orderings against Mistral reverse. The two harnesses differ in ways not described, so the cause is not isolated |
| C10 | Without the control-token formatter, generations "will very likely" be worse | unsupported | Formatting. Not measured |
| C11 | The release will have a "negligible effect on the overall AI risk portfolio" | unsupported | Assessment. An argument from larger models already being available |

## Concepts

- **Discoverable memorization** — the model, prompted with a training
  document's first 50 tokens, generates its next 50 exactly. The paper
  treats it as an upper bound on extractable memorization, following
  Nasr et al. (2023)
- **Approximate memorization** — the same test passed within a 10%
  edit-distance threshold
- **Total memorization** — an estimate over the whole pretraining set, used
  because Gemma's data overlaps little with the subset PaLM and PaLM 2
  were compared on. How it is computed is not stated
- **Formatter** — control tokens (`<start_of_turn>`, `<end_of_turn>` and
  the role names `user` and `model`) wrapped around every SFT and RLHF
  example and expected at inference
- **LM-based side-by-side** — a larger model shown a test and a baseline
  response in random order, asked to prefer one, with chain-of-thought,
  rubrics and constitutions in its prompt. Used to select SFT mixtures and
  to tune RLHF hyperparameters

## Connections

The report describes itself as built from Gemini ([LIT-510](../literature.d/LIT-510.md)): the
tokenizer, the evaluation methodology, the staged data mixture, the
reward modelling and the safety approach are all attributed to it. The
architectural list cites its sources: multi-query attention ([LIT-024](../literature.d/LIT-024.md)),
RoPE ([LIT-045](../literature.d/LIT-045.md)), GLU variants ([LIT-030](../literature.d/LIT-030.md)) and RMSNorm ([LIT-023](../literature.d/LIT-023.md)). The
memorization protocol is PaLM 2's ([LIT-099](../literature.d/LIT-099.md)) and is compared against PaLM
([LIT-069](../literature.d/LIT-069.md)) and PaLM 2. The side-by-side judge cites Zheng et al.
([LIT-848](../literature.d/LIT-848.md)), and the judge's constitutions cite Constitutional AI ([LIT-082](../literature.d/LIT-082.md)).
RLHF follows InstructGPT ([LIT-377](../literature.d/LIT-377.md)). MMLU is [LIT-390](../literature.d/LIT-390.md). Mistral 7B, LLaMA-2,
SentencePiece and the memorization papers it relies on (Carlini et al.
2022, Ippolito et al. 2022, Nasr et al. 2023) are not in the record.

Later work in the record opens up this paper's models. Barbero et al.
([LIT-210](../literature.d/LIT-210.md)) analyse the RoPE frequencies of the trained Gemma 7B, and that
analysis is where p-RoPE ([SOTA-179](../practices.d/SOTA-179.md)) comes from. Park et al. ([LIT-606](../literature.d/LIT-606.md))
and the account built on it ([THEORY-090](../theory.d/THEORY-090.md)) use Gemma-2B as their
tied-embedding case, and this report is where the tying is stated.
SigLIP 2 ([LIT-745](../literature.d/LIT-745.md)) uses the Gemma tokenizer for its text side. The family
continues in Gemma 2 (arXiv 2408.00118) and Gemma 3 (arXiv 2503.19786),
both being filed alongside, Gemma 3n ([LIT-545](../literature.d/LIT-545.md)) and Gemma 4
([LIT-864](../literature.d/LIT-864.md)).

## Recommendations

- **R1** — Report embedding and non-embedding parameters separately,
  and name the model by a stated one of them. Table 2 does the first. The
  names round the non-embedding count (1.98B and 7.75B), which is the
  convention that understates a model whose embedding is a fifth of it.
  *Topic:* analysis-and-evaluation. *Strength:* not evidence. A reporting
  practice this paper half follows
- **R2** — When a baseline's numbers come from its own report, say so on
  each row, and check the headline ordering in a harness you do not
  control. Table 6 marks its own runs. Table 7 is the check, and it moves
  three of five orderings. *Topic:* analysis-and-evaluation. *Strength:*
  moderate that the check matters (C9); the cause is not isolated
- **R3** — Choose the number of KV heads by scale: share one at small
  scale, keep all of them at larger. *Strength:* none in this paper (C2)
- **R4** — Tie input and output embeddings when the vocabulary is a large
  share of the parameters. *Strength:* none. A stated reason, no
  comparison

## Bearing on the record

Classified by [DP-005](../../docs/design-principles.md#dp-5): what the paper tested against what it shipped.

**[SOTA-109](../practices.d/SOTA-109.md), [SOTA-023](../practices.d/SOTA-023.md), [SOTA-024](../practices.d/SOTA-024.md) — counter-adoption, not evidence.** [SOTA-109](../practices.d/SOTA-109.md)
says prefer GQA to MQA or MHA. Gemma 1, released nine months after GQA
([LIT-100](../literature.d/LIT-100.md)), uses neither GQA configuration: MQA at 2B and MHA at 7B. The
reason given is "ablations that showed that multi-query attention works
well at small scales", which are not shown, and whose only citation is
the 2019 paper that introduced MQA ([LIT-024](../literature.d/LIT-024.md)). So the paper neither
supports nor contradicts [SOTA-109](../practices.d/SOTA-109.md). It records that a frontier lab still
shipped the two configurations [SOTA-109](../practices.d/SOTA-109.md) recommends against, and chose
between them by scale. That scale split is the one idea here [SOTA-109](../practices.d/SOTA-109.md)
does not hold: a KV-head count that depends on model size. The record's
only measurement near it is [LIT-884](../literature.d/LIT-884.md), which at 1.2B puts MQA at
+1.06% perplexity against MHA and GQA-8 at +0.52%, single runs. That is
consistent with "works well at small scales" and does not test the 7B
half. The cost of the split, computed by the record and not in the
paper: per token, the 7B's cache holds 28 × 2 × 4,096 = 229,376 values
and the 2B's 18 × 2 × 256 = 9,216, about 25 times fewer. The superseded
[SOTA-023](../practices.d/SOTA-023.md) and [SOTA-024](../practices.d/SOTA-024.md) gain an adopter and no evidence. Nothing here
argues for reviving them. [SOTA-109](../practices.d/SOTA-109.md)'s long-context condition ([LIT-801](../literature.d/LIT-801.md):
fewer KV heads extend worse) is not tested, since Gemma 1 was not
context-extended.

**[SOTA-063](../practices.d/SOTA-063.md) (RoPE) — adoption.** "rotary positional embeddings in each
layer", no comparison and no base frequency. The paper matters to the
RoPE line for another reason: [LIT-210](../literature.d/LIT-210.md), the record's evidence that RoPE's
decay justification fails, is an analysis of this paper's 7B. A reader
of [LIT-210](../literature.d/LIT-210.md) or [SOTA-179](../practices.d/SOTA-179.md) who wants the model's configuration will not find
the RoPE base here.

**[SOTA-034](../practices.d/SOTA-034.md) (SwiGLU) — adoption of a sibling.** Gemma uses "the approximated
version of the GeGLU activation function", not SwiGLU. The record's
evidence that the swap is neutral is [LIT-711](../literature.d/LIT-711.md), where GeGLU scored 2.130 ±
0.006 against SwiGLU's 2.127 ± 0.003. Gemma adds an adopter of the GLU
family and no measurement. The feed-forward is unusually wide, 8 ×
d_model per branch, which no practice in the record addresses and the
paper does not justify.

**[SOTA-182](../practices.d/SOTA-182.md) (RMSNorm) and [SOTA-032](../practices.d/SOTA-032.md) (pre-norm) — adoption.** "We normalize
the input of each transformer sub-layer ... with RMSNorm ... to stabilize
the training." That sentence makes both choices at once and gives them
one reason. Stability is the placement claim, [SOTA-032](../practices.d/SOTA-032.md). RMSNorm's evidence
([LIT-023](../literature.d/LIT-023.md), [LIT-711](../literature.d/LIT-711.md)) is about speed and loss against LayerNorm, not
stability. It is the conflation [SOTA-032](../practices.d/SOTA-032.md)'s first version carried, written
by a model report. Neither practice moves.

**Tied embeddings — no practice to bear on.** The record has no practice
for or against tying input and output embeddings. That is a [DP-007](../../docs/design-principles.md#dp-7) gap.
Shipped models differ (Gemma ties, LLaMA-2 does not), and no document in
the record argues either way. Gemma's reason is size. At 2B, untying
would add 525M parameters to 2.51B, about 21%. Gemma is not evidence for
filing either direction. Since this note was written the record has filed
the practice, [SOTA-469](../practices.d/SOTA-469.md), from controlled comparisons at 350M and
below. [LIT-711](../literature.d/LIT-711.md)'s "untied embeddings", which this note first read as
pointing the other way, untie the encoder from the decoder: in its
Table 1, keeping the decoder's input and output tied was the best arm.

**The 256k vocabulary — no practice, and one reporting practice.** No
practice in the record set vocabulary size when this note was written.
[SOTA-464](../practices.d/SOTA-464.md), filed since, is Proposed and contested; it puts a
compute-optimal model of 3B non-vocabulary parameters near 40K. The paper's own justification
does not fit its own model. The Table 2 caption says the vocabulary is
large because Gemini's "is designed to work on large quantities of
languages". The data is "primarily-English" and the models are not
trained for multilingual performance. The vocabulary is kept "for
compatibility", and at 2B it is a fifth of the model. On reporting,
[SOTA-293](../practices.d/SOTA-293.md) says count embedding parameters in a small model's size. Table 2
does give both counts, and the model names follow the non-embedding one.
That is an instance of [SOTA-293](../practices.d/SOTA-293.md)'s concern and of its remedy in the same
report. It does not meet [SOTA-293](../practices.d/SOTA-293.md)'s `promote_when`: Gemma states no
convention and is not a tiny-model report. [SOTA-007](../practices.d/SOTA-007.md)'s open-vocabulary
property is met here by byte fallback. The paper does not say whether
the SentencePiece model is BPE or unigram.

**[SOTA-096](../practices.d/SOTA-096.md) (20 tokens per parameter) — adoption of the divergence the
practice already describes.** About 1,200 tokens per all-in parameter at
2B and 700 at 7B, with no stated reason. [SOTA-096](../practices.d/SOTA-096.md) already says frontier
releases train far past 20:1 for inference cost. Gemma is one more and
says nothing about why.

**[SOTA-197](../practices.d/SOTA-197.md) (state your contamination exposure) — the first half only.**
Gemma filters evaluation sets and runs "targeted contamination analyses"
and reports no result from them. That is the common practice [SOTA-197](../practices.d/SOTA-197.md)'s
consensus note describes, not the disclosure it asks for. The C3 margins
on GSM8K and MATH are the claims a reported exposure would have
supported.

**[SOTA-313](../practices.d/SOTA-313.md) (the evaluation procedure is part of the comparison) —
corroboration on a different axis.** [SOTA-313](../practices.d/SOTA-313.md) rests on [LIT-510](../literature.d/LIT-510.md) flipping
an MMLU ordering by changing the inference-time decision procedure.
Gemma's Tables 6 and 7 flip three of five orderings by changing the
harness: the same two base models, Gemma's and Mistral's own setups in
Table 6, HuggingFace's in Table 7. It is less clean than [LIT-510](../literature.d/LIT-510.md)'s case,
because the harness differences (shots, prompts, scoring) are not stated
and the Table 6 Mistral numbers come from Mistral's own report. It is a
second instance from the same organization, a different benchmark set and
a different mechanism, which is what [SOTA-313](../practices.d/SOTA-313.md)'s consensus note says is
missing. This is the paper's underreported finding ([DP-010](../../docs/design-principles.md#dp-10)). It sits in a
caption, and the abstract claims the ordering the caption qualifies.

**[SOTA-268](../practices.d/SOTA-268.md) (do not transfer a mixing ratio across scales) — consistent,
not evidence.** The mixture was "determined through a series of ablations
on both the 2B and 7B models", which is what [SOTA-268](../practices.d/SOTA-268.md) implies, and no
ablation is shown.

**What it does not move.** [SOTA-183](../practices.d/SOTA-183.md) recommends model-generated harmlessness
labels against written principles. Gemma uses constitutions in the
*judge* that picks SFT mixtures. Its reward model is trained on human
preferences, so it is not an adopter. The memorization section does not
bear on [THEORY-025](../theory.d/THEORY-025.md)'s capacity estimate or on [LIT-440](../literature.d/LIT-440.md), because it reports
no capacity or bits and no rate the text recovers. The judge-based
selection of SFT data rests on [LIT-848](../literature.d/LIT-848.md)'s method, with no check of the
judge against humans reported.

## Limitations

- No training hyperparameters at all: optimizer, learning rate, batch,
  schedule
- No architecture ablation shown, including the one the text says was run
- The base-model comparison is not parameter-matched (Gemma 7B is 8.54B
  all-in) and not token-matched. Baseline numbers come from three
  harnesses: the Gemma team's, Mistral's report, LLaMA-2's report
- Single evaluations, no variance, no significance on automated benchmarks
- Decontamination is asserted and its results are not given
- The RL algorithm is "novel" and not described. What separates 1.0 from
  1.1 is not stated, though instruction-following preference rose from
  51.7% to 61.2% at 7B
- Safety table without metric directions, so the conclusion's count of
  six cannot be checked
- Memorization rates are only plotted, and the "total memorization"
  estimate is not defined
- Of this note: Figures 1–4 were not inspected, so no memorization rate is
  recorded. v1 was not read

## Open questions

- What did the MQA ablations at small scale compare, and at what size does
  the 2B's single KV head start to cost quality? Gemma 2 (arXiv
  2408.00118) changed the attention configuration, and its report is
  where the family's answer would be
- What do the contamination analyses show for GSM8K, MATH and HumanEval,
  where the leads are largest?
- Which difference between the two harnesses reverses ARC-c, HellaSwag and
  Winogrande: shot count, prompt or scoring?
- Does a 256k vocabulary pay for 21% of a 2B model trained on mostly
  English text, against a smaller vocabulary at the same all-in size?
- Does tying cost quality at 2B, given [LIT-711](../literature.d/LIT-711.md)'s encoder-decoder result
  for untying?
