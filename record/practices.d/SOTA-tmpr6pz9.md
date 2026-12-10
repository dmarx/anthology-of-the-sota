---
status: Proposed
promote_when: >-
  A second group growing a vocabulary during one pre-training run and
  comparing it with a from-scratch run on the same final vocabulary and
  with a run on an ordinary BPE vocabulary of the same size, all matched
  in training FLOPs and characters seen, above 100M parameters, with more
  than one seed per arm and a downstream score beside the loss. What would
  not satisfy it: another comparison matched only in iterations, or one
  scored only in bits per character across vocabulary sizes, which
  carries the tokenizer offset SOTA-468 describes.
consensus: unreplicated
consensus_note: >-
  One paper, one author, one 10M-parameter model on enwik8, one run per
  cell, in-distribution bits per character, iterations matched but not
  FLOPs or characters seen. By the paper's account an earlier vocabulary
  curriculum for decoder-only models (Feng et al.) found no gain; it is
  not in the record. The record's other vocabulary papers fix one
  vocabulary per run.
title: 'Grow the vocabulary during pre-training by merging runs the model already predicts at low entropy, rather than fixing it at step 0'
version: 1
tags:
- representation-and-encoding
- training-optimization
- tiny-models
date: '2026-12-10'
source:
# LIT-tmpkekwi Table 1: curriculum against a from-scratch run of equal
# iterations at each vocabulary the curriculum reached. The only evidence.
- LIT-tmpkekwi
introduced_by:
- LIT-tmpkekwi
implementations: []
summary: >-
  Yu (2025), [LIT-tmpkekwi](../literature.d/LIT-tmpkekwi.md). A 10M GPT starts on 92 characters and grows its
  vocabulary five times, to 18,276, by merging runs of tokens the current
  model predicts at low, falling entropy, continuing from the same
  weights. On enwik8 it ends at 1.3764 bits per character against 1.4637
  for a from-scratch run of equal iterations, 6% lower. One run per cell,
  one small model, no downstream score, no BPE baseline.
---
<!-- inactive-ok-file: SOTA-247, SOTA-468, SOTA-tmpiplu5 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpr6pz9: Grow the vocabulary during pre-training by merging runs the model already predicts at low entropy, rather than fixing it at step 0

## What to do

Instead of choosing a vocabulary before training and keeping it, start
small and grow it in rounds during one run:

1. Train on the current vocabulary.
2. Score every token in the corpus by the model's entropy over it.
3. Merge a run of tokens into a new token when every token after the
   first has entropy below a threshold (ε = 0.3 in the paper) and below
   its predecessor's; cap the new tokens per round (3K in the paper).
4. Initialize the new token's input row from the model's final hidden
   state over the merged run, and its output row from an existing
   token's; continue training from the checkpoint.

The evidence is one 10M model. Treat this as a direction to test, not a
recipe to adopt.

## Why

**At equal iterations, the grown vocabulary ended lower.** [LIT-tmpkekwi](../literature.d/LIT-tmpkekwi.md)
trains a 6-layer, d = 384 GPT on a cleaned enwik8 and compares, at each
vocabulary size the curriculum reached, the curriculum model with one
trained from scratch for the same total iterations (Table 1, bits per
character): 1.5131 against 1.5303 at 4,359 (1.1% lower), 1.4385 against
1.5103 at 7,941 (4.8%), 1.4032 against 1.5035 at 11,382 (6.7%), 1.3853
against 1.4780 at 14,819 (6.3%) and 1.3764 against 1.4637 at 18,276
(6.0%). Both start from the same 92-character model at 1.7141. The two
arms are scored at the same vocabulary size, very probably the same
vocabulary, so the tokenizer offset of [SOTA-468](SOTA-468.md) cancels in the gap.

**The proposed mechanism is unmeasured.** The paper reads its per-token
analysis (Table 2: new long tokens score about 0.76 bits per character,
single characters rise from 2.26 to 4.82) as the model allocating
computation to hard contexts. Selection alone produces the same table:
once a character's predictable occurrences are merged away, the ones
left are the hard ones.

## Conditions

- **One 10M model, one corpus, one run per cell.** The largest gap is
  0.10 bits per character with no estimate of run-to-run spread. The
  title's "LLM" and "scaling" are not tested; the paper defers larger
  models.
- **Iterations matched, not FLOPs or text.** The curriculum's early
  rounds at small vocabularies cost less per step and see less text, so
  the FLOP confound runs in the curriculum's favour; it used less and
  still ended lower. Batch size, learning rate, iterations per round and
  the evaluation split are not reported.
- **The gain stops growing.** It peaks at 11,382 and falls after.
  Compute-matched runs past about 18K "deteriorated" and a shrinking
  curriculum was "comparable" to training directly; both are stated
  without numbers (§4.2, §4.3).
- **No ordinary tokenizer to beat.** There is no BPE arm, so whether a
  fixed BPE vocabulary of 18K would beat either is unknown.
- **Merges cross spaces**, as in SuperBPE, which runs against
  [SOTA-tmpiplu5](SOTA-tmpiplu5.md)'s default; the paper does not isolate that choice.
- **Untied embeddings.** The initialization sets a new token's input and
  output rows differently, which a tied model cannot do. The paper does
  not say which it used.
- **The initialization is not ablated here.** Initializing a new token
  from the model's own representation of its pieces has its evidence
  elsewhere, for frozen models ([SOTA-247](SOTA-247.md)) and for continued training from
  the mean of the pieces ([SOTA-tmpbut5w](SOTA-tmpbut5w.md)).

## Source

Yu (2025), [LIT-tmpkekwi](../literature.d/LIT-tmpkekwi.md) — Scaling LLM Pre-training with Vocabulary
Curriculum, §3, §4, Tables 1 and 2. Read as [NOTE-tmpijzez](../notes.d/NOTE-tmpijzez.md).

## Known implementations

-
