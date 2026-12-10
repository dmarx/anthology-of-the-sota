---
status: Deferred
promote_when: >-
  One target and one drafter architecture, compared three ways: drafting
  heads trained jointly with the backbone in pretraining, the same heads
  trained after pretraining on the frozen backbone, and the latter kept in
  step through post-training without gradient into the backbone. Report
  acceptance, tokens per second in a serving engine, the backbone's
  quality with and without the joint objective, and the drafter's
  acceptance against each post-trained checkpoint. What would not satisfy
  it: a model report that ships either arrangement, which is adoption
  (DP-005); or a separately trained drafter of a different architecture
  beating native heads, which compares architectures as well as training
  regimes.
consensus: unassessed
consensus_note: >-
  Adopters split, and none compares. DeepSeek-V4.1-Flash (LIT-877) drops
  MTP from backbone pretraining and trains its drafter afterwards, the
  first adopter in the record to do so. Gemma 4 (LIT-864) ships a separate
  drafter and does not say when it is trained. Qwen3.5 drafts with native
  MTP heads (LIT-tmpeien5, Table 11), and Kimi K3 fine-tunes its MTP head
  into an EAGLE-3-style draft model (SOTA-162's implementations). That is
  four labs and three arrangements, counted as adoption.
title: "Train the drafter after pretraining on the frozen backbone, and keep training it through post-training with no gradient into the backbone, rather than drafting with pretraining's MTP heads"
version: 1
tags:
- inference-optimization
- training-optimization
- model-architecture
date: '2026-12-10'
source:
# LIT-877 (DeepSeek-V4.1) states the arrangement and the one reason given,
# keeping the drafter aligned with the evolving policy; it measures nothing.
# LIT-tmpeien5 (DFlash) Table 11 is the one comparison of native MTP heads
# with a separately trained drafter, confounded by the drafters' designs.
# LIT-tmpjf0g5 (Medusa) measures the opposite arrangement, gradient from the
# heads into the backbone, and what it buys.
- LIT-877
- LIT-tmpeien5
- LIT-tmpjf0g5
introduced_by:
# Drafters trained apart from a frozen target are as old as the draft model
# itself (LIT-376) and EAGLE's heads (LIT-tmpxdztf). What DeepSeek-V4.1
# first states is the choice of that arrangement over the MTP heads the
# same lab had pretrained with, and stop-gradient co-training through
# post-training.
- LIT-877
extends:
- SOTA-227
implementations: []
summary: >-
  Xu et al., DeepSeek-AI (2026), [LIT-877](../literature.d/LIT-877.md). DeepSeek-V4.1-Flash omits the
  multi-token-prediction module its predecessors pretrained with, trains
  its drafter in a stage after pretraining with the backbone frozen, and
  keeps training it during post-training without propagating its gradient
  into the backbone, which keeps it "aligned with the evolving policy" for
  serving and for RL rollouts. No reason is given for dropping MTP, and
  nothing is measured. The one comparison of native MTP heads with a
  separate drafter (DFlash) finds equal acceptance at half the speed, and
  confounds training with design. Deferred.
---
<!-- inactive-ok-file: SOTA-tmpf5nsz, SOTA-tmpo8yhr — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmptxr94: Train the drafter after pretraining on the frozen backbone, and keep training it through post-training with no gradient into the backbone, rather than drafting with pretraining's MTP heads

## What to do

If you pretrain the model you will serve and want a drafter for [SOTA-227](SOTA-227.md)'s
accept-reject decoding:

1. Leave the drafting objective out of backbone pretraining.
2. After pretraining, train the drafter as its own module on the frozen
   backbone.
3. During post-training, keep training the drafter alongside the backbone,
   with its loss stopped from reaching the backbone, so that it tracks each
   checkpoint the backbone becomes. The same drafter then serves RL rollouts
   as well as deployment.

This is DeepSeek-V4.1-Flash's arrangement, with its DSpark drafter of three
Transformer blocks ([LIT-877](../literature.d/LIT-877.md), §2.1 and §2.4.3).

## Why

**It separates the two motives [SOTA-162](SOTA-162.md) bundles.** [SOTA-162](SOTA-162.md) recommends
multi-token-prediction heads as a pretraining objective and notes that they
are sold twice, as a training signal and as a free drafter, with nobody
separating the two. DeepSeek-V4.1 is the first adopter in the record to
take them apart. Its report says that, "unlike the MTP module in
DeepSeek-V3, which is trained jointly with the backbone throughout
pre-training, DSpark is introduced in a dedicated stage after
pre-training", trained "while keeping the backbone frozen", and continued
during post-training "without propagating gradients from the DSpark
objective into the backbone. This keeps DSpark aligned with the evolving
policy, enabling it to accelerate both online serving and rollout
generation for RL and OPD" ([LIT-877](../literature.d/LIT-877.md), §2.4.3). That last sentence is the
only reason given, and it is a reason for co-training through
post-training, not for dropping MTP from pretraining, which the report
states without one (§2.1).

**A drafter that does not follow the target decays.** [SOTA-227](SOTA-227.md) records
that acceptance drifts when a drafter is not retrained alongside a target
that keeps being post-trained. Keeping the drafter in the post-training
loop is the direct answer to that, and a frozen-backbone stage is what lets
it be trained at all after pretraining. Nothing measures how fast the
decay is, or how much the co-training recovers.

**Native heads are not the faster drafter by default, in the one
comparison there is.** On three Qwen3.5 models in SGLang at concurrency 8,
native MTP heads accepted about as many tokens per cycle as a separately
trained block drafter (τ 5.2–7.1 against 5.4–7.9) at about half its
speedup (1.2–1.7× against 1.7–3.5×) ([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md), Table 11, single runs,
from the drafter's authors, the MTP configuration undescribed). The equal
acceptance says the pretrained heads were well aligned; the speed gap comes
from how each drafts, since the block drafter fills its block in one pass
([SOTA-tmpo8yhr](SOTA-tmpo8yhr.md)). So the comparison shows a separately trained drafter can
be freer to take a faster design, not that training it separately is what
made it better.

**Gradient into the backbone buys acceptance and changes the model.**
Medusa ([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md)) measured the opposite arrangement. Fine-tuning the
backbone together with its draft heads (Medusa-2) took Vicuna-7B from 2.18×
to 2.83× at batch 1 and Vicuna-13B from 2.33× to 2.83× (§3.2, Table 2),
with MT-Bench quality moving by −0.14 to +0.05 across four models (Table 1,
one GPT-4-judged score each, single runs).
That is a different trade, admissible only where the served model may
change, and it is filed as [SOTA-tmpf5nsz](SOTA-tmpf5nsz.md). The stop-gradient here is what
keeps the backbone exactly the model that was post-trained.

## Conditions

**Deferred, and why.** The arrangement is one lab's, stated without a
comparison, and its stated reason is about post-training only. Whether
dropping MTP from pretraining costs the backbone anything is [SOTA-162](SOTA-162.md)'s
question, and its evidence is mixed by scale: null or negative below about
1B parameters ([LIT-tmp0vi0r](../literature.d/LIT-tmp0vi0r.md), [LIT-872](../literature.d/LIT-872.md)), positive at 13B in its source
([LIT-163](../literature.d/LIT-163.md)). A lab that keeps MTP for the training signal can still draft
with a separate module; the two choices are independent.

**DSpark itself is not in the record.** The drafter's design (a Markov
head over five positions drafted in one pass, and a confidence head that
sets the verification length from the engine's throughput curve) is
attributed to Cheng et al. (2026, arXiv 2607.05147), and the report gives
no acceptance rate for it.

**Gemma 4 is not evidence either way.** It trains its drafter "with our
models" ([LIT-864](../literature.d/LIT-864.md), §2.6), which does not say whether jointly or after, and
it calls the drafter a multi-token-prediction head although it is an
autoregressive draft model ([NOTE-427](../notes.d/NOTE-427.md)).

## Source

Xu et al., DeepSeek-AI (2026), [LIT-877](../literature.d/LIT-877.md) — DeepSeek-V4.1-Flash, the arrangement and its
reason.
Chen et al. (2026), [LIT-tmpeien5](../literature.d/LIT-tmpeien5.md) — DFlash, native MTP heads against a
separate drafter.
Cai et al. (2024), [LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md) — Medusa, joint fine-tuning of heads and
backbone.

## Known implementations

- DeepSeek-V4.1-Flash (DSpark). Adoption, not evidence ([DP-005](../../docs/design-principles.md#dp-5)).
