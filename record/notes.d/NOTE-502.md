---
number: 502
status: Read
formerly:
- NOTE-tmpv5q8o
paper: 'LIT-893'
title: 'A Mathematical Framework for Transformer Circuits'
version: 1
date: '2026-12-09'
summary: >-
  Writes an attention-only transformer as a sum of token-to-logit paths, and
  each head as a QK matrix and an OV matrix. Zero layers give bigrams and one
  layer skip-trigrams, read from the weights. One two-layer model makes
  induction heads by K-composition with a previous-token head. All of it is
  on toy models without MLPs, with no baseline and no seeds; the induction
  evidence is attention patterns on two inputs and an eigenvalue statistic,
  and the composition figure was later corrected for a bug.
---
<!-- pattern-ok-file: retired-citations THEORY-073 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-502: A Mathematical Framework for Transformer Circuits

Read in full from the text extracted from the HTML article, including the
appendices (Additional Intuition, Notation, Technical Details) and the
"Comments & Replications" section added later (follow-up summary as of
February 2023, and the correction). The article is interactive and most of
its evidence is in figures and widgets. The extraction kept captions and
prose but none of the diagrams, plots, attention-pattern viewers or tables
of QK/OV entries. Most displayed equations rendered as images were lost; the
inline LaTeX survived. So every number from a figure is missing here: the
eigenvalue histograms, the composition-score heatmaps before and after the
correction, the term-importance ablation and the 2D eigenvalue plot of the
induction heads are recorded only as the text describes them.

## Contribution

A way of writing a transformer down that makes small ones readable from
their weights. Multi-head attention is rewritten as independent heads
summed into a linear residual stream. Each head becomes two low-rank
matrices, and the product of layers is expanded into a sum of end-to-end
paths. The paper then uses that form to reverse-engineer attention-only
models of zero, one and two layers, and names the mechanism it finds in the
two-layer model: the induction head.

## Key insight

**Separate where a head attends from what it moves, and expand the model
into paths.** W_QK = W_Qᵀ W_K decides the attention pattern; W_OV = W_O W_V
decides what is copied and where it lands. With the attention pattern held
fixed, everything else is linear, so each path from a token to a logit is a
matrix that can be read. Depth adds composition: a later head can use an
earlier head's output to form its query, its key or its value. In the
two-layer model the important case is the key: a previous-token head writes
"the token before me was X" into each position, and a second-layer head
matches its present token against that, attends to whatever followed the
earlier X, and copies it.

## Assumptions

- Attention-only, decoder-only transformers. No MLP layers anywhere in the
  analyzed models. The appendix sketches how MLP neurons enter the path
  expansion, but nothing is analyzed with them
- Biases dropped, layer norm folded into adjacent weights "up to a variable
  scaling". The scaling is a per-vector scalar, which makes paths through
  different layers not directly comparable (Technical Details)
- Position by sinusoids added immediately before W_Q and W_K, as in Press et
  al., so no positional information is in the residual stream. The paper
  says this excludes the pointer-arithmetic route to induction heads that
  residual-stream position embeddings allow, which it observed once in
  GPT-2
- d_model = n_heads × d_head, typically 12 × 64, and one one-layer model at
  32 × 128. Context 2048, dense attention, vocabulary about 50,000, the
  dataset of Kaplan et al. Training length, final losses and run counts are
  not given
- "Understanding" in the paper's sense is reading expanded matrices, like
  reading the weights of a large linear regression. The paper says one-layer
  models are understood in that sense and no further

## Key results

- **Head additivity** (Attention Heads are Independent and Additive): W_O^H
  applied to the concatenated head results equals Σ_i W_O^{h_i} r^{h_i}. An
  identity, not a finding
- **Attention as a tensor product**: h(x) = (A ⊗ W_O W_V) · x, with
  A = softmax(xᵀ W_Qᵀ W_K x). Products of heads are heads:
  (A² ⊗ W_OV²)(A¹ ⊗ W_OV¹) = (A²A¹) ⊗ (W_OV² W_OV¹)
- **Zero layers**: T = W_U W_E, which optimally approximates the bigram
  log-likelihood. In deeper models this direct path keeps the bigram
  residue other paths do not explain
- **One layer**: T = Id ⊗ W_U W_E + Σ_h A^h ⊗ W_U W_OV^h W_E, with
  A^h = softmax(tᵀ W_Eᵀ W_QK^h W_E t). Each head is a QK table (which source
  token a destination token attends to) and an OV table (how an attended
  token moves the logits). Each is a ~50,000 × 50,000 matrix of rank d_head,
  about 2.5 billion entries
