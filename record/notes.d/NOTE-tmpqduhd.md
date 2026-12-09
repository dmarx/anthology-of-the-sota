---
status: Read
paper: LIT-tmpgowld
title: 'Tokenization Is More Than Compression'
version: 1
date: '2026-12-09'
summary: >-
  64 models, 54 of them 350M MPT models across 18 tokenizer variants at
  three vocabulary sizes, ~200B Pile tokens each, one run per cell, ten
  5-shot multiple-choice tasks. Corpus token count correlates with accuracy
  at r = +0.241. The best five tokenizers, BPE among them, are not
  separable. Holding a vocabulary fixed and switching to the fewest-token
  segmentation cuts tokens about 1% and costs 2.5 (BPE) and 5.4 (Unigram)
  points. Compression is not a sufficient account of tokenizer quality.
  Read in full at arXiv v2, appendix included.
---

<!-- inactive-ok-file: SOTA-125, SOTA-293, SOTA-294, SOTA-326, SOTA-417, SOTA-tmp2dktx, SOTA-tmp7yl0w, SOTA-tmpduqvi, THEORY-090 — Proposed; cited as related work, its status noted where it bears -->
# NOTE-tmpqduhd: Tokenization Is More Than Compression

Read in full from the arXiv v2 PDF (7 October 2024, the EMNLP 2024
version) as extracted text: seven sections, limitations, ethics,
references and Appendices A–G, including all fourteen tables. v1 was not
compared. Figures 1, 3, 4 and 6 were not inspected as plots. Their numbers
are recovered from Tables 10, 11 and 14, which give the same data. Figure 2's
p-value heat map and Figure 7's checkpoint curves are known only from the
text. The bar labels and p-values of Figures 8–22 survived extraction.

## Contribution

A controlled test of the claim that a tokenizer is good because it
compresses. The authors built a tokenizer that minimizes token count by
construction, PathPiece, and varied every stage of tokenization around it
and around BPE, WordPiece, Unigram and SaGe. They trained 54 models at
350M on the results and 10 more at 1.3B and 2.4B. After it, the record has
a measurement that tokenizers at nearly equal compression differ in
downstream accuracy by more than compression differences predict, and
that the four mainstream algorithms are statistically level at 350M.

## Key insight

**Token count is a property of a tokenizer, not a measure of its quality.**
The same vocabulary, segmented two ways that differ by about 1% in token
count, gives models 2.5 to 5.4 points apart. The way a tokenizer reaches a
given count matters more than the count over the range tested. Which
property of the segmentation matters is not established. The authors
point to morphological alignment, from one example (Table 3), and do not
measure it.

## Assumptions

- English only, the Pile for training and its 6GB MiniPile subset for
  building vocabularies. Byte-level, lossless tokenizers with all 256 bytes
  in every vocabulary. Tokens at most 16 bytes for PathPiece
- MPT decoder at 350M: d = 1024, 24 layers, 16 heads, expansion 4, ALiBi,
  2,048 context, QK clipping at 6. AdamW at lr 3e-4, betas (0.9, 0.95),
  weight decay 1e-4, cosine with 5% warmup to 0.1, bf16, gradient clipping
  1.0, batch 1,024 sequences (about 2M tokens), 100,000 steps (Appendix B)
- 2.4B: d = 2560, 20 heads, 32 layers. The extracted 1.3B configuration
  reads "d_model: 1024", the same as the 350M one, which cannot be right.
  The 1.3B shape is therefore not known from this reading
- **Training tokens are matched, bytes are not.** Every model sees about
  200B tokens. A tokenizer producing 1.8 times as many tokens (Table 11,
  1.25B against 2.33B) sees about 1.8 times less text, and spends 1.8 times
  the compute on each byte. The paper does not say whether data repeated
