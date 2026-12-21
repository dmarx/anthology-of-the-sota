---
number: 561
status: Deferred
formerly:
- SOTA-tmpjbl3q
promote_when: >-
  An ablation of weight decay on the n-gram table alone, everything else
  matched, reporting loss and downstream benchmarks (knowledge-heavy ones
  in particular, where SOTA-326 finds the table's gains) with more than one
  seed, and ideally the norms of rarely read rows over training, which
  would test the mechanism. What would not satisfy it: another model
  whose configuration lists the table with no decay, however many.
consensus: emerging
consensus_note: >-
  Every n-gram table recipe in the record that states its optimizer
  exempts the table from decay: Engram (LIT-869, Table 5), Qwen3.8-Flash-Next
  (LIT-152, §3.1) and DeepSeek-V4.1-Flash (LIT-877, §2.5). That is two
  labs, not three, and Qwen took Engram's design, so the second is not
  an independent choice. Over-Encoding (LIT-872) does not state the
  optimizer of its language-model runs. None of the three ablates it or
  gives a reason. Adoption, not evidence (DP-005).
title: 'Exempt an n-gram embedding table from weight decay, even when the rest of the model is decayed'
version: 1
tags:
- training-optimization
- model-architecture
date: '2026-12-10'
source:
# LIT-869 (§4.1, Table 5) is the earliest recipe in the record to exempt
# the table, and states it as configuration: Adam, 5x learning rate,
# weight decay 0.0 against 0.1 elsewhere. It gives no reason and no
# ablation, so it is the statement of the practice, not evidence for it.
# LIT-152 and LIT-877 repeat the choice, also unablated; they are
# adoption and are kept in the body and consensus_note (DP-005).
- LIT-869
introduced_by:
- LIT-869
extends:
- SOTA-326
implementations:
- Engram-27B and Engram-40B
- Qwen3.8-Flash-Next
- DeepSeek-V4.1-Flash
summary: >-
  Cheng et al. (2026), [LIT-869](../literature.d/LIT-869.md), Table 5. Engram trains its n-gram table
  with no weight decay while everything else is decayed at 0.1. Qwen and
  DeepSeek-V4.1 do the same. No paper ablates it or says why. The likely
  reason, that decoupled decay keeps shrinking rows no batch reads, is the
  record's conjecture and is unmeasured.
---
<!-- pattern-ok-file: retired-citations SOTA-326, SOTA-493 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-561: Exempt an n-gram embedding table from weight decay, even when the rest of the model is decayed

## What to do

When you add an n-gram embedding table ([SOTA-326](SOTA-326.md)), put its rows in a
parameter group with weight decay 0, and leave the rest of the model's
decay as it is. This extends [SOTA-326](SOTA-326.md):
the table is that practice's, and this is how to train it.

The three recipes in the record:

| model | table optimizer | table LR | table decay | elsewhere |
|---|---|---|---|---|
| Engram-27B, -40B ([LIT-869](../literature.d/LIT-869.md), Table 5) | Adam | 5× | 0.0 | 0.1; backbone on Muon |
| Qwen3.8-Flash-Next ([LIT-152](../literature.d/LIT-152.md), §3.1) | Adam | not stated | disabled | Muon and AdamW |
| DeepSeek-V4.1-Flash ([LIT-877](../literature.d/LIT-877.md), §2.5, §4.2.2) | Sinkhorn-balanced momentum ([SOTA-493](SOTA-493.md)) | 5× | none | 0.1 on Muon and AdamW |

V4.1 drops the Adam half and keeps the no-decay half. It also drops decay
on the token embedding and output head, which share the table's update.

## Why

**Nobody says.** [LIT-869](../literature.d/LIT-869.md) gives the setting in its training description
("updated using Adam ... with a learning rate scaled by 5× and no weight
decay") and in Table 5, with no reason. [LIT-152](../literature.d/LIT-152.md) says only that "the
n-gram embedding table runs on Adam with weight decay disabled". [LIT-877](../literature.d/LIT-877.md)'s
stated reason for its update is optimizer memory; that its update carries
no decay is stated, not argued.

**A plausible mechanism, unmeasured.** A hashed n-gram table has millions
of rows per head, and most are read by few batches. Decoupled weight decay
shrinks every row at every step whether or not it was read, so a rarely
read row decays between the updates that train it. [SOTA-326](SOTA-326.md)'s Conditions
record the same conjecture. The same aim shows in V4.1's update, which
zeroes the update of any row with near-zero gradient, so an unread row is
left exactly as it was. The paper gives that as a numerical safeguard, not
as a reason.

## Conditions

- **No evidence.** Configuration in three models, two labs, no ablation
  and no stated reason. Filed `Deferred` because the instruction is real
  and followed, and nothing has tested it
- **Not the same as exempting embeddings.** Engram's Table 5 lists one
  weight decay, 0.1, and an exemption for the table alone; V4.1 exempts
  the token embedding and head as well. Whether the rule belongs to hashed tables or
  to lookup matrices in general is not separated by anything here
- **Goes with a raised learning rate in two of three.** Engram and V4.1
  pair it with a 5× learning rate on the table; Qwen does not say. The two
  settings are never varied apart

## Source

Cheng et al. (2026), [LIT-869](../literature.d/LIT-869.md), §4.1 and Table 5.

## Known implementations

- Engram-27B and Engram-40B, Qwen3.8-Flash-Next, DeepSeek-V4.1-Flash
