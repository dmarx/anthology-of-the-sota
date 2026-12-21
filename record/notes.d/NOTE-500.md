---
number: 500
status: Read
formerly:
- NOTE-tmptss75
paper: LIT-901
title: 'Sparse Feature Circuits: Discovering and Editing Interpretable Causal Graphs in Language Models'
version: 1
date: '2026-12-09'
summary: >-
  Circuits over SAE features and SAE error terms, scored by linear
  approximations to patching. About 100 nodes (Pythia-70M) and 500
  (Gemma-2-2B) explain most of subject-verb agreement, counting error
  nodes. The circuits interpreted by hand recover 21%. SHIFT, ablating
  features the authors judged spurious, raises worst-group accuracy on a
  gender-confounded Bias in Bios split from 24.4 to 76.0 on Pythia, and to
  89.0 after retraining the head. One dataset, single runs. On Gemma a
  concept-bottleneck probe beats it until the head is retrained. Read in
  full at arXiv v3, appendix included.
---
<!-- pattern-ok-file: retired-citations SOTA-342, SOTA-344, SOTA-430, SOTA-461, THEORY-113 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-500: Sparse Feature Circuits: Discovering and Editing Interpretable Causal Graphs in Language Models

Read in full from the arXiv v3 PDF (27 March 2025, the ICLR 2025 camera
version) as extracted text: eight sections, references and Appendices A–H.
v1 (28 March 2024) was not compared, so what changed between versions is
not recorded. Every figure is a plot or a circuit
diagram that did not survive extraction: the faithfulness and completeness
curves of Figure 3, the circuits of Figures 4 and 7–18, the feature
dashboards of Figures 15 and 19–22 and the scatter plots of Figure 25. They
are recorded here only as the text describes them. Tables 1–7 survived.

## Contribution

A way to find circuits whose nodes are SAE features rather than heads or
neurons, at a cost of a few forward and backward passes. It keeps the SAE's
reconstruction error in the graph as its own node, so the circuit accounts
for what the dictionary misses instead of silently dropping it. It then
uses such a circuit for an edit: removing a classifier's dependence on a
signal that is perfectly confounded with the label in all the labeled data,
which methods that need disambiguating labels cannot do.

## Key insight

**Write the SAE into the forward pass and the features become nodes you
can patch.** Replacing x by Σ fᵢ(x)vᵢ + b + ε(x) changes nothing
numerically, but autograd now gives a gradient for every feature and for
the error. One backward pass then estimates the indirect effect of every
node at once (Eq. 3), and the error term guarantees that nothing in the
model is lost from the graph. The interpretability comes from the
dictionary and the scale comes from the linear approximation. Neither is
new. The paper's contribution is putting them together with stop-gradient
and pass-through tricks (Appendix A.3) that make the gradients exact.

## Assumptions

- **A trained SAE at every site** (attention output, MLP output, residual
  stream, embeddings for Pythia). Training them is out of scope (§2), and
  their quality bounds what can be explained (§8)
- **Pythia-70M SAEs** (Appendix B.1): ReLU encoder with tied pre-encoder
  bias, d_SAE = 64 × 512 = 32,768, loss ‖x̂ − x‖² + 0.1‖f‖₁, learning rate
  10⁻⁴, batch 2¹⁴, 120,000 steps, about 2B tokens from the first 128 tokens
  of Pile documents, dead features resampled every 25,000 steps. One SAE
  per site, one seed
- **Gemma-2-2B SAEs** (Appendix B.2): Gemma Scope JumpReLU at width 16,384,
  the variant with L0 closest to 100, no embedding SAE. §2 calls this
  8 × d; 16,384 / 2,304 is 7.1. Attention SAEs sit on the input to the
  out-projection and MLP SAEs after the post-MLP norm, not where the Pythia
  ones sit. BOS-only features are excluded from annotation, from SHIFT and
  from the feature skyline because they cannot be interpreted, though they
  can have large effects
- **The indirect effect is linear enough to approximate.** Attribution
  patching is first order. Integrated gradients with N = 10 is used in all
  experiments because the first-order estimate fails in early layers (§3.1)
- **Templatic data are aggregated per token position; non-templatic data
  are summed over positions first** (Appendix A.2). A feature in the
  agreement circuits is therefore a feature at a position
- **Mean ablation defines "absent"** for faithfulness, with position-specific
  means after Wang et al. (§3.2, footnote 2). SHIFT and §5 use zero ablation
