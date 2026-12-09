---
status: Active
title: 'Tokenizer Myths and Where To Find Them'
version: 1
tags:
- analysis-and-evaluation
- representation-and-encoding
- training-optimization
date: '2026-12-09'
published: '2026-11-03'
arxiv: '2611.04215'
first_author: 'Schaeffer'
keywords:
- 'bits per byte'
- 'tokenizer evaluation'
- 'vocabulary size'
- 'unigram-normalized loss'
- 'strictly proper scoring rules'
- 'tokenizer trilemma'
- 'format, decision and rendering terms'
- 'vocabulary scaling laws'
implementations: []
summary: >-
  Schaeffer and Koyejo (2026), [ARXIV-2611.04215](https://arxiv.org/abs/2611.04215). Bits per byte is not
  neutral across tokenizers. For a uniform (untrained) model it equals
  tokens per byte times log V, which on English web text with BPE is lowest
  at V = 24,114 (3.24 against 3.93 at 2^20). That is computed exactly from
  token counts, not trained, and it shows the tokenizer's head start at
  initialization, not its size after training. On TokEval's 85 tokenizers
  (one 1B-class network, same documents, but 0.98–1.60B parameters and
  9.0–10.5B tokens), BPB on each benchmark's own text correlates with its
  score at r = +0.02 to −0.30, on scores that spread only 1.2–2.4 times
  their run-to-run noise. Re-digitizing Tao et al.'s 56 runs, the 0.989
  correlation of unigram-normalized loss with bits per character falls to
  0.057 within model size. The units-error refit is unreleased.
---

<!-- inactive-ok-file: SOTA-418 — Proposed; cited as related work, its status noted where it bears -->
# LIT-tmps8wjj: Tokenizer Myths and Where To Find Them

Rylan Schaeffer and Sanmi Koyejo (2026), Stanford, [ARXIV-2611.04215](https://arxiv.org/abs/2611.04215),
submitted 3 November 2026. A preprint. The reanalysis code is described as
"will be released". Read in full: [NOTE-tmpjizjv](../notes.d/NOTE-tmpjizjv.md).

## Key takeaways

- **Myth #1: BPB is tokenizer-agnostic.** For a model uniform over its V
  tokens, BPB = (tokens per byte) × log V (Eq. 5). The first factor falls
  with V and the second rises, so uniform models do not tie. On
  FineWeb-Edu-dedup with byte-level BPE, BPB is lowest at V = 24,114 (3.2386)
  and is 3.9320 at 2^20 (Table 2). The minimum is at 8,271 on code, 26,977
  on French, 504 on Hindi and 117,360 on Russian, and on Chinese there is
  none up to 2^20. SuperBPE (t = 2^18) scores below BPE at every size above
  t, by 1.74 BPB at 1.05M. The released 200K BPE and SuperBPE tokenizers of
  [ARXIV-2503.13423](https://arxiv.org/abs/2503.13423) differ by 0.88 BPB at initialization. Every BPE point is
  an exact token count, not a fit (Appendix B)
- **The untrained models are uniform distributions, not networks.**
  Appendix H argues that a µP-style random initialization is close to
  uniform, adding s²/2 nats per token: 0.0045 bits per token in the worked
  example at width 4,096. The argument assumes the readout is not tied to
  the input embedding. Standard parameterization is not treated
- **The paper never measures how much of the head start survives
  training.** Myth #1 shows that a BPB comparison across tokenizers starts
  from unequal positions. It does not show how far apart trained models
  remain for that reason
- **Myth #2: lower BPB means a better model.** Under 81 nested BPE
  tokenizers (2^8 to 2^20), uniform-model MMLU accuracy on option letters is
  0.2295 at every V while BPB moves from 4.34 to 10.00. On answer text, BPB
  is lowest between 8K and 39K across five benchmarks and accuracy is flat
- **On trained models the correlation is weak, and the comparison is not
  controlled for size.** TokEval's std-1B runs ([ARXIV-2608.18062](https://arxiv.org/abs/2608.18062)): one
  24-layer, width-1,536 network trained with 85 tokenizers on the same
  documents in the same order. The vocabulary (64K–200K) moves the
  parameter count from 0.98B to 1.60B and the token count from 9.0B to
  10.5B. BPB is measured on each benchmark's own problem-plus-reference
  text. Pearson r with the score: BLiMP +0.02 [−0.27, +0.31], GSM8K −0.30
  [−0.46, −0.11], MBPP −0.22 [−0.46, +0.08], HumanEval −0.28 [−0.53,
  −0.02]. The scores spread only 1.2 to 2.4 times their run-to-run noise.
  Noise ceilings are 0.90, 0.66, 0.51 and 0.77, and each r is below half
  its ceiling
- **Held-out BPB tracks GSM8K better than in-domain BPB does, and the paper
  reports it only in an appendix.** BPB on TokEval's held-out mixture
  co-ranks with GSM8K at Spearman −0.65 [−0.78, −0.47], against −0.22 for
  BPB on GSM8K's own text. BPB on multilingual text co-ranks with BLiMP and
  MBPP in the wrong direction (+0.31, +0.36). The authors read this as
  showing that the held-out correlation is not about coding GSM8K text
- **The code length of a correct answer splits three ways** (Eq. 6): a
  format term (probability outside the offered options), a decision term
  (which option) and a rendering term (which string of the right outcome).
  Accuracy reads only the decision term. On 49 released models
  (TokSuite, 16 runs of 14 tokenizers, 1B non-embedding parameters, 100B
  tokens each; TokEval, 33 runs of 24 tokenizers), the decision term's slope
  on BPB across tokenizers is below one half in all 16 conditions, between
  0.03 and 0.46 on answer text. On MMLU letters the decision term is 75–83%
  of BPB and carries a slope of 0.05 or less. The split is algebraic over
  the harness's scores, not exact string probabilities
- **The decision term is the better proxy for accuracy across
  tokenizers.** In TokEval, accuracy co-ranks with the decision term at
  ρ = −0.94 on HellaSwag and −0.89 on ARC-Easy, and with the full code
  length at −0.81 and −0.37 (Appendix G)
- **Proposition 1**: if two responses share an outcome, no score is both
  strictly proper over exact responses and a function of outcome
  probabilities only. A rendering term is unavoidable in BPB on generative
  benchmarks
- **Myth #3: tokenizer-agnostic metrics agree.** The unigram-normalized loss
  L_u of Roh et al. and Tao et al. ([ARXIV-2407.13623](https://arxiv.org/abs/2407.13623)) equals bytes per token
  times the gap between the model's BPB and its unigram model's BPB (Eq. 8),
  so a per-token denominator returns. Tao et al.'s r = 0.989 between L_u and
  bits per character pools six model sizes (33M–1.13B non-vocabulary
  parameters). The 56 points were digitized from their Figure 11 and matched
  to released final losses. Within a size r runs from −0.61 to +0.48, and
  with each size's mean removed it is 0.057 (0.046–0.067 under one-pixel
  jitter)
- **The two metrics pick different vocabularies.** L_u is lowest inside the
  grid, between 10,240 and 48,128. Bits per character is lowest at the
  largest vocabulary trained, 96,256, at every size, which is the edge of
  the grid and not a located optimum
- **Tao et al.'s downstream test does not support their law** (Appendix E).
  One model each at 32K and the predicted 35K (2.87B non-vocabulary
  parameters, 1.2 × 10^21 FLOPs) differ by +0.6 points on a seven-benchmark
  average. Their own law gives the two a loss difference of 4.5 × 10^-5 nats
  per token, against checkpoint scatter of about 0.009. No per-task gain
  exceeds the unpaired standard error. The released fitting code evaluates
  tokens per character at V/1000 instead of V. Refit correctly, the law fits
  as well (R² 0.968 against 0.972), its optimum moves to about 20K, and it
  ranks 35K below 32K. That optimum is weakly identified: refits holding it
  anywhere from 10K to 64K are within 0.001 R². It stays below 32K in 60
  leave-one-out refits
- **The tokenizer trilemma** (Theorem 1): no metric has (P1) strict
  propriety, (P2) the same score for the same predictions under any
  tokenizer, and (P3) a tie between untrained models. BPB keeps P1 and P2.
  L_u keeps P1 and P3. The proof holds for unrestricted autoregressive
  models. For a fixed architecture it needs the class to contain the copy
  model. A fixed k-byte block tokenizer gives exactly 8 bits per byte for
  every k, so the head start comes from a vocabulary learned from data
- **Discussion**: [ARXIV-2407.13623](https://arxiv.org/abs/2407.13623) and [ARXIV-2605.01188](https://arxiv.org/abs/2605.01188) reach "opposing
  prescriptions" for scaling vocabulary size, and neither explains why. The
  closing claim that intelligence is discrimination rather than compression
  far from the data distribution is a conjecture, and no experiment tests it

## Standing in the anthology

**Filed as a measurement critique, which is what it is.** It recommends no
tokenizer and no vocabulary size. Its findings are about how such choices
are scored. Two of its three myths are settled by algebra and by exact
token counts. Only the trained-model half of Myth #2 and the reanalysis of
Myth #3 depend on data, and both use other groups' released runs.

**What the abstract compresses** ([DP-010](../../docs/design-principles.md#dp-10)). "BPB prefers some tokenizers" is
shown at initialization, and the paper itself calls the 24K location "a
stress test of the metric rather than a recommendation". How much of a
trained model's BPB gap is the head start is never measured. "Correlates
weakly with downstream performance" is on models whose parameter and token
counts move with the tokenizer, on scores close to their noise floor, and
on in-domain text. The held-out BPB the reply proposed tracks GSM8K at
−0.65, and that number is in Appendix F.

**What it bears on in the record.** [SOTA-418](../practices.d/SOTA-418.md) rests part of its case on
bits per byte across a byte-level model and a GPT-2 BPE Transformer (0.715
against 0.730), which is the comparison Myth #1 says starts unequal.
[SOTA-418](../practices.d/SOTA-418.md)'s downstream average (58.2 against 55.5) is not affected. The
paper cites the H-Net paper, [LIT-679](LIT-679.md), among the byte-level models that compare
with subword baselines in bits per byte. It quotes the Pile, [LIT-426](LIT-426.md), for the
claim that bits per byte is invariant to tokenization, which is the folk
wisdom of Myth #1. No practice in the record sets vocabulary size, and this
paper supplies none. What it does is remove two ways of choosing one, BPB
and L_u, and the evidence behind the law of [ARXIV-2407.13623](https://arxiv.org/abs/2407.13623).
