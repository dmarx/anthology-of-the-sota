---
status: Active
consensus: emerging
consensus_note: >-
  Each item is a discrepancy measured inside one paper, and the papers come
  from at least five independent groups: EAGLE's (LIT-tmpxdztf), DFlash's
  (LIT-tmpeien5), PEFT-BD's (LIT-tmpp518a), TiDAR's (LIT-tmps4rqw) and
  DistillSpec's (LIT-tmpjaeqc). Some recent papers report this way in part
  (DFlash gives absolute baseline throughput by concurrency; PEFT-BD
  reports against optimized greedy decoding with run-to-run spread), but
  the common form in the record is still a speedup over Hugging Face
  decoding at batch 1, against a speculative baseline of different size
  and data. Not `converged`.
title: "Report a speculative or parallel decoder's speedup as tokens per second against an optimized plain decoder on the same stack, and state the load, the tokens verified per cycle and how the drafter and its baseline were trained"
version: 1
tags:
- analysis-and-evaluation
- inference-optimization
date: '2026-12-10'
source:
# Each source measures, inside one paper, that one of the items this
# practice asks for moves the headline. LIT-tmpxdztf (EAGLE): the plain
# baseline's optimization (Table 4) and batch size (Table 7).
# LIT-tmpeien5 (DFlash): the speculative baseline's training data (Tables 1
# and 5), load and tree size (Table 5), and acceptance against speed.
# LIT-tmpp518a (PEFT-BD): an optimized greedy baseline beating both
# speculative methods (Table 3). LIT-tmps4rqw (TiDAR): tokens per forward
# against tokens per second. LIT-tmpjaeqc (DistillSpec): percentage points
# against ratios. LIT-tmp3f6sn (SpecDiff-2): evaluation prompts inside the
# drafter's alignment data. LIT-tmptzjb3 (EAGLE-2): a headline over trees
# of unstated, unmatched size.
- LIT-tmpxdztf
- LIT-tmpeien5
- LIT-tmpp518a
- LIT-tmps4rqw
- LIT-tmpjaeqc
- LIT-tmp3f6sn
- LIT-tmptzjb3
# Searched and not found: no paper in the record states this reporting
# rule. Nine readings (NOTE-tmpbte08, NOTE-tmpr07ie, NOTE-tmp0way2,
# NOTE-tmp0hfr4, NOTE-tmpm40rm, NOTE-tmpjr1uy, NOTE-tmplwwrm,
# NOTE-tmp58w8i, NOTE-tmpw841k) each wrote one part of it as reviewing
# advice the paper did not give; PEFT-BD (LIT-tmpp518a) comes closest, in
# arguing that accepted length does not decide speed, without stating a
# rule. A paper that states it is how a reader refutes this (ADR-053).
introduced_by: []
extends:
- SOTA-227
implementations: []
summary: >-
  The speedup ratio of a speculative or parallel decoder moves by 1.5× or
  more with things papers routinely leave out. In EAGLE's own table, the
  same decoder is 4.1× over Hugging Face decoding and 1.8× over a compiled
  one. DFlash's 2.5× over EAGLE-3 is 1.2–1.4× when EAGLE-3 is trained on
  the same data, and EAGLE-3's tree goes from 1.9× to 0.6× between
  concurrency 1 and 32. At 0.6B, both speculative methods in one paper
  were slower than optimized greedy decoding, which a ranking between them
  hides. Report tokens per second against an optimized plain decoder on
  the same stack, with the load, the tokens verified per cycle and both
  drafters' size and data.
---

# SOTA-tmpcv828: Report a speculative or parallel decoder's speedup as tokens per second against an optimized plain decoder on the same stack, and state the load, the tokens verified per cycle and how the drafter and its baseline were trained

## What to do

When you report, or read, a speedup for a decoder built on [SOTA-227](SOTA-227.md)'s
draft-and-verify loop, or for any decoder that emits several tokens per
forward pass:

1. **Give wall-clock tokens per second, and the plain decoder's absolute
   throughput beside the ratio.** The baseline is plain autoregressive
   decoding of the same model, in the same serving engine, with the same
   kernels, compilation, precision and hardware the speculative decoder
   gets. Tokens per forward pass, accepted length and FLOPs are
   diagnostics, not the result.
2. **State the load**: the batch size or concurrency, and report more than
   one if the method is meant for serving.
3. **State the tokens verified per cycle** (tree size or block length) for
   every method in the table.
4. **For each speculative baseline, state its size, its training data and
   who trained it.** A third-party checkpoint of unknown data against your
   own drafter trained on more is two comparisons at once.
5. **Say whether the evaluation prompts were in the drafter's training or
   alignment data.**
6. **Quote a gain as a ratio of speedups**, not as percentage points of
   one, and say how many runs stand behind it.

## Why

Each item is in the list because a paper in the record measured it moving
the headline, inside its own experiments.

**The plain decoder's optimization.** EAGLE ([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md), Table 4) ran
LLaMA2-Chat 7B on one RTX 3090 at temperature 0: Hugging Face decoding at
24.5 tokens/s, gpt-fast's compiled decoding at 55.1, and EAGLE on top of
gpt-fast at 100.2. The same decoder is 4.1× against the first baseline and
1.8× against the second. EAGLE's headline tables are against Hugging Face
decoding.

