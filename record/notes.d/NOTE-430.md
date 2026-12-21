---
number: 430
status: Read
formerly:
- NOTE-tmp3elmj
paper: LIT-875
title: 'Scaling Laws with Vocabulary: Larger Models Deserve Larger Vocabularies'
version: 1
date: '2026-12-09'
summary: >-
  Fits the compute-optimal vocabulary from single runs at 33M–1.13B
  non-vocabulary parameters and 4K–96K vocabularies: vocabulary parameters
  grow as non-vocabulary parameters to the 0.83–0.84. Only the output
  matrix is counted, and tying is never varied. Validated by three
  FLOP-matched single-run pairs at 2.87B against 32K, +0.6, +0.7 and +1.3
  average points, mostly within the reported error. Everything above 3B is
  extrapolation. Read in full at arXiv v3, appendix and checklist included.
---

<!-- pattern-ok-file: retired-citations SOTA-293, SOTA-294, SOTA-326, SOTA-418, THEORY-090, THEORY-108 — Proposed; cited as related work, its status noted where it bears -->
# NOTE-430: Scaling Laws with Vocabulary: Larger Models Deserve Larger Vocabularies

Read in full from the arXiv v3 PDF (1 November 2024, the NeurIPS 2024
camera-ready) as extracted text: seven sections, Appendices A–C and the
NeurIPS checklist. The plots in Figures 1–5 and 7–14 were not inspected.
Figure 6's bar labels survived extraction and are used below. Every
statement here about a fitted curve, a heatmap or a correlation plot is the
paper's description of it.

## Contribution

Vocabulary size enters a language-model scaling law as its own axis.
Earlier laws either excluded vocabulary parameters (Kaplan) or held the
vocabulary fixed. The paper gives a way to compare losses across
vocabularies, a fitted curve from vocabulary size to tokens per character,
and three estimates of how vocabulary parameters should grow with compute.
Its answer is that they should grow, more slowly than the rest of the
model.

## Key insight

**A vocabulary buys compression and costs parameters, and the balance
point moves with compute.** A larger V packs more characters into each
token, so a fixed token budget covers more text. It also adds a V·d output
layer that every token pays for and that rare tokens are too seldom seen
to train. At a small budget the second cost wins early. At a large budget
the model can afford, and train, a larger table. The paper states the
result as `N_v^opt ∝ N_nv^γ` with γ ≈ 0.83 < 1.

## Assumptions

- Llama architecture, dense decoder, sequence length 2048, BPE tokenizers
  trained per vocabulary size on English SlimPajama (A.7.1, A.8). Not
  multilingual, not code-specific and not MoE (B.2, B.4)
- Vocabulary parameters are `N_v = V·d`: the output layer only (§2.2,
  footnote 1). The width d is set by a step function of `N_nv` (Table 5),
  so only V varies within a group. `N_nv` excludes both embedding tables.
  By the record's arithmetic from Table 4, the 33M model is
  8 × (4·512² + 3·512·2048) = 33.6M and the 85M model is
  12 × (4·768² + 3·768·2048) = 85.0M. The input embedding is in neither
  count and in no FLOP count
- Whether input and output embeddings are tied is not stated. "We adopt
  the Llama architecture" implies untied, and counting one V·d matrix is
  correct only for a tied model or for FLOPs
- Compute is `C ≈ 6(N_nv + V·d)·D` (Eq. 5). Attention FLOPs are omitted
- Compute-optimal means Chinchilla's equal scaling of parameters and data.
  Approach 1 imposes `α1 = α3`, the same exponent for `N_nv` and characters
  (§4.1). Approach 3 imposes `α1 = β` (§4.3)
- Tokens per character is `f(V) = a·ln²V + b·lnV + c` with a = 0.0064,
  b = −0.1581, c = 1.2047, fitted to 25 tokenizers from 1K to 1,024K on
  SlimPajama validation text, and clamped at V = 200K because the quadratic
  turns up past about 218K (§2.2, A.8, A.9). The record checked it against
  Table 2: it gives 0.253 tokens per character at 32K and 0.251 at 35K,
  against 67.3/266.6 = 0.252 and 67.1/268.2 = 0.250
