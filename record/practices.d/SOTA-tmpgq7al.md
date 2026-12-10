---
status: Proposed
promote_when: >-
  An RL run that samples its rollouts with and without a min-p floor from
  the same checkpoint and recipe, and reports both the rate of rare-token
  corruption and the task accuracy of each arm after training, over more
  than one seed; and, for the replay half, an arm that applies min-p in the
  engine without renormalizing the trainer's probabilities over the kept
  tokens. What would not satisfy it: another before-and-after rate of
  flagged responses at a single checkpoint, which shows min-p removes the
  tokens it is built to remove and says nothing about whether training is
  better for it.
consensus: unreplicated
consensus_note: >-
  One measurement in the record, by one group (LIT-867, Appendix E), on one
  checkpoint and with a detector its authors call imprecise. Min-p itself
  is LIT-tmp3qro7's, registered from its abstract and not read, and the
  record holds no other paper applying it to RL rollouts. The replay half is a
  recommendation with no measurement.
title: "Sample RL rollouts with a min-p floor near 10⁻⁵ to stop rare-token gibberish, and compute the trainer's probabilities over the same kept tokens"
version: 1
tags:
- adaptation-and-tuning
- model-stability
- analysis-and-evaluation
- reinforcement-learning
date: '2026-12-10'
source:
# LIT-867 (ZAYA1-8B), Appendix E: the only measurement, flagged gibberish
# 19.9% → 0.1% under min-p 10⁻⁵ on one degraded checkpoint, and the
# recommendation to replay the kept-token mask in the trainer. Min-p
# sampling itself is LIT-tmp3qro7's, cited in the body.
- LIT-867
implementations: []
summary: >-
  Long RL rollouts at temperature 1 occasionally sample a token of
  near-zero probability, an unused or foreign-script token in the middle
  of a coherent chain of thought, and a rollout that still gets rewarded
  reinforces it. ZAYA1-8B ([LIT-867](../literature.d/LIT-867.md)) found that a min-p threshold of 10⁻⁵
  cut the share of responses flagged for such tokens from 19.9% to 0.1% on
  its most degraded checkpoint, and recommends replaying the kept-token
  mask so the trainer renormalizes over the same tokens the engine did.
  One checkpoint, an imprecise detector, accuracy not reported, and the
  replay half not tested.
---
<!-- inactive-ok-file: LIT-tmp3qro7, SOTA-tmpa0efl, SOTA-tmps4ydg — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpgq7al: Sample RL rollouts with a min-p floor near 10⁻⁵ to stop rare-token gibberish, and compute the trainer's probabilities over the same kept tokens

## What to do

When sampling RL rollouts from the model's full distribution, add a
min-p floor so that tokens with probability far below the most likely
token's are never sampled. ZAYA1-8B ([LIT-867](../literature.d/LIT-867.md), Appendix E) used a threshold
of 10⁻⁵, which removes only the extreme tail. Min-p is Nguyen et al.'s
([LIT-tmp3qro7](../literature.d/LIT-tmp3qro7.md)), proposed for open-ended generation: keep the tokens whose
probability is at least the threshold times the top token's, so the cut
tightens when the model is confident and loosens when it is not. That
paper recommends a threshold of 0.05 to 0.1; at 10⁻⁵ it is a floor on the
extreme tail rather than a quality-diversity trade.

Then make the trainer compute each token's probability under the same
truncated distribution: pass the engine's kept (or omitted) token set to
the trainer with the rollout, and renormalize the trainer's softmax over
it. [LIT-867](../literature.d/LIT-867.md) calls this "min-p replay". Without it, the engine samples from
a truncated distribution and the trainer differentiates the full one,
which is the engine–trainer mismatch that [SOTA-tmpa0efl](SOTA-tmpa0efl.md) and [SOTA-tmps4ydg](SOTA-tmps4ydg.md)
exist to remove.

## Why

**The failure.** [LIT-867](../literature.d/LIT-867.md) defines gibberish as brief, recoverable episodes
of a seemingly random token in an otherwise coherent chain of thought: an
`<unused>` token or a single character from an unrelated script (CJK,
Ethiopic, Tibetan) in the middle of an English derivation (Table XVI). Around the flagged token the
entropy spikes, yet the top three tokens still hold a median 0.7 of the
probability (Figure 14), and the top token is usually a coherent
continuation (often "the"). The authors' reading is that the sampled token
was not likely; it was one of very many unlikely tokens whose summed mass
is large. They also report that such a token is "likely to reinforce
itself as a result of successful (rewarded) traces containing gibberish
tokens", which is stated, not measured.

**What min-p did.** On "the most degraded test checkpoint available", 19.9%
of responses were flagged; with min-p at 10⁻⁵, 0.1% were (Appendix E). The
number of responses, the task and the checkpoint's stage are not given.

**Why replay the mask.** The paper gives the reason in one clause, "to
prevent engine/trainer mismatch". It does not test it, and does not say
whether its production RL used min-p at all.

## Conditions

- **One checkpoint, one detector.** The detector combines a low-logprob
  mask (2 nats below uniform) with a token-ID rarity mask, after another
  group's method; the appendix says it is not "precise or sensitive enough
  to be used in training for reward zeroing or loss masking". The 19.9% and
  0.1% are counts of what that detector flags.
- **Accuracy is not reported.** Truncating the tail changes the sampling
  distribution, and so what RL explores. Whether the floor costs or buys
  accuracy is unmeasured.
- **The replay half is a recommendation with no arm.** It follows from the
  same principle as matching precision, and nothing measures what skipping
  it costs.
- **It is a monitor's fix, not a detector.** ZAYA1-8B also tracks the
  fraction of tokens from the top of the tokenizer's ID range as a cheap
  early canary (§IV-F); a rising fraction "often precedes other failure
  indicators". That is an observation without a number.
- **Min-p's own evidence has not been read here** ([LIT-tmp3qro7](../literature.d/LIT-tmp3qro7.md), registered
  from its abstract). It was introduced for creative generation at high
  temperature, not for RL.

## Source

Washbourne et al. (2026), [LIT-867](../literature.d/LIT-867.md) — ZAYA1-8B, Appendix E, §IV-F.

## Known implementations

-
