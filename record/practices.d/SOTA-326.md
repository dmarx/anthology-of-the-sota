---
number: 326
status: Proposed
formerly:
- SOTA-tmp0fz4e
promote_when: >-
  A group other than Qwen ablates n-gram table placement (one layer against
  the same budget split over several, early against deep) and the trade
  against expert parameters, and reports downstream benchmarks with seed
  variance, not loss alone. The present evidence is one team, one scale and
  single runs, with most placement differences under a point. A second paper
  that adopts one early table without ablating it does not count.
title: 'Add n-gram embedding memory as one table read early in the network, on top of the expert budget rather than in place of experts'
version: 2
history:
- version: 2
  date: '2026-12-09'
  note: >-
    Engram (LIT-869), the paper the Qwen report took its gate and
    allocation protocol from, is now in the record. It ran the same
    expert-for-table trade and found downstream gains where Qwen found
    none, so the second instruction is contested and SOTA-471
    recommends the opposite. Its placement sweep agrees with the first
    instruction. Instructions and status unchanged.
tags:
- model-architecture
- systems-optimization
date: '2026-09-22'
source:
- LIT-152
introduced_by:
- LIT-152
contested_by:
- LIT-869
consensus: contested
consensus_note: >-
  Contested on the second instruction. DeepSeek's Engram paper
  (LIT-869) traded experts for table parameters at a fixed total, as
  LIT-152 did, and found gains on all 27 benchmarks where Qwen found none.
  Both groups agree on the loss optimum, and on putting the table early.
  Both are single runs. The broader idea, capacity in deterministically
  addressed tables held off the accelerator, has independent adopters:
  Gemma 3n and Gemma 4 E2B/E4B (token-keyed, LIT-545) and RWKV-8's
  DeepEmbed. DeepSeek-V4.1-Flash ships Engram at 196B in two modules
  (LIT-877), without ablating it or comparing table with experts. That
  is adoption, not evidence on either instruction (DP-005).
implementations:
- Qwen3.8-Flash-Next
summary: >-
  Qiu et al. (2026), [LIT-152](../literature.d/LIT-152.md) — Qwen3.8-Flash-Next's ablations. One n-gram
  embedding table at layer 2 takes loss from 1.585 to 1.541 and the benchmark
  average from 45.44 to 47.94. Splitting the same table across two layers
  buys nothing, and no depth clearly wins. Trading experts for table
  parameters at a fixed total lowers loss slightly and moves no downstream
  benchmark. Grown on top of the budget, the table keeps lowering loss after
  downstream accuracy has flattened. Layer 2 is a systems choice: the
  host-memory prefetch overlaps layer 1.
explained_by:
- THEORY-136
extended_by:
- SOTA-tmp8bk59
- SOTA-tmpifitm
- SOTA-tmpjbl3q
---

<!-- inactive-ok-file: SOTA-471, SOTA-tmp32kcl, SOTA-tmp7eciq, SOTA-tmp8bk59, SOTA-tmpifitm, SOTA-tmpjbl3q, SOTA-tmpk01um — Proposed, filed from Engram as the opposite of this practice's second instruction; cited as the contesting practice -->

# SOTA-326: Add n-gram embedding memory as one table read early in the network, on top of the expert budget rather than in place of experts

## Source

Qiu et al. (2026), [LIT-152](../literature.d/LIT-152.md) — §2.3, Tables 7–9. All runs at 300 tokens per
active parameter.

## The practice

An n-gram embedding layer uses the short n-grams ending at each token as
keys into a large table, and adds the retrieved vectors to that token's
representation. It adds parameters without adding per-token FLOPs. Because
the addresses depend only on the input ids, the table can be kept in host
memory and prefetched. Qwen3.8-Flash-Next holds 51B parameters this way,
next to a 125B-A6B backbone. Routed experts cannot be fetched this way, because
their address is a router's output: EdgeMoE ([LIT-874](../literature.d/LIT-874.md)) has to predict
them from the earlier layers' routing, and notes that hash-routed experts,
whose address is the token, can be prefetched exactly as this table is.

What the offload costs has been measured twice, and at inference only. A
100B-parameter Engram table in host DRAM, read at block 2 of dense 4B and
8B models and prefetched while block 1 runs, cost 1.9% and 2.8% of
throughput serving 512 sequences on an H800 ([LIT-869](../literature.d/LIT-869.md), Table 4).
Over-Encoding's table offloaded to CPU cost a dense 1B model 7% of decode
speed at batch 1 and 1% at batch 64 on one A100 ([LIT-872](../literature.d/LIT-872.md), Table 7). Neither
measures an offloaded table in training. There [LIT-872](../literature.d/LIT-872.md) reports a 25%
slowdown under plain FSDP, against 4.6% and 8.3% in its Table 6 with the
table row-sharded across data-parallel ranks and read by all-to-all.