- One learning rate (4e-4, decayed to 4e-5), one batch size (512) and
  AdamW at every size (A.7.3). The schedule's shape and its length relative
  to each budget are not given
- One run per configuration. "For our pre-training experiments, we do not
  provide error bars due to their computational cost" (checklist item 7)

## Key results

- **Fitting runs** (Table 4, A.7.1): `N_nv` 33M, 85M, 151M, 302M, 631M,
  1.13B, trained on 4.3, 11.1, 19.6, 43.0, 101.6 and 201.3B characters,
  each at ten vocabularies (4,096; 6,144; 8,192; 10,240; 16,384; 24,576;
  32,768; 48,128; 64,512; 96,256). The character budget of each group is
  set at V = 16,384. More IsoFLOP points are obtained "cheaply" by
  interpolating loss along training curves and between (N_nv, N_v, H)
  triplets (§4.1, A.7.4). In Analysis 2, models with fixed `N_nv` are
  trained for the same steps and the loss at each budget is interpolated
  (§3)
- **Approach 1** (Figure 5): `N_nv = 0.08·C^0.50`, `N_v = 0.20·C^0.42`,
  `H = 6.42·C^0.50`, so γ = 0.42/0.50 = 0.84. The printed coefficients are
  rounded too far to reproduce Table 1. The record gets about 47K at
  `N_nv` = 3B and about 262K at 70B from them, against Table 1's 39K and
  212K
- **Approach 2** (§4.2, A.1): minimize `6(N_nv + V·d)·H·f(V)` over V at
  fixed `N_nv` and H, then fit `N_v ∝ N_nv^γ` across sizes: γ = 0.83. It
  assumes the loss reached at fixed `N_nv` and H does not depend on V
  (Eq. 6). Approach 3's fit gives V its own loss term, so the two
  approaches do not share an assumption
- **Approach 3** (Eq. 8): A1 = 1.831, A2 = 0.196, B = 2.124, E = 5.533,
  α1 = β = 0.447, α2 = 0.671. The record evaluated it at these constants
  with raw counts. That reproduces the paper's predictions: 35K at 2.87B
  and 1.2e21 FLOPs, 42K at 2.3e21, 24K at 2.8e20, 59K at 7B and 218K at
  70B. It also shows every term but E below 1.1 × 10⁻⁴. Across the whole
  fitting range the predicted `L_u` moves by under 10⁻³, and 32K and 35K
  at 2.87B differ by about 10⁻⁸. The paper does not report the spread of
  its measured `L_u`, so a reader cannot tell whether the constants are in
  unstated units or the vocabulary term carries almost no weight
- **Predictions** (Table 1, compute-optimal data), Approaches 1/2/3:
  `N_nv` 3B → 39K/43K/37K; 7B → 62K/67K/60K; 13B → 83K/91K/81K; 30B →
  142K/154K/142K; 70B → 212K/231K/218K; 130B → 237K/258K/248K; 300B →
  356K/389K/383K. The abstract's "at least 216K" for Llama2-70B matches
  none of these exactly and sits between them. Llama3-400B is put at 487K
  (Figure 14)
- **Public models at their reported tokens** (Figure 6, Approach 3):
  current against predicted vocabulary parameters, e.g. Llama2-7B 131M
  against 472M, Llama3-8B 525M against 881M, Llama3-70B 1.05B against
  3.21B, Gemma2-9B 786M against 712M. Gemma2-9B is the only model above its
  prediction. Both Gemma 2 entries read 786.43M, which is 256,000 × 3,072,
  Gemma 1 7B's width. With Gemma 2's widths of 3,584 and 4,608, which the
  paper does not give, they would be about 917M and 1.18B, and the 27B
  would sit at its prediction (1.20B). That is the record's arithmetic
- **Validation, compute-optimal** (Table 2, `N_nv` = 2.87B, 1.2e21 FLOPs,
  one run each): 32K (0.10B head, 67.3B tokens, 266.6B characters)
  against 35K (0.11B, 67.1B, 268.2B). Average 47.9 → 48.5. ARC-C 28.5 →
  29.1 (±1.3), ARC-E 49.2 → 50.6 (±1.0), HellaSwag 47.5 → 48.1 (±0.5),
  OBQA 31.6 both, WinoGrande 50.4 → 51.9 (±1.4), PIQA 71.4 both, BoolQ
  56.4 → 57.1 (±0.9). That is 23 tokens per non-vocabulary parameter
