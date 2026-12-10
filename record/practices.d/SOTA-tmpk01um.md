---
status: Proposed
promote_when: >-
  A second group ablating hashed byte n-gram tables and the
  encoder/decoder layer split in a patch-based byte model at 1B or more,
  with the tables' parameters counted and the no-table arm given the same
  total parameters some other way (wider local models or a larger latent
  model), more than one seed per arm, and a downstream score beside bits
  per byte. What would not count: another byte model that uses the tables
  without ablating them, or a token model with n-gram tables, which is a
  different input.
consensus: unreplicated
consensus_note: >-
  One group (Meta's BLT), ablated at 1B parameters and 100B bytes, single
  runs, bits per byte only, and carried unchanged to 8B. Compute Optimal
  Tokenization (LIT-879), from the same group, removed the tables
  and trailed BPE by about what BLT's ablation says they are worth, which
  is a consistency across different data, not a second ablation. H-Net
  (LIT-679) reaches a similar place with a different recipe.
title: 'In a patch-based byte model, feed hashed byte n-gram embeddings to a one-layer local encoder, give the local decoder the depth, and connect both to the patches by cross-attention'
version: 1
tags:
- representation-and-encoding
- model-architecture
date: '2026-12-10'
source:
# LIT-tmpqo6u9 (BLT) §7: Table 8 (hash table size and n-gram lengths),
# Table 9 (encoder/decoder layers with and without the tables), Table 7
# (cross-attention placement and query initialization), Table 12
# (frequency-based against hashed tables). All at 1B, 100B bytes.
- LIT-tmpqo6u9
introduced_by:
# The combination is BLT's. Hash n-gram embeddings are credited there to
# Bai et al. (2010), and the cross-attention pooling to Perceiver's input
# module (LIT-747); neither of those stated it for a byte model.
- LIT-tmpqo6u9
implementations:
- 'github.com/facebookresearch/blt'
summary: >-
  Pagnoni et al. (2024), [LIT-tmpqo6u9](../literature.d/LIT-tmpqo6u9.md). In a byte model whose large
  Transformer runs on patches, add to each byte's embedding hashed
  embeddings of the byte n-grams ending at it, with large tables. Then a
  one-layer encoder is enough and the decoder gets the other layers: 0.822
  bits per byte against 0.844 for an even 5 + 5 split, and 0.850 without
  the tables. Cross-attention between bytes and patches, decoder included,
  took 0.866 to 0.844. Single runs at 1B, bits per byte only, table
  parameters uncounted.
---
<!-- inactive-ok-file: SOTA-418, SOTA-tmp0xp88 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpk01um: In a patch-based byte model, feed hashed byte n-gram embeddings to a one-layer local encoder, give the local decoder the depth, and connect both to the patches by cross-attention

## What to do

In a byte-level model with a small local encoder, a large latent
Transformer over patches and a small local decoder:

1. **Add hashed byte n-gram embeddings to the encoder's input.** For each
   byte, look up the n-grams of 3 to 8 bytes that end at it, each in its
   own hashed table, and add the normalized sum to the byte's embedding.
   Spend on rows per n-gram length before anything else. If you must
   choose lengths, the short ones (3–5) are worth more than the long ones.
2. **Then make the encoder one layer and give the decoder the rest.**
   BLT's default local budget is ten layers, one in the encoder and nine
   in the decoder.
3. **Pool bytes into patches, and read patches back into bytes, by
   cross-attention.** In the encoder the patch queries attend to their
   own bytes and are initialized by pooling those bytes. In the decoder
   the bytes attend to the patch outputs, at every layer.

## Why

All of the evidence is BLT's own ablation ([LIT-tmpqo6u9](../literature.d/LIT-tmpqo6u9.md), §7), at a 1B
model trained on 100B bytes, scored in bits per byte (BPB) on a sample of
the training distribution, one run per arm.

**The tables help, and size per n-gram matters most** (Table 8). Without
them, 0.850. With 3- to 8-grams at 400K rows each, 2M rows in all, 0.826.
At 100K rows per length, 3- to 5-grams gave 0.837 and 6- to 8-grams 0.842;
at 400K rows, 0.832 and 0.834. Going from 100K to 400K rows per length was
worth more than any choice of lengths. Frequency-based tables of the most
common n-grams did no better than hashed ones of the same size (Table
12). At 8B, cutting from 500K to 300K hashes changed BPB by 0.001 after
15k steps, which the authors read as diminishing returns past 300K.

**The tables are what make a one-layer encoder enough** (Table 9).

| Hash n-grams | Encoder layers | Decoder layers | BPB |
|---|---|---|---|
| No | 1 | 9 | 0.850 |
| No | 5 | 5 | 0.843 |
| Yes | 5 | 5 | 0.844 |
| Yes | 3 | 7 | 0.824 |
| Yes | 1 | 9 | 0.822 |

Without the tables, a deeper encoder was the better use of the layers.
With them, a 5 + 5 split gained nothing from the tables at all, and the
gain appeared only as layers moved to the decoder. So the instruction is
the pair, not either half: the tables do the encoder's work at the input,
and the freed layers are worth more in the decoder.

**Cross-attention, with the decoder's mattering most** (Table 7). With no
cross-attention on either side, 0.866. Decoder cross-attention at every
layer with encoder cross-attention at the last layer, queries initialized
by pooling, 0.846; at every encoder layer, 0.844. Encoder cross-attention
without pooled initialization and no decoder cross-attention was worse
than none (0.886 and 0.891). The authors say the gain is largest on
Common Crawl and with larger patches.

The recipe as a whole was carried to 8B, where an entropy-patched BLT
scored a seven-task average of 61.1 against 60.0 for a Llama 3 BPE model
trained by the same authors at the same FLOPs and bytes (Table 1, one
pair). That is evidence that the recipe works, not that each part of it
is needed at 8B. [LIT-879](../literature.d/LIT-879.md), which runs a BLT without the hash tables as its
instrument, trailed BPE by 0.039 BPB at 1e19 FLOPs and 0.002 at 2e21, on
different data and evaluation, about what Table 8 says the tables are
worth at 1B.

## Conditions

- **The tables' parameters are not counted.** The 8B default is "500,000
  hashes"; at the encoder width of 1,280 that is about 3.8B parameters if
  it is per n-gram length and 0.6B if it is the total, which the paper does
  not say. None of it is in the paper's parameter counts, and lookups are
  costed at zero FLOPs. The no-table arms are therefore smaller models, and nothing
  tests whether the same memory spent elsewhere would do as well.
- **1B and 100B bytes, single runs, bits per byte.** The ablation
  differences are 0.002–0.028 BPB with no variance. The tables in §7 were
  run at different base configurations (Table 7's no-cross-attention arm,
  0.866, is not Table 8's no-table arm, 0.850), so their gains do not add.
  No ablation reports a downstream score.
- **Which cross-attention does the work is not separated.** Table 7 has
  no arm with decoder cross-attention alone, so "the decoder's matters
  most" is the authors' reading of rows that all add encoder
  cross-attention too.
- **This is one recipe, not the only one.** H-Net ([SOTA-418](SOTA-418.md), [LIT-679](../literature.d/LIT-679.md))
  reaches parity with BPE with learned two-stage chunking and SSM local
  layers and no hash tables. Nothing compares the two recipes.
- **Patching is separate.** These choices sit around the patcher and were
  ablated with entropy patching. The patcher's own inference behaviour is
  [SOTA-tmp0xp88](SOTA-tmp0xp88.md).

## Source

Pagnoni et al. (2024), [LIT-tmpqo6u9](../literature.d/LIT-tmpqo6u9.md) — §3.2, §7, Tables 1, 7, 8, 9 and 12.
Read as [NOTE-tmp03pd7](../notes.d/NOTE-tmp03pd7.md).

## Known implementations

- BLT, the source's code (github.com/facebookresearch/blt).
