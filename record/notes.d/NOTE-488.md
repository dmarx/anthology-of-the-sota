---
number: 488
status: Read
formerly:
- NOTE-tmpm40rm
paper: 'LIT-922'
title: 'Accepted Prefixes Are Not All You Need: A Negative Result on PEFT-Based Block-Diffusion Drafting'
version: 1
date: '2026-12-09'
summary: >-
  A LoRA adapter makes Qwen3-0.6B a one-step, 16-token block-diffusion
  drafter for itself. It accepts 2.881 tokens a round against FastMTP's 1.511
  and runs 5.5× slower than FastMTP and 12.7× slower than greedy decoding:
  SGLang, batch 1, greedy, three runs of one checkpoint each. The paper
  blames the draft pass, which costs as much as the verify pass. That is a
  factor of two. The other factor of about six is a verify pass costing
  18 greedy steps in an integration without CUDA graphs. Read in full,
  appendix included.
---
<!-- pattern-ok-file: retired-citations SOTA-157, SOTA-229, SOTA-328 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-488: Accepted Prefixes Are Not All You Need: A Negative Result on PEFT-Based Block-Diffusion Drafting

Read in full from the arXiv v1 PDF (14 July 2026) as extracted text: seven
sections, limitations, references and Appendix A.1–A.7. Figure 1 is a
scatter plot whose point labels survived extraction and are recorded
below. Every number in the paper's four tables was read. The GPU is not
named anywhere in the paper.

## Contribution

A measured negative result for one design of same-backbone speculative
decoding: a LoRA adapter that turns the verifier into a block-diffusion
drafter for itself. It gets longer accepted prefixes than a multi-token
prediction baseline trained on the same data, and is several times slower.
The paper separates acceptance from draft cost, and adds a computed oracle
for what cheaper drafting would buy at the measured acceptance.

## Key insight

**Parameter-efficient is not compute-efficient.** An adapter adds 1.7%
trainable parameters but still runs the whole backbone, so each round
pays for two full forward passes, and acceptance has to cover both. That
is the paper's framing, and the cost arithmetic behind it is right. The
reading this note adds is that in the paper's own numbers the second pass
is the smaller problem. Each pass costs about 18 greedy decoding steps.

## Assumptions

- One target: Qwen3-0.6B instruct, thinking disabled, bf16 (§4.1, A.1)
- Greedy throughout. Continuations, training targets and evaluation are
  all at temperature 0, and verification accepts the longest prefix that
  matches the verifier's top-1 (A.1). Sampling is not run
- Batch 1. SGLang at concurrency 1, tensor parallel 1 (A.4)
- Self-distillation data: 50k training, 1k validation and 1k held-out
  test prompts from the TULU-3 SFT mixture, with continuations up to 256
  tokens generated greedily by the frozen verifier. Both methods train on
  this same artifact (A.1)
- PEFT-BD: LoRA rank 16, alpha 32, dropout 0, on every linear projection
  in the transformer blocks, plus diffusion special-token embeddings. 10k
  steps, batch 64, learning rate 2 × 10⁻⁴, mask ratio drawn from
  [0.3, 1.0], "linear-prefix" loss with γ = 0.9. 10.1M of 605.9M
  parameters trained. Final eval masked-token accuracy 0.6453,
  target-token accuracy 0.4413 (A.2)
- FastMTP: the official recipe on the same frozen verifier and data, MTP
  layers only. 10k steps, batch 64, learning rate 5 × 10⁻⁵, three
  speculative steps, loss weights [0.51, 0.31, 0.18]. 17.8M of 613.9M
  parameters trained (A.3). Same steps and batch as PEFT-BD; learning rates
  are each method's own, and neither was swept
- The serving paths differ. PEFT-BD runs with radix caching, overlap
  scheduling and CUDA graphs disabled, because each round alternates
  adapter state, attention masks and scratch KV. FastMTP runs through
  SGLang's EAGLE path with CUDA graphs on, chain drafting (top-k = 1), 3
  steps, draft width 4 (A.4)
- One training run per method. The "n = 3" in Table 3 is three repeated
  serving runs of the same checkpoint on the same prompts

## Key results

