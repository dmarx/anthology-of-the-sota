---
status: Active
title: 'Sparse Feature Circuits: Discovering and Editing Interpretable Causal Graphs in Language Models'
version: 1
tags:
- analysis-and-evaluation
- concept-geometry
- adaptation-and-tuning
date: '2026-12-09'
published: '2024-03-28'
arxiv: '2403.19647'
first_author: 'Marks'
keywords:
- 'sparse-feature-circuits'
- 'sparse-autoencoder'
- 'circuit-discovery'
- 'attribution-patching'
- 'integrated-gradients'
- 'indirect-effect'
- 'sae-error-nodes'
- 'faithfulness-and-completeness'
- 'subject-verb-agreement'
- 'spurious-correlation-removal'
- 'shift'
- 'bias-in-bios'
- 'behavior-clustering'
- 'pythia-70m'
- 'gemma-scope'
implementations:
- github.com/saprmarks/feature-circuits
summary: >-
  Marks, Rager, Michaud, Belinkov, Bau and Mueller (ICLR 2025),
  [ARXIV-2403.19647](https://arxiv.org/abs/2403.19647). Circuits whose nodes are sparse-autoencoder features and
  SAE error terms, found by linear approximations to activation patching
  (attribution patching, and integrated gradients where it underestimates).
  On Pythia-70M and Gemma-2-2B subject-verb agreement, about 100 and 500
  circuit nodes explain most of the behaviour where about 1,500 and 50,000
  neurons explain half, but each SAE error node counts as one node there.
  The circuits interpreted in detail explain 21% of it. SHIFT, ablating the
  features an annotator judges spurious, takes worst-group accuracy on a
  gender-confounded Bias in Bios split from 24.4 to 76.0 (Pythia) and 18.2
  to 50.0 (Gemma), and to 89.0 and 92.9 after retraining the probe head.
  One dataset, single runs, no error bars.
---
<!-- inactive-ok-file: SOTA-342, SOTA-461, SOTA-tmp43za8, SOTA-tmpgnxjk, SOTA-tmpi6294, SOTA-tmpj7z8l, SOTA-tmpx9tka — Deferred/Proposed; cited as related work, its status noted where it bears -->

# LIT-tmpbjetx: Sparse Feature Circuits: Discovering and Editing Interpretable Causal Graphs in Language Models

Marks, Rager, Michaud, Belinkov, Bau and Mueller (2024), Northeastern,
MIT, Technion and independent — [ARXIV-2403.19647](https://arxiv.org/abs/2403.19647), submitted 28 March 2024,
ICLR 2025. Read at v3 (27 March 2025); earlier versions were not
compared. Code, data and the Pythia SAEs are released.

## Key takeaways

- **The unit and the graph** (§2, §3.1): each submodule's activation is
  written as an SAE reconstruction plus an error term, x = Σ fᵢ(x)vᵢ + b +
  ε(x). The feature activations fᵢ and the error ε become nodes of the
  computation graph at each token position. A node's importance is its
  indirect effect on a metric, such as the log-probability difference
  between "is" and "are", when it is patched from a clean to a contrastive
  input or zero-ablated. Edges are scored the same way with intermediate
  nodes held fixed. Nodes and edges above thresholds T_N and T_E form the
  circuit
- **Linear approximations, checked against exact patching** (§3.1,
  Appendix H): attribution patching (one backward pass) is accurate for
  most SAE features and errors but underestimates the layer-0 MLP and
  early residual stream. Integrated gradients with N = 10 steps fixes that
  and is what the experiments use. The check is a scatter plot on 30
  inputs from one task on Pythia-70M, with no number attached
- **SAEs** (§2, Appendix B): their own Pythia-70M suite, 64× expansion
  (32,768 features), L1 penalty, about 2B tokens of the Pile, one SAE per
  site. For Gemma-2-2B, the public Gemma Scope JumpReLU SAEs at width
  16,384 and L0 near 100. SAE training is declared out of scope
- **Subject-verb agreement** (§3.2, Figure 3): feature circuits on held-out
  pairs, scored by faithfulness (share of the full model's metric
  recovered, with everything outside the circuit mean-ablated) and
  completeness (faithfulness of the complement). "The majority of
  performance" is explained by about 100 nodes in Pythia-70M and 500 in
  Gemma-2-2B. About 1,500 and 50,000 neurons are needed to explain half.
  Removing the residual-stream SAE error nodes "severely disrupts the
  model". Faithfulness is computed over the last two thirds of the circuit
  only, because early layers are token-specific
- **The circuits read in detail are small** (§3.3, Appendix C.1): 86
  nodes in Pythia and 223 in Gemma for agreement across a relative clause,
  both at faithfulness 0.21. Both show two pathways: subject-number
  features that promote matching verbs directly, and a route that carries
  number to the end of the clause through PP/RC boundary features. The
  relative-clause and prepositional-phrase circuits share over 85% of
  their features. Thresholds were chosen by hand to keep annotation
  manageable
- **Interpretability ratings** (Appendix F, Table 7, Pythia only):
  crowdworkers from an alignment Slack channel rated, on 0–100, random
  neurons 32.6, random features 52.8, the top 30 agreement-circuit features
  62.3 and the top 30 Bias in Bios features 81.5. The number of raters and
  any test behind "significantly" are not reported
- **SHIFT** (§4, Table 2): a probe trained on male professors against
  female nurses, so gender predicts the label perfectly. The circuit has 67
  features (Pythia) and 46 (Gemma). The authors judged 55 and 43 of them
  task-irrelevant and zero-ablated them. Profession accuracy on the
  balanced set goes 61.9 → 88.5 (Pythia) and 67.7 → 76.0 (Gemma), and
  93.1 and 95.0 once the linear head is retrained on the ambiguous set.
  The oracle trained on balanced labels gets 93.0 and 95.0. Ablating the
  same number of random features does nothing (61.8 and 67.3). Ablating
  the neurons most implicated in gender, chosen with balanced labels, does
  much less (75.5 and 65.1)
- **The baseline that matches it** (Table 2): Concept Bottleneck Probing,
  a probe over cosine similarities to 20 hand-chosen profession keywords,
  scores 83.3 and 90.2. On Gemma it beats SHIFT before retraining, worst
  group 86.7 against 50.0. The text does not discuss this
- **Unsupervised circuits** (§5, Appendix G): next-token contexts from the
  Pile that Pythia-70M predicts confidently are clustered (spectral on
  8,192 samples, or k-means on random projections of parameter gradients
  for 100,000). Each cluster gets a zero-ablation circuit. Thousands are
  published, unlabeled. Two are annotated, and each turns out to be two
  mechanisms. The authors call evaluating these circuits "an important
  open problem"

## Standing in the anthology

**Filed as the method paper for circuits over SAE features, and as the
first circuit-discovery paper in the record.** The record held SAE training
and evaluation ([LIT-571](LIT-571.md)), the case against SAE probes ([LIT-568](LIT-568.md)), SAE seed
instability ([LIT-863](LIT-863.md)), the identifiability result for circuits ([LIT-504](LIT-504.md))
and a survey ([LIT-862](LIT-862.md)), but no paper that builds a causal graph over SAE
features. Read in full: [NOTE-tmptss75](../notes.d/NOTE-tmptss75.md).

**A demonstration, not a controlled result** ([DP-010](../../docs/design-principles.md#dp-10)). The abstract says
the circuits "enable detailed understanding". The circuits that were
understood in detail recover 21% of the behaviour, and faithfulness is
measured with the first third of each circuit left out. The 100-against-1,500
node comparison counts SAE error nodes as single nodes. Each error node is
a full d_model vector, and the paper says the comparison with neurons is
not fair for that reason. Its error-free curves are in Figure 3 and were
not read. The classifier result is one dataset, one annotation pass by the
authors, one run per arm. On Gemma the probing layer was chosen with the
balanced test distribution, as the layer where the baseline generalized
worst (Appendix E.1). The paper says so, and it sets up the headroom SHIFT
then fills.

**What it shows that the record did not have.** On this one task, features
an annotator could label were usable for an edit where neurons were not.
Random features had no effect, and neurons chosen with labels the method
was not allowed did worse. That is a downstream task where SAE features
beat a neuron baseline. [SOTA-345](../practices.d/SOTA-345.md) explicitly leaves this kind of task open
("circuit analysis, steering or unlearning"). The paper does not compare
against a probe on raw activations given the same human prior. CBP is the
nearest such baseline, and it was close on Pythia and ahead on Gemma
before retraining.

**What it is evidence for elsewhere.** Its own SAE tables (Appendix B.1)
report fidelity as percent of cross-entropy recovered against zero
ablation, 88–99% across sites, next to absolute CE increases up to 0.58
nats. That is the reporting [SOTA-342](../practices.d/SOTA-342.md) advises against, and the tables
illustrate why. Its narratives rest on single latents from one SAE per
site, the case [SOTA-461](../practices.d/SOTA-461.md) was written for. Its circuits are presented as the
mechanism without alternatives counted, the case [SOTA-310](../practices.d/SOTA-310.md) addresses. The
reading note says how each is affected.

[SOTA-tmpi6294](../practices.d/SOTA-tmpi6294.md) takes from it the choice of SAE features over neurons as circuit units, and from Figure 3's error-free curves the instruction to report faithfulness without the error nodes, because without them the feature circuits are no more faithful than neuron circuits. [SOTA-tmpgnxjk](../practices.d/SOTA-tmpgnxjk.md) cites its faithfulness and complement-ablation completeness as IOI's criteria carried to feature circuits, and its completeness as the single knockout set K = C, with no search and no minimality test.

[SOTA-tmpj7z8l](../practices.d/SOTA-tmpj7z8l.md) cites its faithfulness ablation as a second group mean-ablating, over the task's own inputs rather than IOI's task-free distribution, which is why that practice asks for the distribution to be named. [SOTA-tmpx9tka](../practices.d/SOTA-tmpx9tka.md) takes its edge weights (Appendix A.1) as path patching linearised, and its Appendix H check, attribution patching underestimating the layer-0 MLP and early residual stream on 30 inputs, as the reason to test the approximation against exact patching. [SOTA-tmp43za8](../practices.d/SOTA-tmp43za8.md) files SHIFT (§4, Table 2) as an instruction of its own, with the concept-bottleneck probe that beat it on Gemma before retraining as its main condition.
