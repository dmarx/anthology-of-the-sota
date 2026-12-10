---
status: Proposed
promote_when: >-
  A method that judges a change to the final hidden state by its size (an
  interpretability ranking of components by logit distance, a concept
  erasure or edit that takes a small change of the state as its safeguard,
  a representation-similarity score) re-evaluated by a second group under
  both measures, showing that the per-document KL or loss change reorders
  its components or reverses a verdict the distance gave. What would not
  satisfy it: another demonstration that logit distance and KL disagree
  along the unembedding's bottom band, which is the source's own result and
  is already strong, or an argument from the Fisher metric. The question
  open is whether the disagreement changes a conclusion anyone draws.
consensus: unreplicated
consensus_note: >-
  One author (LIT-tmpqo55l), with a prespecified protocol and an
  independent recomputation, on ten models up to 8B. The move it argues for
  is older and made elsewhere: sparse-autoencoder fidelity is already
  judged by downstream loss rather than reconstruction error (LIT-571,
  SOTA-342), and the tuned lens ranks directions by the KL their removal
  causes (LIT-569). Nobody has re-evaluated an interpretation, editing or
  similarity method under the two measures, which the source says itself.
title: 'Judge an intervention on the final hidden state by the prediction change it causes, per document and with its distribution, not by how far it moves the state or the logits'
version: 1
tags:
- analysis-and-evaluation
- concept-geometry
date: '2026-12-10'
source:
# LIT-tmpqo55l holds the whole case: at equal length, changes along the
# unembedding's smallest singular directions move the logits 0.1–0.3× as far
# as random changes and the prediction several times as much, in ten models;
# and the per-document distribution shows the average carried by a tenth of
# documents. Both halves of the instruction come from that one experiment.
- LIT-tmpqo55l
introduced_by:
# Stated as an implication in the source's §5.2 ("measuring the effect on
# the prediction, for example by the KL divergence or the loss change
# document by document, would register what distance misses"). The general
# preference for downstream measures is older (LIT-571 for SAEs), but the
# instruction for the final state, with the reason, is this paper's.
- LIT-tmpqo55l
implementations: []
summary: >-
  Xu (2026), [LIT-tmpqo55l](../literature.d/LIT-tmpqo55l.md): a change to the final hidden state along the 5%
  of directions the unembedding amplifies least moves the logits about
  0.1–0.3× as far as a random change of the same length and changes the
  prediction about 3.5–9× as much, in ten models from Pythia-70M to
  Llama-3.1-8B. A distance in state or logit space ranks such a change below
  harmless ones. The average is carried by a tail: the median document's
  loss excess is −0.13 to 0.02 nats. One author, no method re-evaluated.
---
<!-- inactive-ok-file: SOTA-342 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpphisn: Judge an intervention on the final hidden state by the prediction change it causes, per document and with its distribution, not by how far it moves the state or the logits

## What to do

When you change a model's final hidden state (an ablation, a projection, an
edit, a concept erasure, a truncation of the output head) and need to say how
much the change matters:

1. **Measure what it does to the prediction.** Report the KL divergence from
   the unchanged next-token distribution to the changed one, or the change in
   the loss on the observed token. Do not let the length of the change in the
   state, or the distance it moves the logits, stand for its effect.
2. **Compare with a reference of equal length.** A change that matters "more
   than random" should beat random changes rescaled to its own length,
   document by document, so a larger effect cannot come from a larger change.
3. **Report the per-document distribution, not only the mean.** Give the
   median and the share of documents in which the change beats its
   reference, and say how much of the total the most affected tenth carries.

## Why

