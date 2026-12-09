---
status: Active
title: 'Scaling Laws with Vocabulary: Larger Models Deserve Larger Vocabularies'
version: 1
tags:
- representation-and-encoding
- training-optimization
- model-architecture
- analysis-and-evaluation
date: '2026-12-09'
published: '2024-07-18'
arxiv: '2407.13623'
doi: '10.52202/079017-3626'
first_author: 'Tao'
keywords:
- 'vocabulary size'
- 'scaling laws'
- 'compute-optimal allocation'
- 'unigram-normalized loss'
- 'isoflops'
- 'tokenizer compression ratio'
- 'vocabulary parameters'
- 'overtraining'
implementations:
- github.com/sail-sg/scaling-with-vocab
extends:
- LIT-068
summary: >-
  Tao et al. (NeurIPS 2024), [ARXIV-2407.13623](https://arxiv.org/abs/2407.13623). Fits how vocabulary
  parameters should grow with compute, from single runs of Llama-style
  models at 33M–1.13B non-vocabulary parameters and 4K–96K BPE
  vocabularies on English SlimPajama, scored by a unigram-normalized loss.
  Optimal vocabulary parameters grow as non-vocabulary parameters to the
  0.83–0.84. The validation is three single-run pairs at 2.87B, FLOP-matched
  against a 32K baseline: averages 47.9 → 48.5 (35K, compute-optimal),
  43.2 → 43.9 (24K, undertrained) and 50.3 → 51.6 (43K, 2× overtrained),
  mostly within the reported error. The abstract's ARC-C 29.1 → 32.0 is the
  overtrained pair. "Llama2-70B should have been at least 216K" is an
  extrapolation about 60× past the largest fitted model, not a measurement.
  A later reanalysis ([ARXIV-2611.04215](https://arxiv.org/abs/2611.04215)) reports a units error in the
  released fitting code, and refit it puts the optimum near 20K.
---

<!-- inactive-ok-file: SOTA-293 — Proposed; cited as related work, its status noted where it bears -->
# LIT-tmpps3wh: Scaling Laws with Vocabulary: Larger Models Deserve Larger Vocabularies

Chaofan Tao, Qian Liu, Longxu Dou, Niklas Muennighoff, Zhongwei Wan, Ping
Luo, Min Lin and Ngai Wong (2024), HKU, Sea AI Lab, Contextual AI,
Stanford and Ohio State, [ARXIV-2407.13623](https://arxiv.org/abs/2407.13623), submitted 18 July 2024.
Published at NeurIPS 2024. The version read is v3 (1 November 2024).
Code and a demo are released. Read in full: [NOTE-tmp3elmj](../notes.d/NOTE-tmp3elmj.md).

## Key takeaways

- **The question**: how should vocabulary size change with compute? The
  paper splits parameters into non-vocabulary `N_nv` and vocabulary
  `N_v = V·d`, and measures data in characters `H` instead of tokens, so
  that a vocabulary change does not move the data axis (§2.2)
- **Only the output layer is counted as vocabulary parameters.** `N_v = V·d`
  is one matrix. The footnote says vocabulary parameters "typically
  encompass both the word embedding layer and the output layer" and the
  paper counts one because the FLOPs are in the output layer. By the
  record's arithmetic from Table 4, `N_nv` excludes both tables (the 33M
  model is exactly 8 × (4·512² + 3·512·2048)). So the input embedding of
  these untied, Llama-style models is in neither count. Tying is never
  stated, varied or discussed
- **Losses are compared on a unigram-normalized loss** `L_u`, the per-token
  loss minus the unigram model's (Eq. 4), because raw per-token loss rises
  with V. Its case is a correlation with bits per character of 0.9888 across
  the fitting runs (A.5), and a figure showing raw loss rising with
  downstream accuracy across vocabulary sizes while `L_u` falls (A.10)
- **Three approaches, one data set.** Approach 1 fits power laws to the
  IsoFLOP minima: `N_nv ∝ C^0.50`, `N_v ∝ C^0.42`, `H ∝ C^0.50`, so
  γ = 0.84. Approach 3 fits a Chinchilla-style loss with a separate
  vocabulary term, `L_u = −E + A1/N_nv^α1 + A2/N_v^α2 + B/D^β`, to the same
  runs. Approach 2 uses no loss at all. It finds the V that minimizes
  `C = 6(N_nv + V·d)·H·f(V)` at fixed `N_nv` and `H`, where `f(V)` is a
  fitted tokens-per-character curve, then scales one small-model optimum by
  γ = 0.83. "Our approaches converge" is two fits to one set of runs and one
  FLOPs identity, not three measurements
- **The fitting runs**: `N_nv` of 33M, 85M, 151M, 302M, 631M and 1.13B,
  ten vocabularies from 4,096 to 96,256, 4.3B to 201.3B training characters,
  one run each, AdamW at one learning rate (4e-4) and batch size (512) for
  every size (A.7). Many IsoFLOP points are interpolated along training
  curves rather than trained to that budget (§3, §4.1, A.7.4). The pretraining
  runs have no error bars (checklist item 7)
- **Predictions** (Table 1, compute-optimal data): the optimal vocabulary is
  about 37–43K at `N_nv` = 3B, 60–67K at 7B, 212–231K at 70B and 356–389K at
  300B. At reported (overtrained) token counts, Approach 3 puts every public
  model it plots except Gemma2-9B below its optimum (Figure 6). Those
  predictions extrapolate fits made at 1.13B and below
- **The validation is three pairs of single runs** at `N_nv` = 2.87B, each
  32K against the Approach 3 prediction, FLOPs matched, parameters not
  (Tables 2–3). Compute-optimal, 1.2e21 FLOPs, 67B tokens: 47.9 → 48.5 on a
  seven-task zero-shot average with 35K. Undertrained, 2.8e20, 16B tokens:
  43.2 → 43.9 with 24K. "Overtrained", 2.3e21, 128B tokens, about 45 tokens
  per parameter: 50.3 → 51.6 with 43K. Most per-task gains are inside the
  reported standard deviations (about ±1 to ±2 on ARC, OBQA and Winogrande),
  and OBQA falls in the undertrained pair
- **Less data, smaller vocabulary** (Figure 7, `N_nv` = 302M, six
  vocabularies from 8K to 48K): the best vocabulary moves from 16K to 10K
  when data is scarce and to 24K when it is plentiful. The paper then
  recommends using the compute-optimal vocabulary even when overtraining,
  because a larger vocabulary costs inference (§5)

## Standing in the anthology

**Filed as the record's only scaling law for vocabulary size, and as a
contested one.** It extends the parametric loss fit of Chinchilla
([LIT-068](LIT-068.md)), Hoffmann et al.'s `E + A/N^α + B/D^β`, by splitting the
parameter term into a non-vocabulary and a vocabulary term with their own
exponents, and it adopts Chinchilla's equal scaling of parameters and data
as the definition of compute-optimal. It counts the output layer in both
`N` and FLOPs, which is the counting [SOTA-413](../practices.d/SOTA-413.md) asks for, and it is an
adopter of that convention rather than evidence for it.

**What the abstract compresses** ([DP-010](../../docs/design-principles.md#dp-10)). The abstract's example, ARC-C
29.1 → 32.0, is the largest single gain in the paper and comes from the
overtrained pair. The compute-optimal pair, which is the setting the law is
fitted for, moves the average by 0.6 points, one run each. "Consistently
improves downstream performance" is three pairs. "At least 216K" for
Llama2-70B is computed from fits that stop at 1.13B non-vocabulary
parameters, under the assumption that Llama2-70B was trained
compute-optimally, which the paper says it was not. The f(V) curve is
clamped at V = 200K (A.9), so predictions above that rest on the
assumption that compression stops improving there.

**The evidence has been disputed.** Tokenizer Myths ([ARXIV-2611.04215](https://arxiv.org/abs/2611.04215))
reanalyzes this paper. It finds the 0.989 correlation between `L_u` and
bits per character falls to 0.057 within a model size. It also finds the
released fitting code evaluates tokens per character at V/1000. Refit
correctly, the law fits as well and puts the optimum near 20K at the
2.87B validation point, below the 32K baseline. That reanalysis is filed
beside this note, and this record has not rerun it. Until someone has, the
direction of this paper's law is better supported than its numbers.

**What it does not move.** It says nothing about tying input and output
embeddings: the input table is not counted and tying is never varied.
[SOTA-293](../practices.d/SOTA-293.md)'s tiny-model counting is about reporting, and the paper's
non-vocabulary naming (a "3B" model that is 2.87B plus an uncounted input
table plus 0.10–0.14B of head) is the convention that practice warns about.