The report's ablations support three instructions, and they are the whole
practice. All three originate in [LIT-152](../literature.d/LIT-152.md)'s §2.3, where the Qwen team ablated
table placement (Table 7), the trade against experts at a fixed total (Table
8) and table size on top of the budget (Table 9) to justify Qwen3.8-Flash-Next's
single 51B-parameter table at layer 2.

**Use one table, and put it early.** At a fixed table budget (Table 7):

| placement | loss | benchmark avg |
|---|--:|--:|
| no n-gram table | 1.585 | 45.44 |
| layer 1 | 1.541 | 47.30 |
| **layer 2** | **1.541** | **47.94** |
| layer 15 | 1.543 | 47.37 |
| layer 25 | 1.541 | 47.40 |
| layers 2 + 15 | 1.541 | 47.01 |
| layers 2 + 25 | 1.540 | 47.75 |

Engram ([LIT-869](../literature.d/LIT-869.md), §6.2) agrees, on a 3B MoE with a 1.6B table. Its
sweep of a single table found layer 2 best (loss 1.770, against 1.808
with no table), and worse the deeper it went. Splitting the same budget
over layers 2 and 6 gave 1.768, which that paper calls "even better" and
which is well inside single-run noise. DeepSeek-V4.1-Flash ([LIT-877](../literature.d/LIT-877.md)) reads two
Engram modules at the same depths as Engram-27B (layers 1 and 14,
zero-indexed), and gives a systems reason: "to balance memory usage across
training pipeline stages".

Adding a table is worth about 2.5 points of average. *Where* it goes is worth
well under one point, and the report reads that correctly: "No single depth
regime consistently dominates", and "a single N-gram embedding layer is
sufficient". The ordering was the same under full attention and under
Gated DeltaNet. **The reason for layer 2 is not quality.** It lets the
host-memory fetch overlap the first layer's compute, so the table costs no
latency.

**Do not pay for it with experts.** Holding the total parameter count fixed
and removing experts to fund the table (Table 8), loss is lowest at a 10×
vocabulary (25% of parameters): 1.197 against 1.202. That matches the
allocation sweet spot Engram reported ([LIT-869](../literature.d/LIT-869.md), §3.1). Out-of-domain
perplexity barely moves, and the report finds "no clear improvement over
the MoE-only baseline" downstream. The table and the experts are not
substitutes. The table is capacity you add, not capacity you reallocate.

**This instruction is contested.** Engram ([LIT-869](../literature.d/LIT-869.md), Table 1) made
the same trade at 26.7B total and 3.8B active parameters. It cut routed
experts from 72 to 55 for a 5.7B-parameter table, and scored higher than
the pure-MoE model on all 27 benchmarks, 15 of them by 2 to 5 points.
[SOTA-471](SOTA-471.md) files that as the opposite recommendation. The two runs
differ in training length (about 69 tokens per active parameter there,
300 here), backbone (mHC with per-branch gating there, Gated-DeltaNet
hybrid here) and benchmark suite. Neither reports seeds. Nothing in either
paper says which difference decides it.

**Expect loss to overstate the gain as the table grows.** Adding table
parameters on top (Table 9), loss falls steadily from 20× to 200× of the
base vocabulary (1.553 → 1.526). MMLU is flat from 50× on, GSM8K *falls*
from 65.09 to 62.96, and C-Eval rises from 71.75 to 74.94. Past a modest
size, a bigger table buys mainly knowledge-heavy and Chinese-language
benchmarks. Choose its size on the benchmarks you care about, not on loss.
Engram shows the same parting at 27B. Adding 12.8B more table at the same
active parameters (Engram-40B) lowered validation loss from 1.622 to 1.610
and scored below Engram-27B on HumanEval (38.4 against 40.8), MBPP, C3 and
MATH ([LIT-869](../literature.d/LIT-869.md), Table 1). The authors attribute this to under-training. One
run each.

## Conditions

- **An MoE backbone at 300 tokens per active parameter.** The expert
  trade-off is measured against experts specifically. Against a dense
  model's width it is untested
- **Single runs.** The report gives no seed variance. Differences of 0.003
  in loss and one point of average, which is all that separates the
  placements, are the size single-seed noise often reaches