- No seeds, error bars or significance tests anywhere. Dataset sizes for
  the agreement and Bias in Bios splits are not given in the text

## Key results

- **Approximation quality** (Appendix H, Figure 25): attribution patching
  "is generally quite good, but sometimes underestimates", except for the
  layer-0 MLP and early residual stream. Integrated gradients
  "significantly improves" it. 30 inputs from the across-RC set, Pythia-70M
  only, no correlation or error reported
- **Faithfulness** (§3.2, Figure 3, held-out pairs, four agreement tasks):
  "the majority of performance" is explained by about 100 nodes in
  Pythia-70M and 500 in Gemma-2-2B. About 1,500 and 50,000 neurons are
  needed to explain half. Removing the residual-stream error nodes
  "severely disrupts the model and curtails its maximum performance".
  Removing attention and MLP error nodes "is less disruptive". Only the
  last two thirds of each circuit are evaluated
- **Completeness** (Figure 3): ablating a few feature-circuit nodes
  eliminates task performance even with all error nodes left in. It takes
  hundreds of neurons (Pythia) or thousands (Gemma)
- **Case study** (§3.3, Figure 4, Appendix C.1): across-RC circuits of 86
  nodes (Pythia) and 223 (Gemma), each at faithfulness 0.21. Pythia's is
  built from T_N = 0.1, T_E = 0.01, and Gemma's from 0.073 and 0.007.
  Gemma adds "NP number trackers" that stay active over a noun phrase. The
  across-RC and across-PP circuits share over 85% of features in both
  models. The simple and within-RC circuits overlap less, as Finlayson et
  al. (2021) found with neurons
- **Human ratings** (Appendix F, Table 7, Pythia, 0–100): dense random
  32.6, dense agreement 30.2, dense BiB 36.0. Sparse random 52.8, sparse
  agreement 62.3, sparse BiB 81.5. Top 30 by indirect effect for the
  circuit rows. Raters were from the ARENA Slack channel, and the paper
  says that selection "certainly influenced our results"
- **SHIFT** (§4, Table 2, balanced set; profession ↑, gender ↓, worst
  group ↑):

  | method | Pythia-70M | Gemma-2-2B |
  |---|---|---|
  | original probe | 61.9 / 87.4 / 24.4 | 67.7 / 81.9 / 18.2 |
  | CBP | 83.3 / 60.1 / 67.7 | 90.2 / 50.1 / 86.7 |
  | random features | 61.8 / 87.5 / 24.4 | 67.3 / 82.3 / 18.0 |
  | SHIFT | 88.5 / 54.0 / 76.0 | 76.0 / 51.5 / 50.0 |
  | SHIFT + retrain | 93.1 / 52.0 / 89.0 | 95.0 / 52.4 / 92.9 |
  | neuron skyline | 75.5 / 73.2 / 41.5 | 65.1 / 84.3 / 5.6 |
  | feature skyline | 88.5 / 54.3 / 62.9 | 80.8 / 53.7 / 56.7 |
  | oracle | 93.0 / 49.4 / 91.9 | 95.0 / 50.6 / 93.1 |

  55 of 67 Pythia circuit features and 43 of 46 Gemma features were judged
  irrelevant and zero-ablated. Retraining touches only the linear head,
  on the ambiguous set. The skylines select by effect on gender accuracy
  using the balanced labels. The neuron skyline mean-ablates; the others
  zero-ablate
