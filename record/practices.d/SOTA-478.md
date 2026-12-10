---
number: 478
status: Proposed
formerly:
- SOTA-tmpuxqv3
promote_when: >-
  An equal-cache comparison with rotary positions at long context: values
  tied to keys on GQA with 2g key-value heads against plain GQA with g
  heads, at matched parameters, data and tokens, with more than one seed
  and long-context retrieval at the trained length. A separate arm should
  apply the tying to global layers only in a local/global model, which is
  the form that ships. A model report that adopts the tying and compares
  itself with its previous generation does not count.
title: 'Once the KV heads are cut as far as they go, tie the values to the keys to halve the cache again, and cut the heads first'
version: 1
tags:
- attention-techniques
- inference-optimization
- model-architecture
date: '2026-12-09'
source:
# LIT-884 is the controlled measurement, and the reason the title puts
# head reduction first. Gemma 4 (LIT-864) is the one adopter and is
# not evidence (DP-005): it ablates nothing.
- LIT-884
introduced_by:
- LIT-884
compared_against:
- SOTA-109
consensus: unreplicated
consensus_note: >-
  One controlled study, single runs at 300M and 1.2B, 2,048-token context,
  learned absolute positions (LIT-884). One adopter, Gemma 4
  (LIT-864), in the global layers of its 12B, 26B-A4B and 31B models,
  with no ablation and in a setting (p-RoPE, local/global layers, long
  context) the study never tested.
implementations:
- Gemma 4 12B
- Gemma 4 26B-A4B
- Gemma 4 31B
summary: >-
  Kayyam, Gopal and Lewis (2026), [LIT-884](../literature.d/LIT-884.md). Use one projection for keys
  and values, so the cache holds keys only. It halves the cache for +3.1%
  validation perplexity at 300M and +2.48% at 1.2B, single runs. In the
  same tables, cutting KV heads is cheaper per byte saved: MQA costs +1.06%
  at 1.2B for a 33× smaller cache than K=V's 2×. Stacked on MQA, the tying
  halves the cache again for about 3% more. Gemma 4 ships it in global
  layers only, with p-RoPE, untested.
---
<!-- inactive-ok-file: SOTA-tmp0fhbd, SOTA-tmpq0ayw — Proposed; cited as related work, its status noted where it bears -->

# SOTA-478: Once the KV heads are cut as far as they go, tie the values to the keys to halve the cache again, and cut the heads first

## Source

Kayyam, Gopal and Lewis (2026), [LIT-884](../literature.d/LIT-884.md) — Do Transformers Need Three
Projections? Systematic Study of QKV Variants, §4 and Tables 4 and 9. Read
as [NOTE-425](../notes.d/NOTE-425.md).

## The practice

**Compute one projection for keys and values.** Attention reads the same
vector as the key it matches and the value it returns, so the cache stores
one vector per head per token instead of two. Queries keep their own
projection. Tying queries to keys instead saves no cache and was worse in
[LIT-884](../literature.d/LIT-884.md) (+4.9% at 300M), and tying all three was much worse (+25.4%).

**Do it last, after the head count.** [SOTA-109](SOTA-109.md) reduces the number of
key-value heads, and in [LIT-884](../literature.d/LIT-884.md)'s own tables that is the cheaper axis
at every point measured:

| 1.2B, 10B tokens | Val PPL | vs QKV | Cache at 32K |
|---|---|---|---|
| QKV | 5.004 | — | 5,900 MB |
| K=V | 5.128 | +2.48% | 2,950 MB |
| GQA-8 | 5.030 | +0.52% | 1,408 MB |
| MQA | 5.057 | +1.06% | 176 MB |
| K=V on GQA-8 | 5.158 | +3.08% | 704 MB |
| K=V on MQA | 5.212 | +4.16% | 88 MB |

