---
status: Deferred
status_note: seeded from the abstract on 2026-12-10, as the dissent a filed practice names; not read
title: 'SuperBPE: Space Travel for Language Models'
version: 1
tags:
- representation-and-encoding
- signal-structure
date: '2026-12-10'
published: '2025-03-17'
arxiv: '2503.13423'
first_author: 'Liu'
keywords:
- 'tokenization'
- 'byte-pair encoding'
- 'superword tokens'
- 'pretokenization curriculum'
- 'encoding efficiency'
implementations: []
summary: >-
  Liu et al. (2025), [ARXIV-2503.13423](https://arxiv.org/abs/2503.13423). SuperBPE adds a pretokenization curriculum to BPE: it first learns subwords inside word boundaries, then lifts the whitespace restriction and learns "superword" tokens that span spaces. The abstract claims up to 33% fewer tokens than BPE at a 200k vocabulary and, in 8B models trained from scratch with model size, vocabulary size and training compute held fixed, a +4.0% average over 30 downstream tasks with 27% less inference compute.
---
<!-- inactive-ok-file: SOTA-tmpiplu5 — Proposed; cited as related work, its status noted where it bears -->

# LIT-tmps1vcc: SuperBPE: Space Travel for Language Models

Alisa Liu, Jonathan Hayase, Valentin Hofmann, Sewoong Oh, Noah A. Smith, Yejin Choi (2025), *COLM 2025* — [ARXIV-2503.13423](https://arxiv.org/abs/2503.13423)

## Key takeaways

- Claimed: nearly all LM tokenizers assume tokens are subwords inside word
  boundaries, and whitespace is not a reliable delimiter of meaning
  (multi-word expressions, compounds across languages, languages written
  without spaces).
- Claimed: SuperBPE, BPE with a curriculum that first learns subwords and
  then superwords bridging whitespace, encodes a fixed text with up to 33%
  fewer tokens than BPE on average at a vocabulary of 200k.
- Claimed: in 8B transformers pretrained from scratch, varying only the
  algorithm that learns the vocabulary at fixed model size, vocabulary size
  and training compute, SuperBPE gains +4.0% absolute on average across 30
  downstream tasks (+8.2% on MMLU) and needs 27% less compute at inference.
- Claimed, as an analysis: SuperBPE's segmentations are more uniform in
  per-token difficulty, perhaps because its tokens capture multi-word
  expressions that act as single semantic units.

*Seeded from the abstract, not a reading. What follows is what the work says about itself.*

The paper questions the default that a token must not cross a space,
builds a tokenizer that crosses spaces once its subword vocabulary is
learned, and trains matched 8B models on it and on ordinary BPE to compare
them downstream.

## Standing in the record

Registered as the dissent behind [SOTA-tmpiplu5](../practices.d/SOTA-tmpiplu5.md), which recommends keeping
word-boundary pre-tokenization and holds this paper in its `contested_by`:
the paper lets tokens cross spaces on purpose and reports downstream gains
over BPE. The record's other evidence about SuperBPE is [LIT-879](LIT-879.md)'s
bits-per-byte comparison, which finds it worse than BPE at every budget,
with compression and vocabulary size changed at the same time. `Deferred`
because nobody has read it here, not on merit; whether its 8B comparison
separates crossing spaces from compressing more is what a reading would
need to settle.
