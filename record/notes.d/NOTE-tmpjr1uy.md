---
status: Read
paper: 'LIT-tmptzjb3'
title: 'EAGLE-2: Faster Inference of Language Models with Dynamic Draft Trees'
version: 1
date: '2026-12-09'
summary: >-
  EAGLE's drafter, unchanged, builds a per-context draft tree: expand and
  keep the nodes with the highest product of draft confidences along the
  path, then verify the top 48–60. Against EAGLE's static tree on the same
  devices, MT-bench speedup rises 16–39% at temperature 0 and 43–64% at 1,
  with the tree budgets unmatched. Ablated on one 7B target. Hardware,
  batch, run count and the temperature-1 verification rule are not given.
  Read in full at arXiv v2, appendix included.
---
<!-- inactive-ok-file: SOTA-157, SOTA-229, SOTA-tmpo8yhr — Proposed; cited as related work, its status noted where it bears -->

# NOTE-tmpjr1uy: EAGLE-2: Faster Inference of Language Models with Dynamic Draft Trees

Read in full from the arXiv v2 PDF (30 June 2024) as extracted text: seven
sections, references and Appendix A (implementation details, one
paragraph). The plots in Figures 5 and 6, the calibration evidence, were
not inspected; the text quotes two of Figure 6's bins and nothing from
Figure 5. The bar labels of Figures 1 and 2 survived extraction and agree
with Tables 1 and 2. The diagrams in Figures 3, 4 and 7 were read only
through their captions and the surrounding text.

## Contribution

A way to choose the shape of the draft tree per context with no new
training. EAGLE, Medusa and Sequoia draft a tree whose shape is fixed in
advance, which assumes a draft token's chance of acceptance depends on its
position in the tree. EAGLE-2 estimates each node's chance from the
drafter's own confidences and builds the tree from the nodes most likely
to survive verification. The drafter, its training and the verification
stage are EAGLE's, unchanged (§4).

## Key insight

**If the drafter is calibrated, it already knows which branches are worth
verifying.** A node is accepted only if every token above it is, so its
chance is the product of acceptance rates along its path. Replace each
rate by the drafter's confidence and the product is computable at drafting
time, before the target runs (§4.1). The tree then grows where the
drafter is confident and stays narrow where it is not. In the paper's
example, "10+2=" gets one candidate and "10+2" gets two (Figure 4).
Everything rests on the calibration, and that is shown on one target and
one dataset.

## Assumptions

- The drafter's confidence approximates the acceptance rate. Shown for
  Vicuna 7B on Alpaca only (§3.2, Figure 6), with two bins quoted:
  confidence below 0.05 is accepted at about 0.04, above 0.95 at about
  0.98. The paper says GLIDE and CAPE's drafters show "similar phenomena"
- The drafter is EAGLE's: it autoregresses over the target's
  second-to-top-layer features, takes the sampled token shifted by one as
  extra input, and reads tokens through the target's own LM head (§2.2,
  Figure 3). Its size is not stated in this paper. Vicuna and LLaMA2-Chat
  use EAGLE's released weights; the LLaMA3-Instruct drafters were trained
  here on ShareGPT (Appendix A). Training cost is not given
- Per-cycle budget (Appendix A): 60, 50 and 48 tokens verified for 7–8B,
  13B and 70B targets, tree depth 6, top 10 nodes expanded per step. The
  static tree EAGLE is run with is not described, so the baseline is not
  shown to verify the same number of tokens
- Speedup is wall-clock against Hugging Face Transformers with a
  pre-allocated KV cache (Appendix A), all methods "on the same devices"
  (§5), through Spec-Bench. The devices, the batch size, the generation
  length, the number of prompts per task and the number of runs are not
  stated. Batch 1 is the evident setting and is not stated
- Temperatures 0 and 1 only. Medusa and Hydra are compared at temperature
  0 only, because "Methods like Medusa relax acceptance conditions under
  non-greedy settings, which do not guarantee lossless acceleration"
  (Table 1 caption)

## Key results