MQA alone beats K=V alone on both columns, and beats K=V on GQA-8 on both.
The tying earns its place only where the heads are already at the floor
the model can take. There it halves the cache once more for about 3%
perplexity. [LIT-884](../literature.d/LIT-884.md)'s own summary table recommends K=V as the
"default replacement for QKV". Its data does not support that, and this
practice does not follow it.

**This is Gemma 4's.** The Gemma 4 report ([LIT-864](../literature.d/LIT-864.md)) reuses keys as
values in the global attention layers of its 12B, 26B-A4B and 31B models.
It cites [LIT-884](../literature.d/LIT-884.md) for the idea and attributes a global KV cache saving
of up to 37.5% to it together with p-RoPE at p = 0.25. It shows no
arithmetic and no ablation. The record's reading of the 37.5%, in
[NOTE-427](../notes.d/NOTE-427.md), is that with p = 0.25 only the rotated quarter of each key
needs an unrotated copy to serve as a value: 1.25 stored vectors in place
of 2. That reading is the record's, not the report's.

## What was measured

- **The price, controlled.** [LIT-884](../literature.d/LIT-884.md) trains every arm from scratch
  on about 10B SlimPajama tokens, with identical settings and one learning
  rate. K=V costs +3.1% validation perplexity at 300M and +2.48% at 1.2B,
  one run per arm. The tied arms have fewer parameters (1,123M against
  1,215M at 1.2B), so part of the gap may be capacity.
- **Downstream: nothing.** Five-shot averages are 35.99 against 36.40,
  with every arm near chance. That neither shows harm nor rules it out.
- **Measured inference: small.** On one A100 at 1.2B, with 128 prompt
  tokens and 128 generated, peak memory fell 6.5–6.9% and decode
  throughput rose 4.4–5.3%. The 2× context and 40–50% serving-cost figures
  in the paper are computed.
- **The gap shrinks with length, in a test the paper cautions against
  comparing.** +5.4%, +3.7% and +2.2% at 512, 1,024 and 2,048 tokens, on
  truncated inputs.

## Conditions

- **Never tested with rotary positions.** [LIT-884](../literature.d/LIT-884.md) uses learned
  absolute position embeddings. With RoPE, a key carries a position-
  dependent rotation that a value should not, so tying needs a decision
  about what is rotated, which Gemma 4 makes through p-RoPE and which no
  paper in the record measures.
- **Never tested in global layers only, nor past 2,048 tokens.** Gemma's
  restriction is the shape that ships. It is untested, and it is exactly
  where a cache saving is worth most, since in a local/global model the
  global layers hold almost all the long-context cache.
- **Single runs at 1.2B and below.** The differences between K=V and
  head reduction are a few hundredths of perplexity, with no variance
  reported.
- **The absolute perplexities are unusually low.** Near 5 at 300M on
  SlimPajama, against 12–13 at 1B on the same corpus in [LIT-880](../literature.d/LIT-880.md),
  while downstream scores sit at chance. The paper does not reconcile
  this. The relative comparisons are what this practice uses.

## What this does not say

**It does not say K=V is better than fewer KV heads.** The data says the
opposite, and the title orders the two accordingly.

**It does not say the tying is free.** Every language-modelling arm in
[LIT-884](../literature.d/LIT-884.md) is worse than untied attention.

**It does not explain Gemma's 37.5%.** That figure needs p-RoPE in the
account, and nothing in the record measures the pair.

**It does not speak for encoders.** In the same paper's small non-causal image classifiers, tying queries to keys or all three projections cost no measurable accuracy ([LIT-884](../literature.d/LIT-884.md), Table 3); [SOTA-tmp0fhbd](SOTA-tmp0fhbd.md) files that scope. And every arm here ran at one learning rate, which [SOTA-tmpq0ayw](SOTA-tmpq0ayw.md) gives reason to distrust for gaps this size.

## Known implementations

- Gemma 4 12B, 26B-A4B and 31B, global layers only, with p-RoPE at
  p = 0.25 ([LIT-864](../literature.d/LIT-864.md))
