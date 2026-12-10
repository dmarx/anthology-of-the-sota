---
status: Active
title: 'Spectral Filters, Dark Signals, and Attention Sinks'
version: 1
tags:
- analysis-and-evaluation
- attention-techniques
- concept-geometry
date: '2026-12-09'
published: '2024-02-14'
arxiv: '2402.09221'
first_author: 'Cancedda'
keywords:
- 'logit-lens'
- 'logit-spectroscopy'
- 'spectral-filters'
- 'dark-signals'
- 'attention-sinks'
- 'unembedding-spectrum'
- 'residual-stream'
- 'interpretability'
implementations: []
extends:
- LIT-191
- LIT-570
summary: >-
  Cancedda (2024), [ARXIV-2402.09221](https://arxiv.org/abs/2402.09221). Splits the right singular vectors of
  LLaMA-2's unembedding into 20 bands and projects activations onto them at
  inference. In the 13B base model an early MLP (layer 3) writes a large
  vector almost entirely in the bottom 5% band onto the beginning-of-sequence
  token, and removing that band from the BoS state alone raises NLL where
  swapping it on every other token does not. Keeping that band while
  dropping a middle 25% at layer 12 moves NLL only from 2.47 to 2.74. NLL on
  13,268 tokens, deterministic inference, mostly 13B; 7B and 70B by figure.
  The link from attention-bar tokens to the dark band is a correlation the
  paper calls inconclusive.
---

# LIT-tmpfwtc6: Spectral Filters, Dark Signals, and Attention Sinks

Cancedda (2024), FAIR at Meta, single author — [ARXIV-2402.09221](https://arxiv.org/abs/2402.09221),
submitted 14 February 2024.

## Key takeaways

- **The instrument.** Take the SVD of the unembedding matrix `W_u` (and of
  the embedding `W_e`), split its right singular vectors into 20 bands of
  d/20 each, and project an activation onto a chosen set of bands. The
  bottom band, the 5% of directions with the smallest singular values, is
  called **U-dark**: what lies there barely moves the logits. RMSNorm gains
  are folded into the downstream matrices first. The paper calls the method
  "logit spectroscopy"
- **The models.** LLaMA-2 7B, 13B and 70B, pretrained base models only,
  no instruction tuning. Almost every number in the body is 13B. The 7B and
  70B results are heatmaps in the appendix, described in two sentences
- **The data.** 405 CCNet prompts, 13,268 tokens, scored by mean NLL. One
  repeat on 117 code prompts (14,641 tokens) for 13B. Inference is
  deterministic, so run count is not the issue; sample size and the single
  metric are
- **Dark signals are load-bearing, and they are early.** In 13B the MLPs at
  layers 0 and 3 dwarf every other MLP when filtered. For layer 3's MLP, NLL
  stays poor until the bottom 5% band is let back in, for both the
  embedding and unembedding bases. Filtering the residual stream after
  layer 3 hurts even when only a little is removed
- **What the dark band carries is the sink.** Layer 3's MLP in 13B writes a
  large-norm vector "almost completely U-dark" onto the BoS token's
  residual stream. It is kept through the middle of the network and erased
  and replaced in the last few layers. The same vector is written at layer 1
  in 7B and in two steps, at layers 2 and 8, in 70B. In 70B it is U-dark
  but not E-dark
- **The intervention that separates content from sink.** Instead of
  deleting the filtered bands, swap them with the same bands from another
  prompt at the same position and layer. The BoS state is identical across
  prompts, so this changes every token except BoS. The step in NLL at the
  bottom band disappears. Filtering the BoS state alone brings it back. The
  paper concludes that the dark subspace's "primary function" is the sink.
  That is shown on NLL, in 13B. Attention to BoS is never measured after
  the intervention
- **Keep the tail, drop the middle.** A filter that keeps the top k bands
  and the bottom band (Ω) holds NLL down where one that drops the bottom
  band does not. Applying Ω_u,14 after layer 12, which removes 25% of the
  directions, moves NLL from 2.47 to 2.74. That is one layer at a time,
  never several at once. Sample generations stay coherent under Ω at 10–20%
  removal and fall into repetition under the dark-removing filter. Those
  generations are sampled and hand-picked
- **Attention bars: inconclusive by the paper's own account.** Tokens that
  receive high, steady attention from later tokens (12,236 of 404,748
  token-layer pairs in 13B, by thresholds "selected manually") have a
  higher U-dark ratio than average from about layer 13. Their cosine
  similarity with the BoS state is near zero. "These results neither
  confirm nor invalidate the hypotheses that attention bars are auxiliary
  attention sinks." The introduction calls this "a significant positive
  correlation"; no test or coefficient is reported

## Standing in the anthology

**Filed as the record's mechanism-level account of where the attention
sink lives in a model that has one.** It extends Xiao et al. ([LIT-191](LIT-191.md)), which
found that LLaMA-2 parks surplus attention on the first tokens and that
evicting them costs three orders of magnitude of perplexity. This paper
takes that phenomenon as given and locates its implementation: one early
MLP, one large vector on the BoS state, in the bottom 5% of the
unembedding spectrum. It adds no new account of *why* sinks form. Its §5
restates Xiao et al.'s, that softmax normalization forces a head to put
mass somewhere. It also observes, in a footnote, that BoS is "by far" the
token attracting most attention, where Xiao et al.'s operational
definition keeps four.

It extends the logit lens ([LIT-570](LIT-570.md)) from reading an activation through the
unembedding to decomposing it by the unembedding's spectrum. The finding
that makes the extension matter is that the band the logit lens is
nearly blind to is the band that carries the sink. It is not compared with
the tuned lens ([LIT-569](LIT-569.md)).

**Interventions on activations, at inference, on one family.** The
NLL results are causal: bands are removed or swapped and NLL is measured.
The parameter projections (§3) are descriptive, and the attention-bar
result (§7) is correlational. Nothing is trained, no gated or sink-token
model is examined, and the paper says other models may "not realise
attention sinks in the same way, or ... might not need them", naming
softmax off-by-one ([LIT-413](LIT-413.md)) in a footnote.

**What it is independent of.** Sun et al.'s massive activations
([LIT-190](LIT-190.md)) appeared thirteen days later and is not cited. It reports
large, input-independent activations at a few token positions of LLaMA-2
that act as an attention bias; this paper reports a large,
input-independent vector at BoS that serves the sink. Whether the U-dark
vector and the massive activations are the same object is plausible and
was not checked by either paper.

**What it does not move.** The output gate of [SOTA-134](../practices.d/SOTA-134.md): no gated model is
studied. The "spectral compression" its conclusion proposes is future
work, and nothing here compresses a model. Read in full:
[NOTE-tmp50ji0](../notes.d/NOTE-tmp50ji0.md).

Its swap against beginning-of-sequence-only filtering is cited in [SOTA-tmp0ej5l](../practices.d/SOTA-tmp0ej5l.md) as the case for testing the sink position separately in any activation-level intervention, since a filter that is harmless averaged over positions can be destroying that one.
