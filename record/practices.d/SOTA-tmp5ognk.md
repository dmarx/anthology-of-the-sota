---
status: Proposed
promote_when: >-
  A depth or width sweep of a language model under a named
  parameterization, at a realistic token budget and with more than one seed
  per point, that reports the optimal learning rate at several checkpoints
  of the same runs and at the end, under the schedule the final model uses.
  Either outcome settles something: an optimum that moves late confirms
  this practice; one that is fixed early, in that setting, would scope it.
  What would not satisfy it: another vision sweep on training loss, a
  single checkpoint, or a short run whose end is read as the end of a long
  one.
consensus: contested
consensus_note: >-
  Two groups, posted a week apart, measured when a transferred learning
  rate's optimum settles and reported opposite things. Bordelon et al.
  (LIT-tmpre8ky) found the optimum fixed after the first few epochs on a
  CIFAR-10 residual CNN and a Tiny ImageNet ViT, and recommend choosing it
  there. Yang et al. (LIT-tmpskozh) found the optimum of a Megatron
  Transformer depth-invariant a third of the way through a 4B-token run and
  scaling like 1/√L at its end. Each is one setup, read by eye, and they
  differ in architecture, task and schedule, so the disagreement is
  between settings as much as between groups.
title: 'Judge a learning-rate transfer rule by the loss at the end of training, not at an early or mid-run checkpoint'
version: 1
tags:
- training-optimization
- analysis-and-evaluation
date: '2026-12-10'
source:
# LIT-tmpskozh (Tensor Programs VI) holds the one language-model
# measurement: the same Megatron depth sweep read a third of the way in and
# at the end, with the optimum moving between them (its Figures 15-16).
- LIT-tmpskozh
introduced_by:
# The same paper, §10.3, which concludes that the 1/√L rule is brittle to
# "simple things like training time" and that the optimum's scaling trend
# should be measured empirically. It does not phrase the instruction as an
# instruction; the record found no earlier statement of it.
- LIT-tmpskozh
contested_by:
# LIT-tmpre8ky's Appendix B.2 recommends the opposite: pick the learning
# rate after a few epochs, since its optimum is already fixed there.
- LIT-tmpre8ky
implementations: []
summary: >-
  Yang et al. (2023), [LIT-tmpskozh](../literature.d/LIT-tmpskozh.md), §10.3. In a Megatron depth sweep of
  about 4B tokens, the best raw learning rate was the same at every depth a
  third of the way through, and scaled like 1/√L at the end, so a transfer
  rule checked mid-run would have been judged wrong. Bordelon et al.
  ([LIT-tmpre8ky](../literature.d/LIT-tmpre8ky.md)) report the opposite on vision: the optimum is visible
  after a few epochs. One setup each, by eye.
---
<!-- inactive-ok-file: SOTA-144, SOTA-275 — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmp5ognk: Judge a learning-rate transfer rule by the loss at the end of training, not at an early or mid-run checkpoint

## What to do

When you test whether a learning rate tuned on a small model transfers to
a larger one (across depth or width, under µP, CompleteP or any other
rule), read each run's loss at the end of the schedule it was given, and
choose the optimum there. Do not stop the sweep early and read the optimum
off a checkpoint, and do not evaluate a transfer rule by where the optimum
sits mid-run, unless you have shown, for that architecture and schedule,
that the two agree.

This costs a full run per sweep point at the proxy scale, which is the
cost a transfer rule exists to make affordable. The saving from reading
early is real where it holds, and the evidence below says it has not been
shown to hold for a Transformer language model.

## Why

