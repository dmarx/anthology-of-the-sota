---
number: 227
status: Active
formerly:
- SOTA-tmp6mgiw
consensus: converged
consensus_note: >-
  Two independent groups derived it two months apart, and the record's own
  literature is the adoption count: LIT-131, LIT-135 and LIT-136 name
  speculative decoding in their notes, LIT-163 sells multi-token prediction
  partly on it, and LIT-185 is a paper about making the draft cheaper. Not
  `universal` because
  it is chiefly a latency technique, and where it stops paying on throughput
  is less settled than this document first said — see the conditions.
title: 'Decode with a draft model and an accept-reject rule, which is exactly lossless'
version: 2
history:
- version: 2
  date: '2026-09-25'
  note: >-
    The open correction about LIT-139 is settled from DeepSeek-V4's full
    report (NOTE-361): it keeps MTP as a training objective and never
    mentions speculative decoding, so it is not an adopter here; LIT-185 is
    repaired to match.
tags:
- inference-optimization
date: '2026-09-16'
source:
- LIT-376
- LIT-375
introduced_by:
- LIT-376
implementations: []
summary: >-
  Autoregressive decoding runs one serial model pass per token and each pass
  is bounded by streaming the weights, so the arithmetic units idle. Have a
  cheap draft model guess the next `gamma` tokens, score all `gamma + 1`
  positions in one target pass, and keep a prefix under an accept-reject rule
  built so the output distribution is the target's exactly. 2x-3x at 11B and
  2-2.5x at 70B, with no retraining, no architecture change and nothing traded
  away.
extended_by:
- SOTA-229
- SOTA-tmpo8yhr
- SOTA-tmpbhwv4
- SOTA-tmpdco7u
- SOTA-tmpifrk2
- SOTA-tmp4f8ed
- SOTA-tmp4ix89
- SOTA-tmp7dqrx
- SOTA-tmp888ch
- SOTA-tmpb295u
- SOTA-tmpbo4ly
- SOTA-tmpcv828
- SOTA-tmpg5n20
- SOTA-tmph6mmk
- SOTA-tmphbx8d
- SOTA-tmpnz80k
- SOTA-tmpqcpjv
- SOTA-tmptxr94
---
<!-- inactive-ok-file: SOTA-229, SOTA-tmp4f8ed, SOTA-tmp7dqrx, SOTA-tmp888ch, SOTA-tmpb295u, SOTA-tmpbhwv4, SOTA-tmpbo4ly, SOTA-tmpdco7u, SOTA-tmpg5n20, SOTA-tmph6mmk, SOTA-tmphbx8d, SOTA-tmpifrk2, SOTA-tmpnz80k, SOTA-tmpo8yhr, SOTA-tmpqcpjv, SOTA-tmprdsf8, SOTA-tmptxr94 — Deferred/Proposed/Superseded; cited as related work, its status noted where it bears -->

# SOTA-227: Decode with a draft model and an accept-reject rule, which is exactly lossless

## What to do

Put a cheaper model in front of the one you are serving.

1. Draft `gamma` tokens with the small model — usually autoregressively,
   though a model that fills the whole draft in one or a few parallel passes
   is admissible under the same rule ([SOTA-tmpo8yhr](SOTA-tmpo8yhr.md)).
2. Run the target **once**, scoring all `gamma + 1` prefixes in a single
   batched pass.
3. Walk the draft left to right. Accept position `i` when
   `r_i <= p_i(x)/q_i(x)` for `r_i ~ U(0,1)`, where `p` is the target's
   probability and `q` the draft's. At the first rejection, resample that
   position from the normalised positive part of `p - q` and stop.
4. If nothing was rejected you get a free extra token from the target's own
   distribution at position `gamma + 1`.

Any model that exposes logits over the same vocabulary is admissible as the
draft. The accept-reject rule — not the draft's quality — is what carries the
guarantee, provided each drafted token really is a sample from the `q` used
in the ratio. A draft chosen by beam search and scored with a proxy `q`, as
DiffuSpec does ([LIT-tmpjs8q8](../literature.d/LIT-tmpjs8q8.md)), keeps the guarantee only at temperature 0.
A rule that needs only the target's probability is also exactly lossless:
accept a drafted token with probability `p(x)`, otherwise resample from `p`
with that token removed ([LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md)). It admits any proposer at the cost of
lower single-draft acceptance, and no paper in the record compares the two
rules.