- **MT-bench against EAGLE** (Figures 1–2, Tables 1–2), speedup and τ:

  | target | temp | EAGLE | EAGLE-2 | ratio |
  |---|---|---|---|---|
  | Vicuna 7B | 0 | 2.90×, 3.94 | 3.62×, 4.98 | 1.25 |
  | Vicuna 13B | 0 | 3.07×, 3.98 | 4.26×, 4.83 | 1.39 |
  | LLaMA2-Chat 7B | 0 | 2.78×, 3.62 | 3.43×, 4.70 | 1.23 |
  | LLaMA2-Chat 13B | 0 | 3.03×, 3.90 | 4.21×, 4.75 | 1.39 |
  | LLaMA2-Chat 70B | 0 | 3.01×, 3.81 | 3.51×, 4.48 | 1.17 |
  | LLaMA3-Instruct 8B | 0 | 2.72×, 3.65 | 3.46×, 4.53 | 1.27 |
  | LLaMA3-Instruct 70B | 0 | 2.83×, 3.62 | 3.29×, 4.16 | 1.16 |
  | Vicuna 7B | 1 | 2.13×, 3.17 | 3.05×, 4.28 | 1.43 |
  | Vicuna 13B | 1 | 2.32×, 3.20 | 3.80×, 4.40 | 1.64 |
  | LLaMA2-Chat 7B | 1 | 2.22×, 3.30 | 3.19×, 4.41 | 1.44 |
  | LLaMA2-Chat 13B | 1 | 2.68×, 3.45 | 3.92×, 4.51 | 1.46 |

  The ratio column is the record's. The 70B and LLaMA3 rows are MT-bench
  only, temperature 0 only
- **Six tasks** (Table 1, four 7B–13B targets): EAGLE-2 is fastest in all
  48 cells. Mean over tasks 3.39–4.10× at temperature 0 and 2.94–3.88× at
  1, against EAGLE's 2.78–3.09× and 2.18–2.64×. Range 2.76–5.00× and
  2.48–4.58×. HumanEval is the best task, Natural Questions the worst
- **At 13B the speedup gain outruns the acceptance gain.** On Vicuna 13B
  at temperature 0, τ rises 1.21× over EAGLE and speedup 1.39×; on
  LLaMA2-Chat 13B 1.22× and 1.39×. At 7B the two move together
  (1.26× and 1.25×). A larger tree should make each cycle dearer, not
  cheaper. The paper does not remark on it, and it suggests the two
  methods' runs differ in something beyond the tree
- **Other baselines** (Table 1, temperature 0, mean over tasks): standard
  speculative sampling with Vicuna-68M 1.76–1.88× (τ 2.18–2.34), Medusa
  1.76–2.07× (τ 2.40–2.44), Hydra 2.55–2.69× (τ 3.37–3.40), Lookahead
  1.56–1.58×, PLD 1.33–1.70×. These run with default settings and
  official weights (Appendix A)
- **Ablation** (Table 3, Vicuna 7B, temperature 0), speedup and τ on
  MT-bench / GSM8K:

  | arm | MT-bench | GSM8K |
  |---|---|---|
  | neither value nor reranking | 2.81×, 3.92 | 2.85×, 3.93 |
  | reranking, confidence instead of value | 3.21×, 4.39 | 2.93×, 3.96 |
  | value, no reranking | 3.48×, 4.86 | 3.50×, 4.85 |
  | EAGLE-2 | 3.62×, 4.98 | 3.63×, 4.97 |

  Expanding by path value is most of the gain (+24% and +23% over
  neither). Reranking adds 4% on top of it. The arm with neither, a
  dynamic tree expanded on local confidence, is no faster than EAGLE's
  static tree on the same model and benchmark in Table 1 (2.90×, 3.94)
- **The task gap** (§5.1): every SFT-trained drafter is weakest on
  Natural Questions and CNN/DM. The paper says the 68M drafter, trained on
  pretraining data too, "does not show this reduction" and reads the gap
  as one of drafter training data. Its own table has the 68M drafter's
  lowest τ on Natural Questions as well (1.88 at 13B, 2.16 at 7B), so the
  reading fits CNN/DM only, and no experiment tests it

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Acceptance rates depend on context, not only on tree position | weak | §3.1, Figure 5: one target, one dataset, a scatter read by eye. No statistic is given |
| C2 | EAGLE's drafter is well calibrated, so its confidence can stand in for acceptance | weak | §3.2, Figure 6: Vicuna 7B on Alpaca, two bins quoted. Not shown for the 13B, 70B or LLaMA3 drafters the method also runs on |
| C3 | A dynamic draft tree is 20–40% faster than EAGLE | moderate | Tables 1–2: 11 MT-bench rows, all positive, +16% to +64%, same devices. Tree budgets unmatched, runs uncounted, hardware unstated |
| C4 | Expanding by path value, and reranking all nodes, each raise speedup | moderate for value, weak for reranking | Table 3: one target, two benchmarks, temperature 0. Reranking adds 4% over value alone |
| C5 | EAGLE-2 is lossless | strong at temperature 0, asserted at temperature 1 | §1 says "provably", citing Leviathan et al.'s proof for a chain of sampled tokens (§2.1). EAGLE-2's tree keeps the top nodes by value, a deterministic choice, and the rule that verifies it under sampling is not stated here. No quality check is run (§5) |
| C6 | It "does not require training any extra models" | strong | The drafter is EAGLE's and unchanged. It still needs an EAGLE drafter trained for each target, as the LLaMA3 runs did (Appendix A) |
| C7 | The task gap on QA and summarization comes from SFT-only drafter data | unsupported | §5.1. An inference from the pattern, contradicted for Natural Questions by the 68M drafter's own τ |
| C8 | EAGLE-2 is about 2× Medusa and 2.3× Lookahead on MT-bench | moderate | Figure 2: 1.90× and 2.06× over Medusa, 2.13–2.66× over Lookahead, temperature 0. Baselines at default settings |

