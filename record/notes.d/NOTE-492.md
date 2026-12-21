---
number: 492
status: 'Read'
formerly:
- NOTE-tmpoewuq
paper: 'LIT-926'
title: 'The Smallest Singular Directions of the Unembedding Matter Disproportionately for Next-Token Prediction'
version: 1
date: '2026-12-09'
summary: >-
  At equal length, a change to the final hidden state along the
  unembedding's smallest 5% of singular directions moves the logits 0.1–0.3×
  as far as a random change and the prediction several times as much, in ten
  pretrained models up to 8B, because the two leading candidate tokens
  differ mostly there. The effect is per unit of logit distance and is
  carried by the most confident tenth of documents. Truncating the head by
  singular value costs more loss than random truncation. Interventions only,
  no training. Read in full at v2, appendices included.
---
<!-- pattern-ok-file: retired-citations SOTA-293, SOTA-342, SOTA-378, SOTA-469, THEORY-059, THEORY-063, THEORY-090 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-492: The Smallest Singular Directions of the Unembedding Matter Disproportionately for Next-Token Prediction

Read in full from the arXiv v2 PDF (3 November 2026) as extracted text:
seven sections and Appendices A–G. Figures 2 and 4 were inspected as
rendered pages, and ranges below marked "read from the figure" come from
them. Figures 1b, 3, 5–9 were not inspected beyond their captions and the
numbers the text gives. v1 (16 May 2026) was not compared.

## Contribution

A measurement that separates how far a change to the final hidden state
moves the logits from how much it changes the prediction, band by band
along the unembedding's singular spectrum, against random changes of equal
length. It finds the two measures agree over most of the spectrum and
disagree sharply at its small end, explains why in terms of the top two
candidate tokens, and shows the consequence for low-rank truncation of the
head. Cancedda (2024, not in the record) had seen that removing the band
after the final layers raises the loss more than a random subspace of equal
rank. This paper adds the equal-length control and the explanation.

## Key insight

**The singular value counts every vocabulary token equally, and the
prediction counts almost only the probable ones.** A unit change along a
singular direction vᵢ moves the logits by σᵢaᵢ. The logit distance is
σᵢ², a sum over all token pairs. The KL divergence, to second order, is a
sum over pairs weighted by the product of their probabilities, so it is
dominated by the leading pair. Per unit of logit distance the singular value
cancels (Eq. 8: F/D = ½ Var_p(aᵢ)), so a direction can be small for the
vocabulary as a whole and large for the few tokens that matter in a given
context. The bottom of the spectrum is where that happens.

## Assumptions

- The site is the final hidden state, after the last block, at a single
  position. The normalization's scale is held at its unchanged value, so
  the map to the logits is linear (§2.1). The "natural path", recomputing
  it, is checked as a robustness variant
- The intervention replaces the band's component with its calibration
  mean. Equal-length random changes "need not produce states that occur
  naturally" (Limitations)
- Ten released base checkpoints: Pythia 70M, 160M, 410M, 1B, 1.4B, 2.8B,
  6.9B; Llama-3.1-8B; Qwen3-1.7B-Base and Qwen3-8B-Base, run in float32.
  Two instruction-tuned models in §3.3, read without a chat template
- 1,536 OpenWebText documents of 128 tokens: 512 for calibration and
  1,024 for measurement. Code from DeepMind Code Contests in §3.3. The
  variance is over documents only. There is no training, so there are no
  seeds
- Eight random reference subspaces per comparison, drawn uniformly from the
  whole state space

## Key results

- **Equal-length comparison** (§3.1, Fig. 2a, read from the figure): D
  ratio to random about 0.1–0.3, K ratio about 3.5–9, F/D about 12–30, in
  every model. Against unrescaled references K is 3.3–21× random (App.
  E.1). The top-variance subspace of equal rank has F/D 0.4–2.5 against
  12–38 for the bottom band in the same run (App. E.1)
- **Per document** (§3.1, App. E.2): F/D above random in 83–93% of
  documents, K per unit D in 77–92% with a median ratio of 4.9–12.1. Total
  K larger than random in only 47–68%. Median loss excess −0.13 to 0.02
  nats; the top tenth of documents carries 63–115% of the summed excess
