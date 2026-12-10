---
number: 470
status: Proposed
formerly:
- SOTA-tmpduqvi
promote_when: >-
  A second group training subword tokenizers of different compression on
  the same corpus, at matched training FLOPs and at two or more budgets,
  with more than one seed per arm and downstream scores beside the loss,
  and finding the best compression on English near four bytes per token.
  A result on bits per byte alone does not count unless it reports each
  tokenizer's untrained baseline (SOTA-468).
title: 'Do not push English tokenizer compression much past four bytes per token'
version: 1
tags:
- representation-and-encoding
- training-optimization
date: '2026-12-09'
source:
- LIT-879
introduced_by:
- LIT-879
implementations: []
consensus: unreplicated
consensus_note: >-
  One group, 988 latent-tokenized and 320 subword models from 50M to 6.7B
  at budgets from 1e19 to 2e21 FLOPs, one run per point, learning rate
  fixed across sizes. The latent grid is unambiguous; the subword grid is
  four tokenizers whose top three differ by about 0.001 bits per byte. Its
  bits-per-byte scoring carries the tokenizer head start LIT-881
  describes, which no one has measured after training.
summary: >-
  Limisiewicz et al. (2026), [LIT-879](../literature.d/LIT-879.md). At fixed training FLOPs, the loss
  per byte is lowest near four bytes per token. Latent-tokenized models at
  compression 4 beat 1, 2, 6 and 8 at all eight budgets. SuperBPE, at 6.16
  bytes per token, was worse than ordinary 128k BPE at 4.57 at every budget.
  Longer tokens save sequence length but cost the model compute per byte.
extended_by:
- SOTA-tmpaj96n
---

<!-- inactive-ok-file: SOTA-464, SOTA-468, SOTA-tmpaj96n, SOTA-tmpbz20n — Proposed; cited as related work, its status noted where it bears -->
# SOTA-470: Do not push English tokenizer compression much past four bytes per token

## Source

- Limisiewicz et al. (2026), [LIT-879](../literature.d/LIT-879.md) — Compute Optimal Tokenization,
  Tables 1, 2 and 10. Read as [NOTE-446](../notes.d/NOTE-446.md).

## The practice

**Stop lengthening tokens at about four bytes each.** A tokenizer that
packs more bytes into a token shortens sequences, which looks like a
saving. At a fixed training budget it is not one past a point: each token
then carries more text through the same network, so the model spends less
compute per byte. On English web text the point is near four bytes per
token. Ordinary BPE at a 128k vocabulary sits at 4.57, already near it.

For vocabulary size this is a ceiling with a mechanism. A larger BPE
vocabulary raises compression, so growing the vocabulary for its own sake
([SOTA-464](SOTA-464.md)) stops paying where compression passes the optimum. The
paper does not vary vocabulary at fixed compression, so it does not say
where that is in V.

## The evidence

[LIT-879](../literature.d/LIT-879.md) trains a byte-level latent-tokenized model (a modified BLT
without hash embeddings) at fixed compression rates, and subword models
with four tokenizers, on DCLM, scoring C4 in bits per byte at 8,192 bytes
of context. Compute is exact total FLOPs. Its Law I extends Chinchilla's
fit ([LIT-068](../literature.d/LIT-068.md)) by counting data in bytes, and finds the equal-proportion
exponents again (0.475 latent, 0.501 subword) with about 60 training bytes
per non-embedding parameter.

**Latent models**, lowest bits per byte at each budget (Table 10):

| Budget | 1 | 2 | 4 | 6 | 8 |
|---|---|---|---|---|---|
| 1e19 | 1.1790 | 1.1178 | **1.1025** | 1.1095 | 1.1272 |
| 1e20 | 1.0158 | 0.9694 | **0.9601** | 0.9631 | 0.9751 |
| 2e21 | 0.8741 | 0.8491 | **0.8483** | 0.8543 | 0.8650 |

Compression 4 is lowest at all eight budgets.

**Subword models** (Table 2):

| Budget | Characters (1.01) | 90%-masked BPE (3.71) | 75%-masked BPE (4.16) | BPE (4.57) | SuperBPE (6.16) |
|---|---|---|---|---|---|
| 1e19 | 1.2678 | 1.0819 | 1.0709 | **1.0635** | 1.0682 |
| 1e20 | 1.0519 | 0.9554 | 0.9502 | **0.9461** | 0.9532 |
| 2e21 | 0.9027 | **0.8466** | 0.8469 | 0.8479 | 0.8582 |

SuperBPE loses to BPE at every budget. The masked-BPE arms keep all 128k
embedding rows and disable merges, so their embedding cost is BPE's.

## Conditions

- **An optimum over compression, not a ranking of tokenizers.** Schmidt
  et al. ([LIT-tmpgowld](../literature.d/LIT-tmpgowld.md)) vary algorithm, pre-tokenization and segmentation
  across 54 models of 350M, single runs, and find corpus token count
  correlates with downstream accuracy at r = +0.24, the wrong sign for
  "fewer tokens is better". On one BPE vocabulary, re-segmenting by
  shortest path cut tokens about 1% and cost 2.5 points (49.0 to 46.5).
  This practice holds the tokenizer's construction fixed; it does not
  compare tokenizers that differ in other ways.
- **English web text.** Per-language results are at one budget and the
  bytes-per-parameter constant runs from 57.8 to 96.3 across languages.
- **The optimum may fall with compute.** Law II fits one that does, but no
  latent grid point shows it, and the subword differences at 2e21 are
  about 0.001 bits per byte from single runs. Do not tune compression
  down on this basis yet.
- **Scored in bits per byte across tokenizers.** [LIT-881](../literature.d/LIT-881.md) shows an
  untrained model's bits per byte depends on the tokenizer; how much of
  that head start survives training is unmeasured ([SOTA-468](SOTA-468.md)). The
  latent grid shares one byte-level vocabulary and is less exposed.
- **Training cost, not inference.** At matched inference cost a 3.3B model
  at compression 4 beat a 6.7B model at 8 on HellaSwag, 70.6 against 68.6,
  but the paper's claim is about training compute. BLT ([LIT-tmpqo6u9](../literature.d/LIT-tmpqo6u9.md),
  Figure 1 and Table 2) finds that the inference-matched answer can flip
  with more data. In the 2.1e9 inference-FLOPs-per-byte class, BPE leads up
  to about 1T training bytes, 2.5 times its compute-optimal 400B. Past that,
  byte models with entropy patches of average size 6 and 8 and a larger
  latent model end below it in bits per byte, by a margin readable only off
  the plot. This is bits per byte only, from single runs, with [SOTA-468](SOTA-468.md)'s
  tokenizer head start running against the byte model, and patches are not
  a tokenizer's compression.

For other languages, [SOTA-tmpaj96n](SOTA-tmpaj96n.md) extends this practice with the same paper's per-language sweeps: the optimum rises with byte parity, to 8.09 bytes per token on Hindi at 1e20, so four is an English number. For choosing between tokenizers that differ in construction rather than compression, see [SOTA-tmpbz20n](SOTA-tmpbz20n.md).

## Known implementations

None in the record choose compression on this basis.