## Why it is free rather than a trade

**The distribution is exactly the target's.** This is the property that
matters and the one most summaries drop. You are not approximating the big
model with the small one; you are using the small one to *propose* and the big
one to *decide*, under a rule constructed so the composite sampler is unbiased.
[LIT-375](../literature.d/LIT-375.md) states the qualifier worth keeping — the guarantee holds "within
hardware numerics" — and [LIT-376](../literature.d/LIT-376.md) measures its results against **identical
outputs**.

**It cannot be slower in target evaluations.** Every parallel target pass
emits at least one token, so the count of serial target runs is bounded above
by what plain decoding would have taken. The only way to lose is the drafting
overhead.

**The compute it spends was already idle.** [LIT-376](../literature.d/LIT-376.md)'s premise, stated
outright: decoding "is often not bottlenecked on arithmetic operations, but
rather on memory bandwidth and communication, so additional computation
resources might be available". [LIT-375](../literature.d/LIT-375.md) measures the consequence — tokens
per second that "often exceeds the idealised ceiling on auto-regressive
sampling speed imposed by the memory bandwidth". The ceiling being beaten is
the one that made decoding slow in the first place.

**And the economics are computable in advance**, which is unusual. Let
`alpha = E(min(p, q))` be the acceptance rate and `c` the draft's per-run cost
relative to the target's. Then

    expected walltime improvement = (1 - alpha^(gamma+1)) / ((1 - alpha)(gamma*c + 1))

so `gamma` is chosen numerically rather than by habit, and a candidate draft
is evaluated on measured `alpha` and `c` rather than on its benchmark scores.
For a near-free draft the improvement approaches `1/(1 - alpha)`. The
`gamma*c` term assumes the draft runs `gamma` times; a drafter that fills the
block in one pass pays `c` once, which is why such drafters run long blocks
([LIT-tmpltvjx](../literature.d/LIT-tmpltvjx.md), [LIT-tmpeien5](../literature.d/LIT-tmpeien5.md)).

## Conditions

**It is chiefly a latency technique, and the batch size decides how much it
pays.** The whole argument rests on idle arithmetic. Serving one stream
against a large model, that is the regime, and as batch size grows the
speculative work increasingly competes with real work rather than filling a
gap. Neither source measures the crossover.

**But "the trade reverses" was too strong, and this record held the
counter-example while writing it.** [LIT-185](../literature.d/LIT-185.md) reports EAGLE-3 improving
throughput by **40% at batch size 64** in SGLang, noting explicitly that
speculative sampling "is often thought to reduce throughput at large batch
sizes". That is one framework at one batch size with a very good draft, so it
does not establish a new rule — but the first version of this practice said
the record held no measurement of the crossover, and the measurement was in
[LIT-185](../literature.d/LIT-185.md), unread, at the time. Treat the crossover as workload- and
draft-specific, and measure it rather than assuming its sign. [LIT-tmpeien5](../literature.d/LIT-tmpeien5.md)'s
Table 5 now measures it with the training data held fixed: on LLaMA-3.1-8B in
SGLang, EAGLE-3 with a 60-token tree falls to 0.5–0.6× at concurrency 32,
a 10-token tree to 0.9–1.2×, and a one-pass block drafter holds 1.4–1.8×.
The sign depends on how many tokens each cycle verifies.

**Count target evaluations only where a verify pass costs one decoding
step.** The "cannot be slower" argument below counts serial target runs. In
[LIT-tmpp518a](../literature.d/LIT-tmpp518a.md)'s integration a verify pass cost roughly eighteen greedy steps,
and a block drafter that accepted 2.9 tokens per cycle ran at 34 tokens/s
against 431 for plain greedy decoding. Measure the per-pass cost in the
engine you serve with.

At sub-billion targets the margin may not exist at all. On Qwen3-0.6B in
SGLang, FastMTP with CUDA graphs on also ran slower than greedy decoding,
188 tokens/s against 431 (0.44×; the block drafter above is 0.079×), and
the authors say optimized greedy decoding beat both speculative methods at
that scale ([LIT-tmpp518a](../literature.d/LIT-tmpp518a.md), Table 3, one model, three serving runs each).
[LIT-tmp0vi0r](../literature.d/LIT-tmp0vi0r.md) reports the opposite sign at the same size: self-speculative
decoding with MTP heads ran 1.70–1.96× faster than autoregressive decoding
from 167M to 1.2B (its Table 2), on a serving stack it does not describe.
Measure before assuming either sign at this scale.