- **Validation, other budgets** (Table 3, same model, one run each).
  2.8e20 FLOPs, 15.7B tokens: 32K against 24K, 43.2 → 43.9, OBQA 29.0 →
  28.6. 2.3e21 FLOPs, 128.5B tokens (about 45 per parameter, twice
  compute-optimal): 32K against 43K, 50.3 → 51.6, ARC-C 29.1 → 32.0
  (±1.3/1.4), BoolQ 59.5 → 61.9. The source of the ± figures is not stated.
  The checklist calls them standard deviations for downstream performance
- **Data quantity** (Figure 7, `N_nv` = 302M, vocabularies 8K–48K): best
  vocabulary 16K at compute-optimal data, 10K when data is scarce, 24K with
  excess. Read off a heatmap. The figure was not inspected
- **Wider range** (A.4, Figure 10, `N_nv` = 33M only): vocabularies 0.5K
  to 512K at one budget. Loss rises on both sides of an optimum. No numbers
- **Embedding clustering** (A.3, Figure 9, `N_nv` = 85M): mean pairwise
  distance of input embeddings 1.067, 1.011 and 0.952 at 4K, 16K and 64K,
  read as under-training of rare tokens in large vocabularies. One model
  per size, no baseline for what distance a well-trained table should have
- **The metric** (A.5, A.10): `L_u` and bits per character correlate at
  ρ = 0.9888 (RMSE 0.0683) over the final checkpoints of the fitting runs.
  Raw loss correlates *positively* with downstream accuracy across
  vocabulary sizes and `L_u` negatively (Figure 13, not inspected)

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | At a fixed FLOP budget there is an interior optimal vocabulary size, and it grows with the budget | moderate | §3 Figure 3, §4.1, A.4: single runs at 33M–1.13B on one corpus, partly interpolated. The direction appears in every analysis. The located optima depend on the f(V) fit and on interpolation |
| C2 | Optimal vocabulary parameters scale as `N_nv^γ` with γ ≈ 0.83, slower than the rest of the model | weak | Approaches 1 and 3 fit the same runs. Approach 2 is a FLOPs identity whose γ follows from the width schedule of Table 5. The disputed fitting code (see Bearing) bears on the constant |
| C3 | Using the predicted vocabulary instead of 32K improves downstream accuracy at equal FLOPs | weak | Tables 2–3: three pairs at 2.87B, one run each, +0.6, +0.7 and +1.3 average. Most per-task gains are within ±1–2. One task falls. Parameters are not matched |
| C4 | Most public LLMs use vocabularies smaller than optimal; Llama2-70B should have used at least 216K | unsupported as a measurement | Figures 2 and 6 and Table 1: extrapolations up to 265× the largest fitted model, without inference cost. Figure 6's Gemma 2 counts appear to use the wrong width |
| C5 | With less data the optimal vocabulary shrinks, and with more it grows | weak | Figure 7: one model size, six vocabularies, read from a heatmap. §5 then recommends the compute-optimal vocabulary even when overtraining |
| C6 | Per-token loss cannot compare vocabularies and `L_u` can | moderate for the first half, weak for the second | A.10: raw loss correlates with downstream accuracy in the wrong direction. The case for `L_u` is a pooled correlation with bits per character (A.5) |
| C7 | Large vocabularies fail because rare-token embeddings are under-trained | weak | A.3: an embedding-spread statistic on one 85M model per vocabulary. No intervention |
| C8 | Byte-level models may struggle to scale because 256 symbols is too small a vocabulary | unsupported | A.12, one sentence of extrapolation. No byte-level model is trained |

## Method

1. **Normalize the loss.** Subtract the unigram log-probability of each
   token: `L_u = −(1/T)·Σ log[p(w_i | w_<i) / p(w_i)]` (Eq. 4), so a model
   is scored by its gain over a context-free model on the same tokenizer
2. **Map characters to tokens** with f(V) (Eq. 3), so a run's data can be
   stated in characters H and its token count recovered as `D = H·f(V)`