**In the one language-model sweep in the record, the optimum moved late.**
[LIT-tmpskozh](../literature.d/LIT-tmpskozh.md) trained Megatron Transformers of 8 to 128 layers on Common
Crawl for 3,900 steps of 256 sequences of 4,096 tokens, about 4B tokens a
run, under a cosine schedule with 500 warmup steps, and plotted loss
against learning rate at two points of the same runs (Figure 16). At the
slice the figure labels 327680:360448, which, reading the labels as
sequence counts, is steps 1,280 to 1,408, about a third of the way in,
the best raw learning rate was approximately the same at every depth. At
the end it scaled approximately like 1/√L, which is what the paper's
Depth-µP rule predicts. A sweep stopped at the first point would have
endorsed a constant learning rate across depth and rejected the rule that
transferred at the end. Figure 15 shows the loss ordering across depth
reversing too: deeper models were worse at steps 128 to 256, still inside
warmup (read approximately, about 2.288 at 8 layers against 2.307 at 128),
and better at the end (about 2.12 against 1.99). The authors draw the general conclusion: the 1/√L rule
"is likely to be brittle to ... simple things like training time", and
measuring the trend of the optimal rate empirically "can be a practically
more robust way to transfer hyperparameters" (§10.3).

**On vision, the opposite was reported.** [LIT-tmpre8ky](../literature.d/LIT-tmpre8ky.md)'s Appendix B.2
asks after how many steps the optimum is fixed and answers "after the
first few epochs". Figure B.3a plots training loss over 20 epochs for a
residual CNN of width 512 on CIFAR-10 at two depths and four learning
rates, and the curves do not cross after the first few epochs, by eye.
Figure B.3b–c plots the learning-rate sweep of a Tiny ImageNet ViT at
depths 12 to 60 at two checkpoints, and the optimum is the same at both.
That is the case for choosing early, and where it holds it saves most of
the sweep.

**Why they can both be right.** The two setups differ in the ways that
would matter. [LIT-tmpre8ky](../literature.d/LIT-tmpre8ky.md)'s main ViT runs warm up over 1,000 steps and
then hold the rate (its Figure 3 caption); [LIT-tmpskozh](../literature.d/LIT-tmpskozh.md)'s Megatron runs
decay it by cosine, so the late part of the run trains at a rate the
mid-run checkpoint never saw. [LIT-tmpskozh](../literature.d/LIT-tmpskozh.md) puts Transformers at block
depth 2, where its own theory predicts no robust transfer, and [LIT-tmpre8ky](../literature.d/LIT-tmpre8ky.md)'s
CNN is the block-depth-1 case its theory covers. The optimal rate also
depends on the training length itself ([SOTA-142](SOTA-142.md) sets it by a power law in
tokens under WSD), so a checkpoint of a long run is not even a short run of
the same recipe. None of this has been tested; it is why the dispute is
filed as contested rather than settled in one direction.

## Conditions

**Each side is one setup, by eye.** [LIT-tmpskozh](../literature.d/LIT-tmpskozh.md) does not give the width,
optimizer or number of seeds for the Megatron runs, and describes the
parameterization only as "the 1/√L scaling". The loss differences across
depth in Figure 15 are in the second decimal. [LIT-tmpre8ky](../literature.d/LIT-tmpre8ky.md)'s Figure B.3
reports training loss and training accuracy, no seeds or error bars, and
its caption names the ViT checkpoints as epochs 3 and 5 while the text and
the panel titles say 3 and 9.

**"End of training" is the end of the schedule the final model will use.**
A short proxy run with its own full decay is a different object from a
checkpoint, and the evidence here is about checkpoints. Whether a short
complete run predicts a long one is [SOTA-142](SOTA-142.md)'s question, not this one.

**It does not say which transfer rule is right.** In the one setting it
rests on, the end-of-run reading favoured 1/√L over a constant rate, at
about 4B tokens. [SOTA-144](SOTA-144.md) and [SOTA-275](SOTA-275.md) carry the record's position on the
depth rule, and [SOTA-144](SOTA-144.md)'s own `promote_when` already asks for an
end-of-training result at a realistic budget.

## Source

Yang, Yu, Zhu and Hayou (2023), [LIT-tmpskozh](../literature.d/LIT-tmpskozh.md) — Tensor Programs VI, §10.3.
Bordelon, Noci, Li, Hanin and Pehlevan (2023), [LIT-tmpre8ky](../literature.d/LIT-tmpre8ky.md) — Appendix
B.2, the contrary reading.

## Known implementations

-