- **Main comparison** (Table 3, §5.1, n = 3 serving runs, mean ± sd):

  | method | tokens/s | accepted per round | latency (s) |
  |---|---|---|---|
  | PEFT-BD | 34.045 ± 0.195 | 2.881 ± 0.000 | 7519.5 ± 43.0 |
  | FastMTP | 188.011 ± 9.787 | 1.511 ± 0.000 | 1364.1 ± 71.9 |
  | Greedy AR | 431.356 ± 4.249 | 1.000 | 593.5 ± 5.9 |

  Greedy AR counts 1.000, so this "accepted prefix" includes the token the
  verifier contributes itself
- **Derived from Table 3** (this note's arithmetic): a PEFT-BD round takes
  2.881 / 34.045 = 84.6 ms, matching the paper's T0 = 0.0846 s. A FastMTP
  round takes 8.04 ms, and a greedy step 2.32 ms. FastMTP is 0.44× greedy
  decoding and PEFT-BD 0.079×
- **Profiling** (Table 1, A.5, 20 prompts, up to 256 tokens): 1,769 draft
  and 1,769 verify calls, 50.285 ms and 50.621 ms mean, at token width 17.
  Their sum, 100.9 ms, exceeds T0, so the profile is not the Table 3 run.
  The paper does not say which stack it profiled
- **Oracle** (Table 4, A.7, computed, not measured): T(r) = T0(1 − rρ_d)
  with ρ_d = 0.498 from Table 1, acceptance held fixed. Draft cost cut 0%,
  50%, 100% gives 34.0, 45.3, 67.9 tokens/s. Accepted tokens needed to
  match FastMTP 15.9, 11.9, 8.0; to match greedy AR 36.5, 27.4, 18.3
- **HuggingFace diagnostics** (Table 2, single runs, 1,000 prompts):
  greedy AR 30.729 tokens/s at 1.344 GiB peak; FastMTP 12.015 at mean
  prefix 0.653 and 2.508 GiB; PEFT-BD 17.237 at 3.085 and 1.559 GiB. Both
  speculative methods reproduce the greedy output exactly. FastMTP's mean
  prefix is below 1 here and 1.511 in SGLang, so the two stacks count
  differently, and the paper does not say how
- **Ablations** (§5.3, Figure 1 labels, single runs): two denoising steps,
  SGLang, 7.29 tokens/s at 1.021 (the adapter was trained for one step).
  Anchoring, HF loop, 15.60 tokens/s at 3.046 against 15.38 at 2.826

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | PEFT-BD gets longer accepted prefixes than FastMTP at matched data and steps | moderate | Table 3: 2.881 against 1.511, one checkpoint each, greedy, one model. Learning rates and trainable parameters differ (10.1M against 17.8M) |
| C2 | PEFT-BD is much slower than FastMTP and than greedy decoding at 0.6B | strong for this setup | Table 3: 34.0, 188.0, 431.4 tokens/s over three serving runs. Runtime spread is small against the gaps |
| C3 | The draft pass costs about as much as the verify pass | moderate | Table 1: 50.3 against 50.6 ms, 20 prompts, stack unstated, not the Table 3 run |
| C4 | The slowdown is caused by verifier-scale drafting, so the drafter must be much cheaper than the verifier | weak as a diagnosis | The oracle's own output contradicts it: removing the draft pass entirely leaves PEFT-BD 6.4× below greedy decoding, because the remaining verify pass costs about 18 greedy steps. The draft pass explains a factor of 2 of 12.7 |
| C5 | Serving optimizations (CUDA graphs, overlap, prefix cache) would not change the conclusion | unsupported | A.4, asserted. Those optimizations are off for PEFT-BD and on for FastMTP, and the per-pass cost they would address is the larger factor |
| C6 | Better acceptance cannot rescue the method | computed | Table 4: 18.3 tokens a round to match greedy AR even at zero draft cost. The oracle holds the per-pass cost fixed, which is the quantity C5 leaves untested |
| C7 | Extra denoising steps do not help | weak | One run of an adapter trained only for one step, which the paper itself flags |
| C8 | The result does not generalize to block diffusion, lightweight drafters or PEFT broadly | stated scope | Limitations. Not a finding, a disclaimer, and an accurate one |

## Method

At context x₁:t, each round: (1) enable the adapter and append D = 16
masked positions; (2) denoise the block in one step into x̂_{t+1:t+D};
(3) disable the adapter and run the autoregressive model over the block,
width 17; (4) accept the longest prefix of the draft that matches the
verifier's greedy tokens; (5) append it and repeat (§3). The cost model is
that speculation pays when (C_d + C_v)/A is below the cost of the same
tokens from the target alone.

## Concepts

- **Same-backbone drafting** — the drafter is the verifier's own weights
  with something switched on, here a LoRA adapter, so no second model and
  no tokenizer mismatch
- **Accepted prefix** — tokens kept per speculative round, counting the
  verifier's own token in SGLang (greedy AR scores 1.000)
- **Draft-cost oracle** — the round time recomputed with the draft share
  scaled down and acceptance held fixed; a calculation, not a run
- **Anchored drafting** — named in §4.4 and §5.3 and never defined

## Connections

The speculative decoding framework is Leviathan et al. ([LIT-376](../literature.d/LIT-376.md)) and Chen
et al. ([LIT-375](../literature.d/LIT-375.md)), cited by the paper for it, though the paper uses only
the greedy special case of their accept-reject rule. The adapter is LoRA
([LIT-046](../literature.d/LIT-046.md)). The block-diffusion objective follows BD3LM ([LIT-942](../literature.d/LIT-942.md)). The baseline FastMTP (arXiv 2509.18362) is
a multi-token prediction head in the line of [SOTA-162](../practices.d/SOTA-162.md) and [LIT-163](../literature.d/LIT-163.md), served
through SGLang's EAGLE path ([LIT-185](../literature.d/LIT-185.md) is EAGLE-3). DFlash (arXiv 2602.06036,
filed concurrently) and DART (arXiv 2601.19278) are named as the
lightweight block-diffusion and diffusion-inspired drafters that this
design is not, and were excluded as baselines because neither ships a
Qwen3-0.6B checkpoint. Qwen3 is the target.