3. **Approach 1.** For each FLOP budget pick the (`N_nv`, `N_v`, H) with the
   lowest `L_u`, then fit a power law in C to each, with Huber loss in log
   space and L-BFGS from a grid of starts (A.7.4)
4. **Approach 2.** Solve `∂C/∂V = 0` (Eq. 7) for V at fixed `N_nv` and H with
   `scipy.optimize.fsolve`. Fit γ across sizes. Anchor on an empirical
   optimum at a small model (33M in the example) and scale it as
   `N_v^opt = N_v^0·(N_nv/N_nv^0)^γ`
5. **Approach 3.** Fit Eq. 8 to all runs, dropping very small budgets.
   Substitute `D = C/(6(N_nv + N_v))`, which removes f(V) from the
   optimization, and solve `∂L_u/∂V = 0` (A.2). This one also gives an
   optimum when data is not compute-optimal

## Concepts

- **Non-vocabulary parameters** `N_nv` — every parameter except the
  embedding tables. The paper's model sizes are stated in it
- **Vocabulary parameters** `N_v` — V·d, the output layer only, counted
  once whether or not the input table is separate
- **Training characters** H — data measured before tokenization, so that
  vocabularies can be compared on the same text
- **Unigram-normalized loss** `L_u` — per-token loss minus the unigram
  model's per-token loss. It can be negative
- **Overtraining / undertraining** — training on more or less data than
  Chinchilla's equal scaling would allot. In Table 3, "overtraining" is
  about twice compute-optimal, not the hundredfold of current small models

## Connections

The loss form of Approach 3 is Chinchilla's ([LIT-068](../literature.d/LIT-068.md)), with the parameter
term split in two. Kaplan et al. ([LIT-028](../literature.d/LIT-028.md)) left vocabulary parameters out
of the scaling law altogether, which is the omission this paper starts
from. The counting debate between Pearce and Song ([LIT-688](../literature.d/LIT-688.md)) and Porian et
al. ([LIT-690](../literature.d/LIT-690.md)) is about the same two tables. This paper counts the head and
not the input embedding, which is Porian's convention, reached on FLOP
grounds within a month of both papers. The tokenizer is BPE
([LIT-003](../literature.d/LIT-003.md)). The normalized metric is Roh et al.'s unigram-normalized
perplexity (2020), not in the record. The over-training framing follows
Gadre et al. and Sardana and Frankle, neither in the record. Dagan et al.
(2024), cited for vocabulary size in code models, is not in the record.

