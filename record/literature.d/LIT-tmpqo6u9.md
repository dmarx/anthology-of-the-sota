---
status: Active
title: 'Byte Latent Transformer: Patches Scale Better Than Tokens'
version: 1
tags:
- representation-and-encoding
- model-architecture
- training-optimization
- inference-optimization
- analysis-and-evaluation
- adaptation-and-tuning
date: '2026-12-09'
published: '2024-12-13'
arxiv: '2412.09871'
first_author: 'Pagnoni'
keywords:
- 'byte-level-language-modeling'
- 'tokenizer-free'
- 'entropy-patching'
- 'dynamic-patching'
- 'hierarchical-transformer'
- 'hash-ngram-embeddings'
- 'cross-attention-pooling'
- 'bits-per-byte'
- 'fixed-inference-scaling'
- 'flop-matched-comparison'
- 'character-level-robustness'
implementations:
- 'github.com/facebookresearch/blt'
compared_against:
- LIT-179
- LIT-003
summary: >-
  Pagnoni et al. (2024), [ARXIV-2412.09871](https://arxiv.org/abs/2412.09871). A byte model whose large
  Transformer runs on variable-length patches, cut where a separate 100M
  byte LM's next-byte entropy crosses a threshold. Small local encoder and
  decoder Transformers sit either side, and hashed byte 3- to 8-gram
  embeddings feed the encoder. Against Llama-architecture BPE baselines
  trained by the authors, FLOPs matched, single runs. At 8B and 4.5T bytes
  the downstream average is 61.1 against Llama 3 tokenizer's 60.0, at the
  same 4.5 bytes per patch. The title's claim is measured in bits per byte
  only. At fixed inference FLOPs per byte, BLT with patches of 6 or 8
  bytes and a 1.2-1.7x larger latent model crosses below BPE at
  2.5-3x BPE's compute-optimal data, about 6e21 training FLOPs in the larger class.
  The "up to 50% fewer inference FLOPs" is patch size 8 against 4.4, read
  from bits-per-byte curves. The one downstream model with fewer inference
  FLOPs, at 6.1 bytes per patch, scores 2 points below BPE.
extended_by:
- LIT-879
---
<!-- inactive-ok-file: SOTA-tmp0xp88, SOTA-tmp3my0p, SOTA-tmpk01um — Deferred/Proposed; cited as related work, its status noted where it bears -->

# LIT-tmpqo6u9: Byte Latent Transformer: Patches Scale Better Than Tokens

Pagnoni, Pasunuru, Rodriguez, Nguyen, Muller, Li, Zhou, Yu, Weston,
Zettlemoyer, Ghosh, Lewis, Holtzman and Iyer (2024), FAIR at Meta, the
University of Washington and the University of Chicago, [ARXIV-2412.09871](https://arxiv.org/abs/2412.09871),
submitted 13 December 2024. Training and inference code is public.

## Key takeaways

- **The architecture** (§2–§3): a global latent Transformer runs once per
  *patch*, a variable-length group of bytes. A one-layer local encoder
  pools bytes into patches by cross-attention, with patches as queries.
  A local decoder of 6–9 layers cross-attends back from bytes to patches
  and predicts the next byte over 256 values. Boundaries come from a
  separately trained 100M-parameter byte LM: a patch starts where the
  next-byte entropy passes a global threshold, or where it jumps by more
  than a threshold over the previous byte. Patching is a preprocessing
  step, not learned end to end
- **Hash n-gram embeddings** (§3.2.1, §4.8): each byte's embedding gets
  the sum of hashed embeddings of the byte 3- to 8-grams ending at it.
  The default is "500,000 hashes" with one hash function. Table 8 counts
  table sizes per n-gram length, which would make this about 3M rows. At
  the 8B model's encoder width of 1,280 that is about 3.8B parameters,
  or 0.6B if 500,000 is the total. Table 10's parameter counts leave the
  tables out. The input embedding is costed at zero FLOPs (§4.5)
- **Matching protocol** (§4.3, §4.5, §5.1): FLOPs per byte are computed
  from Chinchilla-style formulas, including the BPE models' output
  projection and BLT's local models and cross-attention. Bytes per batch
  are held constant in expectation, so a larger patch gets a shorter
  sequence. BPE runs use Llama 3's compute-optimal data ratio. Each BLT
  run gets a latent Transformer the size of the BPE model. One run per
  configuration throughout. No seeds, error bars or wall-clock times are
  reported
- **Compute-optimal scaling** (§5.1, Figure 6, Llama 2 data, 1B–8B, four
  sizes): entropy-patched BLT at patch size 4 is level with or slightly
  below the Llama 3 tokenizer's BPB at each size. Patch size 8 starts worse
  than BPE at 1B and ends slightly better at the largest size, by about
  0.005 BPB, read from the figure. A MegaByte-style fixed stride and a
  SpaceByte approximation stay above BPE throughout
- **The 8B downstream run** (Table 1, BLT-1T data, FLOP-matched): Llama 3
  tokenizer at 1T tokens (4.4 bytes per token) against BLT-Entropy at 4.5T
  bytes (4.5 bytes per patch) and BLT-Space at 6T bytes (6.1). Seven-task
  averages are 60.0, 61.1 and 58.0. BLT-Entropy wins 4 of 7 tasks.
  Its entropy threshold was lowered from 0.6 to 0.1 at evaluation time,
  which "improve[s] task performance at the cost of more inference
  steps". So the winning model does not use fewer inference FLOPs than
  BPE, and the paper does not report how many it uses
- **"Patches scale better"** (§5.3, Figure 1, Table 2): models matched in
  inference FLOPs per byte at two classes, 3.1e8 and 2.1e9. BLT at patch
  sizes 6 and 8 spends the saved steps on a latent model 1.2–1.7× the
  non-embedding size of Llama 2's BPE model, for example 6.6B against
  3.6B and 3.9B. Each is trained at several budgets. BPE is ahead at
  BPE's compute-optimal data, 50B and 400B bytes. BLT crosses below it at
  150B and 1T bytes, 3× and 2.5× compute-optimal. By the paper's
  FLOP-per-byte figures and its 3× training-to-forward rule, the larger
  crossover is about 6e21 training FLOPs (the record's arithmetic). The
  figure shows about two budgets past each crossover. At the largest
  budget, a little above 1e22 FLOPs, BLT leads by about 0.015 BPB in the
  larger class (read from the figure). This result is in BPB only. No
  downstream task is run on these models
- **Ablations**, all single runs at 1B and 100B bytes unless stated
  (§7): hash embeddings take train-distribution BPB from 0.850 to 0.826
  at 0.4M rows per n-gram length (Table 8). Smaller n-grams and larger
  tables matter more, with "diminishing returns" past 300K at 8B (0.001
  BPB from 300K to 500K after 15k steps). Decoder cross-attention matters
  most (0.866 without either cross-attention, 0.844 with both, Table 7).
  With hash embeddings a one-layer encoder and nine-layer decoder beat
  5 + 5 (0.822 against 0.844, Table 9). Entropy-model gains flatten past
  50M parameters (Figure 8, 400M and 1B BLT)
- **Robustness and characters** (Table 3, 8B, 1T tokens each): noised
  HellaSwag average 64.3 against Llama 3's 56.9 and Llama 3.1's 64.3. CUTE
  54.1 against 27.5, with spelling at 99.9. Llama 3.1 scores 0.0 on four
  CUTE subtasks and has no score on a fifth. The authors concede that BPE
  models "might benefit from additional prompt engineering". FLORES-101 average 14.0 against
  12.1 BLEU into English and 6.4 against 5.9 out of it. The gains are on
  low-resource languages. BLT is worse out of English on Arabic,
  Vietnamese and Thai (Table 4)
- **Byte-ifying Llama 3.1** (§6.2, Table 5): initializing the latent
  Transformer from Llama 3.1 8B and training on 220B tokens' worth of
  bytes gives MMLU 63.7, against 25.2 for BLT from scratch and 66.3 for
  Llama 3.1. "Trained with the same number of flops" leaves out Llama
  3.1's 15T tokens of pretraining. §6.2 says the global weights train at
  a tenth of the learning rate. §9 says they were frozen
- **Vocabulary, in passing**: the Llama 3 tokenizer (128k, 4.4 bytes per
  token) gave lower BPB than Llama 2's (32k, 3.7) at every compute-optimal
  size (§5.1, single runs). At equal inference FLOPs per byte the two
  curves nearly coincide (Figure 1). The paper says the larger token cost
  a 4× larger embedding table (§2.4). Tying is not mentioned

## Standing in the anthology

**Filed as the record's byte-level model trained at the largest scale against a
modern BPE baseline.** It compares itself against the Llama 3 recipe and
tokenizer of [LIT-179](LIT-179.md). The authors retrain that architecture with the
128k tokenizer on their own data at every size, as the BPE baseline for
each BLT run. In Tables 3 and 5 they also score the released Llama 3.1 8B
beside BLT on robustness, character tasks and standard benchmarks. That
baseline is byte-pair encoding, [LIT-003](LIT-003.md)'s segmentation, in the Llama 2
and Llama 3 vocabularies. §7 also runs the Llama 3 BPE segmentation as
one of four patching functions inside BLT. Against both, at matched
FLOPs, BLT's latent model is no smaller than the BPE model. Its local
models and hash tables are extra parameters that the FLOP count barely
sees.

**What the abstract compresses** ([DP-010](../../docs/design-principles.md#dp-10)). "Matches tokenization-based
LLM performance at scale" holds at 8B, by one point of average from one
pair of runs, at the same bytes per step as BPE. "Up to 50% fewer
flops at inference" is a different model, at patch size 8. It rests on
Figure 6's bits per byte at Llama 2 data, where patch size 8 overtakes
BPE only at the largest of four sizes. The downstream model that does save
inference FLOPs, BLT-Space at 6.1 bytes, averages 58.0 against 60.0.
"Significantly better scaling" at fixed inference cost is a measured
crossover, but only from 2.5× BPE's compute-optimal data onward, in bits
per byte, with one or two budgets past it. "Such trends seem to persist
and even improve at larger model scales" is drawn from two inference
classes. "Qualitative improvements on reasoning" has no reasoning
evaluation behind it.

**The unit decides more than the paper says.** §4.6 calls bits per byte
"a tokenizer independent version of perplexity". [LIT-881](LIT-881.md) shows it is
not: an untrained model's BPB is (tokens per byte) × log₂ V, so 8 bits for
a 256-way byte model and about 3.9 for Llama 3's BPE (the record's
arithmetic). That head start favours the BPE side, so it does not
manufacture BLT's crossover. But BPE's BPB is computed from the
canonical tokenization only, which overstates its byte loss and favours
byte models. Nobody has measured how much of either survives training.
The margins they would have to move are 0.005–0.02 BPB. Table 1, the
only downstream comparison at scale, is not exposed to either.

**It is the parent of a design already in the record.** [LIT-879](LIT-879.md),
from the same group, uses a modified BLT as its instrument, with the hash
n-gram embeddings removed. There it trails BPE by 0.039 BPB at 1e19 FLOPs
and 0.002 at 2e21. That matches what Table 8 says the tables are worth,
0.024 BPB at 1B. The data and evaluation differ, so this is a
consistency, not a measurement. Read in full: [NOTE-tmp03pd7](../notes.d/NOTE-tmp03pd7.md).

**Three practices come from its ablations and its methods sections.** [SOTA-tmpk01um](../practices.d/SOTA-tmpk01um.md) takes the local-model recipe from Tables 7–9: hashed byte n-gram tables (0.850 to 0.826 bits per byte at 1B), which make a one-layer encoder and nine-layer decoder the best split (0.822 against 0.844 for 5 + 5), and cross-attention pooling (0.866 to 0.844). [SOTA-tmp0xp88](../practices.d/SOTA-tmp0xp88.md) files the newline reset and relative-entropy rule of §4.4 as Deferred, since only Figure 9's example stands behind it. [SOTA-tmp3my0p](../practices.d/SOTA-tmp3my0p.md) files byte-ifying from Table 5 (MMLU 63.7 against 25.2 from scratch and 66.3 for the donor), with the donor's uncounted pretraining and the paper's frozen-or-not inconsistency as conditions.
