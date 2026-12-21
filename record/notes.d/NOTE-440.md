---
number: 440
status: 'Read'
formerly:
- NOTE-tmpjizjv
paper: 'LIT-881'
title: 'Tokenizer Myths and Where To Find Them'
version: 1
date: '2026-12-09'
summary: >-
  BPB = tokens per byte × bits per token, and for a uniform model the two
  factors do not cancel: English BPE's minimum is at V = 24,114, computed
  exactly, not trained. On TokEval's 85 tokenizers, with parameters and
  tokens moving with the vocabulary, BPB on benchmark text correlates with
  scores at r = +0.02 to −0.30. Within a model size, Tao et al.'s 0.989
  correlation falls to 0.057, and their law's optimum moves from 35K to about
  20K once a units error is fixed (code unreleased). A trilemma proves no
  metric is fully tokenizer-agnostic. Read in full, appendices included.
---

<!-- pattern-ok-file: retired-citations SOTA-208, SOTA-293, SOTA-294, SOTA-417, SOTA-418, THEORY-090, THEORY-126 — Proposed/Superseded; cited as related work, its status noted where it bears -->
# NOTE-440: Tokenizer Myths and Where To Find Them

Read in full from the arXiv v1 PDF (3 November 2026) as extracted text: six
sections, references and Appendices A–H. The plots of Figures 1–12 were not
inspected. Their panel labels, the correlation boxes of Figures 5 and 10 and
the bars of Figures 9, 11 and 12 survived extraction and are used below.
Figure 6's markers did not, and its slopes are taken from Table 4. The
reanalysis code, including the refit of Appendix E, is described as "will
be released" and could not be checked.

## Contribution

A demonstration that the two standard fixes for comparing language models
across tokenizers, bits per byte and the unigram-normalized loss, are not
tokenizer-neutral, and a proof that no metric can be. The demonstrations are
mostly exact computations on uniform models, which isolate the tokenizer
because the model has learned nothing. The paper adds two reanalyses of
other groups' released runs. One finds weak coupling between BPB and task
scores across 85 tokenizers. The other finds that the evidence for Tao et
al.'s vocabulary scaling law does not hold up.

## Key insight

**A tokenizer learned from data is already a language model.** A uniform
distribution over a BPE vocabulary gives common text more probability than
rare text, because common strings became single tokens. Its code length is
tokens per byte times log V. One factor falls with V and the other rises,
so the product has a minimum somewhere, and models that have learned
nothing do not tie. Any metric that scores only predictions (P2) and is
strictly proper (P1) has to see that head start. Any metric that removes
it (P3) has to score identical predictions differently. Choosing a metric
is choosing which of the three to give up, which means choosing a question.

## Assumptions

- **"Untrained" means exactly uniform**, p(t) = 1/V_τ. Appendix H argues
  that a randomly initialized network under µP, u-µP, Depth-µP or
  CompleteP is close to this. The extra code length is s²/2 nats per token,
  with s² = α²σ²w the logit variance. That derivation assumes a pre-norm
  network with RMSNorm, a readout **not tied** to the input embedding, and
  Gaussian logits. Standard parameterization, where s² does not shrink with
  width, is not treated. Eq. 17 keeps the head start for every s²
- Tokenizers are lossless and the predictions of a pair are defined
  through the canonical tokenization (Eq. 12)
- **The trilemma is over the unrestricted class of autoregressive models**
  (Appendix D, representability). For a fixed finite architecture the
  argument needs the class to contain both reference models and the copy
  model
- The sweeps of Myth #1 use FineWeb-Edu-dedup (10.0 GB tokenizer training
  split, 1.04 GB held out) and four FineWeb-2 partitions. Every tokenizer
  is byte-level BPE with the GPT-2 pre-tokenization regex. Every smaller
  vocabulary is a prefix of one 2^20 merge list
- The trained-model comparisons use released runs that vary more than
  the tokenizer. In TokEval's std-1B regime, the vocabulary (64K–200K) sets
  the parameter count (0.98B–1.60B, embeddings counted) and the token count
  for the same documents (9.0B–10.5B), so steps and compute per byte vary
  too. TokSuite holds tokens fixed (100B) at about 1B non-embedding
  parameters. Neither is compute-matched or parameter-matched across
  tokenizers
- Myth #3 uses 56 points digitized from Tao et al.'s Figure 11. The paper
  states one-pixel accuracy and says each point matches the released
  final-checkpoint losses of exactly one model size