Two filings in this batch argue with it. Tokenizer Myths
([ARXIV-2611.04215](https://arxiv.org/abs/2611.04215)) reanalyzes its runs and its code. [ARXIV-2605.01188](https://arxiv.org/abs/2605.01188) is
described there as reaching an opposite prescription. Over-Tokenized
Transformer ([ARXIV-2501.16975](https://arxiv.org/abs/2501.16975)) grows the input embedding with hashed
n-gram tables while keeping the output vocabulary, a distinction this paper does not draw because it counts
only the output side.

## Recommendations

- **R1** — Choose vocabulary size with the compute budget, not by
  convention: larger budgets take larger vocabularies, growing more slowly
  than the rest of the model. *Topic:* representation-and-encoding.
  *Status:* experimental. *Strength:* weak for the numbers (C2, C3),
  moderate for the direction (C1). *Applies when:* dense decoder, English
  BPE, within or near 33M–3B non-vocabulary parameters
- **R2** — Compare models with different vocabularies on a
  per-character or unigram-normalized loss, never on per-token loss.
  *Topic:* analysis-and-evaluation. *Strength:* moderate for "not per-token
  loss" (C6). Which replacement to use is disputed
- **R3** — When data is the constraint, use a smaller vocabulary.
  *Strength:* weak (C5). One size, read from a heatmap
- **R4** — When overtraining for cheap inference, keep the compute-optimal
  vocabulary rather than the larger one the training law prefers, because
  the output layer is paid on every generated token. *Strength:* none. The
  authors' own advice (§5), not measured

## Bearing on the record

Classified by [DP-005](../../docs/design-principles.md#dp-5): what the paper measured, against what it assumed or
shipped.

**[SOTA-007](../practices.d/SOTA-007.md) (BPE) — evidence for its unquantified sentence, and a gap in
it.** [SOTA-007](../practices.d/SOTA-007.md) says "the vocabulary size is a real trade and it is set
once, before training" and names the costs on each side. This paper is
the record's only measurement of that trade. Its controlled result is that
the trade has an interior optimum that moves with compute (C1), and its
fitted numbers are disputed. [SOTA-007](../practices.d/SOTA-007.md) also says a larger vocabulary means
"shorter sequences and so cheaper attention". This paper's FLOP model
leaves attention out, so it neither tests nor uses that half. Its
tokenizers are BPE, so it is adoption of [SOTA-007](../practices.d/SOTA-007.md)'s choice too.

**No practice sets vocabulary size.** [NOTE-447](NOTE-447.md) says so, and this paper
is the obvious source for one, as R1. It would be `Proposed`, sourced to a
law fitted at 1.13B and below and validated by three single-run pairs, with
Tokenizer Myths ([ARXIV-2611.04215](https://arxiv.org/abs/2611.04215)) against its constants. The safe content
is the direction and the order of magnitude near the fitted range (tens of
thousands of tokens for 0.3–3B non-vocabulary parameters at compute-optimal
data). Not the 216K.

**Gemma 1 ([LIT-871](../literature.d/LIT-871.md)) and [NOTE-447](NOTE-447.md)'s open question.** The note asks
whether a 256k vocabulary pays for 21% of a 2B model trained on mostly
English text. This paper does not answer it by measurement. By its Table 1,
a compute-optimal 2–3B model wants about 40K. Gemma 2B was trained on about
75× the compute-optimal token count, and by Approach 3 that raises the optimum, but the
paper computes no figure for Gemma 1. Its Figure 6 places Gemma2-9B
above its prediction and, with the width corrected, Gemma2-27B at it. So
the paper is mild support for the large-vocabulary choice at
heavy overtraining. It is no evidence about tying. Its own §5 advice (R4)
argues the other way.

**[SOTA-413](../practices.d/SOTA-413.md) (count the head) — adoption.** `N_v = V·d` enters both `N` and
`C = 6ND`, and the input table enters neither. That is Porian's convention
([LIT-690](../literature.d/LIT-690.md)) and one of the two [SOTA-413](../practices.d/SOTA-413.md) tells a study to state. The paper
states it in a footnote, with a FLOP reason. It does not test which
convention extrapolates.

**[THEORY-108](../theory.d/THEORY-108.md) — the sweep has two of its three small-scale biases.** One
learning rate and batch size at every size from 33M to 2.87B (factor 3),
and IsoFLOP points interpolated from runs trained for other budgets, which
leaves the decay schedule unmatched to the budget at those points (the
paper does not give the schedule's length). Head FLOPs are counted, so
factor 1 does not apply. [THEORY-108](../theory.d/THEORY-108.md) is about the parameter–data exponent.
Whether the same biases move this paper's vocabulary exponent is untested.

**[SOTA-096](../practices.d/SOTA-096.md) (20 tokens per parameter) — adoption.** Compute-optimal is
defined as Chinchilla's equal scaling, and the 2.87B validation runs at 23
tokens per non-vocabulary parameter.

**[SOTA-293](../practices.d/SOTA-293.md) (count embeddings in a tiny model's size) — an instance of its
concern, at the small end of this paper's range.** The paper names models
by `N_nv`. Its 33M model with a 96K vocabulary has 49M more parameters in
the output layer alone, and as many again in the uncounted input table.
[SOTA-293](../practices.d/SOTA-293.md)'s `promote_when` is not met: the paper states its convention but
is not a tiny-model report.

**[SOTA-294](../practices.d/SOTA-294.md) (fit a small tokenizer to a narrow corpus) — consistent, not
the same claim.** Figure 7 says less data wants a smaller vocabulary.
[SOTA-294](../practices.d/SOTA-294.md) is about a narrow distribution, not a small quantity. Both point
small for small models. Neither tests the other's variable.

**[SOTA-089](../practices.d/SOTA-089.md) (align dimensions to hardware) — adoption.** Every vocabulary
is a multiple of 128 "for compatibility with NVIDIA's tensor core" (A.7.1).

**Tied embeddings: [LIT-711](../literature.d/LIT-711.md), [LIT-681](../literature.d/LIT-681.md), [LIT-606](../literature.d/LIT-606.md), [THEORY-090](../theory.d/THEORY-090.md), [LIT-119](../literature.d/LIT-119.md) — no
bearing.** The paper does not state whether its models tie, never varies
it, and counts one V·d matrix for every public model in Figure 6, tied or
not. So Figure 6 compares the whole embedding of a tied model, such as
Gemma, with half the embedding of an untied one, such as Llama. [LIT-711](../literature.d/LIT-711.md)'s
untied-embedding gain and Cramming's ([LIT-681](../literature.d/LIT-681.md)) null on untying are
untouched. Falcon-H1-Tiny ([LIT-119](../literature.d/LIT-119.md)) ships 32K tied at 90M total. This paper
has no fit at that total size, because its 33M group's total size moves
with V.

**[SOTA-326](../practices.d/SOTA-326.md) and [LIT-545](../literature.d/LIT-545.md) — no bearing.** [SOTA-326](../practices.d/SOTA-326.md) notes that n-gram memory
was never compared with "a larger unigram vocabulary". This paper varies
the unigram vocabulary but adds no n-gram table, so it does not make that
comparison either. Per-layer embeddings ([LIT-545](../literature.d/LIT-545.md)) are input-side tables
with no output cost, which is the half this paper does not count.

**[SOTA-418](../practices.d/SOTA-418.md) and [LIT-679](../literature.d/LIT-679.md) (byte-level hierarchy) — a speculation they
answer.** A.12 suggests byte-level models struggle to scale because 256
symbols is too few. H-Net learns its chunking above bytes and ties or
beats BPE at matched FLOPs, so the record's evidence does not fit the
speculation. The paper trains no byte-level model.

## Limitations

- One run per configuration, throughout. The validation is three pairs at
  one model size
- The law is fitted at 33M–1.13B and validated at 2.87B. Every figure for
  7B and above is extrapolation, and the headline 216K is about 60× past
  the largest fitted model
- The predicted 216K for Llama2-70B assumes compute-optimal training, which
  Llama2 did not have. Predictions above 200K rest on f(V) clamped at 200K
- FLOPs are matched and parameters are not. The larger-vocabulary arm
  always has more parameters and slightly fewer tokens
- Training compute only. The paper says a larger vocabulary raises
  inference cost (§5) and does not measure it
- One corpus (English SlimPajama), one tokenizer family for the fits
  (BPE), one architecture. Multilingual and MoE settings are untested (B.2,
  B.4)
- Many IsoFLOP points are interpolated from runs trained for other
  budgets, at one learning rate and batch size for every size
- `L_u`'s fairness rests on a correlation pooled across model sizes. The
  pooled correlation is disputed ([ARXIV-2611.04215](https://arxiv.org/abs/2611.04215))
- The printed Approach 1 coefficients do not reproduce Table 1, and the
  printed Approach 3 constants imply a nearly flat loss surface whose units
  are not stated
- Of this note: the figures were not inspected, so Figures 1–5, 7 and
  9–14 are recorded only as the text describes them. The released code was
  not read, so the V/1000 finding is Tokenizer Myths' and not checked here.
  The NeurIPS proceedings version was not compared with v3

## Open questions

- Does the refit that Tokenizer Myths reports, with an optimum near 20K at
  2.87B, survive a second reanalysis of the released runs? If it does, the
  validation's +0.6 at 35K was a gain at the wrong vocabulary
- What does the measured `L_u` span across the fitting runs, and in what
  units are A1, A2 and B?
- Does the interior optimum survive seed variance at the 2.87B point,
  where the law predicts a near-zero loss gap?
- Does input-embedding size matter apart from output size? Over-Tokenized
  Transformer ([ARXIV-2501.16975](https://arxiv.org/abs/2501.16975)) is the record's test of separating them
- How does the optimum move with inference cost included, for a model
  overtrained a hundredfold rather than twofold?
