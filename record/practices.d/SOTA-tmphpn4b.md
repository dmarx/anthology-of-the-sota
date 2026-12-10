---
status: Deferred
promote_when: >-
  A retrieval benchmark at language-model scale (multi-query associative
  recall, needle tests, or retrieval-heavy question answering), from a
  group other than the source's, comparing deterministic and random
  feature maps of equal feature dimension in a linear-attention layer, with
  seeds, and showing recall falling as stored associations pass the
  feature dimension. What would not count: language-modelling perplexity,
  which the source itself found insensitive to the feature dimension, or
  another one-hot toy task.
consensus: unreplicated
consensus_note: >-
  One group, LIT-tmpazhvc, on a synthetic retrieval task with one model per
  point, a perplexity null and a mixed translation result. The capacity
  bound itself is a standard property of outer-product memories, which the
  paper restates rather than discovers. No other paper in the record
  compares DPFP with random features, and the delta-rule models that
  followed dropped feature maps of this kind for L2-normalised keys.
title: 'For exact key-value retrieval with linear attention, keep the number of stored associations below the feature dimension, and raise that dimension with a deterministic feature map rather than random features'
version: 1
tags:
- attention-techniques
- representation-and-encoding
- model-architecture
date: '2026-12-10'
source:
# LIT-tmpazhvc: the capacity argument (§4.1), the synthetic capacity test
# across feature maps and sizes (Figure 2), the DPFP map (§5.4), and the
# two real-task checks that limit the claim: translation (Table 1) and
# language modelling at d_dot = 256 (Table 5, Appendix D.3).
- LIT-tmpazhvc
introduced_by:
# DPFP is the paper's own. The capacity limit of an outer-product memory is
# older (the paper points to Smolensky's tensor-product work), but the
# instruction to size linear attention's feature dimension by it, and to
# reach it deterministically, is first stated here in the record.
- LIT-tmpazhvc
implementations:
- github.com/ischlag/fast-weight-transformers
summary: >-
  Schlag et al. (2021), [LIT-tmpazhvc](../literature.d/LIT-tmpazhvc.md). A linear-attention state with
  d_dot-dimensional keys retrieves cleanly only up to about d_dot
  associations. On a synthetic retrieval task each map failed near its
  feature dimension, and random features (FAVOR+) never reached zero loss
  at any size, where the deterministic DPFP map held to its capacity.
  On language modelling a larger feature dimension did not help, and on
  translation DPFP led the Performer at 256 features and trailed it at 512.
---
<!-- inactive-ok-file: SOTA-tmp2hhe0 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmphpn4b: For exact key-value retrieval with linear attention, keep the number of stored associations below the feature dimension, and raise that dimension with a deterministic feature map rather than random features

## What to do

When a linear-attention layer must retrieve stored values exactly (the
value written under a key, recalled later by the same key), size its
feature dimension d_dot to at least the number of associations it must
hold at once. If d_dot has to exceed the key dimension, expand the keys
with a deterministic, parameter-free map such as DPFP (concatenate
ReLU(k) and ReLU(−k), multiply each component by the one ν places along,
for d_dot = 2·d_key·ν) rather than with random features.

Do not expect either step to improve language-modelling perplexity. The
evidence below is for retrieval.

## Why

**The capacity limit.** Linear attention stores associations as a sum of
outer products, and retrieval by a matrix-vector product is free of
crosstalk only for orthogonal keys. A d_dot-dimensional space holds at most
d_dot of them, so a sequence with more associations than that puts the
memory in what [LIT-tmpazhvc](../literature.d/LIT-tmpazhvc.md) calls overcapacity (§4.1). The argument is
informal, with a pointer to tensor-product memory theory.

**Each map failed where the bound says.** [LIT-tmpazhvc](../literature.d/LIT-tmpazhvc.md)'s Setting 1
(§6.1.1, Figure 2) fixes d_key = 64, writes S distinct one-hot key-value
pairs (S = 20 to 600 in steps of 20) and asks for one back, with the
additive write. Plain linear attention (d_dot = 64) accumulated errors
from about 60 associations. DPFP-1, -2 and -3 (d_dot = 128, 256, 384)
failed as they approached 128, 256 and 384. FAVOR+ random features at
m = 64, 128 and 512 (d_dot = 128, 256 and 1,024) "fails to achieve a loss
of 0 in any experiment", including well inside its capacity. Softmax
attention held to about 500. One model per point, best validation loss.

**The bound also binds the delta rule.** With keys re-assigned within the
sequence (Appendix D.2, Figure 5, read by eye from the plot), DPFP-1 with
the delta rule held near zero loss at 20 keys and rose toward the additive
rule's level by about 200, while DPFP-2 held throughout. The delta rule
uses the capacity better; it does not remove it.

## Conditions

**Not for perplexity.** In 40M WikiText-103 models at d_dot = 256, the
additive Performer and DPFP models (38.8 and 38.8 test perplexity) were no
better than the Linear Transformer's 38.3 at d_dot = 16, and doubling d_dot
again "was not beneficial" ([LIT-tmpazhvc](../literature.d/LIT-tmpazhvc.md), Table 5, Appendix D.3). The
authors suggest language modelling "might be less affected by the capacity
issue" than exact retrieval. With the delta rule, DPFP did beat the
Performer at d_dot = 256 (35.0 against 37.0), one run each.

**Translation is mixed.** On WMT14 En–De with Transformer "big" models,
one run per cell, DPFP scored 26.9 and 27.1 test BLEU at d_dot = 256 and
512, against 25.3 and 27.7 for the Performer and 27.7 for softmax attention
(Table 1). DPFP leads only at the smaller size.

**One-hot toy values, one model per point.** The capacity task uses
orthogonal one-hot values and sequences with no repetition, the case the
bound describes most exactly.

**The delta-rule line moved elsewhere.** DeltaNet and its descendants use
a plain SiLU of the key, L2-normalised ([SOTA-tmp2hhe0](SOTA-tmp2hhe0.md)), with d_dot equal
to the head dimension, and buy recall with the write rule and hybrid
global attention ([SOTA-132](SOTA-132.md)) rather than with an expanded feature map. No
paper in the record compares that choice with DPFP.

## Source

Schlag, Irie and Schmidhuber (2021), [LIT-tmpazhvc](../literature.d/LIT-tmpazhvc.md) — §4.1, §5.4, Figure 2,
Tables 1 and 5.

## Known implementations

- github.com/ischlag/fast-weight-transformers (the authors' code)