## Key results

- **Eq. 5**: BPB(τ, p_unif) = (N_τ/B) × log V_τ. Exact
- **Table 2** (uniform models, minimum over every integer V for BPE):
  English 24,114 at 3.2386 against 3.9320 at 2^20; code 8,271 (4.2467
  against 5.3694); French 26,977; Hindi 504; Russian 117,360; Chinese no
  minimum below 2^20. SuperBPE (t = 2^18), on a grid of 67 sizes, has its
  minimum at 2^25 ≈ 33.6M, at 2.0379
- **SuperBPE against BPE**: lower at every V above t. The gap is 1.74 BPB at
  1.05M. The released 200K tokenizers of Liu et al. differ by 0.88 BPB
- **Uniform models on benchmarks** (81 nested tokenizers, 2^8–2^20): on
  option letters, MMLU accuracy is 0.2295 at every V while BPB ranges over
  4.34–10.00. The minimum is at V = 413, where all four labels have become
  single tokens. Letter minima lie between 361 and 484 across five
  benchmarks. On answer text the minima lie between 8K and 39K: MMLU
  38,968, ARC-Easy 23,170, HellaSwag 11,585 (Appendix C)
- **MMLU answer text, uniform model at 39K**: about 135 bits per correct
  answer (44.3 bytes), 95.5 of them in the format term and 40.0 in the
  decision term. Moving to 2^20 adds 27.8 bits, 20.0 of them in the format
  term
- **TokEval correlations** (Figure 5; 84 tokenizers for BLiMP, 75 for the
  others, runs of one tokenizer averaged, 10,000 bootstrap resamples over
  tokenizers): BLiMP r = +0.02 [−0.27, +0.31], ρ = −0.06; GSM8K r = −0.30
  [−0.46, −0.11]; MBPP r = −0.22 [−0.46, +0.08]; HumanEval r = −0.28
  [−0.53, −0.02]. Without the outlier tokenizer no Pearson r moves by more
  than 0.093 (Figure 10)
- **Noise** (17 configurations run twice): score spread across tokenizers
  is 2.4× its run-to-run standard deviation for BLiMP, 1.4× GSM8K, 1.2×
  MBPP, 1.6× HumanEval. The correlation ceilings are 0.90, 0.66, 0.51 and
  0.77, and every Pearson r is below half its ceiling
- **Held-out BPB** (Table 3, Spearman, n = 74): BPB on TokEval's held-out
  mixture against GSM8K −0.65 [−0.78, −0.47]; against HumanEval −0.26;
  against BLiMP +0.11. BPB on multilingual text against BLiMP +0.31 and
  against MBPP +0.36, the wrong sign. In pairs of tokenizers whose GSM8K
  scores differ by less than one run-to-run standard deviation, lower
  held-out BPB goes with the higher score 61% of the time
- **Decision-term slopes** (Table 4, 16 conditions): all below 0.5. Answer
  text 0.03–0.46, with HellaSwag text at 0.29 (TokSuite) and 0.46 (TokEval),
  the only interval reaching above 0.5. MMLU letters −0.01 and +0.05.
  Under the harness's own scoring rule the TokSuite slopes change and the
  conclusion does not
- **Accuracy against the terms** (Appendix G, TokEval, 24 tokenizers):
  Spearman with the decision term −0.94 [−0.98, −0.83] on HellaSwag and
  −0.89 [−0.97, −0.70] on ARC-Easy. With the full code length −0.81 and
  −0.37. On MMLU −0.43 and −0.47, alike
- **Eq. 8**: L_u = (B/N_τ) × [BPB(τ, p) − BPB(τ, u_τ)]
- **Figure 7**: pooled r = 0.989. Within sizes: 33M −0.61, 85M +0.48,
  151M +0.12, 302M +0.32, 632M +0.26, 1.13B −0.04. Centred r = 0.057
- **Figure 8**: L_u minima between 10,240 and 48,128, varying with size.
  BPC minima at 96,256, the largest trained, at every size
- **Appendix E**: Tao et al.'s 32K and 35K models, one each, differ by
  +0.6 points on seven benchmarks (ARC-C +0.6, ARC-E +1.4, HellaSwag +0.6,
  OBQA 0.0, WinoGrande +1.5, PIQA 0.0, BoolQ +0.7). The law's predicted
  L_u difference is 4.5 × 10^-5 nats per token. The refit with each run's
  actual token count has R² 0.968 against 0.972 and an optimum near 20K.
  2,486 starting points all rank 35K below 32K
