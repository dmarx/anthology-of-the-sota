---
status: Proposed
promote_when: >-
  A comparison of one tokenizer algorithm with and without whitespace
  pre-tokenization at the same vocabulary size, trained at matched compute
  (not matched tokens), at 1B parameters or more, with seeds and a
  downstream score, so that compression and word-crossing are not moved
  together. A result in favour of crossing would move this to Rejected as
  readily as one against would promote it. What would not satisfy it:
  another super-word tokenizer compared with BPE at a different
  compression, which cannot separate crossing spaces from compressing
  more.
consensus: contested
consensus_note: >-
  Nearly every production subword tokenizer splits on whitespace before
  merging, which is adoption, not evidence (DP-005), and until now the
  record had no document for the default. The controlled evidence for it
  is one family of one paper (LIT-tmpgowld §6.1). The dissent is public and
  credible: SuperBPE (Liu et al. 2025, LIT-tmps1vcc, registered from
  its abstract) lets tokens cross spaces deliberately and, by LIT-879's account,
  reports downstream gains, and H-Net's second learned stage forms multi-word units and beats
  BPE (LIT-679). LIT-879 finds SuperBPE worse than BPE in bits per byte at
  every budget, with compression changed at the same time.
title: "Keep word-boundary pre-tokenization: do not let a subword tokenizer's tokens cross spaces"
version: 1
tags:
- representation-and-encoding
- signal-structure
date: '2026-12-10'
source:
# LIT-tmpgowld §6.1 (Figure 4, Table 11): the one comparison that varies
# pre-tokenization alone, within one tokenizer family.
# LIT-879 Table 2: SuperBPE, whose tokens cross spaces, against BPE at
# matched FLOPs. Consistent but confounded with compression and vocabulary
# size.
- LIT-tmpgowld
- LIT-879
introduced_by:
# Whitespace pre-tokenization long predates these papers and has no source
# in the record; LIT-tmpgowld is the first paper here to state it as an
# instruction with a measurement behind it.
- LIT-tmpgowld
contested_by:
- LIT-679
- LIT-tmps1vcc
implementations: []
summary: >-
  Schmidt et al. (2024), [LIT-tmpgowld](../literature.d/LIT-tmpgowld.md), §6.1. In one tokenizer family at
  350M, letting tokens span spaces gave the fewest tokens and the lowest
  accuracy, 43.2, against 45.5 with spaces only at a token's start and
  46.7 with each space its own token. SuperBPE, whose tokens cross spaces,
  scored worse than BPE in bits per byte at every budget in [LIT-879](../literature.d/LIT-879.md), but
  also compresses more. Weak, and the dissent is credible.
---
<!-- inactive-ok-file: LIT-tmps1vcc, SOTA-418, SOTA-468, SOTA-470 — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpiplu5: Keep word-boundary pre-tokenization: do not let a subword tokenizer's tokens cross spaces

## What to do

When training a subword tokenizer, split the text at word boundaries
before learning the vocabulary, so that a space can only begin a token
(or stand as its own token) and no token spans two words. This is what
GPT-2's, Llama's and most other production tokenizers already do. The
practice is filed because that default had no document and one
controlled result behind it, and because it now has a public dissent.

## Why

**Removing the boundary did worst in the one controlled comparison.**
[LIT-tmpgowld](../literature.d/LIT-tmpgowld.md) can isolate pre-tokenization for PathPiece with random
tie-breaking on an n-gram initial vocabulary, because that tokenizer is
efficient enough to run on whole documents (§6.1, Figure 4; token counts
averaged over the three vocabulary sizes, from Table 11). With no
pre-tokenization it uses about 1.27B tokens and scores 43.2 averaged over
ten tasks. With FirstSpace (a space may only begin a token) and Digit it
uses 1.44B and scores 45.5; with each space its own token and Digit,
2.31B and 46.7. The Digit rule does not explain the rise: isolated in two
other families it moved accuracy by 0.5 points or less (§E.2). The
tokens the unconstrained arm learned include "ation is", " to b" and
"e $" (Table 3). 350M models, single runs.

**A super-word tokenizer lost in bits per byte.** [LIT-879](../literature.d/LIT-879.md) trains BPE
(Llama 3's 128k, 4.57 bytes per token) and SuperBPE (200k, 6.16 bytes per
token, merges allowed across spaces) at matched FLOPs and scores both on
C4. SuperBPE is worse at every budget: 1.0682 against 1.0635 at 1e19,
0.9532 against 0.9461 at 1e20, 0.8582 against 0.8479 at 2e21 (Table 2),
single runs. This is consistent with the practice and does not test it,
since SuperBPE also compresses past [LIT-879](../literature.d/LIT-879.md)'s optimum and has a larger
vocabulary ([SOTA-470](SOTA-470.md)).

## Conditions

- **The direct evidence is one family.** The authors say the
  pre-tokenization result "may be specific to PathPieceR" (§6.1), and
  cite Gow-Smith et al. (2022) finding the opposite direction, removing
  spaces entirely helped, in a scheme that is not reversible. Their
  Limitations then state it unhedged.
- **Crossing spaces and compressing more move together.** In both
  sources the arm that crosses spaces also has the fewest tokens, and
  [LIT-879](../literature.d/LIT-879.md) and [LIT-tmpgowld](../literature.d/LIT-tmpgowld.md) both find fewer tokens can be worse on their
  own. No paper in the record varies crossing at fixed compression.
- **Matched tokens.** [LIT-tmpgowld](../literature.d/LIT-tmpgowld.md) trains every arm for about 200B
  tokens, so the unconstrained arm sees the most text per step, and still
  lost.
- **The dissent.** SuperBPE ([LIT-tmps1vcc](../literature.d/LIT-tmps1vcc.md)) learns subwords first and then
  lets merges cross spaces, and its abstract reports, for 8B models at
  fixed model size, vocabulary size and training compute, a 4.0-point
  average gain over BPE across 30 downstream tasks with up to 33% fewer
  tokens. [LIT-879](../literature.d/LIT-879.md) summarizes it as downstream performance rising with
  compression even where bits per byte got worse (§6.2). The paper is
  registered from its abstract and not read here, so whether its
  comparison separates crossing spaces from compressing more is open.
  H-Net ([LIT-679](../literature.d/LIT-679.md)) learns its boundaries, which fall mostly at whitespace
  at the first stage and form multi-word units such as "the backbone" at
  the second, and its two-stage model beats BPE downstream ([SOTA-418](SOTA-418.md)). The
  vocabulary curriculum of [LIT-tmpkekwi](../literature.d/LIT-tmpkekwi.md) also merges across spaces, and
  gains only against a baseline using its own vocabulary. If the dissent
  holds, the default is a choice made before anyone measured it.
- **Languages written without spaces** are outside the claim; there is
  no boundary to keep.
- **Bits per byte across tokenizers** carries the offset [SOTA-468](SOTA-468.md)
  describes; [LIT-879](../literature.d/LIT-879.md)'s SuperBPE comparison is in that unit.

## Source

Schmidt et al. (2024), [LIT-tmpgowld](../literature.d/LIT-tmpgowld.md) — Tokenization Is More Than
Compression, §6.1, Table 3, Figure 4. Read as [NOTE-tmpqduhd](../notes.d/NOTE-tmpqduhd.md).
Limisiewicz et al. (2026), [LIT-879](../literature.d/LIT-879.md) — Compute Optimal Tokenization,
Table 2. Read as [NOTE-446](../notes.d/NOTE-446.md).

## Known implementations

-
