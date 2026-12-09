---
status: Proposed
promote_when: >-
  A replication at 2B or above, from another lab or with variance: a
  student pretrained on a larger teacher's next-token distributions
  against the same student on the observed tokens, at matched data and
  tokens far past compute-optimal, scored on named benchmarks with more
  than one seed, and with the teacher's own training cost stated. A model
  report that distils and compares itself with its previous generation
  does not count.
title: 'Pretrain a small language model on a larger teacher''s next-token distributions instead of the observed tokens when it will train far past compute-optimal'
version: 1
tags:
- training-optimization
- tiny-models
- model-architecture
date: '2026-12-09'
source:
# LIT-tmpycr7b's §5 is the controlled comparison, single runs. LIT-tmp8r12e
# adds the teacher-size ablation and keeps the recipe.
- LIT-tmpycr7b
- LIT-tmp8r12e
introduced_by:
- LIT-tmpycr7b
consensus: unreplicated
consensus_note: >-
  One lab. Gemma 2 (LIT-tmpycr7b) and Gemma 3 (LIT-tmp8r12e) ship it, and
  Gemma 2 credits Gemini 1.5 with using it too. The controlled evidence is
  two small single-run comparisons in Gemma 2 and one teacher-size curve
  in Gemma 3. SOTA-257 distils an ensemble and SOTA-420 a classifier;
  neither covers pretraining a language model on a teacher's
  distributions.
summary: >-
  Gemma Team (2024), [LIT-tmpycr7b](../literature.d/LIT-tmpycr7b.md). Replace the next-token target with the
  teacher's whole next-token distribution at every position, and pretrain
  on it. A 2B student trained for 500B tokens from a 7B teacher scored
  67.7 against 60.3 from scratch on three unnamed benchmarks; students of
  200M to 1B gained 2 perplexity points each. One run per arm. Gemma 3
  ([LIT-tmp8r12e](../literature.d/LIT-tmp8r12e.md)) found a smaller teacher better early and a larger one
  better after about 20–30B tokens.
---

<!-- inactive-ok-file: SOTA-257, SOTA-420 — Proposed, named as the neighbouring distillation practices this one is not -->
# SOTA-tmp3gphv: Pretrain a small language model on a larger teacher's next-token distributions instead of the observed tokens when it will train far past compute-optimal

## Source

- Gemma Team (2024), [LIT-tmpycr7b](../literature.d/LIT-tmpycr7b.md) — Gemma 2, §3.2 and §5, Tables 6–7.
  Read as [NOTE-tmpuhhb6](../notes.d/NOTE-tmpuhhb6.md).
- Gemma Team (2025), [LIT-tmp8r12e](../literature.d/LIT-tmp8r12e.md) — Gemma 3, §2.2 and §5.4, Figure 8.
  Read as [NOTE-tmpmss6w](../notes.d/NOTE-tmpmss6w.md).

## The practice

**Train the student on what the teacher predicts, not on what the text
says.** At each position the loss is the cross-entropy between the
teacher's next-token distribution and the student's,
−Σₓ P_T(x | context) log P_S(x | context), in place of the one-hot
observed token. The teacher is a larger, already trained language model.
Gemma 2 frames this not as compression but as a way "to simulate training
beyond the number of available tokens": each position carries a
distribution rather than a label.

**It is for small models trained very long.** Gemma 2 trained its 2B on
2T tokens and its 9B on 8T, which the paper calls more than 50 times
compute-optimal (the record's arithmetic at 20 tokens per parameter gives
about 40 to 50), and distilled both. Its 27B, the largest, was trained from scratch.

**Pick the teacher's size for the horizon.** Gemma 3's teacher-size
curve ([LIT-tmp8r12e](../literature.d/LIT-tmp8r12e.md), Fig. 8) found a smaller teacher better for short
training and a larger teacher better past about 20–30B tokens, by about
0.007 perplexity at 300B. Student and teacher sizes are not stated, and
it is one run per teacher.

## What was measured

- **Table 6 ([LIT-tmpycr7b](../literature.d/LIT-tmpycr7b.md)):** a 2B student, 500B tokens (about ten
  times compute-optimal), a 7B teacher. Average over three unnamed
  benchmarks: 60.3 from scratch, 67.7 distilled. One run each.
- **Table 7 ([LIT-tmpycr7b](../literature.d/LIT-tmpycr7b.md)):** students of 200M, 400M and 1B from the same
  7B teacher. Validation perplexity 23, 19 and 17 from scratch against
  21, 17 and 15 distilled. Token count not stated.
- **Gemma 3 ([LIT-tmp8r12e](../literature.d/LIT-tmp8r12e.md)):** every model distilled, sampling 256
  teacher logits per token rather than the full distribution. Only the
  teacher-size curve is shown.

## Conditions

- **The teacher's cost is not counted.** A comparison at matched student
  tokens leaves out the compute that trained the teacher, and running it
  over every training token. This is worth it when the teacher exists
  anyway, as in a model family
- **The production pairing is untested.** Gemma 2 chose a 7B teacher for
  the 2B "to keep a ratio similar to our target distillation from 27B to
  9B". Nothing above a 2B student is measured
- **The benchmarks are unnamed.** The 7.4-point gain is an average over
  three benchmarks the paper does not list
- **No temperature and no hard-label term.** The loss is the teacher's
  plain distribution. [SOTA-420](SOTA-420.md)'s classifier recipe (softened outputs plus
  a hard-label term) is neither tested nor contradicted
- **The "equal tokens" claim in Gemma 2's conclusion is not this
  comparison.** It compares Gemma 1 2B at 3T with Gemma 2 2B at 2T, with
  new architecture and data. Only Tables 6 and 7 hold the rest fixed

## What this does not say

**It does not say distillation beats a larger student.** Every
comparison is at a fixed student size.

**It does not say why it works at long horizons.** The Gemma reports
offer the framing, not a mechanism, and [SOTA-257](SOTA-257.md)'s account of ensemble
distillation is a different setting.

## Known implementations

- Gemma 2 2B and 9B ([LIT-tmpycr7b](../literature.d/LIT-tmpycr7b.md))
- Gemma 3, all sizes, with 256 sampled logits per token ([LIT-tmp8r12e](../literature.d/LIT-tmp8r12e.md))