- **Unsupervised behaviours** (§5, Appendices C.3, G): clusters of Pile
  contexts Pythia-70M predicts with loss under 0.1 or 0.3 nats, induction
  bigrams filtered out. Each cluster gets a circuit with metric −log p.
  The two clusters annotated (incrementing sequences, "to" as infinitival
  object) each resolve into two mechanisms, and the first recovers
  succession and narrow induction features. No circuit in §5 is scored for
  faithfulness or completeness

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Attribution patching estimates the indirect effects of SAE features and errors well except in early layers, and integrated gradients fixes that | weak | Appendix H: one scatter plot, 30 inputs, one task, one model, no statistic |
| C2 | Small feature circuits explain most of a behaviour where neuron circuits need far more units | moderate | Figure 3: two models, four tasks, held-out pairs. Error nodes are full d_model vectors counted as one node each, which the paper concedes makes the comparison unfair. Error-free curves exist but were not read |
| C3 | Sparse feature circuits "enable detailed understanding of unanticipated mechanisms" | weak | §3.3: the hand-annotated circuits recover 21% of the metric. Mechanisms are read off diagrams by the authors, with thresholds chosen to keep annotation manageable. No alternative explanation is tested |
| C4 | SAE features are more interpretable than neurons | moderate | Table 7: 52.8 against 32.6 for random units. Pythia only. Rater count and test not given, raters self-selected. Replicates Bricken et al. (2023) |
| C5 | SHIFT removes a classifier's dependence on an unintended signal without disambiguating labels | moderate for this task | Table 2: gender accuracy near chance after SHIFT on both models, random-feature control null. One dataset, two professions, one annotation pass by the authors, single runs |
| C6 | SHIFT identifies the features to remove "optimally or near-optimally" | weak | Table 2: matches or beats a feature skyline that picks the top features by effect on gender. The skyline is a heuristic, not an optimum |
| C7 | SHIFT is "significantly more effective" than a neuron-based ablation (§7) | weak | Table 2: large gaps, but no test or variance. The neuron skyline mean-ablates where SHIFT zero-ablates |
| C8 | The pipeline discovers circuits for thousands of behaviours "entirely unsupervised" and scalably | weak | §5: circuits are computed, two are inspected, none is evaluated. Pythia-70M only. Cost and scaling are not measured. The body says "near-fully-automated" |

## Method

1. **Rewrite the model** with each SAE spliced in as x ← Σ fᵢ(x)vᵢ + b +
   ε(x). A stop-gradient on ε lets features receive gradient, and a
   pass-through gradient keeps upstream gradients exact (Appendix A.3)
2. **Score nodes.** For each feature or error at each position, estimate
   IE = m(x_clean | do(a = a_patch)) − m(x_clean) by ∇ₐm · (a_patch −
   a_clean) or by its integrated-gradients version over 10 points on the
   path. With single inputs, a_patch = 0. Average over the dataset and keep
   |IE| > T_N
3. **Score edges** between kept nodes by the same linearisation with
   gradients through intermediate nodes stopped (Eq. 5). A
   Jacobian-vector-product trick makes an error-node edge cost two
   backward passes instead of d_model. Keep |IE| > T_E
4. **Evaluate** on held-out pairs: mean-ablate everything outside the
   circuit for faithfulness, everything inside for completeness
5. **SHIFT**: compute the circuit of a probe's loss, label each feature
   using Neuronpedia's activating examples and logit effects, zero-ablate
   the task-irrelevant ones, optionally retrain the head

## Concepts

- **Sparse feature circuit** — a subgraph whose nodes are SAE feature
  activations and SAE error terms at token positions, kept by thresholded
  approximate indirect effect
- **SAE error node** — ε(x) = x − x̂ at one site and position, treated as
  one node. Uninterpretable by construction, and placed in diagrams only by
  position
- **Faithfulness** — (m(C) − m(∅)) / (m(M) − m(∅)), with ∅ the fully
  mean-ablated model. **Completeness** is the faithfulness of M \ C, ideal
  0
- **Ambiguous set** — training data in which the unintended signal
  predicts the label perfectly (male professors, female nurses). The
  **balanced set** has all four combinations and is used only for
  evaluation, and for the skylines and Gemma's layer choice
- **Skyline** — a comparator given information the method is denied, here
  the balanced labels

## Connections

The indirect-effect framing is causal mediation analysis as Vig et al.
(2020) and Finlayson et al. (2021) applied it to neurons. The same
tradition produced causal tracing in ROME ([LIT-578](../literature.d/LIT-578.md)), from two authors shared
with this paper (Bau and Belinkov). Attribution patching is Nanda (2022), Syed et al. (2023)
and Kramár et al. (2024); integrated gradients is Sundararajan et al.
(2017); none of the four is in the record. The record's integrated-gradients
material ([LIT-724](../literature.d/LIT-724.md), [THEORY-113](../theory.d/THEORY-113.md)) is about input attribution maps, where the
path runs from a baseline input. Here the path runs between two activation
values inside the model, so those failure accounts do not carry over
directly. The SAE recipe follows Bricken et al. (2023), not in the record.
Scaling SAEs is cited to Gao et al. ([LIT-571](../literature.d/LIT-571.md)). The Gemma SAEs are Gemma
Scope on Gemma 2 ([LIT-883](../literature.d/LIT-883.md)). SAE training data and the clustering
corpus are the Pile ([LIT-426](../literature.d/LIT-426.md)). Mean position-specific ablation follows the
indirect-object-identification circuit of Wang et al. (2023), arXiv
2211.00593, filed concurrently. Behaviour clustering follows Michaud et
al.'s quantization model (2023), not in the record. SHIFT is modelled on
Gandelsman et al.'s ablation of CLIP heads, and its CBP baseline is
adapted from Yan et al. (2023).

