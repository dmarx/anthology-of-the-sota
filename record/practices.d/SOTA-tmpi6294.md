---
status: Proposed
promote_when: >-
  A second group building circuits over SAE features and over neurons for
  the same behaviours, on a model other than Pythia-70M and Gemma-2-2B, and
  comparing them at a matched budget in which each error node is priced at
  its dimension or left out, so that the interpretable part of the feature
  circuit is compared with the neuron circuit on equal terms. With it, an
  interpretability rating of the two kinds of unit by raters whose number
  is reported and who do not know which kind they are rating, and more than
  one SAE seed per site. What would not satisfy it: another paper that
  builds feature circuits and narrates them, which is adoption (DP-005); or
  faithfulness curves that count each SAE error vector as one node, which
  is the comparison already held and the one its authors call unfair.
consensus: unreplicated
consensus_note: >-
  One group's comparison of feature circuits with neuron circuits
  (LIT-tmpbjetx). That SAE features are rated more interpretable than
  neurons is the paper's replication of Bricken et al. (2023), which is not
  held, and it is a claim about units rather than circuits. Circuits over
  SAE features have since been widely built, which is adoption and has not
  been assessed here.
title: 'Prefer sparse-autoencoder features to neurons as circuit units when the units must be read, keep each SAE''s error term as a node, and report faithfulness without the error nodes'
version: 1
tags:
- analysis-and-evaluation
- concept-geometry
date: '2026-12-10'
source:
# LIT-tmpbjetx (Sparse Feature Circuits) holds the only comparison: feature
# circuits against neuron circuits found by the same method on the same
# four agreement tasks (Figure 3, with and without error nodes), human
# ratings of the two kinds of unit (Table 7), and a downstream edit where
# neurons could not be used (Table 2).
- LIT-tmpbjetx
introduced_by:
# Circuits over SAE features with the error term as a node are this
# paper's. SAE features as units of analysis come from Cunningham et al.
# (2024) and Bricken et al. (2023), neither of which is held.
- LIT-tmpbjetx
implementations:
- github.com/saprmarks/feature-circuits
summary: >-
  Marks et al. (2024), [LIT-tmpbjetx](../literature.d/LIT-tmpbjetx.md). Pythia-70M raters scored SAE features
  52.8 and neurons 32.6 out of 100, and circuit features 62.3 against
  circuit neurons 30.2. With error nodes counted one each, feature circuits
  of about 100 (Pythia) and 500 (Gemma-2-2B) nodes explain most of
  subject-verb agreement where neuron circuits need about 1,500 and 50,000
  for half. With every error node removed the feature circuit explains
  about a quarter on Pythia, less than a neuron circuit of 1,700 nodes, and
  almost nothing on Gemma. The readable part is not the faithful part. One
  group, single runs.
---
<!-- inactive-ok-file: SOTA-342, SOTA-461, SOTA-tmp43za8 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpi6294: Prefer sparse-autoencoder features to neurons as circuit units when the units must be read, keep each SAE's error term as a node, and report faithfulness without the error nodes

## What to do

When you are about to find a circuit for a behaviour and need to say what
its units mean, for a mechanism you will describe or an edit a person will
choose:

1. **Use SAE features as the nodes, not neurons.** Splice an SAE into each
   site as x = Σ fᵢ(x)vᵢ + b + ε(x), so each feature at each position is a
   node you can patch.
2. **Keep the error term ε(x) at every site as a node of its own.** It is
   what makes the graph account for the whole model. Do not drop it to make
   the circuit look clean.
3. **Report faithfulness three ways**: with all error nodes, with the
   attention and MLP error nodes removed, and with every error node removed.
   The last is the faithfulness of the part you can read.
4. **Count error nodes separately** in any node budget, or price each at its
   dimension. Do not compare a node count that includes them with a neuron
   count.

## Why

**The units are easier to read.** [LIT-tmpbjetx](../literature.d/LIT-tmpbjetx.md) had raters score units of
Pythia-70M on a 0–100 scale, from their top activations, their effects on
output tokens and example contexts (Appendix F, Table 7). Random SAE features
scored 52.8 against 32.6 for random neurons. The top 30 features of the
across-relative-clause agreement circuit scored 62.3 against 30.2 for the
top 30 neurons of the matching neuron circuit, and the top 30 Bias in Bios
features 81.5 against 36.0. The paper calls the difference significant
without reporting a test, the number of raters or the spread.

**Being able to read them is what made the edit possible.** For SHIFT,
[LIT-tmpbjetx](../literature.d/LIT-tmpbjetx.md) tried the same procedure with neurons and gave it up: "essentially
none of the neurons are interpretable, making it difficult to tell if they
ought to be ablated" (§4). It substituted a neuron skyline that picked
neurons with the balanced labels the method is denied. Worst-group accuracy
after ablation was 41.5 on Pythia and 5.6 on Gemma for that skyline, against
76.0 and 50.0 for SHIFT with human-judged features (Table 2). That is one
dataset, one annotation pass by the authors and one run per arm. A
concept-bottleneck probe without any circuit reached 67.7 and 86.7, beating
SHIFT on Gemma until the head was retrained.