**An optimized plain decoder can beat the speculative ones outright.**
PEFT-BD ([LIT-tmpp518a](../literature.d/LIT-tmpp518a.md), Table 3) served Qwen3-0.6B in SGLang with CUDA
graphs: greedy decoding ran at 431 ± 4 tokens/s, FastMTP at 188 ± 10
(0.44×) and the paper's block drafter at 34.0 ± 0.2 (0.079×), three runs
each. A comparison between the two speculative methods alone would have
ranked two slowdowns. The block drafter also accepted more tokens per
cycle than FastMTP (2.88 against 1.51), so ranking by acceptance would
have picked the slower one.

**Acceptance does not convert to speed at a fixed rate.** In DFlash's
serving table ([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md), Table 5, LLaMA-3.1-8B, SGLang, one B200),
EAGLE-3 with a 60-token tree accepts more per cycle than DFlash on GSM8K
(average τ 4.55 against 4.32) and is slower at every concurrency. TiDAR
([LIT-tmps4rqw](../literature.d/LIT-tmps4rqw.md), §4.3) reports 7.45 and 8.25 tokens per forward pass becoming
4.71× and 5.91× in tokens per second, and its authors note that the
conversion rate from one to the other differs between their model and
EAGLE-3 by design.

**The speculative baseline's training.** DFlash's abstract reports "up to
2.5× higher speedup than" EAGLE-3. That comparison (Table 1) is against
third-party EAGLE-3 checkpoints of undescribed training, run in the
Hugging Face Transformers backend, against DFlash's own drafter trained on
about 800K target-regenerated samples. When DFlash is trained on exactly
EAGLE-3's data and both are served in SGLang (Table 5), its margin at
concurrency 1 is 1.22–1.40× over the 60-token tree.

**The load, and the tokens verified per cycle, which interact.** In the
same Table 5, EAGLE-3 with a 60-token tree goes from 1.9× at concurrency 1
to 0.6× at 32 on GSM8K, and with a 10-token tree from 1.6× to 1.0×. The
larger tree is ahead or level at concurrency 1 and behind from 8 on, on all
three tasks. EAGLE's own
batch study ([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md), Table 7) has Vicuna 7B at 2.90× at batch 1 and
2.76× at 4, and a throughput gain of 1.97× at each method's largest batch
that fits in memory, with the tree dropped there. EAGLE-2's 16–39% over EAGLE
([LIT-tmptzjb3](../literature.d/LIT-tmptzjb3.md), Tables 1–2) compares a tree of 48–60 tokens with one whose
size neither paper gives, so the share due to a larger budget cannot be
recovered.

**The unit of the gain.** DistillSpec's abstract reports "10–45%" speedups
over standard speculative decoding ([LIT-tmpjaeqc](../literature.d/LIT-tmpjaeqc.md)). These are percentage
points of the speedup multiple at the best recipe per bar; as a ratio of
wall-clock speedups against the same undistilled drafter they are 4–24%
([NOTE-tmplwwrm](../notes.d/NOTE-tmplwwrm.md), C2).

**The evaluation prompts.** SpecDiff-2 ([LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md)) says all tested
benchmarks lie outside its training and fine-tuning distribution. Its
Appendix B.7 aligns the Qwen drafter on prompts from GSM8K, Alpaca and
LiveCodeBench, and its comparison of alignment objectives (Figure 12) is
distilled on Math500 prompts, the benchmark it is scored on ([NOTE-tmp0way2](../notes.d/NOTE-tmp0way2.md),
C8). Its 70B comparison also sets a 7B drafter against EAGLE-2's heads of
about 1B.

## Conditions

**This is a reporting rule, so nothing in it is ablated.** Each item rests
on a measured discrepancy in one paper, mostly single runs. The claim is
not that any particular number is wrong; it is that each omitted item was
shown, somewhere, to change the headline by a factor that matters. Most of
the gaps are 1.5× or more.

**The baseline should be the decoder you would otherwise serve.** At batch
1 that is a compiled or graph-captured decoder in a serving engine; under
load it is that engine with continuous batching ([SOTA-113](SOTA-113.md)) and paged
attention ([SOTA-105](SOTA-105.md)). A speedup measured in a research harness predicts
little about one measured there.

**It covers lossy and model-changing decoders too, with one more item.** A
decoder that is not exactly the target's distribution (TiDAR's hybrid,
Medusa's typical acceptance, a relaxed acceptance rule) has to report
quality beside speed, against the model it replaces.

**Not every item fits every paper.** A paper about drafter training run at
batch 1 in a research harness can still give the baseline's absolute
throughput, the verify budget and the data, which are the cheap items.

## Source

Li et al. (2024), [LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md) — EAGLE, the plain baseline and batch size.
Chen et al. (2026), [LIT-tmpeien5](../literature.d/LIT-tmpeien5.md) — DFlash, training data, load and tree
size. Javat et al. (2026), [LIT-tmpp518a](../literature.d/LIT-tmpp518a.md) — PEFT-BD, optimized greedy against both speculative
methods. Liu et al. (2025), [LIT-tmps4rqw](../literature.d/LIT-tmps4rqw.md) — TiDAR, tokens per forward against tokens per
second. Zhou et al. (2023), [LIT-tmpjaeqc](../literature.d/LIT-tmpjaeqc.md) — DistillSpec, the unit. Sandler et
al. (2025), [LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md) — SpecDiff-2, evaluation prompts in alignment data.
Li et al. (2024), [LIT-tmptzjb3](../literature.d/LIT-tmptzjb3.md) — EAGLE-2, an unmatched verify budget.

## Known implementations

-