## Recommendations

- **R1** — Keep the SAE error term in any circuit built on SAE features,
  and report faithfulness with and without the error nodes. *Topic:*
  analysis-and-evaluation. *Status:* experimental. *Strength:* weak to
  moderate (C2: the paper's own curves show the residual error nodes carry
  much of the behaviour)
- **R2** — Before trusting attribution patching on a new model, compare it
  with exact patching on a sample, and use integrated gradients for the
  sites where it underestimates. *Strength:* weak (C1). The better source
  would be Kramár et al. (2024), not in the record
- **R3** — Evaluate a circuit on held-out inputs, against mean ablation,
  for completeness as well as faithfulness. *Strength:* this paper uses it
  and does not compare it with an alternative
- **R4** — To remove an unintended signal that no labeled data
  disambiguates, ablate the SAE features in the classifier's circuit that
  a human judges irrelevant, then retrain the head. *Status:*
  experimental. *Strength:* weak beyond this task (C5): one dataset, one
  annotation pass, single runs, and a simpler probe baseline was
  competitive on one of two models

## Bearing on the record

**The thread is new.** Before this filing the record had no paper that
builds circuits over SAE features, and no practice about circuit discovery
or attribution patching. The nearest documents are about SAEs as objects
([LIT-571](../literature.d/LIT-571.md), [LIT-863](../literature.d/LIT-863.md)), SAEs as probes ([LIT-568](../literature.d/LIT-568.md)) and the identifiability of
circuit explanations ([LIT-504](../literature.d/LIT-504.md)). The concurrent filings 2211.00593 (IOI) and
the 2021 transformer-circuits framework are the head-level circuit work
this paper positions itself against. Neither the framework nor arXiv
2407.21787 or 2102.11174 is cited.

**[SOTA-342](../practices.d/SOTA-342.md): illustration, from the reporting it advises against.**
Appendix B.1 reports each Pythia SAE's fidelity as percent of cross-entropy
recovered against zero ablation, 88–99%, beside the absolute increase. The
two disagree in places. Resid 3 recovers 95% at +0.58 nats and Resid 5
recovers 92% at +0.55. MLP 5 recovers 97% at +0.15 and MLP 2 88% at +0.11.
Every residual SAE costs between 0.24 and 0.58 nats while "recovering"
92–97%. That is [SOTA-342](../practices.d/SOTA-342.md)'s point in a second paper's numbers. It does not
meet the practice's `promote_when`: these are SAEs at different sites, so
the zero-ablation denominators differ, and nobody compares two SAEs for one
site. It is adoption of the old metric, not evidence for the new one.

**[SOTA-461](../practices.d/SOTA-461.md): the case the practice was written for, run before the check
existed.** The circuit narratives rest on particular latents from one SAE
per site, such as Gemma Scope's resid 12/13561, the NP number tracker of
Figure 15. No second seed was trained. [LIT-863](../literature.d/LIT-863.md) found that 30–42% of
latents recur across seeds, and [NOTE-423](NOTE-423.md) notes that all Gemma Scope SAEs
probably share a seed. The paper's v1 predates [LIT-863](../literature.d/LIT-863.md) by ten months, so
this is not a fault of the paper. It is a reason to read the §3.3
mechanisms as about these dictionaries. SHIFT's result is aggregate (55 or
43 features, with a random-feature control) and is less exposed than the
named-feature stories. Neither confirms nor contradicts the practice. The
downstream test its `promote_when` asks for, whether a circuit claim
resting on an orphan latent fails to replicate, could be run on this
paper's released circuits.