- **Top token** (App. E.2): the band change replaces the most probable
  token in 25–48% of documents against 10–29% for random changes, and
  top-1 accuracy falls by 0.03–0.20 against at most 0.04
- **Top band** (App. E.2): removing it raises the loss by 0.96–1.75 nats
  against 0.17–1.23 for the bottom band, more in 9 of 10 models. Its Cb is
  0.4–2.4
- **Generality** (§3.3, Table 2): every prespecified comparison holds in 55
  of 56 model–condition–position cells. The exception is the equal-length
  comparison for Qwen3-8B at the 8th code token, where the leading pair's
  share is 5%
- **Leading pair** (§4.1, App. E.3): log contrast-share spectrum and log
  consequence spectrum correlate 0.95–0.98. The leading pair's share of the
  bottom band is 1.29–1.59× a frequency-matched pair's, which is itself
  7.2–10.8× a uniform pair's. Per-document Spearman correlation of K ratio
  with share 0.72–0.82 (post hoc)
- **Where the excess K goes** (§4.2, App. E.3): 44–64% between the leading
  pair and the rest, 27–51% within the pair, 1–15% among the rest
- **Temperature** (§4.3, App. E.3): K ratio 3.6–10.4 at T = 0.5, 0.09–0.30
  at T = 8, where it meets the D ratio (0.09–0.29), as the high-temperature
  limit requires
- **Truncation** (§5.1, Fig. 4, App. E.4): at 20% of the rank, truncation by
  singular value raises the loss 0.11–1.24 nats more than random
  truncation; consequence-ranked truncation 0.07–0.28 less than random and
  0.28–1.42 less than by singular value. The two remove sets overlapping by
  at most 27%. As a ratio to random truncation, read from the figure, the
  median over models is about 15× at 5% of the rank and about 4× at 20% for
  truncation by singular value; about 0.4× for consequence-ranked and about
  0.25× for whitened. Whitened truncation beats consequence-ranked in 8 of
  10 models at 5 and 10% and 9 of 10 at 20%. A Fisher-whitened variant
  rarely beats plain whitening

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | At equal length, bottom-band changes move the logits less and the prediction and loss more than random changes | strong | §3.1, 10 models, prespecified, Bonferroni intervals over 1,024 documents, robust to seven variants (App. E.1) with one exception in Pythia-70M |
| C2 | The disproportion is confined to the last few bands and peaks at the bottom one | strong | §3.2, §3.3: 56 of 56 cells for the peak and the slope |
| C3 | The bottom band carries a large share of the difference between the two leading candidates, and that is why | moderate | §4: share, chain-rule split and temperature tests agree. The donor-transfer test is positive in 9 of 10 models and does not exceed what the share predicts |
| C4 | The bottom band matters disproportionately for prediction, as a statement about the average document | weak | Per-document median loss excess is about zero; the average is carried by a tenth of documents (App. E.2) |
| C5 | Truncating the unembedding by singular value costs more loss than random truncation of equal rank | strong for no retraining | §5.1, every model at 5, 10 and 20%. No retraining, no absolute loss given, head only |
| C6 | Ranking by the expected Fisher term avoids that cost | moderate | Below random in all 10 models at 10 and 20%, not established in three at 5%. Whitened truncation does better without it |
| C7 | Distance-based interpretation, editing and similarity methods undervalue these directions | unsupported | §5.2: an implication. "Not tested on the methods themselves" |
| C8 | The structure originates in training, with exclusion of implausible tokens in the top directions and their odds in the bottom | unsupported | §7: the bottom half is consistent; the top half "is not established" (App. E.3) |

## Method

1. Fold γ into the unembedding, centre it over the vocabulary, and, for
   LayerNorm models, drop the mean direction (Eq. 1). Take the SVD from
   the q × q Gram matrix in float64 and split the directions into twenty
   equal bands
2. For each document, replace the state's component in band b with the
   calibration mean: δu = −P_b(u − μ). Do the same in eight random
   subspaces of equal rank, rescaled to the band change's length
3. Measure D = ‖Wδu‖², K = KL(p‖p′), the Fisher term F = ½Var_p(δℓ) and
   ΔNLL of the observed next token. Report ratios to random, and the
   consequence spectrum C_b, pooled F/D over pooled random F/D (Eq. 7)