**Draft and target must share a tokenizer and vocabulary.** The rule compares
per-token probabilities from both models at the same positions.

**Acceptance is workload-dependent and drifts.** `alpha` is a property of the
draft-target *pair* on *your* prompts. A draft that is not retrained alongside
a target that keeps being post-trained will quietly get worse, and nothing in
either paper addresses that. A drafter can be trained for `alpha`:
distilling a 77M drafter on a 3B target's distributions over generated text
raised the wall-clock speedup by 2–24% with exactness untouched
([LIT-tmpjaeqc](../literature.d/LIT-tmpjaeqc.md), batch 1, one drafter per cell).

**2022-2023 infrastructure.** T5-XXL and LaMDA in one paper, Chinchilla in the
other. Neither interacts with paged attention ([SOTA-105](SOTA-105.md)) or continuous
batching ([SOTA-113](SOTA-113.md)), which attack the same bottleneck from different
directions and which this record holds separately without anything relating
the three.

**`gamma` fixed per loop leaves something on the table.** [LIT-376](../literature.d/LIT-376.md)
estimates up to ~60% further improvement from adapting it within a generation
and does not pursue it. The one measurement in the record, with a diffusion
drafter at batch 1, found adaptive length worth 0.10× over the best fixed
length and 0.04× on its own ([LIT-tmpjs8q8](../literature.d/LIT-tmpjs8q8.md), Tables 2 and 5). EAGLE-2
([LIT-tmptzjb3](../literature.d/LIT-tmptzjb3.md)) adapts the shape of the draft tree per context over a fixed
drafter and gains 16–39% over a static tree at temperature 0 on MT-bench,
batch 1, with the two trees' budgets unmatched.

**A tree chosen by top-k on the draft's confidence is not a sample from
it.** EAGLE-2 ([LIT-tmptzjb3](../literature.d/LIT-tmptzjb3.md)) claims losslessness at temperature 1 without
stating a multi-candidate acceptance rule; exactness is shown at
temperature 0. A tree verify pass costs more than a step: 1.18–1.27× for
Medusa's 64-node tree at batch 1 ([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md), Table 1).

**Lossy relaxations exist, and are a different practice.** Interpolating the
target toward the draft is the per-token optimum under a total-variation
budget ([LIT-tmpu956o](../literature.d/LIT-tmpu956o.md), Theorem 1), and trades accuracy for speed by design.
Nothing here recommends it. The two lossy practices are filed apart: [SOTA-tmpbo4ly](SOTA-tmpbo4ly.md) takes Theorem 1 as the rule to use if you relax at all, and [SOTA-tmp4f8ed](SOTA-tmp4f8ed.md) scopes relaxing to general-purpose diffusion drafters, swept jointly with their denoising steps.

## What builds on this

The record already held two refinements of a practice it did not hold:

- **EAGLE ([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md))** drove the draft's cost toward the `c ≈ 0`
  regime by making it a single decoder layer over the target's features,
  sharing the target's frozen embedding and output head (0.24–0.99B
  trainable for 7B–70B targets). In its hands the family's own 7B model as
  drafter gave nothing on a 13B target, 1.12× on 33B and 1.88× on 70B,
  greedy, best of draft lengths 2–10. EAGLE-2 ([LIT-tmptzjb3](../literature.d/LIT-tmptzjb3.md)) keeps that
  drafter and shapes the draft tree per context; **[LIT-185](../literature.d/LIT-185.md) (EAGLE-3)**
  keeps the layer and changes what it predicts and which features it reads.
  It is `Active` here, and read since ([NOTE-163](../notes.d/NOTE-163.md)).
- **Medusa ([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md))** drafts with extra heads on the target's last
  hidden state, verified as a tree in one pass. Its exact mode is this
  practice's rule; its shipped "typical acceptance" is lossy and fixes the
  first token to the greedy choice.
- **[SOTA-162](SOTA-162.md)** trains auxiliary multi-token-prediction heads, and one of its
  two arguments is that "the extra heads are a draft model for speculative
  decoding you did not have to train separately" — a claim that had no
  document behind it until now.