## Method

At each drafting step:

1. **Expand.** Feed the top-k nodes of the newest layer, by value, to the
   drafter in one forward pass with a tree attention mask, and attach its
   candidate children (§4.1). The value of node t_i is
   V_i = ∏ p_j ≈ ∏ c_j over the path from the root, with c_j the drafter's
   confidence in token j. With k = 10 and depth 6 in all experiments
2. **Rerank.** After the last step, take the top m of all drafted nodes by
   value, preferring shallower nodes on ties (§4.2). Since a child's value
   never exceeds its parent's, the selection is a connected tree
3. **Verify.** Flatten the m nodes into one sequence, build an attention
   mask in which each node sees only its ancestors, and run the target
   once (Figure 7). Acceptance follows EAGLE

The drafter is EAGLE's, and nothing about it is retrained. m is 60, 50
or 48 by target size.

## Concepts

- **Static draft tree** — a tree whose shape is fixed in advance and filled
  in by the drafter; k candidates at step i, the same in every context
- **Dynamic draft tree** — a tree whose shape is chosen per context from
  the drafter's own outputs
- **Value** — the product of drafter confidences along a node's path from
  the root, used as an estimate of its global acceptance rate
- **Average acceptance length τ** — tokens produced per draft-verify
  cycle. Independent of hardware, and blind to drafting cost (§5)
- **Calibration** — here, the agreement between the drafter's probability
  for a token and the rate at which the target accepts it

## Connections

The verification framework is Leviathan et al.'s ([LIT-376](../literature.d/LIT-376.md)) and Chen et
al.'s ([LIT-375](../literature.d/LIT-375.md)). §2.1 restates their accept-reject rule and cites
[LIT-376](../literature.d/LIT-376.md)'s proof of exactness, and their standard speculative sampling is
the SpS baseline here. The drafter is EAGLE's (arXiv 2401.15077, filed
concurrently), and Medusa (arXiv 2401.10774, filed concurrently) is a
temperature-0 baseline. Tree-structured verification comes from SpecInfer
and Sequoia, neither in the record. Partly dynamic trees came before it:
BiLD and Kangaroo stop the draft early on low confidence, and GLIDE with
CAPE adds candidates when the top token is uncertain (§6). Hydra,
Lookahead, PLD and Spec-Bench are not in the record. DistillSpec ([LIT-tmpjaeqc](../literature.d/LIT-tmpjaeqc.md)) is cited in related work only.

Later papers measure against it. EAGLE-3 ([LIT-185](../literature.d/LIT-185.md)) reports about 1.4× over
EAGLE-2. SpecDiff ([LIT-tmpltvjx](../literature.d/LIT-tmpltvjx.md)) is slower than EAGLE-2 at Vicuna 33B,
2.61× against 3.03×. SpecDiff-2 ([LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md)) is faster at 70B with a 7B
drafter, about seven times EAGLE-2's, and slower at LLaMA-2-13B. Its
EAGLE-2 figure on LLaMA-2-70B at temperature 0, 3.48× over three
benchmarks, sits close to this paper's own 3.51× on MT-bench. DFlash
([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md)) does not run EAGLE-2, but its "EAGLE-3 with a 60-token
tree" uses the budget and top-k this paper sets for an 8B target, at
depth 7 rather than 6.

## Recommendations

- **R1** — When drafting a tree, choose its shape per context: expand the
  nodes with the highest product of draft confidences along the path, and
  verify the top m of all drafted nodes by that product. *Topic:*
  inference-optimization. *Status:* experimental. *Strength:* moderate
  (C3, C4). *Applies when:* the drafter is calibrated, batch 1 or close to
  it, and the verify budget is affordable
- **R2** — Check the drafter's calibration on your own traffic before
  relying on its confidence to shape the tree. *Strength:* weak (C2). The
  paper shows it once
- **R3** — Report the number of tokens verified per cycle beside any
  speedup. *Strength:* not from this paper. It is what C3 lacks, and
  [LIT-tmpeien5](../literature.d/LIT-tmpeien5.md) shows that number decides the sign of the speedup under load

## Bearing on the record