**[SOTA-310](../practices.d/SOTA-310.md): applies, and the paper does not do what it asks.** The circuits
are presented as how the models solve agreement ("Our circuits depict
interpretable algorithms"). Thresholds were chosen by hand, and no
alternative circuit or explanation was enumerated. The 85% feature overlap
between the RC and PP circuits is evidence the circuit is stable across
two tasks, not that it is the only admissible one. Under [SOTA-310](../practices.d/SOTA-310.md) the
honest reading is "an explanation", and the paper's 21% faithfulness for
the interpreted circuits makes the point concrete. No change to [SOTA-310](../practices.d/SOTA-310.md).

**[SOTA-345](../practices.d/SOTA-345.md): incomplete, not contradicted.** Its condition says the
probing result "does not rule out SAEs for circuit analysis, steering or
unlearning". This paper is that kind of task, and it is the first
downstream result in the record where SAE features beat a neuron baseline. It does not
compare against [SOTA-345](../practices.d/SOTA-345.md)'s baseline, logistic regression on raw
activations given equivalent help. The closest it has, CBP, a probe on 20
hand-chosen concept directions, matched SHIFT on Pythia (worst group 67.7
against 76.0) and beat it on Gemma before retraining (86.7 against 50.0).
So the evidence for SAEs here is weaker than the gap to neurons suggests.
The condition could name the paper and say that.

**[SOTA-344](../practices.d/SOTA-344.md): no bearing.** The Pythia SAEs are L1-ReLU with resampling,
the recipe [SOTA-344](../practices.d/SOTA-344.md) recommends replacing, and nothing in this paper
compares recipes. Its "% alive" column (12–45% firing within one
512-token batch) is not a dead-latent rate and should not be read as one.

**[LIT-862](../literature.d/LIT-862.md): a number against an unsupported sentence.** The survey's §7.3
says a circuit "typically explains 60–80% of behavioural variance", and
[LIT-862](../literature.d/LIT-862.md) already flags that as uncited. This paper's annotated circuits
recover 0.21 of a logit-difference metric. The metric differs, so it is
not a refutation, but it is a published counterexample to "typically".

**[LIT-574](../literature.d/LIT-574.md): contrast, not contradiction.** Hase et al. found that where
causal tracing localizes a fact does not predict where editing it works.
Here, the features a circuit localizes are the ones whose ablation
changes the behaviour, and random features change nothing. The edit is
different (ablating a spurious signal in a probe, not rewriting a fact),
and the selection is by human judgement over the circuit, not by effect
size alone.

**[THEORY-113](../theory.d/THEORY-113.md), [THEORY-114](../theory.d/THEORY-114.md), [THEORY-115](../theory.d/THEORY-115.md), [SOTA-430](../practices.d/SOTA-430.md): nothing.** They concern
input-attribution maps. This paper's integrated gradients runs between
activations inside the model, and none of their accounts is tested here.

**Practices.** No training practice follows. An interpretability method
paper supports at most an evaluation or reporting practice, and only R1
has a measurement behind it, from the paper's own figure rather than a
controlled comparison of reporting choices. R4 is one task and single
runs, below the bar for a practice even at `Proposed` without a second
dataset.

## Limitations

- Single runs throughout. No seeds, error bars or significance tests,
  though the text says "significantly" four times
- Faithfulness excludes the first third of each circuit, the layers where
  the train and test splits differ in tokens
- The node-count comparison with neurons counts each SAE error vector as
  one node. The paper acknowledges this and plots error-free variants that
  were not read here
- The interpreted circuits recover 21%, chosen by hand-tuned thresholds
  to keep annotation manageable
- SHIFT is one dataset, two professions, one gender split. The feature
  judgements are the authors', not blinded and not repeated. On Gemma the
  probe layer was chosen using the balanced set, to maximise headroom.
  BOS features were excluded from ablation because they could not be read
- The CBP baseline beats SHIFT on Gemma before retraining, and the text
  does not say so
- §5 evaluates nothing. Circuits are unlabeled and Pythia-70M only. No
  cost is reported for "scalable"
- One SAE per site, one seed, so named features are features of these
  dictionaries
- Of this note: no figure was inspected, so the Figure 3 curves, the
  circuit diagrams and the approximation scatter are recorded only as the
  text describes them. v1 was not compared with v3

## Open questions

- Do the agreement circuits survive a second SAE seed, and do the named
  features recur? That is [SOTA-461](../practices.d/SOTA-461.md)'s test, and the released code and SAEs
  make it cheap
- How much of the faithfulness in Figure 3 is carried by error nodes at
  equal node budgets?
- Does SHIFT beat logistic regression on raw activations given an
  equivalent human prior, on a dataset other than Bias in Bios, with
  seeds?
- With different annotators, how many of the 55 and 43 judgements agree,
  and does the result hold?
- How faithful and complete are the §5 circuits, and do the two-mechanism
  findings hold across clustering methods?
