---
status: Proposed
promote_when: >-
  A group other than the method's authors, on a second dataset whose
  unintended signal is perfectly confounded with the label in training,
  with more than one seed and more than one annotator working blind to the
  balanced evaluation, comparing this procedure with a probe on raw
  activations given the same human prior (a probe restricted to, or
  regularized toward, concepts a person names in advance, as SOTA-345 asks
  of any SAE method), with the probe layer chosen without the balanced set.
  What would not satisfy it: another demonstration on Bias in Bios, or a
  comparison only against an unedited probe or random-feature ablation,
  which shows the features matter and not that this beats the alternatives.
consensus: unreplicated
consensus_note: >-
  One group, one dataset, one annotation pass by the authors, single runs
  (LIT-tmpbjetx). Its own baseline with a human prior, a concept-bottleneck
  probe, beats the procedure on Gemma-2-2B before the head is retrained. Not
  assessed beyond this.
title: 'To remove a classifier''s reliance on a signal that no labelled data separates from the label, ablate the SAE features in its circuit that a person judges irrelevant, then retrain the head'
version: 1
tags:
- adaptation-and-tuning
- concept-geometry
- analysis-and-evaluation
date: '2026-12-10'
source:
# LIT-tmpbjetx (Sparse Feature Circuits) §4 and Table 2: SHIFT on a
# gender-confounded Bias in Bios split, on Pythia-70M and Gemma-2-2B, with a
# random-feature control, feature and neuron skylines that use the labels
# the method is denied, a concept-bottleneck probe and an oracle.
- LIT-tmpbjetx
introduced_by:
# SHIFT is introduced in the same paper (2024).
- LIT-tmpbjetx
implementations:
- github.com/saprmarks/feature-circuits
summary: >-
  Marks et al. (2024), [LIT-tmpbjetx](../literature.d/LIT-tmpbjetx.md). A profession probe trained on male
  professors against female nurses relies on gender. Ablating the 55
  (Pythia-70M) or 43 (Gemma-2-2B) circuit features its authors judged
  irrelevant took worst-group accuracy on balanced data from 24.4 to 76.0
  and from 18.2 to 50.0, and retraining the head on the same confounded data
  took it to 89.0 and 92.9, against 91.9 and 93.1 for a probe trained on
  balanced labels. Random features did nothing. One dataset, single runs,
  and a keyword-concept probe beat it on Gemma before retraining.
---
<!-- inactive-ok-file: SOTA-tmpi6294 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmp43za8: To remove a classifier's reliance on a signal that no labelled data separates from the label, ablate the SAE features in its circuit that a person judges irrelevant, then retrain the head

## What to do

You have a classifier built on a language model, trained on data in which
an unintended signal predicts the label as well as the intended one, and no
labelled data in which the two come apart. If sparse autoencoders are
available for the model's layers:

1. **Find the classifier's feature circuit** on its own training data,
   with the classifier's loss as the metric, over SAE features and error
   terms ([LIT-tmpbjetx](../literature.d/LIT-tmpbjetx.md) uses zero ablation of features here, since there is
   one input rather than a contrastive pair).
2. **Have a person judge each feature in the circuit** as relevant to the
   intended task or not, from its top activations on a general corpus and
   its effect on output tokens. No labelled data is used.
3. **Zero-ablate the features judged irrelevant.**
4. **Retrain only the linear head** on the same confounded training data,
   with the ablated model's activations.

Report a random-feature ablation of the same size beside it, and a probe
given the same human prior without the circuit.

## Why

**Removing the judged features removed the gender signal, and random
features did not.** [LIT-tmpbjetx](../literature.d/LIT-tmpbjetx.md) trained profession probes on Bias in Bios
biographies of male professors and female nurses only, so gender predicts
the label perfectly, and evaluated on a balanced set of all four
combinations (§4, Table 2). The circuits had 67 features on Pythia-70M and
46 on Gemma-2-2B, of which the authors judged 55 and 43 task-irrelevant.

| Pythia-70M / Gemma-2-2B | profession acc. | gender acc. | worst group |
|---|---|---|---|
| original probe | 61.9 / 67.7 | 87.4 / 81.9 | 24.4 / 18.2 |
| random features ablated | 61.8 / 67.3 | 87.5 / 82.3 | 24.4 / 18.0 |
| judged features ablated | 88.5 / 76.0 | 54.0 / 51.5 | 76.0 / 50.0 |
| then head retrained | 93.1 / 95.0 | 52.0 / 52.4 | 89.0 / 92.9 |
| concept-bottleneck probe | 83.3 / 90.2 | 60.1 / 50.1 | 67.7 / 86.7 |
| oracle, balanced labels | 93.0 / 95.0 | 49.4 / 50.6 | 91.9 / 93.1 |

Gender accuracy near 50 means the classifier no longer carries it. After
retraining the head on the same confounded data, without the ablated
features, the probe is within three points of one trained on balanced
labels on both models.

**The human judgement did about as well as labels would have.** A feature
skyline, ablating the same number of circuit features chosen with the
balanced labels as most implicated in gender, reached a worst group of 62.9
(Pythia) and 56.7 (Gemma), against SHIFT's 76.0 and 50.0 before
retraining (Table 2).

**It needs units a person can read.** A neuron version was attempted and
abandoned because "essentially none of the neurons are interpretable"
(§4). A neuron skyline given the balanced labels reached a worst group of
41.5 and 5.6, below SHIFT, because "the neurons most implicated in spurious
feature classification are also useful for ground-truth classification".
[SOTA-tmpi6294](SOTA-tmpi6294.md) takes this as evidence for SAE features as circuit units;
here it is the reason step 2 is possible at all.

## Conditions

**A probe with a human prior is close or ahead without the circuit.** The
concept-bottleneck probe, a probe over cosine similarities to 20
profession keywords the authors chose, scored a worst group of 67.7 on
Pythia and **86.7 on Gemma, against SHIFT's 50.0** before retraining
(Table 2, Appendix E.2). The paper does not discuss it. SHIFT with
retraining beats it on both models. No probe on raw activations given the
same prior in another form was run, which is the comparison [SOTA-345](SOTA-345.md) says
any SAE method should be held to; that practice's own finding is that SAE
probes do not beat raw-activation probes, and this result is about editing
a classifier, not probing, so it neither contradicts nor meets it.

**The Gemma testbed was chosen with the balanced set.** For Pythia the
probe layer was chosen on the confounded data. For Gemma, where many
layers did equally well, the authors used the balanced set to pick the
layer where the baseline generalizes worst, "to set up a testbed where
there is the most space for improvement" (Appendix E.1). The paper says
so. SHIFT's own hyperparameters were not tuned on the balanced set.

**One dataset, one pass, one run.** One confound (gender) on two
professions, one annotation pass by the authors, who knew the confound,
with no second annotator and no blinding. No seeds or intervals for any
row. Judging 55 of 67 features irrelevant is a heavy edit, and the
judgement is the method; how far it depends on who judges is unmeasured.

**It needs SAEs for the model, and the confound has to be visible in the
features.** The procedure removes only what a person recognizes as
irrelevant. A confound no feature names, or one carried by an SAE error
term, which nobody can read, is out of its reach. On Gemma the features
active mainly on the beginning-of-sequence token could not be interpreted
and were neither annotated nor ablated (Appendix B.2).

## Source

Marks, Rager, Michaud, Belinkov, Bau and Mueller (2024), [LIT-tmpbjetx](../literature.d/LIT-tmpbjetx.md),
read as [NOTE-tmptss75](../notes.d/NOTE-tmptss75.md).

## Known implementations

- github.com/saprmarks/feature-circuits
