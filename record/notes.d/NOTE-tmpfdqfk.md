---
status: Read
paper: LIT-tmpqodqx
title: 'Tying Word Vectors and Word Classifiers: A Loss Framework for Language Modeling'
version: 1
date: '2026-12-09'
summary: >-
  A soft-target loss built from the model's own embedding similarities,
  and a derivation that under it alone, at high temperature and zero
  training loss, the output matrix spans the input embedding's space,
  which motivates tying. 2-layer LSTMs at 200, 650 and 1500 units, one run
  per arm: the tie alone lowers PTB test perplexity by 2.2, 3.8 and 3.6
  and WikiText-2's by 5.4 and 7.6, with fewer parameters. "Not simply a
  kind of regularization" is asserted, not tested: training perplexity is
  never reported.
---

<!-- inactive-ok-file: SOTA-125, SOTA-293, SOTA-326, SOTA-378, SOTA-420, SOTA-tmp2dktx, SOTA-tmpcglct, THEORY-090, THEORY-105 — Proposed; cited as related work, its status noted where it bears -->
# NOTE-tmpfdqfk: Tying Word Vectors and Word Classifiers: A Loss Framework for Language Modeling

Read in full from the arXiv v3 PDF (11 March 2017, the ICLR 2017 version)
as extracted text: seven sections, references, Appendix A (training
details) and Appendix B (the subspace metric). v1 (4 November 2016) was
not compared. Figures 1 and 2 are plots: the text gives Figure 1's two
end points ("almost 1", "around 0.06") and nothing else from either, and
Figure 2's validation curves were not read. Tables 1–4 extracted cleanly.
Table 2's partition-2 baseline validation reads 163.19, with one more
digit than every other entry, as printed.

## Contribution

A second derivation of the tie, from the loss rather than from the
gradient's structure, and a second set of controlled tied-against-untied
comparisons, concurrent with Press and Wolf. It adds what they did not
run: a middle width (650 units), a second corpus with a vocabulary three
times larger (WikiText-2, 33,278 words), and a soft-target loss with and
without the tie in a two-by-two design.

## Key insight

**If the output layer is trained to score words by their similarity to
the target in embedding space, the best output matrix is the embedding
matrix.** The augmented loss gives every training example a target
distribution over the whole vocabulary, ỹ = softmax(Lᵀu/τ), built from
the target word's embedding u. At high temperature a softmax match is a
logit match, so the output logits Wh are driven to Lᵀu, and W ends up in
the column space of Lᵀ. Tying makes that explicit and saves the matrix.
The argument is about the augmented loss. Why the tie helps a model
trained on cross-entropy alone, which is the arm everyone later adopted,
the derivation does not say, and the paper's §6.3 answer is the smaller
model.

## Assumptions

- **For the derivation (§4)**: embedding width equal to hidden width,
  d = d_x = d_h; output bias b = 0; the augmented loss alone, J = J_aug;
  zero training loss achievable; τ large enough that exp(x) ≈ 1 + x
  (eq. 4.1); ⟨u_t, l_j⟩ = 0 on average (eq. 4.2); W and L full rank and
  more than d linearly independent hidden states. The conclusion is
  span(W) = span(Lᵀ), so W = LᵀA for a square A (eq. 4.5). Taking A = I
  needs the network to absorb A, which is argued, not shown
- **For the main experiments (§6.1, Appendix A)**: 2-layer LSTMs after
  Zaremba et al., at 200, 650 and 1500 units, embedding width equal to
  hidden width in every arm. SGD from learning rate 1 with exponential
  decay, 35-step unrolling, gradient clipping at 5 or 6. Variational
  dropout after Gal, with masks also shared between a layer's recurrent
  state and the next layer's input, and no dropout on the input
  embedding. Dropout is set per width and dataset and is the same across
  the four arms
- **Augmented-loss settings**: τ = 20, α = γτ with γ in 0.5–0.8 on PTB
  and 1.0–1.5 on WikiText-2. The paper does not say how γ was chosen
  within those ranges, or for which runs
