---
number: 521
status: Proposed
formerly:
- SOTA-tmpaj96n
promote_when: >-
  A second group training models on languages of different byte parity at
  matched compute, with tokenizers or patchers whose compression is set per
  language, at two or more budgets and more than one seed per arm, and
  scoring them downstream in each language as well as in bits per byte,
  finding that the best compression rises with parity. What would not
  satisfy it: another measurement of how many bytes per token existing
  multilingual tokenizers reach in each language, which describes the
  tokenizers and says nothing about what compression the model wants.
consensus: unreplicated
consensus_note: >-
  One group, one budget (1e20 FLOPs), six languages plus a synthetic
  English with a dummy byte between every pair, single runs, monolingual
  byte-latent models scored in bits per byte. The English row is the
  DCLM/C4 English run, not FineWeb-2 like the others. Trained jointly on
  all six languages the optimum still rises with parity but is lower in
  every language. That multilingual tokenizers mis-compress is the same
  paper's comparison of its fitted optima with three tokenizers' rates,
  read off a figure.
title: "Do not carry English's optimal compression to other languages: target more bytes per token where a language needs more bytes to say the same thing"
version: 1
tags:
- representation-and-encoding
- training-optimization
- signal-structure
date: '2026-12-10'
source:
# LIT-879 §5, Table 3 (monolingual optima per language), Appendix D,
# Table 9 (the same jointly trained) and Figure 15 (three multilingual
# tokenizers' compression against those optima). The only evidence.
- LIT-879
introduced_by:
- LIT-879
extends:
- SOTA-470
implementations: []
summary: >-
  Limisiewicz et al. (2026), [LIT-879](../literature.d/LIT-879.md), §5. At 1e20 FLOPs the compression
  that minimises bits per byte rises with a language's byte parity, from
  3.71 bytes per token on English to 8.09 on Hindi, in monolingual
  byte-latent models. Llama 3, Qwen 3 and EuroLLM's tokenizers compress
  English past that optimum and Hindi and Vietnamese well short of it.
  One budget, single runs, one group, no downstream score.
---
<!-- pattern-ok-file: retired-citations SOTA-470 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-521: Do not carry English's optimal compression to other languages: target more bytes per token where a language needs more bytes to say the same thing

## What to do

When you build or choose a tokenizer for a language other than English,
or a multilingual one, do not take English's optimum of about four bytes
per token ([SOTA-470](SOTA-470.md)) as the target for every language. Measure each
language's byte parity, its byte length over that of the same text in
English (FLORES-200 gives parallel sentences), and expect the
compute-optimal compression to rise with it: a language that needs twice
the bytes to say the same thing wants roughly half again to twice the
bytes per token. Then check what your tokenizer actually reaches in each
language, because a tokenizer fitted to a mixture dominated by English
will not land there on its own.

This extends [SOTA-470](SOTA-470.md), which holds the optimum for English web text and
says nothing about other languages beyond a condition that the constant
varies.

## Why

**The optimum moves with parity.** [LIT-879](../literature.d/LIT-879.md) trains separate sweeps of its
modified byte-latent model on French, Vietnamese, Arabic, Russian and
Hindi from FineWeb-2, plus English with a dummy byte between every pair of
bytes, all at 1e20 FLOPs, and fits the compute-optimal compression T* and
bytes per parameter ρ* for each (Table 3):

| Language | Parity | T* (bytes per token) | ρ* |
|---|---|---|---|
| English | 1.0 | 3.71 | 62.1 |
| French | 1.2 | 4.16 | 57.8 |
| Vietnamese | 1.4 | 5.11 | 61.2 |
| Arabic | 1.6 | 4.58 | 75.8 |
| Russian | 2.0 | 5.67 | 96.3 |
| English ×2 | 2.0 | 6.97 | 91.1 |
| Hindi | 2.6 | 8.09 | 95.5 |

The rise is not one line: Arabic and Russian sit below the Latin-script
trend (Figure 14), and the authors call the Latin-script relation close
to 1:1. The synthetic English ×2 row is the cleanest piece: the same
information at half the density nearly doubles the optimum, 3.71 to 6.97,
which is what the account (a token should carry a roughly fixed amount of
information, not of bytes) predicts.

**Training on all six together lowers it and keeps the order.** In
Appendix D (Table 9) the same budget is spent on one model trained on all
six languages, sampled in proportion to parity. T* runs from 3.38
(English) to 6.32 (Hindi), below every monolingual value, and still rises
with parity. So the per-language targets above are not the targets for a
multilingual model; the ordering is what carries over.

**Popular tokenizers miss in both directions.** [LIT-879](../literature.d/LIT-879.md)'s Figure 15 sets
the compression that Llama 3, Qwen 3 and EuroLLM's tokenizers reach in
each language beside the monolingual optimum. Read off the plot
(approximate): on English all three sit at about 4.2–4.7 against an
optimum of 3.7, so English is over-compressed. On Hindi, optimum 8.1, Qwen
3 reaches about 2.8, Llama 3 about 4.9 and EuroLLM about 7.3. On
Vietnamese, optimum 5.1, all three are under it, EuroLLM at about 2.0. The
paper's summary, that these tokenizers over-compress high-resource
languages and under-compress low-resource ones, is looser than its
figure: French sits slightly under its optimum, Arabic about on it, and on
Russian EuroLLM (about 6.6) is over and Qwen 3 (about 5.3) under.

## Conditions

- **One budget, single runs, bits per byte only.** Every number above is
  at 1e20 FLOPs from one run per grid point. [LIT-879](../literature.d/LIT-879.md)'s English result
  holds T = 4 best at every budget from 1e19 to 2e21; no language other
  than English has more than one budget. Nothing here is a downstream
  score.
- **The optimum is for byte-latent patches, not a subword vocabulary.**
  The per-language sweeps vary BLT's entropy-patch size at fixed
  parameters. Whether a subword tokenizer tuned to the same per-language
  rates would gain is untested; the paper's subword check is English only.
- **The English row is not FineWeb-2.** Table 3's English values match
  the DCLM-trained, C4-scored English run (BPB 0.960), while every other
  language is trained and scored on FineWeb-2. Its parity of 1.0 is
  defined against itself.
- **Bits per byte across languages is not comparable.** Table 3's BPB
  falls with parity (0.960 to 0.337) because a byte carries less in a
  high-parity language; compare optima, not losses, across languages.
- **Not the cause of the mis-compression.** A multilingual tokenizer's
  rate in a language is largely set by how much of that language its
  fitting corpus held, which [LIT-879](../literature.d/LIT-879.md) itself raises (§6.2). This practice
  says what to aim for, not how to get a single vocabulary there.

## Source

Limisiewicz et al. (2026), [LIT-879](../literature.d/LIT-879.md) — Compute Optimal Tokenization, §5,
Table 3, Figures 14 and 15, Appendix D. Read as [NOTE-446](../notes.d/NOTE-446.md).

## Known implementations

None in the record set compression per language on this basis.
