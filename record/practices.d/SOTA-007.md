---
number: 7
status: 'Active'
title: 'BPE tokenization for open vocabulary tasks'
version: 2
history:
- version: 2
  date: '2026-09-25'
  note: >-
    "Every model in this record tokenises this way" was false once
    LIT-679 (H-Net) was filed. H-Net is a byte-level model, and a matched
    comparison that ties BPE at one stage of learned chunking and beats it at
    two, at up to 1.3B-equivalent FLOPs. The sentence is amended. The
    recommendation and status are unchanged. One group at small scale does
    not make this contested.
tags:
- representation-and-encoding
date: '2026-08-24'
source:
- LIT-003
introduced_by:
- LIT-003
summary: >-
  Sennrich et al. (2015), [LIT-003](../literature.d/LIT-003.md) — [ARXIV-1508.07909](https://arxiv.org/abs/1508.07909).
implementations:
- llama2
---

<!-- inactive-ok-file: SOTA-464, SOTA-470, SOTA-tmpc3lqw, SOTA-tmpca8a7, SOTA-tmpiplu5, SOTA-tmplsq0e, SOTA-tmpxzxqo — Deferred/Proposed; cited as related work, its status noted where it bears -->
<!-- inactive-ok-file: SOTA-418 — Proposed; named as the controlled challenge to this
     default, which is what its standing says about it -->

# SOTA-007: BPE tokenization for open vocabulary tasks

## Source

Sennrich et al. (2015), [LIT-003](../literature.d/LIT-003.md) — [ARXIV-1508.07909](https://arxiv.org/abs/1508.07909).

## Known implementations

- llama2

## The problem it solved

A word-level vocabulary has to be closed, so anything outside it becomes an
unknown token and the model can neither read nor produce it — names, numbers,
morphology, code, any language with productive compounding. A character-level
vocabulary is open and pays for it in sequence length.

The recommendation originates in [LIT-003](../literature.d/LIT-003.md), written for neural machine
translation with RNN encoder-decoders on WMT tasks. There the standard fix for
out-of-vocabulary words was to back off to a dictionary outside the model.
Sennrich et al. instead encoded rare and unknown words as sequences of subword
units, adapting byte pair encoding from compression into segmentation. That
made the model itself open-vocabulary, and it improved translation of rare
words specifically.

BPE takes the middle: start from characters, repeatedly merge the most
frequent adjacent pair, stop at a chosen vocabulary size. Frequent words end
up as single tokens, rare ones decompose into pieces, and **nothing is ever
out of vocabulary** because the character level is always available underneath.
That property — open vocabulary at a bounded size — is why almost every model in
this record tokenises this way. One exception is BLT ([LIT-tmpqo6u9](../literature.d/LIT-tmpqo6u9.md)),
which matches a 128k BPE model at 8B and 4.5T bytes, FLOP-matched, by one
point of average from one pair of runs. The other is H-Net ([LIT-679](../literature.d/LIT-679.md)), a
byte-level model that learns its own chunk boundaries. At matched data and
FLOPs it ties a BPE Transformer with one stage of chunking and beats it with
two on downstream average, up to 1.3B-equivalent FLOPs and at twice the wall-clock
([SOTA-418](SOTA-418.md)). That is one group at small scale. It is a
controlled challenge to this default, not a replacement for it.

## What the choice costs, which the title does not say

The vocabulary size is a real trade and it is set once, before training.
Larger means shorter sequences and so cheaper attention, and a larger
output layer whose cost is paid on every token. The input embedding is a
lookup whose per-token compute does not grow with V, so it costs memory,
not FLOPs ([LIT-872](../literature.d/LIT-872.md)). Shorter sequences also mean less compute per
byte for the whole network, and that has an optimum: at fixed training
compute, English loss is lowest near four bytes per token, and SuperBPE
at 6.16 is worse than BPE at every budget from 1e19 to 2e21 ([LIT-879](../literature.d/LIT-879.md),
[SOTA-470](SOTA-470.md)). How the optimum moves with model size is [SOTA-464](SOTA-464.md),
whose constants are contested. Compression is not the whole of it:
across 54 models of 350M, BPE, Unigram and WordPiece were statistically
level and token count correlated with accuracy at r = +0.24, the wrong
sign ([LIT-tmpgowld](../literature.d/LIT-tmpgowld.md)). BPE is a default nothing in the record has beaten at
small scale in English, not a measured best. Smaller means
the reverse, plus worse handling of anything the merges did not reach.

The merges are also fit to a corpus, so a tokeniser trained on one
distribution is systematically inefficient on another — a language, a
programming language or a domain under-represented at fitting time spends
more tokens per unit of meaning until the tokeniser is replaced, and
replacing it is not free. The cheapest route averages each new token's
old pieces and lets further training do the rest: on BERT-base, with one
epoch of in-domain masked-language modelling, a domain tokeniser cost
0.03–1.56 F1 at full vocabulary size and beat random new rows by up to 12
points ([LIT-tmpnfi8d](../literature.d/LIT-tmpnfi8d.md), three runs). Similarity-weighted initialisations
([LIT-tmpsyzd7](../literature.d/LIT-tmpsyzd7.md), [LIT-tmpoinog](../literature.d/LIT-tmpoinog.md)) start further ahead of random rows and still lead them by about a point after billions of tokens of continued training; no paper compares them with the plain mean once training follows ([SOTA-tmpbut5w](SOTA-tmpbut5w.md)). With no further training at all,
the best published route trains a model-specific hypernetwork to predict
embeddings for the new tokeniser:
[LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md) moved Mistral-7B to a code tokeniser that way, and with 800M
tokens of further training it scored 27.6 pass@1 against the original's 28.1,
one run, on top of the hypernetwork's own training.

That last point is the reason this is worth a body rather than a line. The
tokeniser is one of the few decisions that cannot be revised without
further training at no cost: a frozen 7B model can be re-segmented per input
with such a hypernetwork, and loses 3–6 points on English MMLU doing it ([LIT-tmpp6nq0](../literature.d/LIT-tmpp6nq0.md)).
Its failure mode is a quiet tax rather than an error.

When little or no training can follow a tokenizer change, the hypernetwork route has its own practice, [SOTA-tmpc3lqw](SOTA-tmpc3lqw.md), with what it costs and where a decoder still loses; the per-input re-segmentation is [SOTA-tmpxzxqo](SOTA-tmpxzxqo.md), deferred until someone times it.

How a BPE vocabulary is used and built matters as well as its size. In [LIT-tmpgowld](../literature.d/LIT-tmpgowld.md)'s 350M runs, segmenting a BPE vocabulary by fewest tokens instead of its merges cost 2.5 points ([SOTA-tmpca8a7](SOTA-tmpca8a7.md)), letting tokens cross spaces did worst in the one family tested ([SOTA-tmpiplu5](SOTA-tmpiplu5.md)), and top-down methods did best when seeded with a BPE vocabulary, matching plain BPE rather than beating it ([SOTA-tmplsq0e](SOTA-tmplsq0e.md)).
