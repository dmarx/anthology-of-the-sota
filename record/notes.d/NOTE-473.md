---
number: 473
status: Skimmed
formerly:
- NOTE-tmpbdfk1
paper: LIT-191
title: 'Efficient Streaming Language Models with Attention Sinks'
version: 1
date: '2026-12-10'
summary: >-
  Evicting the first tokens' cache entries raises perplexity in every family
  tested, from about 1.5× (Falcon-7B, Pythia-12B) to three orders of
  magnitude (Llama-2-13B, 5.40 to 5158.07), and keeping four restores it. A
  160M model pre-trained with a learnable sink token streams with that
  token alone and collapses (1235) without it. Skimmed: Tables 1–4 and 10
  and the surrounding text.
---

# NOTE-473: Efficient Streaming Language Models with Attention Sinks

Skimmed from the arXiv v4 PDF (ICLR 2024 version) as extracted text, while
filing [SOTA-481](../practices.d/SOTA-481.md). Read: §3.1's explanation of the sink and Table 1;
Table 2; §4.2 (pre-training with a sink token) with Tables 3 and 4; Appendix
I with Table 10; the list of models evaluated. Not read: the method's
position-assignment details beyond what the LIT summary says, the speed
results (Figure 10), the streaming QA experiments, the long-context
evaluations, the other appendices. No figure was inspected rendered.

## Contribution

Not read as a whole; see the LIT note. From the parts read: a controlled
comparison showing that the initial tokens' cache entries are needed by
position, not content, across four model families, and that a sink token
trained in from the start takes their place.

## Key insight

A softmax head must put its mass somewhere, so a model learns to dump the
surplus on positions every query can see; evicting those positions removes
part of every head's denominator (§3.1, as the paper states it).

## Assumptions

- Pretrained decoders evaluated by perplexity on PG19; window and cache
  configurations written x+y (x initial tokens kept, y recent)
- Table 1 is one book (65K tokens) of PG19; Table 2 is 400K tokens of the
  concatenated PG19 test set; Tables 3 and 10 are the first PG19 sample
- The sink-token experiment is two 160M models trained on the deduplicated
  Pile with Pythia's recipe at batch 256 for 143,000 steps, one run each

## Key results

- **Eviction, Llama-2-13B** (Table 1): 0+1024 window 5158.07; 4+1020 5.40;
  four initial tokens replaced by "\n", 5.60. Position, not content
- **Eviction, other families** (Table 2): Falcon-7B 17.90 at 0+2048 against
  12.12 at 1+2047 and beyond; MPT-7B 460.29 against 14.99; Pythia-12B
  21.62 against 11.95–12.09; Llama-2-7B 3359.95 at 0+4096, 11.88 at one
  initial token, 10.51 at two, 9.59 at four, 9.54 at eight. One or two
  initial tokens suffice for Falcon, MPT and Pythia; Llama-2 needs four
- **Sink token** (Table 3): vanilla 27.87 / 18.49 / 18.05 / 18.05 at 0, 1,
  2, 4 initial tokens; learnable sink token 1235 / 18.01 / 18.01 / 18.02.
  A zero sink token row exists in the table and was not read closely
- **No cost in quality** (Table 4): vanilla against sink-token 160M models
  on seven zero-shot tasks, the sink-token model equal or slightly higher on
  each (e.g. ARC-c 18.6 against 19.6)
- **Two sink tokens** (Table 10, App. I): no gain over one, and the model
  then relies on both (1262 at 0+1024, 25.73 at 1+1023)

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Evicting the initial tokens' entries degrades every family tested | strong | Tables 1–2: Llama-2, MPT, Falcon, Pythia, single deterministic evaluations, effect size from ~1.5× to ~1000× |
| C2 | It is their position, not their content | moderate | Table 1: one model, one book, "\n" substitution |
| C3 | A learnable sink token pre-trained in lets the model stream with that token alone, at no quality cost | moderate | Tables 3–4, 10: one pair of 160M runs |

## Method

Not read beyond the cache configurations above.

## Concepts

- **Attention sink** — a position that receives attention mass regardless
  of content because the softmax must place it somewhere
- **x+y cache** — x initial tokens' KV kept permanently, y most recent kept
  in a rolling window

## Connections

Not read. The paper names SoftMax-off-by-one ([LIT-413](../literature.d/LIT-413.md)) as a possible
remedy in §3.1.

## Recommendations

- **R1** — When evicting from a KV cache, keep the first few tokens'
  entries (four for Llama-2). *Strength:* strong (C1)
- **R2** — If you pre-train for streaming, add a learnable sink token, and
  keep it when evicting. *Strength:* moderate (C3)

## Bearing on the record

**[SOTA-481](../practices.d/SOTA-481.md): primary evidence.** Tables 1–3 are that practice's
eviction case, including the sink-token model's collapse, which corrected
the sweep's premise that a sink-token model is exempt. **[SOTA-134](../practices.d/SOTA-134.md):**
evidence for its corollary that an ungated model needs its sinks
protected; nothing here tests a gated model.

## Limitations

- Perplexity only in the parts read; single evaluations per cell
- The sink-token result is one pair of 160M models
- Of this note: most of the paper was not read

## Open questions

- Does a model with a per-head output gate ([SOTA-134](../practices.d/SOTA-134.md)) or an explicit
  attention bias tolerate eviction of its first entries?
- What sets the number of sink tokens a family needs (one for Falcon, MPT,
  Pythia; four for Llama-2)?
- The speed and streaming-QA results, unread here, are what a full reading
  should check