That ordering is [DP-007](../../docs/design-principles.md#dp-7)'s second failure mode exactly: the refinement filed
before the thing it refines. Filing this does not change either document's
content; it gives both something to stand on.

- **[SOTA-tmpbhwv4](SOTA-tmpbhwv4.md)** shapes the draft tree per context by the drafter's path confidence; EAGLE-2's own ablation puts the gain on that ranking rather than on the tree being dynamic.
- **[SOTA-tmpifrk2](SOTA-tmpifrk2.md)** trains a separate drafter for `alpha`: distil it on the target's logits over generated text, the drafter's own samples being the cheap source.
- **[SOTA-tmpdco7u](SOTA-tmpdco7u.md)** is Medusa's frozen-backbone heads as a practice, retired: EAGLE's group ran the released heads at 1.76–2.07× against EAGLE's 2.78–2.95× on the same devices ([LIT-tmptzjb3](../literature.d/LIT-tmptzjb3.md), Table 1).
- **[SOTA-tmpqcpjv](SOTA-tmpqcpjv.md)** gives a feature-reading drafter the token sampled at the next position, EAGLE's one ablated idea; **[SOTA-tmpb295u](SOTA-tmpb295u.md)** is EAGLE's feature-regression objective, retired in favour of [SOTA-229](SOTA-229.md).
- **[SOTA-tmp4ix89](SOTA-tmp4ix89.md)** verifies a tree of drafts rather than a chain at batch 1, and **[SOTA-tmprdsf8](SOTA-tmprdsf8.md)** shrinks the tree as load grows; **[SOTA-tmpcv828](SOTA-tmpcv828.md)** says how to report a speedup for anything built on this rule. **[SOTA-tmp7dqrx](SOTA-tmp7dqrx.md)**, **[SOTA-tmphbx8d](SOTA-tmphbx8d.md)** and **[SOTA-tmptxr94](SOTA-tmptxr94.md)** (all Deferred) cut a drafter's cost by reading the target's KV cache and by scoring token clusters, and train it after pretraining with no gradient into the backbone. For diffusion drafters, **[SOTA-tmpnz80k](SOTA-tmpnz80k.md)** warms an unaligned one up with an autoregressive drafter, **[SOTA-tmp888ch](SOTA-tmp888ch.md)** searches a causal path through its candidates at temperature 0, **[SOTA-tmpg5n20](SOTA-tmpg5n20.md)** aligns it on the expected accepted streak, and **[SOTA-tmph6mmk](SOTA-tmph6mmk.md)** lets the target choose among several of its drafts.

## Known implementations

None recorded as such. Three model reports in this record name speculative
decoding — [LIT-131](../literature.d/LIT-131.md), [LIT-135](../literature.d/LIT-135.md), [LIT-136](../literature.d/LIT-136.md) — which is adoption of the arrangement
rather than an independent measurement of it, and is counted in
`consensus_note` where counting is the right operation ([DP-005](../../docs/design-principles.md#dp-5)).

One correction while counting: [LIT-185](../literature.d/LIT-185.md)'s standing section said [LIT-135](../literature.d/LIT-135.md) and
[LIT-139](../literature.d/LIT-139.md) "ship the same arrangement". [LIT-135](../literature.d/LIT-135.md)'s note bears that out; [LIT-139](../literature.d/LIT-139.md)'s
did not, and this document left it unrepaired rather than repair it from the
same distance that produced it. **Settled by reading the full report**
([NOTE-361](../notes.d/NOTE-361.md)): DeepSeek-V4 keeps V3's multi-token-prediction module
"without modification" as a depth-1 training objective, and the report never
mentions a draft model, an acceptance rate or speculative decoding. It is not
an adopter of this practice on its own evidence, is not counted above, and
[LIT-185](../literature.d/LIT-185.md) now says so.

DeepSeek-V4.1-Flash ([LIT-877](../literature.d/LIT-877.md)) does adopt it, with DSpark: a three-block
drafter trained after pretraining on a frozen backbone, which drafts five
positions in one pass and chooses the verification length per request from
predicted acceptance and the engine's throughput curve (§2.4.3). DSpark is
not in the record and the report gives no acceptance figure.
