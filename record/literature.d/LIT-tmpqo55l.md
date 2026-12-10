---
status: Active
title: 'The Smallest Singular Directions of the Unembedding Matter Disproportionately for Next-Token Prediction'
version: 1
tags:
- analysis-and-evaluation
- concept-geometry
- inference-optimization
date: '2026-12-09'
published: '2026-05-16'
arxiv: '2605.17084'
first_author: 'Xu'
keywords:
- 'unembedding'
- 'singular value decomposition'
- 'consequence spectrum'
- 'Fisher information'
- 'logit distance'
- 'KL divergence'
- 'low-rank compression'
- 'interpretability'
- 'next-token prediction'
implementations: []
summary: >-
  Xu (2026), [ARXIV-2605.17084](https://arxiv.org/abs/2605.17084). Changes to the final hidden state along the
  5% of directions the unembedding amplifies least move the logits less
  than random changes of equal length (about 0.1–0.3×) but change the
  predicted distribution about 3.5–9× as much, in ten pretrained models from Pythia-70M
  to Llama-3.1-8B, on 1,024 web documents at one token position. These
  directions carry the difference between the two most probable tokens.
  Truncating the unembedding by singular value raises the loss more than
  random truncation of equal rank in every model, without retraining. The
  effect is an average carried by a tail: the median document's loss
  excess is −0.13 to 0.02 nats.
---
<!-- inactive-ok-file: SOTA-469, SOTA-tmpphisn — Proposed; cited as related work, its status noted where it bears -->

# LIT-tmpqo55l: The Smallest Singular Directions of the Unembedding Matter Disproportionately for Next-Token Prediction

Weilun Xu (EPFL), single author, [ARXIV-2605.17084](https://arxiv.org/abs/2605.17084), submitted 16 May 2026,
revised 3 November 2026 (v2, the version read). No training: every
experiment intervenes on released checkpoints.

## Key takeaways

- **The object** (§2.1, App. A): the unembedding with the final
  normalization's weight γ folded in, centred over the vocabulary, and for
  LayerNorm models restricted to the mean-zero subspace. Its right singular
  directions are split into twenty equal bands. The bottom band is the 5%
  with the smallest singular values: 26 directions in Pythia-70M, 205 in
  Llama-3.1-8B and Qwen3-8B
- **The intervention** (§2.3): replace a document's component in the band
  with its mean over 512 calibration documents, and compare with the same
  replacement in eight random subspaces of equal rank, each rescaled
  document by document to the band change's length. Ten base models:
  seven Pythia (70M–6.9B), Llama-3.1-8B ([LIT-179](LIT-179.md)), Qwen3-1.7B and 8B
  ([LIT-182](LIT-182.md)). 1,024 OpenWebText documents, final state at token 128.
  Intervals are 95% bootstrap over documents, Bonferroni-adjusted for
  comparisons fixed in a dated protocol before the outcome was read
- **At equal length, less logit movement and more prediction change**
  (§3.1, Fig. 2a): the band's logit distance D is about 0.1–0.3× random,
  its KL divergence K and its loss change several times random, in every
  model. Against unrescaled references K is 3.3–21× random (App. E.1). Per
  unit of logit distance (F/D) the band is 12–38× random. These ranges are
  read from Figure 2 and Appendix E, not tabulated
- **Only the last few bands** (§3.2, Fig. 1b): per unit of logit distance
  the effect stays within about a factor of two of random over most of the
  spectrum and rises over the last few bands, peaking at the bottom band in
  every model. That holds in all 56 model–condition–position combinations:
  tokens 8, 32 and 128, web text and code, and the instruction-tuned
  Llama-3.1-8B and Qwen3-8B (§3.3, Table 2). The equal-length comparison
  fails in one, Qwen3-8B at the 8th code token
- **Why: the leading candidates differ there** (§4): the share of the two
  most probable tokens' unembedding difference lying in the bottom band
  is several times the band's 5% share of directions, and 1.29–1.59× that
  of a frequency-matched token pair. The log spectra of that share and of
  the consequence spectrum correlate at 0.95–0.98 across models. The
  excess falls on the leading pair (85–99% of the excess K), and vanishes
  as the softmax temperature flattens the prediction: the K ratio falls
  from 3.6–10.4 at T = 0.5 to 0.09–0.30 at T = 8
- **The average is a tail** (§3.1, App. E.2). Per unit of logit distance
  the band beats random in 83–93% of documents, but its total prediction
  change is larger in only 47–68%. The per-document loss excess has a
  median of −0.13 to 0.02 nats. The tenth of documents with the largest
  excess carries 63–115% of the total. Those are the low-entropy documents
  whose leading pair lies in the band
- **In total the top band matters as much** (App. E.2): removing the top
  band's component raises the loss by 0.96–1.75 nats, against 0.17–1.23 for
  the bottom band, more in nine of ten models. "Disproportionately" means
  per unit of logit distance, not in total
- **Compression** (§5.1, Fig. 4, App. E.4): truncating the unembedding at
  5, 10 or 20% of its rank, without retraining. Removing the smallest
  singular values raises the loss more than random truncation of the same
  rank in every model, by 0.11–1.24 nats more at 20%. Ranking the same
  directions by their expected Fisher term on calibration data raises it
  0.07–0.28 nats *less* than random at 20%. SVD-LLM-style whitened
  truncation, which keeps directions the states actually occupy, does
  better still in eight or nine of ten models. The absolute loss of the
  untruncated model and of random truncation is not given
- **Robustness** (App. E.1): the result survives recomputing the
  normalization scale, a donor document in place of the mean, the raw and
  uncentred bases, and projecting out the 16 outlier coordinates. One
  exception: in the raw basis, Pythia-70M's K ratio is 0.71. In the Qwen
  models a few near-zero γ coordinates put two or three almost-null
  directions in the bottom band, carrying 38–43% of the band change's
  length; without them the effect is stronger (K 7.7 and 8.5× random)

## Standing in the anthology

**Filed as a measurement that magnitude is the wrong ranking at the one
matrix where nothing downstream can compensate.** [SOTA-317](../practices.d/SOTA-317.md) tells
compressors not to rank singular directions by magnitude, on [LIT-517](LIT-517.md)'s
evidence from internal weight matrices. This paper reaches the same
direction independently at the unembedding, a matrix [LIT-517](LIT-517.md) did not
test, and it measures against equal-length and equal-rank random
controls rather than against the largest directions. It also explains
the effect: the unembedding's singular values weight every vocabulary
token equally, while the prediction depends on the few probable ones,
and those differ along the small directions. Read in full:
[NOTE-tmpoewuq](../notes.d/NOTE-tmpoewuq.md).

**The careful part is the protocol.** Comparisons were fixed in dated
contracts before the outcome was read, a separate auditor recomputed every
result, and the paper labels each result prespecified, descriptive or
post hoc (App. C). No experiment trains a model. The compression result
is truncation without retraining, and the paper says the implications for
interpretation, editing and representation similarity "are not tested on
the methods themselves" (§5.2, Limitations).

**What the abstract compresses away** ([DP-010](../../docs/design-principles.md#dp-10)). "On average several times
those of random changes" is true, and the per-document median loss excess
is near zero (App. E.2). The effect lives in a tenth of documents with a
confident prediction whose top two candidates differ along the band. And
the top band, which the title does not mention, raises the loss as much or
more when removed. The underreported sentence is the compression one in
App. E.4: activation-whitened truncation, which needs no Fisher term,
beats the paper's own consequence-ranked truncation in most models.

**What it does not move.** It does not test weight tying. Nine of its
ten models have separate input and output matrices. Qwen3-1.7B ties them,
by the Qwen3 report's model table, and the paper neither says so nor
separates it, so [SOTA-469](../practices.d/SOTA-469.md) gains no evidence either way. It does not
quantize the head, so [SOTA-317](../practices.d/SOTA-317.md)'s open question of reduced precision
against deletion is untouched.

Its equal-length comparison of logit distance against prediction change, and the per-document distribution that shows the average carried by a tenth of documents, are the whole evidence for [SOTA-tmpphisn](../practices.d/SOTA-tmpphisn.md), which tells readers to judge interventions on the final state by the prediction change, document by document; the untested implications for interpretation and editing are that practice's `promote_when`.
