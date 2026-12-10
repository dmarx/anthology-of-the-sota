---
status: Deferred
promote_when: >-
  End-to-end prefill or encoding latency and throughput, measured with the
  per-batch merging and the hypernetwork in the loop at realistic batch
  sizes, set against the accuracy lost at the same sequence reduction, on a
  model other than the two in LIT-tmpp6nq0 and with more than one seed. What
  would not count: a FLOP estimate or a sequence-length ratio, which is what
  the record already has (SOTA-tmp9sqkn), or a further accuracy result with no
  timing beside it.
consensus: unreplicated
consensus_note: >-
  One group, one paper (LIT-tmpp6nq0), which depends on the hypernetworks
  of a paper sharing two of its authors (LIT-tmph0tqc). No other group in
  the record has re-segmented a trained model per input.
title: 'To shorten inputs whose text is known in advance, merge frequent adjacent subwords per batch up to word boundaries and embed the merged tokens with a hypernetwork; on a frozen decoder replace only the input embeddings'
version: 1
tags:
- inference-optimization
- representation-and-encoding
- adaptation-and-tuning
date: '2026-12-10'
source:
# LIT-tmpp6nq0 (dynamic tokenization) is the only measurement: XLM-R with a
# LoRA adapter trained for merged inputs, and a frozen Mistral-7B with no
# training, including the input-only against input-and-output embedding arms
# that the last clause of the title rests on.
- LIT-tmpp6nq0
introduced_by:
- LIT-tmpp6nq0
extends:
# The merged tokens' embeddings come from SOTA-tmpc3lqw's hypernetwork; with
# the mean of pieces instead, UNER fell 18 points further.
- SOTA-tmpc3lqw
implementations:
- github.com/DariusFeher/dynamic-tokenization
summary: >-
  Where the whole input is known before the model runs (an encoder, a
  decoder's prefill or scoring), merge the batch's most frequent adjacent
  subword pairs, never across a word boundary, and embed each merged token
  with a hypernetwork trained for the model ([LIT-tmpp6nq0](../literature.d/LIT-tmpp6nq0.md)). An XLM-R encoder with an
  adapter trained for it lost 1.9 XNLI points for 22.5% shorter inputs. A
  frozen Mistral-7B lost about 6 MMLU points for 17% shorter prompts, most of
  it from the hypernetwork's embeddings rather than the merging, and less when
  only its input embeddings were replaced. One seed, and the speedup is a FLOP
  count. Deferred until someone times it.
---
<!-- inactive-ok-file: SOTA-tmp9sqkn, SOTA-tmpc3lqw — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpxzxqo: To shorten inputs whose text is known in advance, merge frequent adjacent subwords per batch up to word boundaries and embed the merged tokens with a hypernetwork; on a frozen decoder replace only the input embeddings

## What to do

If you need shorter sequences from a trained model and the text is known
before the model runs, which is encoding, and prefill and option scoring in a
decoder:

1. Tokenize the batch with the model's own tokenizer.
2. Apply m BPE-style merges of the most frequent adjacent token pair *within
   this batch*, never across a pre-token (word) boundary. Word level is the
   most it can compress.
3. Embed every token of the merged batch with a hypernetwork trained for this
   model ([SOTA-tmpc3lqw](SOTA-tmpc3lqw.md)), caching frequent tokens' embeddings.
4. **Encoder**: train an adapter on merged inputs, if you can train anything.
5. **Frozen decoder**: replace only the input embeddings. Keep the last
   hidden state and score the answer under the *original* tokenizer with the
   *original* output embeddings.

It does not apply to generated text, whose tokens are not known in advance.

## Why

**With an adapter, an encoder lost about two points for a fifth shorter
input.** [LIT-tmpp6nq0](../literature.d/LIT-tmpp6nq0.md) trained a LoRA adapter on XLM-R for the task and for merged
inputs jointly, on English, and evaluated zero-shot in other languages. At
word level XNLI over 13 languages was 72.0 against 73.9 with the original
tokenizer, with sequences 22.5% shorter, and UNER over five test sets 77.0
against 78.8 at 26.4% shorter (Tables 2, 3). The hypernetwork mattered: with
the same task adapter, word-level merging scored 71.1 XNLI and 74.6 UNER with
hypernetwork embeddings and 68.2 and 56.3 with the mean of the pieces. That
is why this practice extends [SOTA-tmpc3lqw](SOTA-tmpc3lqw.md).

**On a frozen decoder, keep the original output embeddings.** On Mistral-7B,
with no training, five-language Global-MMLU-lite with the hypernetwork's input
embeddings and the original output embeddings scored about 57.3 before any
merging and about 55.3 at 17% shorter prompts, against 61.2 for the original
model; with the hypernetwork's output embeddings as well, it was lower by 1–3
points at most reductions (Figure 4a, read from the plot). MT-Bench's first
turn held at about 7.1–7.2 against 7.3 with the original output embeddings at
6% shorter, and about 6.0–6.6 with the hypernetwork's (Figure 4b). One model,
one seed, plot readings. This is the weakest clause in the title and the
cheapest to follow.

## Conditions

**The decoder cost is not "minimal".** The abstract says "minimal performance
degradation at up to 17%". For MMLU that is about 6 points, and about 13 at
word level (about 48). Most of it, about 4 points, is there before any
merging, from the hypernetwork's input embeddings alone; the merging is a
smaller share. For MT-Bench, where the reduction was only 6%, "minimal" holds.

**The speed is a FLOP estimate.** Main-model FLOPs per MMLU sample fall from
14.4T to 9.7T in French at word level, with the hypernetwork 0.5–3.0% of the
total (Table 4). No latency, throughput or wall-clock time is measured, the
per-batch merging cost is called "minimal" without a number, and the decoder
runs used batch size 1 on one RTX 4090. That is why this practice is
`Deferred`: its whole point is speed, and nobody has measured any
([SOTA-tmp9sqkn](SOTA-tmp9sqkn.md)).

**The adapter comparison is confounded.** The compression adapter has rank 128
against the task adapter's 32, and at zero merges it scores about 74.3, above
the 73.9 baseline (Figure 2a); against its own zero-merge point word level
costs about 2.3 points. That the trained encoder loses less than the frozen
decoder also varies model, task and size at once.

**Compression and loss are both larger outside English.** XNLI inputs shrank
33% in Greek and 31% in Arabic against 15% in English, and accuracy fell 4.9
in Turkish and 3.8 in Arabic against 1.6 in English. "Fairness across
languages" in the paper means equal compute, not equal quality.

**A merge depends on the batch.** The same input can be segmented differently
beside different neighbours. The decoder results are at batch 1, where this
does not arise, and the effect is not studied.

**It needs a hypernetwork for the model**, about three days on a TPU v4-32 for
a 7B model, and only XLM-R and Mistral-7B have been tried.

## Source

Feher, Vulić and Minixhofer (2024), [LIT-tmpp6nq0](../literature.d/LIT-tmpp6nq0.md), read as [NOTE-tmpbj9ku](../notes.d/NOTE-tmpbj9ku.md).

## Known implementations

- github.com/DariusFeher/dynamic-tokenization