**Distance and prediction disagree, and they disagree most where a distance
says least.** [LIT-tmpqo55l](../literature.d/LIT-tmpqo55l.md) replaced the component of the final hidden state
lying in the unembedding's bottom 5% of singular directions with its
calibration mean, in ten base models (seven Pythia from 70M to 6.9B,
Llama-3.1-8B, Qwen3-1.7B and 8B) on 1,024 OpenWebText documents at the 128th
token, against eight random subspaces of equal rank rescaled document by
document to the same length. The band's change moved the logits about
0.1–0.3× as far as the random changes and changed the prediction about
3.5–9× as much (its Figure 2a, read from the figure, so approximate), in
every model. Per unit of logit distance the band was 12–38× random (App.
E.1). The comparison was fixed in a dated protocol before the outcome was
read, with Bonferroni-adjusted bootstrap intervals over documents, and it
held at three positions, on code and in two instruction-tuned models: 56 of
56 cells per unit of logit distance, and 55 of 56 at equal length, the
exception being Qwen3-8B at the eighth code token (§3.3, Table 2).

**A distance cannot see why.** The logit distance counts every vocabulary
token equally. The KL, to second order, weights each pair of tokens by the
product of their probabilities, so it is dominated by the two most probable
candidates, and [LIT-tmpqo55l](../literature.d/LIT-tmpqo55l.md) found those two differ disproportionately along
the bottom band: the share of their unembedding difference lying there is
1.29–1.59× that of a frequency-matched pair (§4). A ranking by distance
therefore places changes that decide between the leading candidates below
random changes that matter less (§3.1). The effect vanishes as the prediction
flattens: the KL ratio is 3.6–10.4 at temperature 0.5 and 0.09–0.30 at
temperature 8, where it meets the distance ratio, as it must (§4.3). The same
paper's top-1 result says the same thing in a reader's terms: the band's
change replaced the most probable token in 25–48% of documents against
10–29% for random changes (App. E.2).

**The mean is a tail, so the distribution is part of the result.** In the
same experiment the band beat its references per unit of logit distance in
83–93% of documents, but its total prediction change was larger in only
47–68%. The per-document loss excess had a median of −0.13 to 0.02 nats in
every model, and the tenth of documents with the largest excess carried
63–115% of the summed excess (above 100% because the rest summed to a
negative; App. E.2). "Several times random on average" and "about zero for
the median document" are both true of one intervention, and only the
distribution shows it. The tail is identifiable: low-entropy documents whose
two leading candidates differ along the band (§4.1).

This is the move [SOTA-342](SOTA-342.md) already makes for sparse autoencoders, on
[LIT-571](../literature.d/LIT-571.md)'s evidence that reconstruction error understates differences that
matter to the model. This practice makes the same move for any change at the
final state, with a measured reason why distance fails there.

## Conditions

**One site, measured.** Every result is at the final hidden state, after the
last block, with the final normalization's scale held fixed (recomputing it
was checked as a robustness variant). Whether distance and prediction
disagree the same way at earlier layers, where further computation sits
between a state and the logits, is open (§7). The instruction for earlier
layers is the same in spirit and unmeasured.

**What is untested is the consequence.** [LIT-tmpqo55l](../literature.d/LIT-tmpqo55l.md) argues that
interpretability rankings by logit distance, editing methods that take a
small state change as their safeguard, and similarity measures such as
linear CKA undervalue these directions, and says the implications "are not
tested on the methods themselves" (§5.2, Limitations). No method is shown to
reach a different conclusion. That is what `promote_when` asks for.

**"Disproportionate" is per unit of distance, not in total.** Removing the
top band's component raised the loss by 0.96–1.75 nats against 0.17–1.23 for
the bottom band, more in nine of ten models (App. E.2). A large change
matters in total; the instruction is to measure both, not to look only at
the small directions.

**Equal-length controls are artificial.** Random changes rescaled to a
band's length "need not produce states that occur naturally" (Limitations).
Models to 8B, 128-token contexts, no chat template on the instruction-tuned
models, no training anywhere. The interventions are deterministic, so the
uncertainty is over documents only.

## Source

Xu (2026), [LIT-tmpqo55l](../literature.d/LIT-tmpqo55l.md), read as [NOTE-tmpoewuq](../notes.d/NOTE-tmpoewuq.md).

## Known implementations

-