- **The table trains on Adam with weight decay off**, while the key/value
  projection that reads it trains on Muon with the rest of the matrices
  (§3.1). The report gives no reason for this. Engram ([LIT-869](../literature.d/LIT-869.md),
  Table 5) uses the same split, with a 5× learning rate on the table, and
  gives no reason either. A plausible one is that decoupled weight decay
  shrinks every row at every step, including the many rows no batch reads.
  DeepSeek-V4.1-Flash ([LIT-877](../literature.d/LIT-877.md), §2.5) keeps the 5× learning rate and
  the absent weight decay on its 196B of tables, but replaces Adam with a
  Sinkhorn-balanced momentum update to save optimizer memory, which it says
  "empirically outperform[s] Adam" with no number. The no-decay half of
  the split has now been kept by three models, and the Adam half dropped
  by one. The exemption from decay is filed as its own `Deferred` practice,
  [SOTA-tmpjbl3q](SOTA-tmpjbl3q.md), and V4.1's replacement for Adam as [SOTA-tmp32kcl](SOTA-tmp32kcl.md)
- **Parameter-efficiency tricks did not help.** Token normalization to
  compress the vocabulary, uneven allocation across n-gram orders and
  frequency-based partitioning were all tried with "no consistent
  performance gains". The vocabulary compression is Engram's tokenizer
  compression. Engram ([LIT-869](../literature.d/LIT-869.md), §6.2) found removing it among the
  three largest regressions in loss, on its 3B ablation model. The two
  results disagree, and neither reports seeds
- **How the table is built was ablated in loss only, at small scale.** Keep
  the ordinary token embedding beside the n-gram table: in [LIT-872](../literature.d/LIT-872.md) a
  2-gram table without it did worse than no table at all (2.785 against
  2.714 at 50B tokens, Table 3). Two- and three-grams are enough: Engram
  ([LIT-869](../literature.d/LIT-869.md), §6.2) found adding 4-grams at the same budget slightly worse,
  and BLT's byte-level tables favoured 3- to 5-grams over 6- to 8-grams at
  equal size ([LIT-tmpqo6u9](../literature.d/LIT-tmpqo6u9.md), Table 8). Splitting a table into narrower
  slices projected back to model width lowered loss by under 0.01 ([LIT-872](../literature.d/LIT-872.md),
  Table 3: 2.678 → 2.670 at four slices), and sizing it at an exact multiple
  of the base vocabulary, which forces collisions, cost 0.024 against a
  table of about the same size that is not (Table 4: 2.702 against 2.678).
  Every one of these is a single run

## What this does not say

**It is not about per-layer embeddings.** Gemma 3n ([LIT-545](../literature.d/LIT-545.md)) reads a
small *token*-keyed table at *every* layer, and ships it on device for the
same off-accelerator reason. The two-layer result here is about splitting
an *n-gram* table's fixed budget. It does not test Gemma's design and does
not argue against it. Gemma's design is now filed on its own, as [SOTA-tmp7eciq](SOTA-tmp7eciq.md), Deferred for want of any ablation.

**It does not establish n-gram memory against the alternatives.** The
report compares table placements and table sizes with each other and
against no table. It does not compare against the same parameters spent on
width, depth or a larger unigram vocabulary. The one comparison against a
larger dense backbone is [LIT-872](../literature.d/LIT-872.md)'s, with a gateless table at the
input: a 400M model with a 12.8M-row table is level in loss with a 1B
baseline at 400B tokens. That matches tokens, not parameters, and is loss
only. On OLMoE at 1.3B and 7B total, the same table on top lowers loss by
0.08 and raises the downstream average by 1.4 and 0.7 points, single
runs.

**It does not cover byte models.** Hashed n-gram tables at the input of a patch-based byte model are filed as [SOTA-tmpk01um](SOTA-tmpk01um.md), where BLT's ablation found them worth 0.024 bits per byte at 1B and found that they let a one-layer encoder hand its depth to the decoder; nothing there bears on the trade against experts.

How to read and key the table is now filed separately from where to put it: [SOTA-tmpifitm](SOTA-tmpifitm.md) recommends gating the read with the hidden state, and [SOTA-tmp8bk59](SOTA-tmp8bk59.md) normalizing token ids before forming keys, the latter contested by this practice's own source ([LIT-152](../literature.d/LIT-152.md)), both from Engram's single-run loss ablations.

## Known implementations

- Qwen3.8-Flash-Next: one n-gram table at layer 2, 51B parameters,
  prefetched from host memory