**[SOTA-227](../practices.d/SOTA-227.md) (draft and accept-reject).** Use, and the record's second
measurement of an adaptive draft. Its condition "`gamma` fixed per loop
leaves something on the table" cites [LIT-376](../literature.d/LIT-376.md)'s estimate and one
diffusion-drafter measurement at batch 1. This paper adapts the draft's
shape rather than its length, over a fixed drafter, and gains 16–64% over
a static tree on MT-bench, with the caveat that the budgets differ. It is
also not independent evidence for the practice's guarantee. [SOTA-227](../practices.d/SOTA-227.md)
already says a draft chosen by beam search with a proxy `q` keeps the
guarantee only at temperature 0. EAGLE-2's tree is chosen by top-k on
value, which is the same kind of selection, and this paper states no
multi-candidate rule for temperature 1. Its batch condition gains a
mechanism rather than a measurement. This paper verifies 48–60 tokens per
cycle and never leaves batch 1. The tree that [LIT-tmpeien5](../literature.d/LIT-tmpeien5.md) measured
falling to 0.5–0.6× at concurrency 32 uses this paper's budget and
top-k for an 8B target.

**[SOTA-229](../practices.d/SOTA-229.md) (scale the drafter's data).** Background, not evidence. EAGLE-2
leaves EAGLE's feature-prediction objective and data untouched, so it says
nothing about whether that objective caps data scaling. It is the first
paper in the line to point at drafter data, guessing in §5.1 that a gap on
QA and summarization comes from SFT-only data. Its own 68M baseline
contradicts that guess on Natural Questions. [SOTA-229](../practices.d/SOTA-229.md)'s "about 1.4× over
EAGLE-2" compares EAGLE-3 with EAGLE's drafter on EAGLE-2's tree. It
isolates the drafter change only if EAGLE-3 drafts with the same dynamic
tree. The record's reading of EAGLE-3 ([NOTE-163](NOTE-163.md)) does not say, and it
should be checked.

**[SOTA-162](../practices.d/SOTA-162.md) (multi-token-prediction heads).** Indirect, and a qualification.
Its double motive includes "the extra heads are a draft model for
speculative decoding you did not have to train separately". Medusa's heads,
trained on a frozen target, run at 1.76–2.07× mean here at temperature 0,
with τ about 2.4, against 3.39–4.04× for EAGLE-2 on the same devices.
Hydra's sequentially dependent heads sit between, at 2.55–2.69×. Medusa
heads are not [LIT-163](../literature.d/LIT-163.md)'s pretrained MTP heads, and the baselines ran at
default settings, so this is no comparison of [SOTA-162](../practices.d/SOTA-162.md)'s heads. It does say
a free drafter is not a good one by default. Adopters in the record that
draft with their MTP head turn it into an EAGLE-style drafter first
([LIT-131](../literature.d/LIT-131.md)), which fits.

**[SOTA-tmpo8yhr](../practices.d/SOTA-tmpo8yhr.md) (one-pass diffusion drafter).** EAGLE-2 is the
autoregressive baseline two of its corroborating papers lost or won
against: SpecDiff ([LIT-tmpltvjx](../literature.d/LIT-tmpltvjx.md)) below it at 33B, SpecDiff-2
([LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md)) above it at 70B with a drafter about seven times larger.
Neither is matched in drafter size or training data. The practice's
`promote_when` already sets those comparisons aside. This paper adds that
EAGLE-2's speed depends on a large verify budget, so a diffusion drafter
verifying a single 16-token block against it compares a tree against a
chain as well as two drafters.

**[SOTA-157](../practices.d/SOTA-157.md) (masked diffusion LM).** No bearing.

**Theories.** No `THEORY` in the record explains why tree drafts or
drafter calibration work. C2 is the explanation this method stands on, and
it is shown once.

## Limitations

- One run per cell as far as the paper says. No seeds, variance,
  hardware, batch size, generation length or prompt counts
- The EAGLE baseline's tree size is not given, so the 16–64% does not
  separate the dynamic shape from a larger budget. The ablation's
  "neither" arm is the nearest fixed-budget comparison, on one target
- The calibration and position evidence (§3) is one target on one
  dataset, shown as plots
- The 70B and LLaMA3 results are MT-bench at temperature 0 only
- Losslessness at temperature 1 rests on a verification rule the paper
  does not state, with no quality check
- At 13B the speedup gain exceeds the acceptance gain by about 15 points,
  which the tree cannot explain and the paper does not address
- Of this note: Figures 5 and 6 were not inspected, so C1 and C2 are
  recorded as the text describes them

## Open questions

- With the tree budget matched to EAGLE's static tree, how much of the
  16–39% at temperature 0 remains?
- Does the dynamic tree keep its gain at batch above 1, or does its
  48–60-token budget make it the first thing to lose under load, as
  [LIT-tmpeien5](../literature.d/LIT-tmpeien5.md)'s 60-token tree did?
- Is the drafter calibrated at 70B, on code, and at temperature 1?
- What verification rule makes a top-k tree exact under sampling, and
  where is it proved?
