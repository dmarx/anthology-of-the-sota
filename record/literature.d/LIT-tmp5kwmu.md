---
status: Active
title: 'A Mathematical Framework for Transformer Circuits'
version: 1
tags:
- analysis-and-evaluation
- attention-techniques
- in-context-learning
- concept-geometry
- model-architecture
date: '2026-12-09'
published: '2021-12-22'
# Published on the Transformer Circuits Thread, never on arXiv, so the
# source is a `url:` (ADR-009).
url: 'https://transformer-circuits.pub/2021/framework/index.html'
first_author: 'Elhage'
keywords:
- 'mechanistic-interpretability'
- 'residual-stream'
- 'induction-heads'
- 'qk-circuit'
- 'ov-circuit'
- 'path-expansion'
- 'attention-head-composition'
- 'virtual-attention-heads'
- 'skip-trigrams'
- 'attention-only-transformers'
- 'privileged-basis'
implementations: []
extends:
- LIT-570
summary: >-
  Elhage, Nanda, Olsson et al. (Anthropic, 2021), Transformer Circuits
  Thread. Rewrites attention-only transformers as a sum of end-to-end paths,
  and each head as a QK matrix (where to attend) and an OV matrix (what
  moves). Applied to toy models of 0, 1 and 2 layers (12 heads of 64
  dimensions, 2048 context), with no MLPs, no baseline and no seeds. Zero
  layers give bigrams and one layer bigrams plus skip-trigrams, read off the
  weights. One two-layer model forms induction heads by K-composition with a
  previous-token head; the evidence is attention patterns on one paragraph
  and on repeated random tokens, and an eigenvalue statistic. That they
  "explain in-context learning" is not measured here. A later correction
  found that the published composition figure was produced by a bug.
---
<!-- inactive-ok-file: SOTA-tmp2zsfd, SOTA-tmp3qq5b, SOTA-tmp6ptqm, SOTA-tmpjh40z, SOTA-tmpn11ia — Deferred/Proposed; cited as related work, its status noted where it bears -->

# LIT-tmp5kwmu: A Mathematical Framework for Transformer Circuits

