---
status: Deferred
promote_when: >-
  An ablation that holds the evaluation fixed (state carried across
  segments, no truncation) and changes only training: segments trained
  independently from a zero state against segments trained with the state
  carried over, in a linear-attention or other recurrent language model,
  with more than one seed. What would not count: a comparison like the
  source's, in which the training and the evaluation regimes change
  together, or a result for a model evaluated with a sliding window.
consensus: unassessed
consensus_note: >-
  Stated as a principle by Schlag et al. (LIT-tmpazhvc), who credit it to
  earlier work by Irie et al. (2019, LIT-tmp7850l), registered from its
  abstract and unread, and followed in their one carried-state run. No paper in the record isolates
  it, so there is no result for anyone to have replicated or disputed.
title: "If a recurrent layer's state will be carried across segments at inference, carry it across segments in training too"
version: 1
tags:
- training-optimization
- attention-techniques
- model-architecture
date: '2026-12-10'
source:
# LIT-tmpazhvc trains its Delta Net with the fast-weight state carried
# across segments, backpropagation still truncated at the segment, and
# evaluates it without truncation (§6.3, Table 4). The run does not isolate
# the training choice.
- LIT-tmpazhvc
introduced_by:
# LIT-tmpazhvc attributes the principle, "make the training consistent
# with the evaluation mode", to Irie et al. (2019b), which is LIT-tmp7850l.
- LIT-tmp7850l
implementations: []
summary: >-
  Schlag et al. (2021), [LIT-tmpazhvc](../literature.d/LIT-tmpazhvc.md), §6.3. To evaluate a linear-attention
  language model on unbounded context, they carried the fast-weight state
  from one training segment to the next, truncating backpropagation at the
  segment, and called consistency between training and evaluation
  "crucial". The one run, a 90M Delta Net at 29.4 test perplexity, changes
  training and evaluation together, so it does not test the instruction.
---
<!-- inactive-ok-file: LIT-tmp7850l, SOTA-tmp2hhe0 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmphph47: If a recurrent layer's state will be carried across segments at inference, carry it across segments in training too

## What to do

If a model with a fixed-size recurrent state (a linear-attention or
delta-rule layer, a state-space layer) will run at inference over a
stream longer than its training segments, with its state carried from one
segment to the next rather than reset, train it the same way: initialise
each training segment's state from the end of the previous segment of the
same document instead of from zero. Backpropagation can stay truncated at
the segment boundary.

## Why

**The source does it and says why, but does not test it.** [LIT-tmpazhvc](../literature.d/LIT-tmpazhvc.md)'s
WikiText-103 models are otherwise trained on independent segments and
evaluated with a sliding window. For its unbounded-context experiment it
writes that "it is crucial to make the training consistent with the
evaluation mode", and carries the fast weights over between training
segments "while still limiting the backpropagation span to be within the
segment" (§6.3). The resulting 90M Delta Net reached 29.4 test perplexity
with a 0.13M-float state (Table 4), against 31.1 for the same configuration
trained on independent segments and evaluated with a 384-token window
(Table 3). That 1.7-point gain is the effect of carrying the state in both
training and evaluation together. There is no arm trained on independent
segments and evaluated with the state carried, which is the comparison the
instruction needs.

**The principle is older, and may have been tested.** Schlag et al. cite
it to Irie et al. ([LIT-tmp7850l](../literature.d/LIT-tmp7850l.md)), who studied how the construction of
training sequences interacts with the evaluation mode for LSTM and
Transformer language models. Their abstract reports that training on
concatenated sentences with the state carried over across sequences beat
sentence-level training, in perplexity and in word error rate for
cross-utterance speech recognition. It is registered from that abstract
and not read here; whether it holds the arm this practice needs, trained
one way and evaluated the other, is what a reading should check.

**What makes it plausible.** A model that has only ever started from a
zero state has never seen the state statistics that accumulate over a long
stream. The source's own remark that the attention normaliser's
accumulator "blows up" over a carried state ([SOTA-tmp2hhe0](SOTA-tmp2hhe0.md)) is an example
of a quantity that grows past anything a reset training segment shows.
That is an argument, not a measurement of this practice.

## Conditions

**Untested in isolation.** One run, one 90M model, one corpus, with the
training and evaluation regimes changed together.

**Only where the state is carried.** A model served with a sliding window
or with its state reset per request is not covered, and training it on
carried states may cost nothing or something; nobody here measured it.

**Not the same as training on longer context.** Carrying the state with
truncated backpropagation exposes the model to long-range state without
the memory of backpropagating through it. Whether training on longer
segments outright does better is a separate question.

## Source

Schlag, Irie and Schmidhuber (2021), [LIT-tmpazhvc](../literature.d/LIT-tmpazhvc.md) — §6.3 and Table 4.

## Known implementations

-
