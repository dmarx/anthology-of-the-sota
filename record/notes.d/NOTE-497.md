---
number: 497
status: Skimmed
formerly:
- NOTE-tmpr2i5s
paper: LIT-902
title: 'Deep Learning Recommendation Model for Personalization and Recommendation Systems'
version: 1
date: '2026-12-10'
summary: >-
  Skimmed for one question. DLRM keeps its embedding tables out of data parallelism by placing whole tables on separate devices and exchanging looked-up vectors with a personalized all-to-all; it does not split a table by rows.
---
<!-- pattern-ok-file: retired-citations LIT-902, SOTA-586 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# NOTE-497: Deep Learning Recommendation Model for Personalization and Recommendation Systems

*What was read: the abstract and the parallelism section (§3, the
paragraphs on combined model and data parallelism and Figure 2's caption,
as extracted text). Not read: the model description in detail, the data
generation, the experiments and their results. Read on 2026-12-10 to check
what [SOTA-586](../practices.d/SOTA-586.md) names it for.*

## Contribution

From what was read: a reference recommendation model with an open
implementation, and a combined model- and data-parallel training scheme
for it.

## Key insight

Embedding tables hold most of the parameters but little compute; MLPs are
the reverse. So parallelize them differently: tables by model parallelism,
MLPs by data parallelism.

## Key results

Not read. The section read defers a performance study of the parallel
scheme to "forthcoming work".

## Claims

Not filled: this is a skim.

## Method

As far as §3 describes it:

- Several embedding tables each need "in excess of multiple GBs", which
  makes replicating them for data parallelism prohibitive.
- Embedding operators are mapped explicitly to different devices, so each
  device holds some of the tables whole. After the lookup each device has
  its tables' vectors for the whole mini-batch.
- A personalized all-to-all, implemented as a butterfly shuffle, splits
  those vectors along the batch and sends them to the devices that run the
  data-parallel top MLP. In that version the transfers are explicit copies.
- MLP gradients are all-reduced and applied synchronously.

## Bearing on the record

- [SOTA-586](../practices.d/SOTA-586.md) (shard a very large input embedding table by rows and read
  it by all-to-all) says the technique is older than its source and names
  DLRM. DLRM is the older, narrower form: table-wise model parallelism with
  an all-to-all, no row sharding of one table. The practice's origin was
  left empty and DLRM cited in its body.

## Limitations

Not assessed. The scheme is described, not measured, in the version read.

## Open questions

- Which paper first split a single embedding table by rows across ranks?
  The record has not searched for it.