4. Truncation at the head is the same replacement over the removed
   directions with a corrected bias, so the band results are truncation
   results. Consequence-ranked truncation ranks singular directions by
   κᵢ = E[½((u − μ)ᵀvᵢ)² vᵢᵀWᵀΣ_pWvᵢ], optimal brain damage's saliency per
   direction. Whitened truncation follows SVD-LLM and may remove any
   subspace

## Concepts

- **Logit distance D** — the squared length of the centred logit change.
  Exactly the squared Aitchison distance between the two distributions, and
  up to V the squared length under the causal inner product of [LIT-606](../literature.d/LIT-606.md)
  (App. B)
- **Prediction change K** — KL from the unchanged to the changed
  prediction. Its second-order form is the Fisher term F
- **Consequence spectrum C_b** — a band's pooled F/D relative to random
  subspaces of equal rank. Independent of the band's overall singular-value
  scale
- **Contrast share** — the fraction of ‖w₁ − w₂‖², for the unembedding rows
  of the two most probable tokens, that lies in a band
- **Loss excess** — the band's loss change minus its references' mean loss
  change, per document

## Connections

The band is Cancedda's (2024), who tied it to attention sinks at
intermediate layers, and Stolfo et al.'s (2024) "effective null space",
into which entropy neurons write and act mostly through the normalization's
scale. Holding the scale fixed isolates a direct route beside that one.
Neither paper is in the record. The general claim that importance does not
follow the singular value inside the network is [LIT-517](../literature.d/LIT-517.md)'s, which this
paper cites, and [LIT-518](../literature.d/LIT-518.md)'s gains from removing small components of
inner weights are the opposite sign at a different site. The high-temperature limit, in which
matching predictions becomes matching logits, is distillation's
([LIT-680](../literature.d/LIT-680.md)), and the paper derives it in App. B. Ranking directions by
the KL their removal causes is how the tuned lens ([LIT-569](../literature.d/LIT-569.md)) is cited.
The models are from the Llama 3 ([LIT-179](../literature.d/LIT-179.md)) and Qwen3 ([LIT-182](../literature.d/LIT-182.md)) reports;
the Pythia suite is not in the record. On the softmax bottleneck the paper
is explicit that expressivity is a different question from the one it
asks (App. G).

## Recommendations

- **R1** — When truncating an LM head to low rank, do not keep directions by
  singular value. Use activation-whitened truncation (SVD-LLM) or rank
  singular directions by their expected Fisher term on calibration text.
  *Topic:* inference-optimization. *Status:* experimental. *Strength:*
  moderate for the no-retraining case (C5, C6). *Applies when:* the head
  is truncated without retraining; untested with retraining or at scale
- **R2** — Judge an intervention on the final hidden state by its KL or
  loss change, per document, not by its distance in logit or state space.
  *Topic:* analysis-and-evaluation. *Strength:* weak as a rule for any
  specific method (C7); the disagreement it guards against is strong (C1)
- **R3** — Report the per-document distribution of an ablation's effect,
  not only its mean. *Strength:* this paper's own App. E.2 is the case for
  it: a "several times random" average with a median near zero

## Bearing on the record

**[SOTA-317](../practices.d/SOTA-317.md): evidence, independent, at a new matrix.** The practice
says not to rank singular directions by magnitude when deciding what to
discard, on [LIT-517](../literature.d/LIT-517.md)'s evidence from internal weights of BERT, Pythia-410M
and Llama-3.1-8B. Its consensus note says no second group has repeated
it. This paper is a second group reaching the same instruction for a
matrix [LIT-517](../literature.d/LIT-517.md) did not test: removing the unembedding's smallest
5–20% of singular directions raised the loss more than removing a random
subspace of equal rank in all ten models. The unembedding is extremely
non-square, which fits [SOTA-317](../practices.d/SOTA-317.md)'s square/non-square split, though the paper
does not frame it so. It does not touch [SOTA-317](../practices.d/SOTA-317.md)'s other claim, that
fine-tuning writes into the small directions: the instruction-tuned
models are only checked in §3.3, with no pruning. And it does not meet
the practice's `promote_when`, which asks for reduced precision rather
than deletion. It also adds a remedy the practice lacks: a calibration
ranking, or activation whitening, that removed the same fraction at less
loss than random.