- Whether embeddings are tied is not stated. The 350M count is consistent
  with one 32k–49k by 1,024 table counted beside about 302M non-embedding
  parameters (the record's arithmetic). Parameter counts differ across
  vocabulary sizes by up to 16.8M per table
- About 570 training tokens per parameter at 350M, 150 at 1.3B and 83 at
  2.4B: all heavily past compute-optimal
- One training run per configuration. Wilcoxon signed-rank tests treat the
  30 (vocabulary size, task) scores of two variants as pairs. Vocabulary
  size is used as a replicate, which is justified by its small effect
  (§5.1) and is not seed variance
- Ten multiple-choice tasks, chosen because BPE at 40,960 scores well above
  random on them (Appendix C). The averages sit about 17 points above
  random (32%). Only mathqa is mathematical, so Digit pre-tokenization is
  barely tested, as the authors say (§E.2)

## Key results

- **Top group** (Table 10, Figure 2): PathPieceL-BPE 49.4, Unigram 49.0,
  BPE 49.0, BPE with greedy segmentation 49.0, WordPiece 48.8. No member is
  significantly different from any other row. SaGe-BPE 48.6 trails the
  first at p = 0.047. The worst is PathPieceR with no pre-tokenization,
  43.2
- **Vocabulary size** (§5.1): accuracies at 32,768 and 40,960 correlate at
  R² = 0.750, 40,960 and 49,152 at 0.801, and 32,768 and 49,152 at 0.834.
  Per variant the three sizes differ by 0.1 to 2.1 points, with no common
  direction. BPE is 48.8, 50.0 and 48.1. Within BPE the count falls 3%
  across the range, from 1.52B to 1.47B (Table 11)
- **Compression against accuracy** (Table 2, Table 11): Pearson r = +0.241
  for CTC against average accuracy over the 54 (variant, vocabulary) points.
  Rényi efficiency against accuracy is −0.221, −0.169, −0.151, −0.144 and
  −0.141 for α from 1.5 to 3.5. CTC against Rényi efficiency at α = 2.5 is
  −0.891
- **Segmentation at fixed vocabulary** (§E.1, Figures 8 and 9, Table 11 at
  40,960): BPE's own merges 49.0 at 1.49B tokens, greedy 49.0 at 1.48B,
  shortest path 46.5 at 1.47B. Merge against shortest path p = 4.4e-5,
  merge against greedy p = 0.52. Unigram's likelihood 49.0 at 1.77B,
  greedy 48.3 at 1.79B, shortest path 43.6 at 1.75B. Likelihood against
  shortest path p = 2.9e-6, against greedy p = 0.041. With RandTrain
  vocabularies the shortest path also loses to greedy in all three pairs,
  by 2.1 to 9.1 points (Figures 14–16, single vocabulary, 10 paired scores)
- **Pre-tokenization** (§6.1, Figure 4, Table 11): PathPieceR on an n-gram
  vocabulary, CTC averaged over the three sizes, the record's arithmetic:
  none 1.27B, 43.2; FirstSpDigit 1.44B, 45.5; SpaceDigit 2.31B, 46.7.
  "Statistically significant", no p-value printed. Digit alone: SaGe n-gram
  48.0 against 47.5 with Digit, p = 0.025. PathPieceL n-gram, p = 0.54
- **Initial vocabulary** (§6.3): PathPieceL from BPE 49.4, from Unigram
  48.0, from n-grams 44.7, p ≤ 0.01. SaGe from BPE 48.6, n-grams 48.0,
  Unigram 47.7, the last pair not significant
- **Vocabulary construction against random** (Appendix F, 40,960 only):
  RandTrain samples the target vocabulary from the initial one in
  proportion to token counts. PathPieceL-BPE beats it, 49.37 against 46.46,
  p = 0.0137. SaGe-BPE does not significantly, 49.15 against 48.60,
  p = 0.0645, and with n-gram initial vocabularies SaGe is level (p = 0.688)
  or behind (p = 0.15)
- **Model size** (Table 14, 40,960, single runs, no tests): 350M, 1.3B and
  2.4B averages. BPE 50.0, 53.1, 54.2. Unigram 49.1, 52.4, 54.7. SaGe-BPE
  49.2, 52.2, 55.0. PathPieceL-BPE 49.4, 49.2, 52.7. SaGe n-gram 46.9, 50.7.
  PathPieceL n-gram 44.9, 47.6. Table 12 adds a seventh 1.3B model,
  PathPieceL n-gram with SpaceDigit, at 46.3, which no 350M run matches

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Fewer tokens do not by themselves give better downstream accuracy | moderate | r = +0.241 over 54 confounded points (§5.3). The clean form is §E.1: at fixed vocabulary the fewest-token segmentation loses at p ≤ 4.4e-5, two vocabularies, 350M |
| C2 | Among BPE, Unigram, WordPiece and PathPieceL-BPE no tokenizer is significantly best | moderate | Wilcoxon over 30 paired scores, single runs, 350M, English. The tests have power only for gaps of about a point and more |
| C3 | Vocabulary size has little impact between 32,768 and 49,152 | moderate for that range at 350M | R² 0.75–0.83 across sizes, no direction. A 1.5× range, one model size |
| C4 | Pre-tokenization matters, and allowing tokens across spaces hurts | weak | One family (PathPieceR, n-gram vocabulary), three points. The authors hedge it as possibly specific to that family (§6.1) and then state it without the hedge in the Limitations |
| C5 | A BPE initial vocabulary is best for top-down construction | moderate | PathPieceL p ≤ 0.01. SaGe the same order, one comparison not significant |
| C6 | Lack of morphological alignment matters more than token count | unsupported | One example sentence (Table 3). Nothing measures alignment |
| C7 | Relative tokenizer performance varies with model size, within a group that trades places | weak | Table 14, single runs at one vocabulary, no tests. PathPieceL-BPE falls 3.9 points behind BPE at 1.3B, more than the 350M top-six spread |
| C8 | Rényi efficiency does not predict downstream accuracy here | moderate | r = −0.151 at α = 2.5 over the same 54 points. It inherits their confounds |
| C9 | A random count-weighted vocabulary is a fair baseline that SaGe does not beat | weak | Appendix F, 40,960 only, 10 paired scores, p = 0.0645 |

## Method

**PathPiece segmentation** (Algorithm 1): for each byte position e, the
fewest tokens to cover the document up to e is the minimum over tokens
ending at e of one plus the count up to their start. A forward pass keeps
the count and the width of the chosen last token. A backward pass reads the
segmentation off. O(nL) for n bytes and L = 16. Ties go to the longest
token (PathPieceL) or are broken uniformly by reservoir sampling
(PathPieceR).

**PathPiece vocabulary construction** (§3.2, Appendix A.2): start from
262,144 tokens, n-grams or a BPE or Unigram vocabulary. Segment the
corpus. For every token occurrence compute the least increase in token
count if that token were removed, either by a break inside it (from the
forward and backward path lengths) or by a covering token. Sum per token,
drop a batch of the cheapest, repeat. Interactions between nearby
occurrences are ignored. One iteration is O(nL²).

PathPiece is Unigram with every token given the same probability (§3.3).
Unigram's Viterbi segmentation with −log p weights becomes the shortest
path when all weights are equal.

## Concepts

- **Corpus token count (CTC)** — total tokens a tokenizer produces on a
  corpus. Lower means more compression. The paper reports it in billions
  without naming the corpus
- **Pre-tokenization** — splitting text into chunks no token may cross.
  *FirstSpace*: a space may appear only as a token's first character.
  *Space*: each space is its own token. *Digit*: each digit is its own
  token. *None*: tokens may span anything
- **Segmentation** — given a vocabulary, how a document is split. The
  paper's word for what others call inference or encoding
- **Rényi efficiency** — an entropy-based measure of how evenly a
  tokenizer uses its vocabulary, with order α, proposed by Zouhar et al.
  (2023) as a predictor of downstream quality
- **RandTrain** — a control vocabulary sampled without replacement from the
  initial vocabulary in proportion to token counts

## Connections

The hypothesis under test is Gallé (2019), that BPE works because it
compresses, and Goldman et al. (2024), who found CTC correlated with
downstream performance when varying BPE's training data. Ali et al. (2024)
found no such correlation across three tokenizers. Zouhar et al. (2023)
proposed Rényi efficiency. Uzan et al. (2024), from the same group, studied
segmentation applied to vocabularies it was not built with. SaGe is
Yehezkel and Pinter (2023). None of these is in the record. BPE is
[LIT-003](../literature.d/LIT-003.md). The later work in the record that varies compression directly
is [LIT-tmpr73ij](../literature.d/LIT-tmpr73ij.md). [LIT-tmps8wjj](../literature.d/LIT-tmps8wjj.md) makes a related argument about
intrinsic metrics, bits per byte in its case, and also finds trained-model
correlations weak.

## Recommendations

- **R1** — Segment with the method the vocabulary was built for: BPE's
  merges or greedy longest-prefix for a BPE vocabulary, likelihood for a
  Unigram one. Do not re-segment a vocabulary to minimize tokens.
  *Topic:* representation-and-encoding. *Status:* standard. *Strength:*
  moderate (§E.1, controlled at fixed vocabulary, two vocabularies, three
  sizes, 350M, single runs). *Applies when:* choosing a tokenizer's
  encoding step
- **R2** — Do not select a tokenizer by its token count or by Rényi
  efficiency. Train and score downstream. *Topic:* analysis-and-evaluation.
  *Strength:* moderate for "count does not suffice" (C1, C8), weak as a
  ranking claim
- **R3** — Keep word-boundary pre-tokenization. *Strength:* weak (C4),
  one family. It is what every mainstream tokenizer already does
- **R4** — Among BPE, Unigram and WordPiece, choose on other grounds.
  None is significantly better at 350M in English. *Strength:* moderate
  (C2), small scale

## Bearing on the record

**[SOTA-tmpduqvi](../practices.d/SOTA-tmpduqvi.md) (keep English compression near four bytes per token):
compatible, and a bound on it. Not a contradiction.** [LIT-tmpr73ij](../literature.d/LIT-tmpr73ij.md) holds
a tokenizer's construction fixed and varies compression, and finds an
optimum. This paper varies construction and lets compression follow. Its
finding that compression does not predict accuracy says the optimum is not
a ranking of tokenizers that differ in other ways: on one BPE vocabulary,
two segmentations about 1% apart in token count are 2.5 points apart in
accuracy. It cannot test the optimum. Its compression range on any one
algorithm is narrow, 3% across the vocabulary sizes for BPE. Its 350M
models are about 44 times past the compute-optimal bytes per parameter that
result is fitted at (the record's arithmetic, assuming about 4 bytes per
token). Its accuracy is downstream, not bits per byte. Its most compressed
arm is its worst, in the direction [SOTA-tmpduqvi](../practices.d/SOTA-tmpduqvi.md) predicts, but that arm
also lets tokens cross spaces. If CTC was counted on the 6GB MiniPile, its
BPE sits near 4 bytes per token. The paper does not say which corpus.
This is evidence for a condition [SOTA-tmpduqvi](../practices.d/SOTA-tmpduqvi.md) lacks: the optimum
is over compression at fixed construction.

**[SOTA-007](../practices.d/SOTA-007.md) (BPE as the default): evidence, of the "nothing beats it"
kind.** BPE is in the top group of five at 350M, level with Unigram,
WordPiece and PathPieceL-BPE, and highest of six at 1.3B in single runs.
This is controlled evidence that BPE is not worse than its alternatives,
at small scale in English. It is not evidence that BPE is better. The
paper also contradicts compression as the reason BPE works.
[SOTA-007](../practices.d/SOTA-007.md)'s body does not give that reason. It credits BPE's open
vocabulary, which this paper does not test, since every variant has it.

**[SOTA-tmp2dktx](../practices.d/SOTA-tmp2dktx.md) (grow vocabulary with compute): weak evidence on the
flatness, none on the direction.** Between 32,768 and 49,152 at 350M the
choice moves a variant's accuracy by at most 2.1 points with no common
direction. That
fits a flat optimum, and it fits [LIT-tmps8wjj](../literature.d/LIT-tmps8wjj.md)'s point that the fitted
law predicts very small differences near 32K. It does not test scaling,
since vocabulary is varied at one model size only. Vocabularies there are
built per size with the algorithm fixed, which is the design
[SOTA-tmp2dktx](../practices.d/SOTA-tmp2dktx.md)'s condition asks for, but with one seed.

**[SOTA-tmp7yl0w](../practices.d/SOTA-tmp7yl0w.md) (bits per byte is not tokenizer-neutral): adjacent
evidence.** No bits per byte is measured here. The paper does what that
practice recommends, deciding on downstream scores, and finds a second
intrinsic tokenizer metric, Rényi efficiency, uninformative (r = −0.151).

**[SOTA-294](../practices.d/SOTA-294.md) (fit the tokenizer to a narrow corpus): no bearing on the
claim.** One of its conditions notes that WordPiece against BPE is
untested there. Here, on the Pile, they are level (48.8 against 49.0).

**[SOTA-417](../practices.d/SOTA-417.md) (filter documents by tokenizer compression): not moved.**
That practice uses one tokenizer's compression ratio to score documents.
This paper compares tokenizers by their compression of a whole corpus. The
words are shared and the objects are not.

**Embeddings and vocabulary (the batch's questions).** Tying is not
stated or tested, so the paper has no bearing on [LIT-711](../literature.d/LIT-711.md), Gemma's tied
256k table ([LIT-tmpdxc9g](../literature.d/LIT-tmpdxc9g.md)), the tied case in [LIT-606](../literature.d/LIT-606.md) and [THEORY-090](../theory.d/THEORY-090.md),
[SOTA-293](../practices.d/SOTA-293.md), [SOTA-125](../practices.d/SOTA-125.md), [SOTA-326](../practices.d/SOTA-326.md), [LIT-119](../literature.d/LIT-119.md), [LIT-681](../literature.d/LIT-681.md) or [LIT-545](../literature.d/LIT-545.md).
Embedding parameters are inside the reported sizes as far as the arithmetic
shows. They are not matched across vocabulary sizes.

**[THEORY-022](../theory.d/THEORY-022.md) and [THEORY-021](../theory.d/THEORY-021.md) (lexical units, latent vocabulary): not
moved.** The arm that allowed tokens across spaces did worst, but its
cross-word tokens ("ation is", " to b") are not the multi-word constructions
those theories concern. The paper's own appeal to morphological alignment
(C6) is unmeasured.

**Theory candidate.** "BPE works because it compresses" (Gallé 2019) has
no document in the record. This paper is the evidence against it, C1.

## Limitations

- One run per configuration. The tests pair vocabulary sizes and tasks,
  not seeds, and the authors themselves flag a noisy 1.3B checkpoint
- Compression is never manipulated by itself across a wide range. The
  54-point correlation mixes four stages. The controlled manipulation, the
  segmentation swap, moves the count by about 1%
- Training is matched in tokens, not bytes or compute per byte, so arms
  differ in how much text they saw. The paper names "more tokens allow for
  additional computations" as a confound and does not separate it
- 350M models at about 570 tokens per parameter. Ten easy-to-moderate
  multiple-choice tasks at about 17 points above random
- English only. The authors say the pre-tokenization result does not
  apply to languages without spaces
- Vocabulary size over 32,768 to 49,152 only
- The CTC corpus is not named. The model counts disagree across the
  abstract (64), the ethics section (62 including 8 RandTrain), Appendix F
  (6 RandTrain) and Tables 6 and 7 (8 RandTrain rows). Table 12 has seven
  1.3B models where the text has six. The 1.3B configuration in the
  extracted text repeats the 350M width
- HuggingFace's Unigram compresses much worse than SentencePiece's (1.77B
  against BPE's 1.49B), which the authors note. Unigram results may not
  transfer to the SentencePiece implementation most models use
- Of this note: the plots were not inspected. The values are taken from
  the tables, which give the same data

## Open questions

- Why does the shortest-path segmentation hurt on a vocabulary built for
  another segmentation? Is it the rare intermediate merge tokens it reaches
  for, a loss of consistency across contexts, or morphological
  misalignment?
- With bytes matched rather than tokens, does the correlation between
  compression and accuracy change sign?
- Does the 1.3B and 2.4B fall of PathPieceL-BPE survive a second seed?
- At fixed construction and wider compression, does the downstream optimum
  sit where [LIT-tmpr73ij](../literature.d/LIT-tmpr73ij.md)'s bits-per-byte optimum does?