## Recommendations

- **R1** — Before building a drafter, measure the target's plain greedy
  throughput on the serving stack you will use, and report the drafter
  against it. A comparison among speculative methods that omits it can
  rank two slowdowns. *Topic:* analysis-and-evaluation. *Strength:*
  moderate: here both methods lose to it, FastMTP at 0.44×
- **R2** — For a same-backbone drafter that runs the full model once per
  round, require the accepted tokens per round, counting the verifier's
  own, to exceed (C_d + C_v)/C_step, which is 2 when both passes cost a
  decoding step. *Topic:* inference-optimization. *Strength:* this is
  [SOTA-227](../practices.d/SOTA-227.md)'s formula at c = 1, not a finding of this paper. The paper
  clears 2 (2.881) and still loses, for the reason in R3
- **R3** — Count a speculative method's integration cost with its draft
  cost: a verify pass that disables CUDA graphs, prefix caching or overlap
  scheduling can cost many plain decoding steps, and that overhead is
  counted in the same round time as the draft. *Topic:*
  systems-optimization. *Strength:* moderate, derived from Table 3 and
  Table 4, one model, not ablated by the paper
- **R4** — At sub-billion targets on an optimized batch-1 stack, expect
  speculative decoding to be a slowdown unless shown otherwise. *Topic:*
  tiny-models. *Strength:* weak: one model, two drafters, one unnamed GPU

## Bearing on the record

**[SOTA-227](../practices.d/SOTA-227.md) (draft and accept-reject).** Evidence for its condition that
"the only way to lose is the drafting overhead", and an instance of
losing badly: 0.079× at 0.6B. It also sharpens that sentence. Here the
overhead is not the draft model's size but the cost of the round's forward
passes on the serving path, which [SOTA-227](../practices.d/SOTA-227.md)'s `c` folds together and its
formula assumes is one target step for the verify pass. The paper's
setting is greedy only, so it is no evidence about the accept-reject rule
under sampling, and batch 1 only, so it says nothing about the
batch-size condition. Its "Why it is free" sentence, "It cannot be slower
in target evaluations", stays true here — PEFT-BD makes 2.881 tokens per
target pass — and the result shows why target evaluations are the wrong
unit when the verify pass is not a normal decoding step.

