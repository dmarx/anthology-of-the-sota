---
status: Active
title: 'Scaling LLM Pre-training with Vocabulary Curriculum'
version: 1
tags:
- representation-and-encoding
- training-optimization
- tiny-models
date: '2026-12-09'
published: '2025-02-25'
arxiv: '2502.17910'
first_author: 'Yu'
keywords:
- 'vocabulary-curriculum'
- 'dynamic-tokenization'
- 'entropy-guided-merging'
- 'vocabulary-expansion'
- 'curriculum-learning'
- 'bits-per-character'
- 'enwik8'
implementations: []
summary: >-
  Yu (2025), [ARXIV-2502.17910](https://arxiv.org/abs/2502.17910). Starts a 10M-parameter GPT on 92 characters
  and grows the vocabulary five times, to 18,276, by merging runs of
  tokens the current model predicts with low, falling entropy, then keeps
  training from the checkpoint. On enwik8 it scores 1.3764 bits per
  character at 18,276 against 1.4637 for a model trained from scratch on
  the same number of iterations, 5.96% lower. One model size, one run per
  cell, no subword-tokenizer baseline, and training length and evaluation
  split are not reported. The title's "LLM" is a 6-layer model.
---
<!-- inactive-ok-file: SOTA-tmpr6pz9 — Proposed; cited as related work, its status noted where it bears -->

# LIT-tmpkekwi: Scaling LLM Pre-training with Vocabulary Curriculum

Fangyuan Yu (2025), Temus, sole author, [ARXIV-2502.17910](https://arxiv.org/abs/2502.17910), submitted
25 February 2025 as a preprint "under review". The paper says it releases
code; the text gives no address.

## Key takeaways

- **The method** (§3): train a model on vocabulary V_k, then add tokens.
  A run of tokens is merged into one new token when every token after the
  first has per-token entropy below ε and below its predecessor's. A new
  token's input embedding is the model's final hidden state over the
  merged run, and its output row is copied from an existing token's (Eq. 1).
  Encoding is greedy longest match through a trie, and merges may cross
  spaces, unlike BPE. The vocabulary can also be cut back by slicing off
  the newest rows
- **The setup** (§4.1): a cleaned enwik8, a GPT with 6 layers, 6 heads,
  d = 384, context 512 tokens, dropout 0.2, no biases, "10M parameters".
  ε = 0.3, at most 3K new tokens per round. Batch size, learning rate,
  iterations per round, total tokens and the evaluation split are not
  given
- **The result** (Table 1): bits per character, curriculum against a
  baseline trained from scratch with "equivalent total iterations", at
  each vocabulary the curriculum reached. 1.5131 against 1.5303 at 4,359
  (1.12%), 1.4385 against 1.5103 at 7,941 (4.75%), 1.4032 against 1.5035 at
  11,382 (6.67%), 1.3853 against 1.4780 at 14,819 (6.27%), 1.3764 against
  1.4637 at 18,276 (5.96%). Both start from the same 92-character model at
  1.7141. One run per cell
- **The scaling claim** is a fitted slope of bits per character against
  log vocabulary size, −0.147 for the curriculum and −0.109 for the
  baseline (§1). The record's least-squares fit of Table 1, base 10 and all
  six points, gives −0.148 and −0.106. Both arms share the 92-character
  point, which carries much of the fit. The relative gain peaks at 11,382
  and falls after it, so "noticeable improvement which scales with
  vocabulary size" (Figure 4's caption) holds to 11K only
- **The two slopes are swapped in the introduction.** The second
  contribution bullet credits the curriculum with "a shallower slope (0.109
  vs. 0.147)"; the next paragraph gives it −0.147 and the baseline −0.109
- **What is matched**: iterations, not FLOPs, characters or parameters.
  Context is 512 tokens, so a larger vocabulary sees more text per step and
  per window, and the curriculum spends its early rounds at small
  vocabularies where it sees less. Parameters grow with the vocabulary: one
  18,276 × 384 table is 7.0M, against about 10.6M in the six blocks. The
  paper does not say whether its 10M counts embeddings, or whether input
  and output are tied. Eq. 1 sets the two rows to different values, which
  a tied model cannot do
- **Per-token analysis** (Table 2): tokens added in later rounds have
  lower bits per character, 0.76 when new in rounds 4 and 5, and every
  group's value rises in later rounds. Single characters go from 2.26 to
  4.82. The paper reads this as short tokens "specializing" in hard
  contexts. The text does not say how the per-group figure is averaged
- **Stated without numbers**: a decremental curriculum was "comparable to
  direct training but without additional improvements" (§4.3), and
  compute-matched runs beyond 18K "deteriorated" (§4.2), which is why the
  vocabulary stops there

## Standing in the anthology

**Filed as the record's only paper in which the vocabulary changes during
one training run, and as weak evidence that it helps.** The record's other
vocabulary papers choose one vocabulary per run and vary it across runs.
Tao et al. ([LIT-875](LIT-875.md)), whom this paper cites for the
point that the best vocabulary grows with model size, fit that choice
across budgets. Limisiewicz et al. ([LIT-879](LIT-879.md)) vary bytes per token at fixed
compute. This paper holds model size fixed at 10M and grows the vocabulary
in time, so it says nothing about how the best vocabulary moves with
compute. Read in full: [NOTE-tmpijzez](../notes.d/NOTE-tmpijzez.md).

**The comparison is within a vocabulary, the scaling claim is not.**
Schaeffer et al. ([LIT-881](LIT-881.md)) show that an untrained model's bits per byte is
(tokens per byte) × log₂ V, which differs by tokenizer. Here the
curriculum and its baseline are scored at the same vocabulary size, and
an entropy-guided vocabulary needs a trained model to exist, so the
baseline most likely used the curriculum's own; the paper implies this
but does not state it. If so, the offset cancels in Table 1's gap. The
per-arm "log-linear" fall of bits per character with vocabulary size is
across tokenizers, and is exposed in full. At 92 characters the untrained figure is log₂ 92 = 6.52. At 18,276 it
is 14.16 divided by the characters per token, which the paper does not
report. It is confounded besides with parameters, context in characters
and text seen, all of which grow with the vocabulary.

**What the abstract and title claim beyond the body** ([DP-010](../../docs/design-principles.md#dp-10)). "Scaling
LLM pre-training" is one 10M model on a cleaned enwik8, the first 100MB
of an English Wikipedia dump. "Log-linear scaling gains relative to vocabulary size" is a gain that rises to 11K and
then falls. The "optimal computation allocation pattern" is Table 2's
per-token averages, read without a control. The paper's own §4.4 defers
larger models to future work.

**Practice filed from it on 2026-12-10.** [SOTA-tmpr6pz9](../practices.d/SOTA-tmpr6pz9.md) files the vocabulary curriculum as a Proposed practice on Table 1 alone, with the iteration-only matching, the single 10M model and the missing BPE baseline carried as its conditions.
