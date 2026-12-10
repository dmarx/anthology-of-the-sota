---
status: Deferred
promote_when: >-
  An ablation in an entropy-patched byte model that evaluates the same
  trained model with and without the newline reset and the
  relative-entropy rule, on few-shot tasks with repeated content, and
  reports both the task scores and the patches per byte (so the inference
  cost of the fix is visible), with more than one seed or evaluation run.
  What would not count: another model that uses the fix, or patching
  examples that show long patches without a task score, which is what the
  source already has.
consensus: unreplicated
consensus_note: >-
  One group, which describes the fix as used for its 8B run and gives a
  single illustrated example of the problem. No measurement of the
  problem's cost or of the fix's effect, here or elsewhere in the
  record.
title: "When patching by next-byte entropy, reset the entropy model's context at each newline and cut on entropy jumps rather than a global threshold"
version: 1
tags:
- representation-and-encoding
- inference-optimization
date: '2026-12-10'
source:
# LIT-tmpqo6u9 (BLT) §4.4 and Appendix E (Figure 9): the drift described
# and illustrated on an MMLU prompt, and the fix as used for the 8B
# entropy-patched run of Table 1. No ablation.
- LIT-tmpqo6u9
introduced_by:
- LIT-tmpqo6u9
implementations:
- 'github.com/facebookresearch/blt'
summary: >-
  Pagnoni et al. (2024), [LIT-tmpqo6u9](../literature.d/LIT-tmpqo6u9.md). An entropy model with a long
  context finds repeated text predictable, so on repetitive prompts such
  as few-shot multiple choice the patches grow very long and the latent
  model runs on fewer, larger units than in training. BLT's 8B run reset
  the entropy model's context at newlines and cut where entropy rises
  relative to the previous byte. Described and illustrated, never
  measured.
---
<!-- inactive-ok-file: SOTA-418, SOTA-tmpk01um — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmp0xp88: When patching by next-byte entropy, reset the entropy model's context at each newline and cut on entropy jumps rather than a global threshold

## What to do

If a byte model's patch boundaries come from a separate entropy model,
as in BLT:

1. **Reset the entropy model's context at every newline**, so that its
   estimate of how predictable the next byte is does not depend on text
   seen many lines earlier.
2. **Cut a patch where the entropy rises**, H(xᵢ) − H(xᵢ₋₁) > θᵣ (the
   "approximate monotonic" rule), rather than where it exceeds a global
   threshold H(xᵢ) > θ_g.
3. Set the threshold the usual way, to hit the target average patch size
   on the training mix, with the entropies computed under the reset.

## Why

[LIT-tmpqo6u9](../literature.d/LIT-tmpqo6u9.md) reports that entropy patching "yields progressively larger
patches in structured content like multiple choice tasks", because the
entropy model's context makes repeated content predictable (§4.4). Its
Appendix E shows one MMLU few-shot prompt patched with the full context
and a global threshold: a phrase repeated in the answer choices is split
finely the first time and swallowed into very large patches the next
three times (Figure 9). The authors call this "entropy drift". It saves
inference compute, since the latent model runs once per patch, but they
expect it to be "undesirable for reasoning", without a measurement.

For the 8B entropy-patched model of Table 1 (seven-task average 61.1
against 60.0 for BPE, one pair), they used both changes, which the
monotonic rule was chosen for because it "suffers less from 'entropy
drift' from changes in context length". The change affects only how
entropies are computed; the threshold is still set by the same procedure.
The paper describes the fix as applying to that run and does not say
separately whether its training data was patched with it.

That is all the evidence: a mechanism, one example, and the fact that the
headline model used the fix. It is filed as Deferred because the
reasoning is plausible and the source relied on it, and no result says
how much it matters.

## Conditions

- **No ablation.** No table compares the 8B model, or any model, with and
  without the reset or with the global rule, on any task.
- **The headline model changed its threshold at evaluation too.** Table
  1's entropy-patched model had its threshold lowered from 0.6 to 0.1
  for evaluation, "at the cost of more inference steps", so its
  evaluation patches are shorter than its training patches for a second
  reason. The effects of the two changes on Table 1 cannot be separated.
- **Newlines are a proxy.** The reset assumes repetition crosses lines,
  as in few-shot prompts and answer lists. Repetition within a line, and
  long code files where a newline is not a unit boundary, are not
  discussed.
- **Only for a separate entropy model.** A model that learns its
  boundaries end to end, as H-Net does ([SOTA-418](SOTA-418.md)), has no separate
  context to reset, and the drift is not reported for it.
- **The source's recipe around the patcher** is [SOTA-tmpk01um](SOTA-tmpk01um.md).

## Source

Pagnoni et al. (2024), [LIT-tmpqo6u9](../literature.d/LIT-tmpqo6u9.md) — §2.3, §4.4, §5.2 (Table 1),
Appendix E. Read as [NOTE-tmp03pd7](../notes.d/NOTE-tmp03pd7.md).

## Known implementations

- BLT, the source's code (github.com/facebookresearch/blt).