- **Copying**: "10 out of 12 heads are significantly copying" by the share
  of positive OV eigenvalues, in one 12-head one-layer model. The paper notes
  that the eigenvalues of the OV circuit at random initialization look like
  the Ginibre distribution, symmetric between positive and negative, and
  calls positive eigenvalues strong evidence of copying but not proof
- **Skip-trigram bugs**: a head factors f(a, b, c) as f₁(a, b) f₂(a, c), so
  raising "keep… in mind" and "keep… at bay" also raises "keep… in bay".
  Shown by curated examples. The loss these bugs cost is not measured
- **Composition measure** (Analyzing a Two-Layer Model): for K-composition,
  ‖W_QK^{h₂} W_OV^{h₁}‖_F / (‖W_QK^{h₂}‖_F ‖W_OV^{h₁}‖_F), likewise for Q and
  V, minus the expected value for random matrices of the same shapes. In
  the published figure there is only K-composition, from one layer-0 head
- **The correction** (Comments): the figure's library computed
  ‖W_K^{h₂} W_O^{h₁} W_V^{h₁} W_Q^{h₂ᵀ}‖_F or a similar rotation instead of
  ‖W_Q^{h₂ᵀ} W_K^{h₂} W_O^{h₁} W_V^{h₁}‖_F. The rotation is valid for trace
  and eigenvalues but not for the Frobenius norm. The wrong measure
  responds specifically to an induction head's use of a previous-token
  head. Corrected, the K-composition with the previous-token head is
  unchanged, and there is more composition: two induction heads also read
  a head that attends to the last several tokens
- **Induction heads**: in the two-layer model the K-composed second-layer
  heads attend to the token after an earlier copy of the present token and
  raise its logit. Head 1:8 is shown on the first paragraph of *Harry
  Potter*, and the induction heads are shown on a random token sequence
  repeated three times. When there is no earlier copy they attend to the
  special first token "and do nothing"
- **Mechanism check**: all the induction heads sit in the corner where both
  the OV circuit and the K-composition QK term have strongly positive
  eigenvalues. The paper answers the charge of circularity: the heads were
  selected for large K-composition, and nothing about a large term requires
  it to be positive
- **Term importance**: an algorithm reruns the model with frozen attention
  patterns, each time replacing head outputs with the previous run's, so
  that path terms above order n are removed; loss differences give each
  order's marginal effect. Second-order virtual heads have "a pretty small
  marginal effect" in this model, and the second-layer head terms are the
  ones to study. The values are in figures. The paper stresses that this
  ablation says nothing about Q- or K-composition

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Multi-head attention is a sum of independent heads, each determined by W_QK and W_OV | strong | Algebraic identity. Exact once biases and layer norm are set aside |
| C2 | With attention patterns frozen, an attention-only transformer is linear in its tokens and is a sum of end-to-end paths | strong | Algebra. Layer norm's variable scale is folded away by assumption |
| C3 | Zero-layer transformers approximate bigram statistics; one-layer attention-only transformers are bigram plus skip-trigram models, readable from the weights | strong for the decomposition, moderate for the reading | The decomposition is algebra. The skip-trigram tables are curated large entries from two models; the full lists were linked, not reproduced |
| C4 | Most one-layer heads are copying heads | moderate | 10 of 12 heads by an eigenvalue statistic in one model, agreeing with inspection. The statistic's limits are stated |
| C5 | Two-layer models form induction heads by K-composition with a previous-token head | moderate | One two-layer model. Attention patterns on one paragraph and on repeated random tokens, eigenvalue positivity of OV and of the K-composed QK term. No ablation of the previous-token head is reported |
| C6 | Induction heads "can explain in-context learning in these small models" | unsupported here | Introduction. No in-context-learning metric appears; the body defers it to the next paper |
| C7 | Induction heads "only develop in models with at least two attention layers" | moderate as a representational argument, weak as an empirical one | A one-layer head cannot K-compose. Shown by one two-layer model against one-layer models, and the body reports one-layer heads that mimic induction through tokenization quirks |
| C8 | In this model the only significant composition is K-composition from one layer-0 head | contradicted by the paper's own correction | The published figure came from a bug. The corrected figure adds a head that attends over several tokens |
| C9 | Virtual attention heads matter little in small two-layer models | moderate for this model | The term-importance ablation, values in a figure. The paper expects them to matter more in larger models |
| C10 | The same mechanism is a central driver of in-context learning in models of all sizes | unsupported here | "Where Does This Leave Us?" states it as a forthcoming result |
| C11 | Primer's depthwise convolution over Q, K and V would let a single layer express an induction head without K-composition | unsupported | A remark in Related Work. Nothing tests it |

## Method

1. **Rewrite.** Express each head as A^h ⊗ W_OV^h with
   A^h = softmax*(xᵀ W_QK^h x). Treat the residual stream as the sum of the
   embedding and every head's output