**Counted the paper's way, feature circuits are far smaller.** Faithfulness
is the share of the full model's logit difference recovered with everything
outside the circuit mean-ablated, on held-out pairs, averaged over four
agreement structures, over the last two thirds of the model only (§3.2).
[LIT-tmpbjetx](../literature.d/LIT-tmpbjetx.md) reports that about 100 nodes in Pythia-70M and 500 in Gemma-2-2B
explain "the majority of performance", where about 1,500 and 50,000 neurons
explain half. Completeness points the same way: ablating a few dozen feature nodes
(Pythia) or a few hundred (Gemma) removes the behaviour even with every
error node left in, where it takes hundreds of neurons on Pythia and
thousands on Gemma.

**Without the error nodes, the advantage is gone.** The paper says the
count above is unfair, because each error node is a full d_model vector,
and plots the error-free curves in Figure 3 without giving numbers. Read
from that figure (bold averages; values approximate):

| circuit | Pythia-70M, 500 nodes | Pythia-70M, 1,700 nodes | Gemma-2-2B, 5k nodes | Gemma-2-2B, 28k nodes |
|---|---|---|---|---|
| features with all error nodes | 0.87 | 0.96 | 0.80 | 0.97 |
| features with residual error nodes only | 0.64 | 0.78 | 0.70 | 0.87 |
| features with no error nodes | 0.19 | 0.26 | about 0 | about 0 |
| neurons | 0.15 | 0.53 | 0.02 | 0.27 |

On Pythia the error-free feature circuit is ahead of the neuron circuit below
about 650 nodes and behind it above. On Gemma it explains almost nothing at
any size shown, while the neuron circuit climbs to about 0.3 at 30k. The
paper's text says only that removing the residual-stream error nodes
"severely disrupts the model and curtails its maximum performance". So the
faithful circuits are faithful mostly through the residual error nodes,
which are uninterpretable by construction. The readable units are better
units to read, and they are not, on this evidence, a more faithful account
than neurons. That is why step 3 is part of the instruction and not an
optional extra: without it a reader cannot tell how much of a circuit's
faithfulness is carried by the units the write-up describes.

**The interpreted circuits are partial.** The two circuits [LIT-tmpbjetx](../literature.d/LIT-tmpbjetx.md)
annotated by hand, for agreement across a relative clause, have 86 nodes
(Pythia) and 223 (Gemma) and a faithfulness of 0.21 each, with thresholds
chosen to keep annotation manageable (§3.3, Appendix C.1).

## Conditions

**Two small models, one family of tasks.** Pythia-70M and Gemma-2-2B, four
subject-verb agreement structures with templated contrastive pairs. The
unsupervised circuits of §5 are not evaluated for faithfulness at all.

**Attention heads were not compared.** The paper motivates SAE features
against "attention heads or neurons", but every comparison is with neurons.
Nothing here says feature circuits beat head-level circuits.

**The human ratings are thin.** Pythia only. Raters were recruited from an
alignment Slack channel, and the paper says that selection "certainly
influenced our results". Their number, any blinding and any test are not
reported. For Gemma the paper defers to the Gemma Scope report, which is not
held.

**The error-free figures are read off a plot.** They are averages of four
structures, each a single run, and the reading is approximate to about
±0.03. How the node axis counts a circuit whose error nodes were removed is
not stated.

**Faithfulness skips the first third of the model**, where the train and test
pairs differ in tokens, so early-layer units are unevaluated.

**One SAE per site, one seed.** A circuit is a circuit of those
dictionaries. If the write-up names particular features, [SOTA-461](SOTA-461.md)'s check
applies: [LIT-863](../literature.d/LIT-863.md) found only 30–42% of latents recur across seeds.

**A faithful circuit is one admissible explanation.** [SOTA-310](SOTA-310.md) applies to
feature circuits as to any other, and the paper enumerates no alternatives.

**Fidelity of the SAEs bounds the result.** The Pythia SAEs report 88–99%
"loss recovered" against zero ablation beside increases of up to 0.58 nats,
which is the reporting [SOTA-342](SOTA-342.md) advises against. The size of ε is what
step 3 makes visible.

**This is not a case for SAE probes.** [SOTA-345](SOTA-345.md) holds that for probing, raw
activations do as well. This practice is about circuit units, which that
practice leaves open.

The SHIFT edit this practice cites as evidence that features can be read is filed as an instruction in [SOTA-tmp43za8](SOTA-tmp43za8.md), where the concept-bottleneck probe that beat it on Gemma before retraining is the main condition.

## Source

Marks, Rager, Michaud, Belinkov, Bau and Mueller (2024), [LIT-tmpbjetx](../literature.d/LIT-tmpbjetx.md) — Sparse
Feature Circuits. Read as [NOTE-tmptss75](../notes.d/NOTE-tmptss75.md).

## Known implementations

- github.com/saprmarks/feature-circuits
