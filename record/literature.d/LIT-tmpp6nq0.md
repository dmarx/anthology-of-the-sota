---
status: Active
title: 'Retrofitting Large Language Models with Dynamic Tokenization'
version: 1
tags:
- representation-and-encoding
- adaptation-and-tuning
- inference-optimization
date: '2026-12-09'
published: '2024-11-27'
arxiv: '2411.18553'
first_author: 'Feher'
keywords:
- 'dynamic-tokenization'
- 'hypernetwork'
- 'zero-shot-tokenizer-transfer'
- 'embedding-prediction'
- 'vocabulary-expansion'
- 'sequence-compression'
- 'multilingual'
- 'prefilling'
- 'approximate-nearest-neighbour'
- 'xlm-r'
- 'mistral-7b'
implementations:
- github.com/DariusFeher/dynamic-tokenization
summary: >-
  Feher, Vulić and Minixhofer (2024), [ARXIV-2411.18553](https://arxiv.org/abs/2411.18553), ACL 2025. Merge
  the most frequent adjacent subwords within each batch, up to word
  boundaries, and embed the merged tokens with a pretrained hypernetwork.
  On XLM-R with a LoRA adapter trained for it, word-level merging shortens
  XNLI inputs by 22.5% at 1.9 points of accuracy (73.9 to 72.0) and UNER
  by 26.4% at 1.7 F1. On a frozen Mistral-7B the cost is larger than the
  abstract's "minimal": five-language MMLU falls from 61.2 to about 55 at
  a 17% shorter prompt, by the plot, and about 4 of those points are lost
  before any merging, from the hypernetwork's embeddings alone. One seed
  throughout; the speed-up is a FLOP count, not a timing.
---
<!-- inactive-ok-file: SOTA-470, SOTA-tmpc3lqw, SOTA-tmpxzxqo — Deferred/Proposed; cited as related work, its status noted where it bears -->

# LIT-tmpp6nq0: Retrofitting Large Language Models with Dynamic Tokenization

Darius Feher, Ivan Vulić and Benjamin Minixhofer (2024), University of
Cambridge, [ARXIV-2411.18553](https://arxiv.org/abs/2411.18553), submitted 27 November 2024, v3 June 2025,
ACL 2025. Code on GitHub. It repurposes the embedding hypernetwork of
Minixhofer et al.'s Zero-Shot Tokenizer Transfer (arXiv 2405.07883).

## Key takeaways

- **The method** (§3.1, Algorithm 1): tokenize a batch with the model's
  own tokenizer, then apply m BPE-style merges of the most frequent
  adjacent pair *within that batch*, never across a pre-token (word)
  boundary. Word-level is the ceiling, called 100% reduction. Each merged
  token's embedding comes from the hypernetwork, which composes it from its
  subword pieces. No merge table or vocabulary is stored
- **Only where the sequence is known in advance**: encoders, and prefill
  and scoring in decoders. For scoring, only the prompt is merged; the
  answer is scored under the original tokenizer from the last hidden state
  (§4.2). Generation needs a bounded vocabulary, handled separately
- **Encoder, XLM-R (size not stated), LoRA trained jointly for the task
  and for merged inputs, one seed** (Tables 2, 3, 5, 6). XNLI, 13
  languages, word-level merging: 22.5% shorter, accuracy 72.0 against
  73.9 with the original tokenizer. UNER, 5 test sets: 26.4% shorter, F1
  77.0 against 78.8. The compression adapter is rank 128 against the task
  adapter's 32 on XNLI, and at zero merges it scores about 74.3, above the
  baseline (Figure 2a, read from the plot); against that, word-level
  merging costs about 2.3 points
- **The hypernetwork is what makes it work, against averaging.** Fast
  Vocabulary Transfer (mean of subword embeddings) at word level: XNLI
  68.2 against 71.1 with hypernetwork embeddings, UNER 56.3 against 74.6,
  same task adapter (Tables 2, 3). FVT falls steeply past about 30%
  reduction on every curve
- **Decoder, Mistral-7B, zero-shot, no training** (Figure 4, read from the
  plot). Five-language Global-MMLU-lite, baseline 61.2. Hypernetwork input
  embeddings with no merging already score about 57.3. At 50% of the
  word-level reduction (17% shorter prompts, 905.9 to about 752 tokens)
  about 55.3, and about 48 at word level. MT-Bench first turn, baseline
  7.3: about 7.1–7.2 at 40–50% (6% shorter) with the original output
  embeddings. Hypernetwork *output* embeddings cost more than its input
  embeddings
- **A 1M-token vocabulary for generation** (Appendix C, Tables 9, 10):
  BPE on English MADLAD-400 adds to Mistral's 32k, longest-prefix
  tokenization, hypernetwork embeddings for all 1M, ScaNN retrieval of the
  next token. MMLU English 55.9 against 61.8 at 13.6% shorter prompts.
  MT-Bench 6.64 against 7.46 with the same repetition penalty; the
  original setting without it scores 7.54. ScaNN beat exhaustive search
  (6.26 against 5.24 without the penalty), which the authors call
  contrary to expectation and attribute to regularizing noise, untested
- **Speed is computed** (Table 4, Appendix E): FLOPs per MMLU sample fall
  from 14.4T to 9.7T in French at word level, with the hypernetwork at
  0.5–3.0% of the total. No wall-clock time, latency or throughput is
  measured, and decoder runs used batch size 1 on one RTX 4090

## Standing in the anthology

**Filed as the record's only measurement of changing a trained model's
token boundaries at inference without retraining it, and of what that
costs.** It answers a question the record's tokenizer practices set aside.
[SOTA-007](../practices.d/SOTA-007.md) says the tokenizer "cannot be revised without retraining"; this
paper revises it per batch on a frozen 7B decoder and pays for it in
accuracy, so the sentence holds as a statement about cost, not
possibility. Read in full: [NOTE-tmpbj9ku](../notes.d/NOTE-tmpbj9ku.md).

**Does compression cost quality? Yes, and the price depends on whether
anything is trained.** With a LoRA adapter trained for merged inputs, an
encoder (XLM-R) loses about 2 points for 22–26% shorter sequences. A
frozen 7B decoder loses about 6 MMLU points for 17% shorter prompts, most
of it from the hypernetwork's embeddings rather than from the merging,
and about 13 points at word level. The abstract calls the decoder result
"minimal performance degradation at up to 17%"; the figure behind it does
not support "minimal" for MMLU. It does for MT-Bench, where the reduction
was 6%.

**What the abstract omits** ([DP-010](../../docs/design-principles.md#dp-10)). "Less than 2%" is absolute
points against an adapter of a quarter the rank. "Substantially improving
inference speed" is a FLOP estimate. "Promoting fairness across
languages" refers to compute allocation: non-English inputs shrink more
(Greek 33%, Arabic 31%, English 15%), but the accuracy loss is also larger
there (Turkish −4.9, Arabic −3.8, English −1.6), so the accuracy gap
between languages widens slightly.

**What it does not move.** The record's compression optimum,
[SOTA-470](../practices.d/SOTA-470.md), is about training compute at matched FLOPs. This paper
trains nothing at a new compression and never reports bytes per token.
For English the headroom it finds is small anyway: word-level merging
shortens English MMLU prompts by 15% (682 to 578 tokens) and XNLI English
by 14.7%.

[SOTA-tmpxzxqo](../practices.d/SOTA-tmpxzxqo.md) files its method as a practice, deferred because the speed is a FLOP count, and takes its input-only against input-and-output embedding arms on Mistral-7B for the frozen-decoder clause. [SOTA-tmpc3lqw](../practices.d/SOTA-tmpc3lqw.md) takes its word-level comparison of hypernetwork embeddings with FVT (UNER 74.6 against 56.3) as a second set of tokenizers for the hypernetwork route.