Elhage, Nanda, Olsson and 22 others, with Chris Olah as corresponding
author (Anthropic), published 22 December 2021 on the Transformer Circuits
Thread — [url](https://transformer-circuits.pub/2021/framework/index.html).
An interactive web article with no arXiv version. A "Comments &
Replications" section was appended later: a summary of follow-up work as of
February 2023, and a correction to one figure.

## Key takeaways

- **The models.** Decoder-only, attention-only transformers with zero, one
  and two layers, without MLPs. Typically 12 heads with d_head = 64, plus one
  one-layer model with 32 heads and d_head = 128. Context 2048, dense
  attention, a vocabulary of about 50,000 tokens, trained on the dataset of
  Kaplan et al. Sinusoidal position is added just before W_Q and W_K, so no
  position enters the residual stream. Training tokens, losses and the
  number of runs are not reported. The analysis ignores biases and layer
  norm, and folds layer norm into adjacent weights "up to a variable
  scaling"
- **Heads are independent and additive.** The concatenate-then-project form
  of multi-head attention equals a sum of per-head outputs. Each head is two
  low-rank matrices that always act together: W_QK = W_Qᵀ W_K, which sets the
  attention pattern, and W_OV = W_O W_V, which sets what is moved and where
  it is written. The paper calls the individual keys, queries and values
  "superficial", by-products of factoring these two matrices
- **The residual stream as a communication channel.** It is linear and
  additive, so it has no privileged basis, and any later layer reads an
  earlier one through "virtual weights", the product of one layer's output
  weights with the other's input weights. Layers can write to disjoint
  subspaces. The paper argues bandwidth is scarce, because a model has far
  more neurons and head dimensions than residual dimensions, and reports
  "hints" of heads and neurons that delete information from it. Those hints
  are one footnote, with no counts
- **Path expansion.** Multiplying out the layers turns the model into a sum
  of end-to-end paths from tokens to logits. With attention patterns frozen,
  the logits are a linear function of the tokens. That is the paper's
  "freezing attention patterns" device
- **Zero layers:** W_U W_E approximates the bigram log-likelihood. **One
  layer:** the bigram term plus one skip-trigram table per head, "A… B → C",
  read from the expanded QK and OV matrices without running the model.
  Most one-layer heads spend their capacity on copying. One head can raise
  "keep… in mind" and "keep… at bay" only by also raising "keep… in bay",
  which the paper calls a skip-trigram bug. 10 of the 12 heads in one model
  have OV eigenvalues that are mostly positive, the paper's copying statistic
- **Two layers: three kinds of composition.** A second-layer head can read a
  first-layer head's output through its query, its key or its value. Q- and
  K-composition change the attention pattern. V-composition makes "virtual
  attention heads" whose pattern is A²A¹ and whose OV matrix is the product
  of the two
- **Induction heads.** In the one two-layer model analyzed, the composition
  is K-composition between one first-layer head that attends to the
  previous token and several second-layer heads. Those heads find an
  earlier occurrence of the present token and predict the token that
  followed it: [a][b] … [a] → [b]. The evidence is value-weighted attention
  patterns on the first paragraph of *Harry Potter and the Philosopher's
  Stone* and on a random token sequence repeated three times, plus a check
  that all the induction heads have positive eigenvalues in both their OV
  and their K-composition QK terms
- **Virtual heads are small in this model.** An ablation that limits
  V-composition path depth, by rerunning the model with frozen attention
  patterns and substituted head outputs, finds the second-order terms to
  have "a pretty small marginal effect". The value is in a figure, not the
  text
- **The correction.** After publication the authors found that a bug in
  their low-rank matrix library had computed the composition measure
  wrongly, by applying a trace-style transposition identity to a Frobenius
  norm. The corrected figure "remains unchanged" for K-composition with the
  previous-token head and shows more composition overall: two induction
  heads also read a head that attends over the last several tokens

## Standing in the anthology

**Filed as the founding paper of the transformer-circuits line, and as the
source of vocabulary the record already uses without a citation.** Residual
stream as a channel, QK and OV circuits, composition, previous-token and
induction heads all start here. Hoogland et al. ([LIT-543](LIT-543.md)) track a two-layer
attention-only transformer through bigrams, n-grams, previous-token heads
and the induction circuit. Three of those stages are this paper's levels
(zero-layer bigrams, previous-token heads, induction by K-composition),
learned in one run, and the composition scores they track are this paper's
measure, the one whose first implementation was wrong. The spectral reading
of the attention sink ([LIT-tmpfwtc6](LIT-tmpfwtc6.md)) uses this paper's subspace framing of
the residual stream. The induction-heads paper of Olsson et al., which
tests whether these heads drive in-context learning in larger models, is
not in the record. Three papers filed with this one continue the thread:
indirect object identification in GPT-2 small ([ARXIV-2211.00593](https://arxiv.org/abs/2211.00593)), sparse
feature circuits ([ARXIV-2403.19647](https://arxiv.org/abs/2403.19647)), and linear transformers read as fast
weight programmers ([ARXIV-2102.11174](https://arxiv.org/abs/2102.11174)).

It extends the logit lens ([LIT-570](LIT-570.md)). nostalgebraist applied the unembedding
to the intermediate residual stream to read the model's prediction at each
layer. This paper says it makes "a similar observation", that the stream is
a linear sum, and then treats the stream as a sum to expand rather than an
object to read. It multiplies every path out to the logits and pushes the
linearity "as far back into the model as possible".

**It is a method paper with toy evidence, and says so.** It calls itself
"very preliminary steps". Every result comes from models of at most two
layers with no MLPs. MLPs hold two-thirds of a standard transformer's
parameters, and the paper calls its lack of traction on them "a major
weakness of our work". There
is no baseline and no seed variance. One two-layer model is reverse
engineered. Under [DP-006](../../docs/design-principles.md#dp-6) that is enough to file the paper and not enough to
source a practice. When filed it sourced none.

**What the introduction says and the body does not show** ([DP-010](../../docs/design-principles.md#dp-10)). The
introduction says induction heads "can explain in-context learning in these
small models". No in-context-learning measurement appears in the paper. The
body shows that the heads exist and that the mechanism fits, and defers
in-context learning to "our next paper". The heads "only develop in models
with at least two attention layers" because one layer cannot compose. The
body also reports one-layer heads that do a version of induction when
tokenization splits a word ("Ralph" → "R", "alph"). The summary says
compositional algorithms "can also be detected directly from the weights",
and the one figure that detected them was the one with the bug.

**What it does not move.** It sources no practice, and it neither supports
nor contradicts [SOTA-310](../practices.d/SOTA-310.md), which asks that a mechanistic explanation be
reported as one of many. The induction account here is a single
explanation of the kind that practice is about. It is checked by an
eigenvalue statistic that the authors say is not "a dispositive proof" and
by attention patterns on two inputs, and no rival account is tested. Read in full:
[NOTE-tmpv5q8o](../notes.d/NOTE-tmpv5q8o.md).

Since 2026-12-10 it sources five practices after all, each at the low status its toy evidence supports ([DP-006](../../docs/design-principles.md#dp-6)), so the "sourced none" above describes its filing: [SOTA-tmp3qq5b](../practices.d/SOTA-tmp3qq5b.md) takes its value-weighted attention patterns and the resting positions that motivate them, [SOTA-tmpjh40z](../practices.d/SOTA-tmpjh40z.md) its procedure of testing an induction head off distribution and in the weights after a pattern suggested it, [SOTA-tmp6ptqm](../practices.d/SOTA-tmp6ptqm.md) its random-matrix baselines for composition scores and OV eigenvalues, [SOTA-tmpn11ia](../practices.d/SOTA-tmpn11ia.md) its correction, in which a trace identity applied to a Frobenius norm made the composition figure cleaner than the model, and [SOTA-tmp2zsfd](../practices.d/SOTA-tmp2zsfd.md) its frozen-pattern ablation of virtual-head path orders.