2. **Expand.** Multiply out embedding, layers and unembedding into a sum of
   path terms: the direct path W_U W_E, one term per head, and, from two
   layers on, products of heads (virtual heads). Expand each second-layer
   head's QK circuit as well, into a (4,2)-tensor whose terms
   A_q ⊗ A_k ⊗ W say how query-side and key-side information was moved
   before the dot product
3. **Read.** For one layer, list the largest entries of the expanded
   W_Eᵀ W_QK W_E and W_U W_OV W_E as skip-trigrams. Summarize copying by
   eigenvalues, computed on the small factor through λ(AB) = λ(BA)
4. **Find composition.** Score each pair of heads for Q-, K- and
   V-composition by the normalized Frobenius norm of the matrix product,
   less its random expectation
5. **Check.** Test the hypothesized mechanism with off-distribution inputs
   (repeated random tokens) and with eigenvalue signs of the circuit terms
   the mechanism needs
6. **Ablate path orders.** Freeze attention patterns and rerun the model,
   each time feeding in the head outputs of the previous run, to remove all
   V-composition paths above a given order and read off each order's
   marginal loss

## Concepts

- **Residual stream** — the running sum of the embedding and every layer's
  output, treated as a shared channel that layers read from and write to by
  linear maps
- **Privileged basis** — an activation whose basis directions the
  architecture encourages features to align with, as an elementwise
  nonlinearity does. Tokens, attention patterns and MLP activations have
  one; the residual stream, keys, queries and values do not
- **Bottleneck activation** — a lower-dimensional activation between two
  higher-dimensional ones, such as the residual stream between MLP layers
  or a value vector between positions. Expected to be hard to interpret
- **Virtual weights** — the product of one layer's output weights and a
  later layer's input weights, the effective connection between them
  through the residual stream
- **QK circuit, OV circuit** — W_Eᵀ W_QK^h W_E and W_U W_OV^h W_E in a
  one-layer model: token-to-token attention scores, and the logit effect of
  attending to each token
- **Skip-trigram** — "[source] … [destination] → [out]": the source token,
  attended to from the destination, raises the probability of the out token
- **Q-, K-, V-composition** — a head's query, key or value reading a
  subspace that an earlier head wrote to
- **Virtual attention head** — the V-composition of two heads, a term with
  pattern A²A¹ and OV matrix W_OV² W_OV¹
- **Induction head** — a head that attends to the token after an earlier
  occurrence of the present token and copies it, [a][b] … [a] → [b]
- **Previous-token head** — a head that attends mainly to the token before
  the present one
- **Value-weighted attention pattern** — attention weights scaled by the
  norm of the value vector at the source, "how big a vector is moved from
  each position", used because heads park attention on default positions
  whose values are small

## Connections

The Distill Circuits thread on InceptionV1 is the project this one adapts,
and it is not in the record. The logit lens ([LIT-570](../literature.d/LIT-570.md)) is the nearest
earlier work: it reads the residual stream at each layer through the
unembedding, and this paper keeps the linearity and multiplies it out
instead. Dong et al.'s path analysis of self-attention and the multi-way
einsum notation of Shazeer et al. are credited with the same algebra.
Kobayashi et al. introduced value-norm weighting of attention
independently. The relative-position construction for a one-layer
previous-token head with sinusoidal embeddings, a rotation of the
sinusoidal dimensions, resembles the construction the RoPE analysis
([LIT-210](../literature.d/LIT-210.md)) gives for high-frequency positional heads.

Later work in the record builds on it. Hoogland et al. ([LIT-543](../literature.d/LIT-543.md)) watch a
two-layer attention-only model pass through bigrams, previous-token heads
and the induction circuit in one run, scored with this paper's composition
measure. von Oswald et al. ([LIT-533](../literature.d/LIT-533.md)) offer induction heads as a special
case of their gradient-descent account of in-context learning, through a
copying layer. Gloeckle et al.
([LIT-163](../literature.d/LIT-163.md)) find on small algorithmic tasks that multi-token prediction
favours induction heads. The constant-depth lower bounds of [LIT-464](../literature.d/LIT-464.md) extend
one-layer impossibility results that include induction. The spectral
reading of attention sinks ([LIT-907](../literature.d/LIT-907.md)) starts from this paper's account
of the residual stream as a channel with separate subspaces. The induction
heads paper of Olsson et al., which was this paper's promised sequel, is
not in the record.

## Recommendations

- **R1** — When reading an attention pattern, scale it by the value norm at
  each source position, so default positions with small values do not look
  like real attention. *Topic:* analysis-and-evaluation. *Status:*
  experimental. *Strength:* weak: a recommendation from experience with no
  comparison