- **Theorem 1 / 2**: if two lossless tokenizers' reference models predict
  different distributions, no metric has P1, P2 and P3. Proof in three
  lines from representability
- **Proposition 1**: if two responses share an outcome, no score is
  strictly proper over exact responses and a function of outcome
  probabilities alone

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | BPB does not tie untrained models across tokenizers or vocabulary sizes | strong | Eq. 5, exact token counts at every V on six corpora (Table 2) |
| C2 | A BPB comparison across tokenizers of *trained* models includes a head start from the tokenizer | moderate | Follows from C1 and Eq. 17 at initialization. How much survives training is never measured |
| C3 | Lower BPB does not imply higher task accuracy | strong for uniform models, weak to moderate for trained ones | Figures 3 and 4 are exact. Figure 5 is weak correlation on 85 tokenizers whose models differ in size and tokens, with noisy scores, BPB in-domain |
| C4 | Most of the BPB difference between tokenizers is in the format term, which accuracy ignores | moderate | Table 4: 16 conditions, 49 models from two suites. The split is algebraic over harness scores. TokSuite has one seed per tokenizer except Llama 3.2 |
| C5 | The decision term tracks accuracy across tokenizers better than BPB does | moderate | Appendix G, one suite, 24 tokenizers, two of three benchmarks |
| C6 | Unigram-normalized loss is not tokenizer-agnostic | strong | Eq. 8, an identity |
| C7 | Tao et al.'s 0.989 correlation comes from pooling model sizes | strong | Figure 7 on digitized points matched to released losses, robust to one-pixel jitter |
| C8 | L_u and BPC select different vocabularies | moderate | Figure 8. BPC's minimum is at the edge of the grid, so the BPC optimum is a bound, not a location |
| C9 | Tao et al.'s predicted optimum comes from a units error, and corrected it is near 20K | moderate | Appendix E. The refit is described in detail, but the code is unreleased and the optimum is weakly identified (10K–64K within 0.001 R²) |
| C10 | Tao et al.'s Table 2 gain does not support their law | strong | One model per arm, gains within the unpaired standard error, and the law's own predicted difference is negligible |
| C11 | No metric is tokenizer-agnostic in the full sense | strong, as stated | Theorem 2, for the unrestricted model class |
| C12 | Far from the data distribution, intelligence is discrimination rather than compression | unsupported | §6, labelled a conjecture. Figure 6 is offered as consistent with it |

## Concepts

- **Tokenizer-model pair** (τ, p) — the object a metric scores. Its
  predictions are the probabilities it gives whole texts through canonical
  tokenization
- **Head start** — the code length advantage a tokenizer gives a model that
  has learned nothing, from merging frequent strings
- **Format term** — −log p(F | x), the code length spent on the response
  being one of the offered options at all
- **Decision term** — −log p(Y = c⋆ | F, x), the log loss of the
  distribution over options. A strictly proper score on what accuracy
  reads
- **Rendering term** — −log p(y⋆ | Y = c⋆, F, x), the cost of the exact
  string among those with the right outcome. Zero when each option is one
  string
- **(P1) strict propriety, (P2) representation invariance, (P3) null
  neutrality** — the three properties of the trilemma, as in Appendix D
- **Unigram-normalized loss** L_u — per-token loss minus the tokenizer's
  unigram model's, Eq. 7

## Connections