**[SOTA-469](../practices.d/SOTA-469.md): no bearing.** Nothing here compares tied with untied
heads. Of the ten models, Qwen3-1.7B ties its embedding to its output
projection, by the Qwen3 report's own model table, and the other nine do
not. The paper never mentions tying and reports nothing that separates
Qwen3-1.7B from Qwen3-8B. Their shared oddity, near-zero singular values,
comes from near-zero entries of the final RMSNorm weight γ, present in the
untied 8B too, so it is not a tying effect. The practice's
`consensus_note`, "no tied-against-untied comparison in a decoder above
350M", stands.

**[THEORY-063](../theory.d/THEORY-063.md): consistent, and a consequence of a different kind.**
That account places contextual concept directions in the low-variance tail
of the unembedding's second moment. This paper's App. D finds the states
just before the output hold 1.5–6.6× their share of variance in the bottom
band, and §4 finds the leading candidates differ there, which is the same
placement seen from the prediction. Its bases differ: centred and with γ
folded in, against [THEORY-063](../theory.d/THEORY-063.md)'s uncentred moment. The account's
`promote_when` asks for an intervention restricted to the low-variance
subspace beating an unrestricted one. This is not that, so it does not
promote it. It does extend the account's own count of "small end carries
more than its magnitude suggests" results, and it is the first of them on
the unembedding itself and measured on the prediction.

**[SOTA-378](../practices.d/SOTA-378.md) and [THEORY-090](../theory.d/THEORY-090.md): a qualification, not a test.** App. B
shows the logit distance D is, up to V, the squared length of the state
change under [LIT-606](../literature.d/LIT-606.md)'s causal inner product. That metric weights every
vocabulary token equally, and this paper shows that at the final state
it undervalues the directions that decide the prediction, by a factor of
12–38 per unit length at the bottom band. [SOTA-378](../practices.d/SOTA-378.md) is about angles
between concept directions, not about the size of a change, so this does
not test it. It does say the geometry [SOTA-378](../practices.d/SOTA-378.md) recommends is
context-free, and that the prediction's geometry, given locally by the
Fisher term, is not (§7, "Two geometries").

**[SOTA-342](../practices.d/SOTA-342.md): consistent.** That practice reports a sparse autoencoder's
fidelity as downstream loss. This paper's R2 is the same move one step
earlier, and §5.2 cites SAE evaluation by loss as the right direction. It
does not test SAEs.

**What it does not move.** No quantization experiment exists in the
paper, so the low-rank-branch quantization of [SOTA-314](../practices.d/SOTA-314.md) and its account
[THEORY-059](../theory.d/THEORY-059.md) are untouched, and so is any practice of quantizing the head
specially. [SOTA-318](../practices.d/SOTA-318.md) chooses how much rank per matrix, and this paper
truncates only one matrix at three fixed fractions. [SOTA-293](../practices.d/SOTA-293.md)'s
parameter-counting convention is unaffected.

## Limitations

- One site, the final hidden state, at one position per document, on 1,024
  documents. Models up to 8B. No training
- Truncation is without retraining, and only the head is truncated.
  Absolute loss values for the untruncated model and for random truncation
  are not given, so a reader cannot tell what 20% truncation costs in
  absolute terms beyond the differences in App. E.4
- Most headline ratios are plotted rather than tabulated
- The equal-length replacement produces states that may not occur
  naturally (Limitations)
- In the Qwen models, two or three almost-null directions from near-zero γ
  carry 38–43% of the band change's length; the paper reports the result
  with and without them
- The interpretation, editing and similarity implications are untested
  (§5.2)
- Of this note: Figures 1b, 3 and 5–9 were not inspected as images; v1 was
  not compared

## Open questions

- Does the cost of truncating by singular value survive a short retraining
  of the truncated head?
- Does quantizing the head, rather than truncating it, show the same
  ordering? That is the comparison [SOTA-317](../practices.d/SOTA-317.md)'s `promote_when` asks for
- Does a tied head, where the same matrix is also the input embedding,
  organize its small directions differently? The paper's one tied model is
  not separated
- Does the disagreement hold at earlier layers, where further computation
  sits between a state and the logits (§7)?
- Is the training-origin account right: do the top directions carry the
  exclusion of implausible tokens? App. E.3 does not establish it
