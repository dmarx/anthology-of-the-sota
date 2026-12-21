---
number: 522
status: Deferred
formerly:
- SOTA-tmpawo4b
promote_when: >-
  A report that trains with on-the-fly filtering and tokenization and
  measures what it costs and buys against a pre-tokenized pipeline on the
  same data: loader throughput or GPU idle time at the training step rate,
  the cost of a tokenizer change in both, and whether the exact token stream
  a run saw can be reconstructed afterwards. What would not count: another
  training framework or model report that says it tokenizes on the fly, which
  is adoption, or a convenience argument with no measurement.
consensus: unassessed
consensus_note: >-
  Not assessed. The record holds one report that does it (LIT-865) and says
  "unlike previous approaches that utilize pre-tokenized data"; how far the
  field streams raw text against pre-tokenizing has not been looked at here.
title: 'Filter and tokenize raw text during training rather than pre-tokenizing it, so the tokenizer can change without rebuilding the dataset'
version: 1
tags:
- data-pipeline
- representation-and-encoding
- systems-optimization
date: '2026-12-10'
source:
# LIT-865 (OpenELM, §2.2) is the statement and the adoption: it filters and
# tokenizes on the fly and gives the convenience as the reason. It compares
# nothing.
- LIT-865
introduced_by: []
# Left empty: OpenELM presents it as a departure from "previous approaches"
# and names no origin, and the record holds no earlier statement.
implementations:
- OpenELM (CoreNet)
summary: >-
  Mehta et al. (2024), [LIT-865](../literature.d/LIT-865.md). Keep the corpus as raw text, and apply the
  length filters and the tokenizer in the data loader as training reads it,
  so that changing the tokenizer needs no new dataset. OpenELM skips
  sequences under 200 characters or 256 tokens this way. Stated as a
  convenience for prototyping, with no comparison and no throughput number.
  The same paper cannot say which 1.5T of its 1.8T tokens were trained on,
  which is the reproducibility cost the practice has to answer for.
---
<!-- pattern-ok-file: retired-citations SOTA-532 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-522: Filter and tokenize raw text during training rather than pre-tokenizing it, so the tokenizer can change without rebuilding the dataset

## What to do

This is a design choice stated without a measurement; filing it is not
endorsement ([DP-006](../../docs/design-principles.md#dp-6)). As OpenELM states it ([LIT-865](../literature.d/LIT-865.md), §2.2):

Store the training corpus as text. In the data loader, apply the filters and
then the tokenizer to each document as it is read, instead of tokenizing the
corpus once and training from token files. OpenELM applies two length
filters in the loader, skipping any sequence under 200 characters or under
256 tokens.

## Why

The reason given is the one in the title: "This facilitates seamless
experimentation with various tokenizers, thereby significantly simplifying
prototyping and research endeavors" ([LIT-865](../literature.d/LIT-865.md), §2.2). A pre-tokenized corpus
fixes the tokenizer, and a token-level filter, at the moment the dataset is
built; streaming defers both to the run. That matters most where tokenizers
are the thing being compared: [SOTA-532](SOTA-532.md) says to choose between
tokenizers by training models on them rather than by corpus statistics, and
each arm of such a comparison would otherwise need its own tokenized copy of
the corpus. OpenELM itself never changes its tokenizer; every model uses
LLaMA's.

## Conditions

**Nothing is measured.** OpenELM gives no loader throughput, no comparison
with a pre-tokenized pipeline and no tokenizer sweep. The benefit is the
authors' description of their workflow.

**It makes the token stream harder to state.** OpenELM's public sources come
to about 1.8T tokens and it trains on about 1.5T (350k steps at about 4M
tokens); how the mixture is sampled, and which 1.5T were seen, the paper
does not say ([LIT-865](../literature.d/LIT-865.md), Table 2, §2.3; [NOTE-429](../notes.d/NOTE-429.md)). A filter applied at read
time, whose token-level threshold depends on the tokenizer, means the
dataset a run trained on exists only as the run's own reading of it. If you
stream, log what was read, or record the sampler's seed and order, so the
run can be reconstructed. A paper that releases its framework as a
reproducibility contribution, as OpenELM does, needs this most.

**It moves tokenization onto the training hosts.** Tokenizing at the step
rate costs CPU in the loop, and whether it keeps up depends on the model's
step time and the host. Nothing here measures it. [SOTA-045](SOTA-045.md)'s advice to
profile data loading separately from training applies directly.

**Which filters are safe to defer.** A filter that depends on the tokenizer
(OpenELM's 256-token minimum) has to run after tokenization, so it changes
with the tokenizer; deduplication and quality filtering over the whole
corpus cannot be done per document at read time at all, and OpenELM does not
claim they are.

## Source

Mehta et al. (2024), [LIT-865](../literature.d/LIT-865.md) — OpenELM, §2.2, the statement and the
adoption. Read in full: [NOTE-429](../notes.d/NOTE-429.md).

## Known implementations

- OpenELM, in CoreNet