**[SOTA-229](../practices.d/SOTA-229.md) (scale the drafter's data).** No bearing on the scaling claim.
Both drafters here train on 50k examples, and neither is varied.

**[SOTA-162](../practices.d/SOTA-162.md) (MTP heads as drafts).** Weak evidence against the adopting
motive at this scale: a FastMTP head on Qwen3-0.6B, trained on the target's
own continuations and served on SGLang's optimized EAGLE path with CUDA
graphs, accepts 1.511 tokens a round and runs at 0.44× greedy decoding.
That stands beside [LIT-886](../literature.d/LIT-886.md), whose self-speculative MTP reports
speedups of 1.74× to 1.90× from 1.2B down to 167M at 1.67 to 1.70 accepted
tokens near 1.2B, falling with scale. Its note does not record how that
speedup was timed or on what stack, so the two are not yet in conflict,
but they point opposite ways on whether MTP drafting pays below 1B. The
difference may be the serving stack, the baseline it is measured against
or the GPU, none of which is matched, and this paper does not name its
GPU.

**[SOTA-157](../practices.d/SOTA-157.md) (train as masked diffusion), [LIT-217](../literature.d/LIT-217.md) (LLaDA).** No bearing.
The drafter is a block-diffusion adapter on an autoregressive model,
trained for drafting, and the paper makes no claim about diffusion
language models as models.

**[SOTA-328](../practices.d/SOTA-328.md) (nested models, use the nesting for drafting).** Consistent:
there the draft is a smaller extracted submodel, which is the compute
asymmetry this paper's design lacks. Nothing here measures it.

**[LIT-046](../literature.d/LIT-046.md) (LoRA).** Adoption of the adapter as a drafting mechanism, and a
reminder that LoRA's parameter saving is not a saving in serving compute.
It contradicts nothing in that note.

**The concurrently filed drafting papers.** The paper names DFlash
(arXiv 2602.06036) as the design its negative result points toward and
excludes it from the comparison for lack of a Qwen3-0.6B checkpoint. It is
not evidence against DFlash, Speculative Diffusion Decoding (arXiv
2408.05636), DiffuSpec (arXiv 2510.02358), SpecDiff-2 (arXiv 2511.00606) or
TiDAR (arXiv 2511.08923), and says so. It is a contradiction only of the
unstated assumption that a block-diffusion drafter is cheap because it
proposes many tokens in one pass: one pass of the whole verifier is still
a whole pass.

## Limitations

- One model at 0.6B, batch 1, temperature 0, one GPU the paper does not
  name, 256-token generations
- One training run per method. Table 3's n = 3 is repeated serving of one
  checkpoint, so it bounds runtime noise and nothing else
- The serving comparison is not matched: CUDA graphs, overlap scheduling
  and the radix cache are off for PEFT-BD and CUDA graphs on for FastMTP.
  The paper's diagnosis is therefore not isolated, and its oracle holds
  fixed the per-pass cost those optimizations would change
- The profile in Table 1 is from a different run than Table 3 (its two
  passes sum to more than the measured round), on 20 prompts, stack
  unstated
- FastMTP is the only speculative baseline. No small autoregressive
  drafter, no EAGLE-style drafter and no block-diffusion drafter with a
  small draft path. The paper explains the exclusions
- The two-step ablation uses an adapter trained for one step. "Anchoring"
  is never defined. The accepted-prefix metric is counted differently in
  the SGLang and HuggingFace tables, without explanation
- Training cost in GPU-hours is not reported for either method
- Of this note: the figure was read from its point labels only

## Open questions

- With CUDA graphs and a mode-aware prefix cache, what does the
  adapter-off verify pass cost against a greedy step on the same stack?
  If close to one step, the paper's own acceptance (2.881) predicts about
  1.4× over greedy decoding with the full-backbone draft unchanged
- Does PEFT-BD's acceptance advantage over FastMTP hold at a larger
  target, where a verify pass is closer to memory-bound and the stack's
  overheads are a smaller share?
- Under sampling, with [SOTA-227](../practices.d/SOTA-227.md)'s accept-reject rule rather than top-1
  matching, how much of the 2.881 survives?
- Would early-exit or layer-skipped drafting through the same adapter,
  which the Discussion proposes, keep the acceptance?
