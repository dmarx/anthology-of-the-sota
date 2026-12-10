---
status: Proposed
promote_when: >-
  A paper reporting a warm-started method both ways, with the source
  checkpoint's pretraining charged and uncharged, where the two give
  different answers to whether the method saves compute; or a matched-total-
  compute comparison that reverses an uncharged claim already in the record
  (SOTA-438's and SOTA-tmpsnuv0's are the candidates). What would not count:
  another paper quoting an uncharged saving, which is an instance of the
  omission rather than evidence about what charging changes.
consensus: unassessed
consensus_note: >-
  Not assessed as a field position. In the record, sparse upcycling
  (LIT-227) reports its savings as a fraction of the dense checkpoint's sunk
  cost and compares at matched total compute; HyperCloning (LIT-765) and
  WECHSEL (LIT-tmpsyzd7) count only the target's tokens. Three papers are a
  sample, not a reading.
title: "When quoting a training saving from starting at a pretrained checkpoint, charge the checkpoint's own pretraining, or say the saving is only for reusing a checkpoint that already exists"
version: 1
tags:
- analysis-and-evaluation
- training-optimization
- adaptation-and-tuning
date: '2026-12-10'
source:
# LIT-tmpsyzd7 (WECHSEL) is the worked case: its "up to 64x less training
# effort" divides CamemBERT's 419.4B tokens by its own 6.55B target tokens
# and leaves out the English pretraining it starts from.
# LIT-765 (HyperCloning) is the second: 2.2-4x sooner to the random-init
# baseline's accuracy, counted in target tokens, with sources that had seen
# up to 2.4T tokens.
- LIT-tmpsyzd7
- LIT-765
# introduced_by is empty on purpose (ADR-053). The rule is the record's own,
# first written as SOTA-438's promote_when and summary and as a
# recommendation in the reading of LIT-tmpsyzd7. Sparse upcycling (LIT-227)
# practises it, reporting against the dense sunk cost, but does not state it
# as an instruction. A paper that states it would be the origin.
introduced_by: []
implementations: []
summary: >-
  A warm start's saving is usually counted in the target run's tokens, and
  the source model's pretraining is left out. That answers "should I start
  from a checkpoint that already exists?" and not "should I train a source in
  order to start from it?". WECHSEL's "64× less training effort" is 419.4B
  target tokens for CamemBERT against its own 6.55B, with the English
  pretraining uncounted ([LIT-tmpsyzd7](../literature.d/LIT-tmpsyzd7.md)); HyperCloning's 2.2–4× is in target tokens,
  from sources that had seen up to 2.4T ([LIT-765](../literature.d/LIT-765.md)). Say which question the number
  answers.
---
<!-- inactive-ok-file: SOTA-209, SOTA-438, SOTA-tmpsnuv0 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmp6y5ay: When quoting a training saving from starting at a pretrained checkpoint, charge the checkpoint's own pretraining, or say the saving is only for reusing a checkpoint that already exists

## What to do

When you report that starting from a pretrained checkpoint (transfer to a
new language, growth to a wider model, upcycling to experts, a new
tokenizer) saves training:

1. **Say what was counted.** Target-run tokens or FLOPs, or total compute
   including the source checkpoint's pretraining.
2. **If the source is not charged, say the saving applies to reusing a
   checkpoint that already exists**, and not to training one in order to
   reuse it.
3. **If you want the second claim**, compare at matched total compute, with
   the source's pretraining added to the warm-started arm.

## Why

**The two questions have different answers, and the uncharged number
answers only one.** [LIT-tmpsyzd7](../literature.d/LIT-tmpsyzd7.md) reports that French and German models
transferred from English RoBERTa outperform released monolingual models "with
up to 64x less training effort". The 64× is CamemBERT's 419.4B tokens divided
by WECHSEL's 6.55B target tokens at its 25k-step checkpoint, where French NER
ties CamemBERT exactly and NLI leads by 0.75 (Table 1, §5.1). The English
pretraining WECHSEL starts from is not in the count. [LIT-671](../literature.d/LIT-671.md) describes
RoBERTa's final recipe as 500K steps at batch 8K; if the released base
checkpoint was trained that way, its pretraining alone is about 2.1T token
positions, several times CamemBERT's whole run. On that reading the charged
comparison runs the other way. The paper does not give the base checkpoint's
budget, so the reversal is the record's arithmetic on an assumption, not a
measurement.

[LIT-765](../literature.d/LIT-765.md) has the same shape for width growth. Cloned targets reached the
random-init baseline's final accuracy 2.2–4× sooner, counted in the target's
tokens. The Pythia and OLMo sources were downloaded, OLMo-1B had seen 2.4T
tokens against the target's roughly 250B, and the one source the authors
trained, OPT-350M on 30B tokens, is not added to the curve either. [SOTA-438](SOTA-438.md)
files that practice and says so in its own summary.

**It can be done.** Sparse upcycling ([LIT-227](../literature.d/LIT-227.md)) states its savings as a
fraction of the dense checkpoint's sunk cost, and its strongest comparison,
upcycled against sparse models trained from scratch on 100% of that budget,
is at matched total compute ([SOTA-209](SOTA-209.md)). That is the form this rule asks for.

## Conditions

**Both questions are legitimate.** Released checkpoints exist, and "start
from one if you have it" is useful advice; [SOTA-tmpsnuv0](SOTA-tmpsnuv0.md) and [SOTA-438](SOTA-438.md) both
give it. The rule is about labelling the number, not about forbidding the
uncharged one.

**The evidence is arithmetic.** No paper here measures a charged and an
uncharged saving side by side, and the WECHSEL reversal rests on an
assumed source budget. This is why it is `Proposed`, though the arithmetic
itself is not in doubt.

**Amortized sources are a third case.** A checkpoint reused for many targets
(one English model transferred to eight languages) is fairly charged in
part. Say how it was divided if you divide it.

## Source

Minixhofer, Paischer and Rekabsaz (2021), [LIT-tmpsyzd7](../literature.d/LIT-tmpsyzd7.md) — the 64× claim, §5.1 and Table 1.
Samragh et al. (2024), [LIT-765](../literature.d/LIT-765.md) — HyperCloning.

## Known implementations

-