- **Data**: PTB (Mikolov's version, 10k vocabulary, 923k training words)
  and WikiText-2 (2,088k training tokens, 33,278 vocabulary). Word-level,
  no subwords
- **One run per arm** in Tables 1 and 2, by every indication. No seeds,
  variance or significance tests. Figure 1 alone averages ten runs
- **Not parameter-matched.** The tie removes a V × d matrix and the output
  bias. By the record's arithmetic the untied models are about 4.65M,
  19.8M and 66M on PTB and 14.0M and 50.0M on WikiText-2. Tied, 2.6M,
  13.3M, 51M, 7.3M and 28.4M. The paper reports parameters only in
  Table 3 (51M for the tied 1500-unit model)

## Key results

- **Figure 1** (§6.2): a 2×300 LSTM on a 20,000-word contiguous PTB
  slice, no dropout or weight decay, embedding rows held at norm 1. Loss
  J_tot = β·τ²|V|·J_aug + (1 − β)·J (eq. 6.1). Subspace distance
  d² = mean sin² of the principal angles between span(Lᵀ) and span(W)
  (Appendix B). At τ = 10, β = 0 gives "almost 1" and β = 1 "around
  0.06". At β = 1 the distance is already small at τ = 2 and falls further
  with τ. Averaged over ten runs. No perplexity is reported for these
  models
- **Table 1, PTB** (validation / test):

  | Width | Baseline | + AL | + RE | + both |
  |---|---|---|---|---|
  | 200 | 92.6 / 87.3 | 86.3 / 82.9 | 89.9 / 85.1 | 86.3 / 82.7 |
  | 650 | 82.0 / 77.7 | 77.4 / 74.7 | 77.1 / 73.9 | 75.7 / 73.2 |
  | 1500 | 76.8 / 72.6 | 74.5 / 71.2 | 72.5 / 69.0 | 71.1 / 68.5 |

- **Table 1, WikiText-2** (validation / test):

  | Width | Baseline | + AL | + RE | + both |
  |---|---|---|---|---|
  | 200 | 112.2 / 105.9 | 110.3 / 103.8 | 106.1 / 100.5 | 105.6 / 98.9 |
  | 650 | 100.2 / 95.3 | 98.8 / 93.1 | 92.3 / 87.7 | 91.5 / 87.0 |

  1500 units not run on WikiText-2 ("computational resources were
  insufficient")
- **Table 2**, 200 units on each half of WikiText-2's training set
  (1,044k tokens each, against PTB's 929k), test: partition 1 148.0,
  142.5, 141.9, 140.6; partition 2 148.6, 143.7, 140.9, 138.4 (baseline,
  AL, RE, both)
- **Table 3**, PTB test against published models: tied 1500-unit LSTM
  with AL, 51M, 68.5. Gal's untied variational LSTM, 66M, 73.4 with Monte
  Carlo dropout. Ten of them, 660M, 68.7. Zaremba's 38-model ensemble,
  2.51B, 68.7. Recurrent highway network (Zilly et al.), 32M, 68.5, and
  with the tie, 24M, 66.0. Footnote 6 says the tied RHN "was developed
  following our work"
- **Table 4 and §6.4**: hand-picked PTB test phrases where the tied model
  puts more mass on words near the target. The probability of `<unk>` and
  of "a", "an", "the" is said to be "significantly lower" with no number

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Tying the output matrix to the input embedding lowers test perplexity in a word-level LSTM | moderate | Table 1: five pairs that change only the tie (three PTB widths, two WikiText-2), all lower, by 2.2 to 7.6. Table 2 adds two more at 200 units. One run each, with fewer parameters in the tied arm |
| C2 | Under the augmented loss alone, at high temperature and zero training loss, W comes to span the same space as Lᵀ | strong as derived, moderate as measured | §4 derivation under stated assumptions; Figure 1, ten runs, one small setting with no regularization. The conclusion is a shared span, W = LᵀA, not W = Lᵀ |
| C3 | Tying is "not simply a kind of regularization, but ... an optimal choice in our framework" | unsupported for the first half | §6.2. Nothing measures regularization: no training perplexity, and Figure 1 runs without regularization and measures no generalization. "Optimal" holds only under C2's assumptions |
| C4 | The augmented loss without the tie improves perplexity, most for small models | moderate | Table 1: test gains 4.4, 3.0, 1.4 on PTB from 200 to 1500 units; 2.1 and 2.2 on WikiText-2. One run each. γ searched for these arms and not the baseline |
| C5 | The augmented loss is weaker on WikiText-2 because the training set is larger | weak, and contradicted by its own test | §6.3, Table 2: at PTB's data size the augmented loss still loses to the tie (142.5 against 141.9; 143.7 against 140.9), where on PTB at 200 units it won (82.9 against 85.1). Vocabulary, which is three times larger, is the remaining difference and is not tested |
| C6 | For large networks the tie alone gets most of the gain | weak | Table 1, PTB 1500 units: 69.0 tied, 68.5 tied with AL, 72.6 baseline. One width, one run |
| C7 | The framework gives state-of-the-art PTB perplexity "with a variety of network models" | weak | Table 3: the paper's best LSTM (68.5) ties an earlier RHN at 32M. The 66.0 row is a tied RHN attributed to Zilly et al. One LSTM family is trained here |
| C8 | The tie reduces parameters at no cost in compute | strong | By construction: one V × d matrix and a V-dimensional bias are removed, nothing else changes |
| C9 | The tied model puts more probability on words near the target and less on `<unk>` and function words | weak | §6.4, Table 4: selected examples, no aggregate measurement |

## Method

Baseline, per token t (eqs. 2.1–2.3): x_t = L y*_{t−1}, h_t = LSTM(x_t,
h_{t−1}), y_t = softmax(W h_t + b), loss J_t = CE(y*_t ‖ y_t).

Augmented loss (eqs. 3.1–3.3, 3.6–3.7): u_t = L y*_t, the target word's
embedding. ỹ_t = softmax(Lᵀ u_t / τ), a distribution over the vocabulary
by embedding inner product. ŷ_t = softmax(W h_t / τ). J_t^tot = J_t + α
KL(ỹ_t ‖ ŷ_t). The target is computed from the current embeddings, so it
is uninformative early and is expected to improve as training proceeds
(§3). Whether gradients flow into L through ỹ is not stated.

Reused embeddings (§4): W = Lᵀ and b = 0. With both changes, ŷ_t =
softmax(Lᵀ h_t / τ), and the augmented loss asks Lᵀh_t to match Lᵀu_t.

## Concepts

- **Augmented loss (AL)** — the KL term between the embedding-similarity
  target ỹ and the temperature-scaled prediction ŷ, added to cross-entropy
  with weight α
- **Reused embeddings (RE)** — the paper's name for tying: W = Lᵀ, b = 0
- **REAL** — RE and AL together
- **Estimated target distribution ỹ** — a stand-in for the true
  next-word distribution, satisfying Eỹ = Ey* by assumption (§3). Built
  from the model's own embeddings, not from a teacher
- **Subspace distance** — √(mean sin² θ_i) over the principal angles
  between two column spaces (Appendix B). 0 when they coincide, 1 when
  orthogonal

## Connections

The augmented loss is Hinton et al.'s distillation term ([LIT-680](../literature.d/LIT-680.md)) with the
teacher replaced by the model's own embedding table, and §4 repeats
[LIT-680](../literature.d/LIT-680.md)'s high-temperature step from softmax matching to logit matching.
§3's argument for why the soft target helps, that each example updates
every class in proportion to its probability and the update is less
noisy, is the account [THEORY-105](../theory.d/THEORY-105.md) records for [LIT-680](../literature.d/LIT-680.md). Press and Wolf
([LIT-tmpu262a](../literature.d/LIT-tmpu262a.md)) reached the tie concurrently. The paper names their work
as "purely empirical" and runs none of it, and Press and Wolf in turn
name this paper's explanation as "based on" distillation without
testing it. The baselines are Zaremba et al.'s LSTMs with Gal's
variational dropout, and WikiText-2 is Merity et al.'s; none of these is
in the record. Later, Chung et al. ([LIT-tmpdm53d](../literature.d/LIT-tmpdm53d.md)) cite both tying papers
and test untying in an encoder.

## Recommendations

- **R1** — In a small word-level language model whose embedding width
  equals the last hidden width, tie the output matrix to the input
  embedding and drop the output bias. *Topic:* model-architecture,
  tiny-models. *Status:* standard at the scale tested. *Strength:*
  moderate (C1, C8). *Applies when:* recurrent, up to 66M parameters
  untied, 10k–33k vocabularies
- **R2** — For a small model on little data, add a soft-target term built
  from the model's own embedding similarities. *Status:* experimental.
  *Strength:* weak (C4, C5). Its benefit shrinks with width and is
  mostly absorbed by the tie
- **R3** — When reporting a tie, report training perplexity as well, so a
  reader can tell a regularization effect from a better fit. *Strength:*
  not from this paper. It is what C3 lacks

## Bearing on the record

**[SOTA-tmpcglct](../practices.d/SOTA-tmpcglct.md): evidence, in the same direction as its existing
sources.** The practice ties the output projection to the input
embedding in small models, and names Press and Wolf as source and
introducer. This paper is the concurrent second controlled measurement,
and it adds three things the practice's evidence lacks. A 650-unit
width, where the tie gains 3.8 test perplexity on PTB. A second corpus
and vocabulary, where it gains 5.4 and 7.6. And a test of whether the
gain shrinks with width on PTB: 2.2, 3.8, 3.6 from 200 to 1500 units, so
not, while the tied matrix's share of the model falls from about 43% to
23%. The practice's sentence that the vocabulary "is never varied" now
needs a qualification: this paper has two vocabularies, though each
comes with its own corpus. Table 2 holds the training-set size at about
PTB's, and the tie's gain there (6.1 and 7.7) is still about three times
PTB's at the same width (2.2), which is consistent with the tie mattering
more at a larger vocabulary and does not separate vocabulary from
corpus. The practice's comment that this paper is "not in the record"
is now stale, and its `introduced_by` could name it beside Press and
Wolf.

**[LIT-tmpu262a](../literature.d/LIT-tmpu262a.md) and [NOTE-tmpg1oqz](NOTE-tmpg1oqz.md): two stale sentences and one shared
row.** Both say this paper is not in the record. Both papers print the
same tied recurrent highway network, 24M parameters, validation 68.1 and
test 66.0. Press and Wolf present it among their results; this paper
attributes it to Zilly et al. and says it was developed following its
own course report. Neither paper describes training it. [SOTA-tmpcglct](../practices.d/SOTA-tmpcglct.md)'s
evidence table gives the row to Press and Wolf.

**The regularization reading in [LIT-tmpu262a](../literature.d/LIT-tmpu262a.md): not tested, not
contradicted.** Press and Wolf read the tie as regularization because
training perplexity rose in every dropout pair. This paper says the tie
is "not simply a kind of regularization", and reports no training
perplexity, so the claim and the signature are never set side by side.
Its own explanation for the cross-entropy-only arm (§6.3) is the smaller
model "preserving the representational power", which is a capacity
account close to Press and Wolf's. The one result that could bear on the
mechanism is the two-by-two. On PTB at 200 units the tie adds 0.2 on top
of the augmented loss (82.9 → 82.7), while alone it gives 2.2. That fits
the two changes working through one mechanism, as §4 says. Elsewhere
they come closer to adding: the sums of the separate test gains against
the joint gain are 6.8 against 4.5 at 650 units and 5.0 against 4.1 at
1500 on PTB, and 7.5 against 7.0 and 9.8 against 8.3 on WikiText-2. These are single runs, and every 200-unit PTB model was
trained a second time from its own final weights, which improved every
arm but the baseline (footnote 4). The two-by-two does not decide between
the accounts.

**[THEORY-105](../theory.d/THEORY-105.md) and [LIT-680](../literature.d/LIT-680.md): an instance, not a test.** The augmented loss is
self-distillation with an embedding-similarity target, and §3 argues for
it in [THEORY-105](../theory.d/THEORY-105.md)'s terms, more information per example and less gradient
noise. There is no label-smoothing arm and no arm with a shuffled
similarity ranking, so it cannot show that the ranking over wrong words is
what helps. It leaves [THEORY-105](../theory.d/THEORY-105.md)'s `promote_when` unmet. [SOTA-420](../practices.d/SOTA-420.md), on
distilling a classifier from a teacher, is not moved: there is no teacher
here.

**[SOTA-293](../practices.d/SOTA-293.md): consistent, not a second group stating it.** Table 3 counts
parameters all-in, embeddings included, which is [SOTA-293](../practices.d/SOTA-293.md)'s convention.
Table 1, where the comparison is made, gives no counts at all.

**[SOTA-tmp2dktx](../practices.d/SOTA-tmp2dktx.md): no bearing.** The vocabulary is fixed by each corpus and
never chosen. Nothing here locates a best vocabulary.

**[LIT-711](../literature.d/LIT-711.md), [LIT-681](../literature.d/LIT-681.md) and [LIT-tmpdm53d](../literature.d/LIT-tmpdm53d.md): no reconciliation.** These found
untying neutral or helpful in transformer encoders and an
encoder-decoder. This paper's evidence is word-level LSTMs, and it does
not touch the encoder case that [SOTA-tmpcglct](../practices.d/SOTA-tmpcglct.md)'s conditions exclude.

**[LIT-tmpdxc9g](../literature.d/LIT-tmpdxc9g.md) (Gemma) and [LIT-119](../literature.d/LIT-119.md) (Falcon-H1-Tiny): adoption, no change.**
Both tie without measuring it. This paper is evidence for the tie at a
scale and architecture neither uses.

**[LIT-606](../literature.d/LIT-606.md), [THEORY-090](../theory.d/THEORY-090.md) and [SOTA-378](../practices.d/SOTA-378.md): no test.** They treat Gemma-2B as the
tied-embedding case. Figure 1 shows an untied cross-entropy output
matrix whose column space is about as far from the input embedding's as
chance would make it, in a 2×300 LSTM on 20,000 words. That is a fact
about untied matrices at toy scale, not about the geometry of a tied one.

**[SOTA-125](../practices.d/SOTA-125.md), [SOTA-326](../practices.d/SOTA-326.md) and [LIT-545](../literature.d/LIT-545.md): no bearing.** Depth against width,
n-gram tables and per-layer embeddings are not tested.

## Limitations

- One run per arm in Tables 1 and 2. No variance, so the 0.2-point
  differences in the two-by-two are not interpretable
- Parameters are not matched. The tied arm is always smaller, and Table
  1 reports no counts
- Training perplexity is never reported, so the regularization question
  cannot be examined from this paper's numbers
- Footnote 4: every 200-unit PTB model was trained a second time from its
  own final weights. That second session improved every arm but the
  baseline, so the 200-unit PTB gains include a step the paper reports
  only in a footnote
- γ was set per dataset from a range for the augmented-loss arms; the
  baseline had no matching search
- The derivation's conclusion is a shared column space under the
  augmented loss alone, at τ → ∞ and zero training loss. It is offered as
  the motivation for a tie that is then trained without that loss
- Figure 1 is one small unregularized setting; its curves were not read
  beyond the two end points the text gives
- 1500 units was not run on WikiText-2
- Of this note: v1 and v2 were not compared with v3. The parameter
  counts other than 51M are the record's arithmetic, not the paper's

## Open questions

- Is the tie's gain under plain cross-entropy regularization, or the
  output space sharing the embedding's geometry? A tied model against an
  untied one of equal size, with training perplexity reported, would
  start to separate them; so would an untied model whose W is constrained
  to LᵀA with a learned A
- Does the tie's gain grow with vocabulary at a fixed corpus? Re-tokenize
  one corpus at two vocabulary sizes
- Do the augmented loss and the tie overlap, as the 200-unit PTB row
  suggests, once seeds are run?
- Does the derivation's prediction hold under cross-entropy at scale,
  that an untied output matrix drifts towards the input embedding's span?
  Figure 1 says it does not, at 2×300 on 20,000 words
