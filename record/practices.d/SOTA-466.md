---
number: 466
status: Proposed
formerly:
- SOTA-tmp3gphv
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
# LIT-883's §5 is the controlled comparison, single runs. LIT-868
# adds the teacher-size ablation and keeps the recipe.
- LIT-883
- LIT-868
introduced_by:
- LIT-883
contested_by:
# LIT-876's Appendix G is the one controlled arm from outside the Gemma
# team, in this practice's regime (125M and 350M students at about 2,000
# and 700 tokens per parameter, a 7B teacher), and it is null on benchmarks
# at about three times the wall-clock. Label plus KD loss, one run per arm.
- LIT-876
consensus: unreplicated
consensus_note: >-
  One lab. Gemma 2 (LIT-883) and Gemma 3 (LIT-868) ship it, and
  Gemma 2 credits Gemini 1.5 with using it too. The controlled evidence is
  two small single-run comparisons in Gemma 2 and one teacher-size curve
  in Gemma 3. The one controlled arm from outside the team, MobileLLM's
  (LIT-876), is null at 125M and 350M. SOTA-257 distils an ensemble and
  SOTA-420 a classifier;
  neither covers pretraining a language model on a teacher's
  distributions.
summary: >-
  Gemma Team (2024), [LIT-883](../literature.d/LIT-883.md). Replace the next-token target with the
  teacher's whole next-token distribution at every position, and pretrain
  on it. A 2B student trained for 500B tokens from a 7B teacher scored
  67.7 against 60.3 from scratch on three unnamed benchmarks; students of
  200M to 1B gained 2 perplexity points each. One run per arm. Gemma 3
  ([LIT-868](../literature.d/LIT-868.md)) found a smaller teacher better early and a larger one
  better after about 20–30B tokens.
---

<!-- pattern-ok-file: retired-citations SOTA-257, SOTA-420 — Proposed, named as the neighbouring distillation practices this one is not -->
# SOTA-466: Pretrain a small language model on a larger teacher's next-token distributions instead of the observed tokens when it will train far past compute-optimal

## Source

- Gemma Team (2024), [LIT-883](../literature.d/LIT-883.md) — Gemma 2, §3.2 and §5, Tables 6–7.
  Read as [NOTE-448](../notes.d/NOTE-448.md).
- Gemma Team (2025), [LIT-868](../literature.d/LIT-868.md) — Gemma 3, §2.2 and §5.4, Figure 8.
  Read as [NOTE-442](../notes.d/NOTE-442.md).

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
curve ([LIT-868](../literature.d/LIT-868.md), Fig. 8) found a smaller teacher better for short
training and a larger teacher better past about 20–30B tokens, by about
0.007 perplexity at 300B. Student and teacher sizes are not stated, and
it is one run per teacher.

## What was measured

- **Table 6 ([LIT-883](../literature.d/LIT-883.md)):** a 2B student, 500B tokens (about ten
  times compute-optimal), a 7B teacher. Average over three unnamed
  benchmarks: 60.3 from scratch, 67.7 distilled. One run each.
- **Table 7 ([LIT-883](../literature.d/LIT-883.md)):** students of 200M, 400M and 1B from the same
  7B teacher. Validation perplexity 23, 19 and 17 from scratch against
  21, 17 and 15 distilled. Token count not stated.
- **Gemma 3 ([LIT-868](../literature.d/LIT-868.md)):** every model distilled, sampling 256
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
- **An outside controlled arm found nothing.** MobileLLM ([LIT-876](../literature.d/LIT-876.md), Appendix
  G, Table 16) added a cross-entropy loss on LLaMA-2 7B's distributions to
  125M and 350M pretraining at 0.25T tokens, about 2,000 and 700 tokens per
  parameter, which is the far-past-optimal regime this practice names. The
  eight-task zero-shot average went from 43.9 to 43.8 and from 49.1 to
  48.8, at 3.2 and 2.6 times the wall-clock (29 to 93 hours, 42 to 109).
  It is one run per arm, a label-plus-distillation loss rather than
  Gemma's pure distribution target, and a teacher from another family; its
  students overlap the 200M and 400M of Gemma 2's Table 7, which reported
  perplexity rather than benchmarks. Nothing in either paper says which
  difference decides it

## What this does not say

**It does not say distillation beats a larger student.** Every
comparison is at a fixed student size.

**It does not say why it works at long horizons.** The Gemma reports
offer the framing, not a mechanism, and [SOTA-257](SOTA-257.md)'s account of ensemble
distillation is a different setting.

## Known implementations

- Gemma 2 2B and 9B ([LIT-883](../literature.d/LIT-883.md))
- Gemma 3, all sizes, with 256 sampled logits per token ([LIT-868](../literature.d/LIT-868.md))
