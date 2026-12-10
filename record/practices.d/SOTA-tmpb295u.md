---
status: Superseded
superseded_by: SOTA-229
status_note: >-
  Removing the feature-regression loss, predicting tokens directly from
  features fused across depths and simulating the multi-step draft in
  training, let EAGLE's successor keep improving with training data where
  this objective had flattened, up to 6.5× and about 1.4× over EAGLE-2
  ([LIT-185](../literature.d/LIT-185.md)). Not retired: drafting from the target's features, the
  sampled-token input ([SOTA-tmpqcpjv](SOTA-tmpqcpjv.md)), the shared frozen embedding and
  output head ([SOTA-tmpkjk9x](SOTA-tmpkjk9x.md)), and tree verification, all of which the successor keeps.
consensus: unreplicated
consensus_note: >-
  The evidence for the objective and the evidence against it are both one
  group's (LIT-tmpxdztf, LIT-185). That group abandoned it in EAGLE-3, and
  the drafters published since compare against EAGLE-3 and train on tokens
  (DFlash, LIT-tmpeien5). EAGLE-2 kept EAGLE's drafter unchanged. No paper
  in the record defends the objective now, which is the field moving away,
  not a replication of the reason.
title: "Train the draft head to regress the target's next hidden feature, with a token loss beside it, and read tokens off the predicted feature"
version: 1
tags:
- inference-optimization
- model-architecture
date: '2026-12-10'
source:
# LIT-tmpxdztf (EAGLE) is the objective and its evidence: acceptance that
# stays flat as the draft's own features enter its input (Tables 2, 3, 8).
- LIT-tmpxdztf
introduced_by:
- LIT-tmpxdztf
extends:
- SOTA-227
implementations:
- SafeAILab/EAGLE
summary: >-
  Li et al. (2024), [LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md) — EAGLE. Train a one-layer draft head on
  the target's features with Smooth L1 on the next feature plus 0.1 ×
  cross-entropy on the token read off it through the target's frozen LM
  head. Its drafts kept their acceptance over four steps of their own
  features. Superseded by [SOTA-229](SOTA-229.md): the same group found the regression
  target was what stopped the drafter improving with more data.
---
<!-- inactive-ok-file: SOTA-229, SOTA-tmpkjk9x, SOTA-tmpqcpjv — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpb295u: Train the draft head to regress the target's next hidden feature, with a token loss beside it, and read tokens off the predicted feature

## What to do

This is EAGLE's training objective ([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md), §3.2), retired. Read
"What replaced it" before following it.

1. Train a draft head (one decoder layer in EAGLE) to predict the target's
   next last-layer hidden state f_{i+1} from the earlier features and the
   sampled tokens ([SOTA-tmpqcpjv](SOTA-tmpqcpjv.md)).
2. Use Smooth L1 between predicted and true feature, plus 0.1 times the
   cross-entropy between the target's next-token distribution and the one
   the target's frozen LM head gives on the predicted feature. The
   cross-entropy is about ten times larger in value, so the two are
   roughly balanced.
3. Add U(−0.1, 0.1) noise to the input features during training, against
   the error the draft's own features will carry at inference.
4. At inference, read each draft token off the predicted feature with the
   target's LM head, append feature and token, and run the head again.
   Verify the resulting tree exactly with [SOTA-227](SOTA-227.md)'s rule; the objective
   changes the drafter, not the guarantee.

## Why it worked

**The regression target gave multi-step drafts something to stand on.**
In EAGLE's chain drafts on MT-bench, acceptance with every input feature
exact (0-α) was 0.74–0.79 at temperature 0, and with one to four of the
draft's own predicted features in the input (1-α to 4-α) it stayed at
0.64–0.74 ([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md), Table 2; Tables 3 and 8 agree). The first
imprecise feature costs some acceptance and further ones barely cost more.
[SOTA-229](SOTA-229.md)'s account is that the feature loss supplied that multi-step
signal, which EAGLE-3 had to replace by simulating the draft in training.

**It was cheap and fast in its day.** One decoder layer of 0.24–0.99B
trainable parameters, trained in 1–2 days on 68K fixed ShareGPT
dialogues, gave 2.78–3.07× at batch 1 on MT-bench at temperature 0
against Hugging Face decoding, and 1.82× against a compiled gpt-fast
baseline ([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md), Tables 1 and 4).

EAGLE's claim that autoregression over features is "simpler" than over
tokens is not evidence for the objective: its ablation (Figure 4) varies
the drafter's *inputs*, feature against token, and its own wording narrows
the result to "slightly better" when the drafter is small.

## What replaced it

[SOTA-229](SOTA-229.md). EAGLE-3 ([LIT-185](../literature.d/LIT-185.md)), from the same group, observed that EAGLE
barely improved with more training data and traced it to the feature
loss: it constrains what the drafter can express. Removing it, predicting
tokens directly, fusing features from several depths, and feeding the
draft's own step-one output into step two during training let the speedup
keep rising with data, to 6.5× and about 1.4× over EAGLE-2 on roughly 8×
the data. Without the training-time simulation, removing the feature loss
collapses step-two acceptance, which is the multi-step signal this
objective had been supplying.

## Conditions

**The retirement rests on one group's diagnosis.** The data-scaling
ceiling is EAGLE-3's measurement, on one target, one benchmark and a
limited data range, and the two architectural changes it made are not
ablated apart ([SOTA-229](SOTA-229.md), Conditions). EAGLE itself never varies data
volume; its one data comparison varies only where the answers came from
(2.78× against 2.88×, Table 6).

**A fixed dataset may have been part of the ceiling.** A token-predicting
drafter trained on a fixed dataset also flattened after about 40K steps
where one trained on generated text kept improving ([LIT-tmpjaeqc](../literature.d/LIT-tmpjaeqc.md)), and
EAGLE trained on fixed ShareGPT answers.

## Source

Li et al. (2024), [LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md) — EAGLE, §3.2, Tables 2–4. Superseded on the
evidence of Li et al. (2025), [LIT-185](../literature.d/LIT-185.md) — EAGLE-3. The reading is
[NOTE-tmpbte08](../notes.d/NOTE-tmpbte08.md).

## Known implementations

- SafeAILab/EAGLE, the authors' release of EAGLE-1 and EAGLE-2.
