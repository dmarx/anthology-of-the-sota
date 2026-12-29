---
number: 142
status: Active
title: 'Set the peak learning rate by a power law in tokens so it transfers across batch size and training length'
short_label: "Power-law peak LR"
version: 3
history:
- version: 2
  date: '2026-09-07'
  note: >-
    Sourced to LIT-119 as well as LIT-146. The body says Falcon-H1-Tiny's
    independent adoption "is what moves this from one group's result to a
    practice" — a sentence that makes it support, not an aside. The
    recommendation is unchanged.
- version: 3
  date: '2026-09-07'
  note: >-
    LIT-119 removed from source again. Version 2 added it on the strength
    of the body's own sentence; ADR-017 draws the line at whether the
    adopter tested the claim, and Falcon-H1-Tiny used the power law without
    reporting a comparison. The adoption still counts — for consensus, not
    for support. The recommendation is unchanged.
tags:
- training-optimization
date: '2026-09-05'
source:
# The power law is fitted under WSD and sets its peak; SOTA-140's
# Sequence names this practice as the step that does it.
# LIT-119 was added here in #62 and removed again by ADR-017:
# Falcon-H1-Tiny used the power law rather than testing it, so its adoption
# is consensus evidence and belongs in consensus_note, not in source.
- LIT-146
introduced_by:
- LIT-146
extends:
- SOTA-140
summary: >-
  Shen et al. (2024), [LIT-146](../literature.d/LIT-146.md) — under WSD the optimal learning rate is a power law in tokens and batch size; the Power scheduler applies it, and with µP the same setting carries across model sizes; adopted independently by Falcon-H1-Tiny.
---

# SOTA-142: Set the peak learning rate by a power law in tokens so it transfers across batch size and training length

## Source

Shen et al. (2024), [LIT-146](../literature.d/LIT-146.md) — the Power scheduler.

## The law

Under a warmup-stable-decay schedule ([SOTA-140](SOTA-140.md)), the optimal learning rate
follows a power law in the number of training tokens and the batch size.
The Power scheduler applies the law directly: the learning rate is a power
of the tokens seen, capped at a maximum, with the WSD decay at the end. A
value found on a short run at one batch size then holds when the run is
lengthened or the batch changed, and with µP ([SOTA-143](SOTA-143.md)) when the model is
widened, so one sweep serves the whole family.

The law and the scheduler built on it are [LIT-146](../literature.d/LIT-146.md)'s. Its authors studied how
the optimal learning rate correlates with batch size and token count under
WSD, found the power law, and trained their 3B dense and MoE models
(PowerLM-3B and PowerMoE-3B) with the Power scheduler combined with µP, which
is the case for one setting carrying across model sizes.

## Conditions, and what the one adoption counts for

Fitted under WSD; the exponents are the paper's and were
measured on its own model family, so a new family should re-fit them from
a few short runs. Falcon-H1-Tiny ([LIT-119](../literature.d/LIT-119.md)) is the record's independent
adoption — a square-root decay of the learning rate from 100 GT onward,
inside its WSD schedule. It used the law rather than testing it, so under
[ADR-017](../decisions.d/ADR-017.md) that adoption is evidence about the field and not about the
claim: it moves the consensus reading, not the evidence base.

## Known implementations

- PowerLM-3B and PowerMoE-3B; Falcon-H1-Tiny