The trilemma's P2 is Mielke's 2019 principle that a metric whose
denominator does not depend on segmentation is comparable. Theorem 1 says
that principle costs P3. Myth #1 is a counterexample to the compensation
Delétang et al. expected between fewer symbols and a larger alphabet.
Paloma had already said byte normalization only partly corrects for
vocabulary. The paper quotes eight sources calling BPB tokenizer-agnostic,
among them the Pile ([LIT-426](../literature.d/LIT-426.md)), BLT ([LIT-927](../literature.d/LIT-927.md)), SuperBPE
([ARXIV-2503.13423](https://arxiv.org/abs/2503.13423)) and Limisiewicz et al. ([ARXIV-2605.01188](https://arxiv.org/abs/2605.01188)). It lists the
H-Net paper ([LIT-679](../literature.d/LIT-679.md)) among the byte-level models compared with subword
baselines in bits per byte. The decomposition of Eq. 6 continues the
first author's line on metrics that hide or create structure:
[LIT-471](../literature.d/LIT-471.md) showed that a discontinuous metric can manufacture emergence from
smooth per-token improvement. This paper shows the converse case: a
continuous code length can move with no change in what a task reads. The
µP family of Appendix H is [LIT-148](../literature.d/LIT-148.md), [LIT-548](../literature.d/LIT-548.md), [LIT-149](../literature.d/LIT-149.md) and [LIT-150](../literature.d/LIT-150.md). Gopher
([LIT-617](../literature.d/LIT-617.md)) is cited for using BPB against models with other tokenizers.
[ARXIV-2501.16975](https://arxiv.org/abs/2501.16975) is cited once, for lower loss with larger input
vocabularies, and its comparison unit is not examined.

## Recommendations

- **R1** — Do not compare models with different tokenizers by BPB alone
  and read the difference as model quality. If BPB is used, report the
  untrained reference's BPB under each tokenizer beside it, which costs one
  token-counting pass. *Topic:* analysis-and-evaluation. *Status:*
  experimental. *Strength:* strong that the bias exists (C1), unmeasured in
  size after training (C2)
- **R2** — Do not choose a vocabulary size by minimizing BPB or L_u
  across vocabularies. Each metric builds in a preference of its own (C1,
  C6, C8). *Topic:* representation-and-encoding. *Strength:* moderate
- **R3** — For a smooth stand-in for multiple-choice accuracy across
  tokenizers, use the decision term (log loss renormalized over the
  options), not the code length of the correct answer. *Strength:*
  moderate (C5), one suite
- **R4** — Compute a code length and a task score on the same strings
  before calling them correlated. A correlation across distributions can
  take either sign (Table 3). *Strength:* moderate
- **R5** — Do not cite Tao et al.'s law, or its 35K prediction at 2.87B,
  as a basis for a vocabulary size. *Strength:* moderate (C9, C10), from
  a reanalysis whose code is not yet public

## Bearing on the record

**[SOTA-418](../practices.d/SOTA-418.md) — incomplete, not contradicted.** Its third instruction rests
in part on "0.715 against 0.730 bits/byte at 1.3B FLOPs" between H-Net and a
GPT-2 BPE Transformer, and it describes the arms as matched in bytes per
batch and FLOPs per byte. By C1 those two pairs do not start level. A
uniform model over bytes scores exactly 8 bits per byte. A uniform model
over this paper's own BPE, fitted on FineWeb-Edu, the corpus H-Net trained
on, scores between 3.24 (at 24K) and 3.93 (at 2^20) on held-out text
(Table 2). GPT-2's tokenizer was not measured. The BPE arm starts ahead by
roughly 4 bits per byte. How much of that is left after 100B
tokens is not measured here, so this does not say the comparison is
biased in H-Net's favour or against it. The downstream average (58.2
against 55.5) is a task score and is untouched. The practice should say
its bits-per-byte margin is not a tokenizer-neutral quantity, and should
put the weight on the downstream average. Contradiction of the margin
would need the head start measured at the end of training, which this
paper does not do. [SOTA-007](../practices.d/SOTA-007.md)'s sentence that H-Net "beats" BPE with two
stages cites [SOTA-418](../practices.d/SOTA-418.md) and inherits the same qualification.

**[SOTA-294](../practices.d/SOTA-294.md) — supported in its reasoning.** It defends judging
SimpleStories by a model judge rather than perplexity because "a smaller
vocabulary changes what perplexity even means". This paper gives the exact
reason (Eqs. 3 and 5) and shows that bits per byte does not escape it
either. It is evidence for the caution, and not for the practice's claim,
which this paper does not test.

**[SOTA-007](../practices.d/SOTA-007.md) — its vocabulary-size trade is untouched.** "Larger means
shorter sequences ... and a larger embedding and output layer" is a cost
statement and stands. This paper offers no evidence on which size is
better. It removes two ways of deciding, BPB and L_u, and undermines the
evidence for one published law.

**[SOTA-200](../practices.d/SOTA-200.md) and [THEORY-040](../theory.d/THEORY-040.md) — consistent, with one condition to add if
they are ever applied across tokenizers.** Both recommend rescoring under
a continuous metric or proper scoring rule to see whether emergence is
real. Eq. 6 shows the converse failure: a code length on the correct
answer can move with nothing that accuracy reads. In the record's cases
the rescoring is within one model family's tokenizer, so nothing changes.
Across tokenizers, the decision term is the proper score to use (R3).

**[SOTA-417](../practices.d/SOTA-417.md) — not affected.** Its threshold is a tokens-per-character
ratio under one tokenizer, and the practice already says it must be
re-derived for each tokenizer.

**Same-tokenizer BPB comparisons in the record are not affected.** The
BPB figures in [SOTA-132](../practices.d/SOTA-132.md), [SOTA-135](../practices.d/SOTA-135.md), [SOTA-208](../practices.d/SOTA-208.md), [LIT-162](../literature.d/LIT-162.md), [LIT-799](../literature.d/LIT-799.md) and
[THEORY-126](../theory.d/THEORY-126.md) compare architectures under one tokenizer. N_τ/B is then common
to both arms and the head start cancels. The paper's critique is about
comparisons across tokenizers.

**Embeddings and vocabulary (the questions open in the record).** The
paper does not test tying. Its only contact is Appendix H's assumption of
an untied readout, under which initial logits are independent across
tokens. It does not bear on [LIT-711](../literature.d/LIT-711.md), [LIT-681](../literature.d/LIT-681.md) or [THEORY-090](../theory.d/THEORY-090.md)'s Gemma-2B case.
On vocabulary size its trained-model data (TokEval, 64K–200K) counts
embedding parameters and lets them vary from 0.98B to 1.60B. That matches
neither parameters nor compute, so it cannot set a size, and the paper
does not try. It bears on [SOTA-293](../practices.d/SOTA-293.md) only indirectly: it is one more case
where the vocabulary changes the parameter count by more than half
(0.98B to 1.60B at fixed layers). It is not a tiny-model case. Tao et al.'s
vocabulary law ([ARXIV-2407.13623](https://arxiv.org/abs/2407.13623)) is filed alongside this paper. Its
correlation evidence and its downstream test are both weakened here (C7,
C9, C10). The paper names it and Limisiewicz et al. ([ARXIV-2605.01188](https://arxiv.org/abs/2605.01188)) as
reaching opposite prescriptions, with no explanation from either.

**Kind of evidence.** Contradiction, of claims in sources rather than of
any practice: the Pile's stated invariance ([LIT-426](../literature.d/LIT-426.md)), and Tao et al.'s
fit and test. Evidence, by algebra and exact counting, for an evaluation
practice the record does not yet hold (R1). No adoption.

## Limitations

- The trained-model correlations are on runs that differ in parameters
  (embeddings counted), tokens and compute per byte as well as in the
  tokenizer. The scores are close to their noise floor (1.2–2.4× run-to-run)
- BPB is measured on each benchmark's own text. On held-out pretraining
  text it co-ranks with GSM8K at −0.65. The paper argues that correlation
  is not evidence BPB measures the score, which is a fair reading and is
  also the strongest counter-evidence in the paper, kept to Appendix F
- No experiment measures how much of the initialization head start
  remains in a trained model's BPB
- The uniform-model approximation assumes µP-style readout scaling and an
  untied readout. Standard parameterization is not covered
- Myth #3 rests on digitized points. The Appendix E refit and the units
  error depend on code the paper has not yet released
- The trilemma holds for unrestricted autoregressive models
- The discrimination conjecture is untested
- Of this note: the figures were not inspected, so Figure 6 is read
  through Table 4, and the curves of Figures 1–4 through the text and
  Table 2

## Open questions

- How large is the tokenizer's share of a BPB gap at the end of training?
  Measuring BPB minus the untrained reference's BPB on a tokenizer sweep
  with compute matched would answer it, and would say whether [SOTA-418](../practices.d/SOTA-418.md)'s
  0.015 bits-per-byte margin means anything
- Does the decision term's advantage over code length (C5) hold on
  TokSuite, and on generative benchmarks where the rendering term is not
  zero?
- What vocabulary size wins downstream when parameters including
  embeddings, or compute, are held fixed and several seeds are run? This
  paper argues no loss-based metric can answer that alone
- Why do [ARXIV-2407.13623](https://arxiv.org/abs/2407.13623) and [ARXIV-2605.01188](https://arxiv.org/abs/2605.01188) reach opposite
  prescriptions? This paper raises the question and leaves it open