- **R2** — Do not read an attention pattern as the explanation of a head's
  behaviour without checking what it composes with. An induction head's
  pattern points at the right token, but where it attends is decided by a
  previous-token head through K-composition. *Strength:* weak: one worked
  example and an argument
- **R3** — Score composition and copying statistics against their expected
  value for random matrices of the same shape, and check any shortcut
  identity used to compute them. *Strength:* weak. It is what the paper did
  and what its own correction shows can still go wrong
- **R4** — When ablating a term that exists only in the expanded equations,
  freeze the attention patterns and substitute recorded head outputs to
  remove paths above a given order. *Strength:* a method, not a result

## Bearing on the record

**Practices: none sourced when read, none contradicted.** (Since 2026-12-10 it sources five practices at Deferred and Proposed; see [LIT-893](../literature.d/LIT-893.md).) This is a method paper on
toy models with no controlled comparison, so it cannot source a practice.
No practice in the record is about how to read attention heads. [SOTA-310](../practices.d/SOTA-310.md)
(report a mechanistic explanation as one of many) is the nearest. This
paper is an example of the single-explanation report that practice was
written against, not evidence for or against it. Its own correction does
show how a summary statistic can produce the explanation it is used to
find: the buggy composition measure picked out the induction circuit more
cleanly than the right one did. [SOTA-162](../practices.d/SOTA-162.md) says small algorithmic tasks
suggest that "multi-token prediction favours induction heads". That rests
on [LIT-163](../literature.d/LIT-163.md), and nothing here bears on it beyond defining the term.

**Theories: an earlier observation, not a test.** [THEORY-019](../theory.d/THEORY-019.md) explains
attention sinks as softmax mass with nowhere to go, from [LIT-191](../literature.d/LIT-191.md) (2023).
This paper saw the behaviour two years earlier in a two-layer model:
induction heads with no match attend to the first token and "do nothing",
heads use punctuation and special tokens as a default, and the value
vectors at default positions are small. The first token was a special start
token, so the observation does not separate position from content, which
[LIT-191](../literature.d/LIT-191.md)'s linebreak substitution does. It is consistent with [THEORY-019](../theory.d/THEORY-019.md) and
adds a diagnostic, value-weighted patterns, not evidence. [THEORY-073](../theory.d/THEORY-073.md)
(training stages marked by changes in degeneracy) sorts its stages by
bigrams, previous-token heads and the induction circuit. That is this
paper's taxonomy, and [THEORY-073](../theory.d/THEORY-073.md) credits the depth ladder to Olsson et al.

**LIT notes.** It is evidence for nothing the record holds, and it supplies
the origin of terms several notes use without citing it: [LIT-543](../literature.d/LIT-543.md) and
[NOTE-287](NOTE-287.md) (composition scores, the bigram and skip-trigram ladder), and
[LIT-907](../literature.d/LIT-907.md) with [NOTE-464](NOTE-464.md) (the residual stream as a channel, which
that note says is "not in the record"). For Primer ([LIT-709](../literature.d/LIT-709.md)) the record says
MDHA "has no practice" and gives it no mechanism. This paper offers one,
untested: a depthwise convolution over the last three positions lets one
layer express an induction head without K-composition.

## Limitations

- Toy models only: at most two layers, attention only. MLPs hold about
  two-thirds of a standard transformer's parameters and are left out
- One two-layer model is reverse engineered. There are no seeds, no
  alternative models trained to the same recipe, and no baselines
- The induction evidence is attention patterns on two inputs and eigenvalue
  signs. No head is ablated to show the induction behaviour depends on it
- The composition figure, which the two-layer analysis rests on, was
  produced by a bug. The original text was kept, with a notice pointing to
  the correction, which says the K-composition with the previous-token head
  survived
- In-context learning is named in the introduction and not measured
- The positional scheme keeps position out of the residual stream, which
  rules out one known route to induction heads. Results may differ with
  learned absolute positions
- Training details are thin: token counts, losses and optimizer are absent
- Of this note: no figure, table, interactive diagram or image-rendered
  equation was inspected. The copying histogram, composition heatmaps,
  eigenvalue scatter and term-importance plots are recorded only as the
  prose describes them

## Open questions

- Does removing the previous-token head remove the induction behaviour, and
  by how much loss? The paper argues the dependency and does not ablate it
- How much loss do skip-trigram bugs cost, and do they persist in larger
  models? The paper asks both and answers neither
- Is there a copying statistic that is dispositive? The eigenvalue measure
  allows matrices with all positive eigenvalues that lower some tokens' own
  logits
- Do virtual attention heads matter in deeper models, as the paper
  expects? The ablation method is given and run only on two layers
- Does Primer's depthwise convolution in fact let one layer form induction
  heads, and is that where its gain comes from?
