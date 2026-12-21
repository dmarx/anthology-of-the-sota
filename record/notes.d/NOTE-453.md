---
number: 453
status: Read
formerly:
- NOTE-tmp0hfr4
paper: LIT-932
title: 'TiDAR: Think in Diffusion, Talk in Autoregression'
version: 1
date: '2026-12-09'
summary: >-
  One model drafts by one-step diffusion and checks the previous draft with
  its own causal head in the same forward pass. Acceptance is argmax match,
  so the output is not any fixed model's distribution, and the base model is
  replaced by a continually pretrained one. 4.71× and 5.91× tokens per
  second over Qwen2.5 1.5B and Qwen3 8B at batch 1, in native PyTorch. At 8B
  it trails Qwen3 8B, 65.31 against 68.09, and the EAGLE-3 comparison uses
  third-party drafts for the instruct model. Single runs. Read in full at
  arXiv v1, appendix included.
---
<!-- pattern-ok-file: retired-citations SOTA-157, SOTA-229 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-453: TiDAR: Think in Diffusion, Talk in Autoregression

Read in full from the arXiv v1 PDF (12 November 2025) as extracted text:
six sections, references, Appendix A (task configuration) and Appendix B
(prefill mask). v1 is the only version read. The plots in Figures 1, 4, 5
and 6 were not inspected. In Figure 4 the tokens-per-forward labels above
each point survived extraction and are used below. The x-positions, which
carry the speedup of each point including EAGLE-3's, did not. Figure 5's
values, which include the same-recipe AR arm, are not in the text at all.

## Contribution

A single model that both drafts and verifies, with both done in the same
forward pass. Earlier speculative schemes run a drafter and then the
verifier in sequence, and earlier diffusion LMs decode several tokens per
step at a cost in quality. TiDAR trains one transformer with a hybrid
attention mask so that a causal section yields next-token logits and a
bidirectional mask block yields one-step diffusion drafts. It also
pre-drafts the next block for every possible accepted length, so the
proposal for the next step is ready whatever the check decides. It keeps
an exact KV cache, which diffusion LMs with bidirectional attention lack.

## Key insight

**At batch 1 the extra token slots in a forward pass cost almost nothing,
so fill them with drafts and checks at once.** Decoding is memory-bound, so
latency stays roughly flat as tokens are added until the pass becomes
compute-bound (Figure 1). Diffusion supplies many draft tokens per slot in
parallel. The causal head supplies a check that restores left-to-right
conditioning. Done in one pass, the draft costs no separate forward, and
the conversion from tokens per forward to tokens per second is higher than
for a sequential drafter (§4.3).

## Assumptions

- Batch size 1. Every speed number is at batch 1 on one H100 (§4.1,
  §4.3). The free-slot argument holds only while the pass stays
  memory-bound, and at block 16 the pass carries 272 query tokens
  (footnote to §3.3: q_len = b·(1 + b)). Figure 1 profiles Qwen3-32B, not
  either model the paper trains
- The served model is a new model, not the AR model it started from:
  continual pretraining of Qwen2.5 1.5B for 50B tokens and Qwen3 8B for
  150B tokens, 2M-token global batch, 4,096 context, cosine schedule from
  1e-5 to 3e-6 with 1% warm-up, distributed Adam, BF16 (§4.1). Training
  doubles the sequence length. The training data is not described
- Greedy decoding. A draft token is accepted when it equals the argmax of
  β·AR logits + (1 − β)·diffusion logits (§4.4.3). No temperature is
  reported, and no stochastic accept-reject rule is used
- An implementation in native PyTorch with Flex Attention, for TiDAR and,
  as far as the text says, for the AR baselines. The EAGLE-3 serving stack
  is not described. The authors say every method would gain from custom
  kernels and scheduling (§4.3)
- One run per configuration. No seeds, variance or significance are
  reported. Evaluation is lm_eval_harness 0.4.8, few-shot settings in
  Appendix A

## Key results

- **Speed** (§4.3, Figure 4): 4.71× tokens per second over Qwen2.5 1.5B
  and 5.91× over Qwen3 8B, averaged over generative tasks, while
  "maintaining comparable performances". Tokens per forward (T/NFE) 7.45
  at 1.5B and 8.25 at 8B (Table 2). The 1.5B block size behind 4.71× is
  not stated. Figure 4's 8B average label, 8.36, matches the mean over five
  tasks without Minerva Math. *Holds when:* batch 1, one H100, native
  PyTorch, greedy
- **Against EAGLE-3** (Figure 4, footnotes 2–4): public draft weights from
  AngelSlim and Tengyunw on Qwen3 8B Instruct, speedup measured against
  Qwen3 8B Instruct. Point labels give EAGLE-3 3.55 and 4.51 T/NFE on
  HumanEval, 3.52 and 4.30 on MBPP, 3.32 and 4.20 on GSM8K, 3.49 and 4.37
  on average, against TiDAR 8B's 7.30, 10.00, 7.07 and 8.36. Which label is
  which EAGLE-3 set cannot be read from the text. The paper states that
  TiDAR's T/NFE and its conversion from T/NFE to tokens per second are both
  higher
- **Generative quality** (Table 2, coding and math, Pass@1 and exact
  match): TiDAR 1.5B 44.03 (T/NFE 7.45) against Qwen2.5 1.5B 41.64 and
  Block Diffusion 1.5B 38.41 trained on the same recipe. TiDAR 8B 63.90
  Trust AR (8.23) and 65.31 Trust Diff (8.25) against Qwen3 8B 68.09,
  Qwen3 4B 63.37, Dream 7B 58.74, LLaDA 8B 41.78 and Block Diffusion 4B
  60.27. Every diffusion baseline decodes one token per forward here, its
  best-quality setting
- **Likelihood quality** (Table 3): TiDAR 1.5B 64.43 against Qwen2.5 1.5B
  65.16. TiDAR 8B 75.40 against Qwen3 8B 74.25, Dream 71.86, LLaDA 68.06.
  TiDAR is scored by exact causal likelihood in one pass. The diffusion
  models are scored by Monte Carlo over 128 steps
- **Same recipe at 1.5B** (§4.4.1, Figure 5): AR, AR fine-tuned on the same
  50B tokens, Block Diffusion at several thresholds, TiDAR random-mask and
  full-mask at block 4, 8 and 16. TiDAR has the best frontier among the
  diffusion arms and "a remaining quality gap from the fine-tuned AR
  models", which the authors expect more data to close. No values are given
  in the text
- **Decoding strategy, same model** (Table 4): TiDAR with 4, 8 and 16
  drafts at T/NFE 3.47, 5.49 and 6.97 scores 38.42, 39.94 and 41.16 on
  HumanEval (mean of HumanEval and HumanEval+) and 50.96, 52.13 and 51.26
  on MBPP (mean of MBPP and MBPP+). One-token-per-step left-to-right
  diffusion decoding scores 36.28 and 46.51, and confidence-threshold
  decoding at 2.63 to 3.81 T/NFE scores 32.01 down to 22.56 on HumanEval. Which block
  size the non-TiDAR rows were run on is not said
- **Full mask against random mask** (Table 5): average 48.42 against
  45.45 at draft 4, 48.94 against 45.68 at draft 8, with T/NFE equal or
  higher. GSM8K differs by under a point
- **β, trust AR or diffusion** (Figure 6): average roughly flat across
  β from 0 to 1 at three loss weights. Read from the caption and text; the
  values are not in the text

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | At batch 1, forward latency is roughly flat over a range of added token slots | moderate | Figure 1: one profile, Qwen3-32B, H100, FlashAttention-2, three prefix lengths. The bound of the flat region is not stated |
| C2 | TiDAR decodes 4.71× (1.5B) and 5.91× (8B) faster than AR | moderate, for batch 1 in native PyTorch | Figure 4, measured tokens per second, one implementation. No batch > 1, no optimized serving stack, single runs |
| C3 | TiDAR matches AR quality ("closes the quality gap", "lossless" at 1.5B) | weak, and contradicted at 8B | Table 2: 1.5B above Qwen2.5 1.5B as released, 8B 2.8 points below Qwen3 8B. §4.4.1: below AR continued on the same recipe |
| C4 | TiDAR beats speculative decoding in throughput | weak | Figure 4: third-party EAGLE-3 drafts on a different (instruct) target, serving stack unstated, speedups plotted not tabulated. The authors concede the two are not like for like (§4.3) |
| C5 | TiDAR beats diffusion LMs in efficiency and quality | moderate against Block Diffusion at 1.5B, weak against LLaDA and Dream | Same-recipe arm at 1.5B (Table 2, Figure 5). LLaDA and Dream are published models with other data, and the 8B group's Block Diffusion is 4B |
| C6 | Training the diffusion half on all-mask inputs is better than random masking | moderate | Table 5: one pair of runs at 1.5B, two draft lengths, about 3 points on average, most of it on coding |
| C7 | The quality comes from the autoregressive check, not from AR knowledge | weak | §4.4.3: inferred from β making little difference (Figure 6). Nothing isolates it |
| C8 | TiDAR works at large batch sizes | unsupported | §5, asserted. No measurement |

## Method

Training (§3.1): append to each length-S sequence S mask tokens. The clean
half attends causally and is trained with next-token prediction. The mask
half attends to the clean prefix and bidirectionally within its block, and
is trained to predict the token at its own position with no label shift.
Because every position in the mask half is masked, both losses have S − 1
terms and are averaged as (α·L_AR + L_Diff)/(1 + α), with α = 1 by default.

Decoding (§3.2, §3.3, Figures 2, 3 and 7):

1. Prefill the prompt causally and draft a first block of b tokens by one
   diffusion step from b masks
2. Each subsequent step, send in one pass: the b tokens drafted last step,
   under causal attention, and b blocks of b masks, one per possible
   accepted length, each conditioned on the prefix plus that many drafted
   tokens
3. Accept the longest prefix of the drafted tokens that matches the argmax
   of the β-mixed logits at each position, plus the next token from the
   logits at the first mismatch
4. Keep the mask block corresponding to the accepted length as the next
   draft. Keep the KV cache of accepted tokens and evict the rest. Nothing
   is recomputed

The attention mask for a step is a slice of one mask built at
initialization, reordered so that the draft sections come first.

## Concepts

- **Free token slots** — token positions that can be added to a forward
  pass without raising its latency, because the pass is memory-bound.
  *Cheap token slots* are the next range, where latency rises slowly
- **Pre-drafting** — drafting the next block for every possible outcome of
  the current check, so a draft is ready whichever prefix is accepted. The
  paper credits the idea to Apple's multi-token prediction work
- **Trust AR / Trust Diff** — the endpoints β = 1 and β = 0 of the logit
  mix used to decide acceptance
- **T/NFE** — tokens produced per network function evaluation, that is per
  forward pass of the served model. For EAGLE-3 it counts target passes
  only
- **Full mask** — training the diffusion half with every position masked,
  which matches the one-step drafting used at inference

## Connections

The draft-then-check frame is speculative decoding from Leviathan et al.
([LIT-376](../literature.d/LIT-376.md)) and Chen et al. ([LIT-375](../literature.d/LIT-375.md)), with the drafter folded into the
target and the stochastic accept-reject rule replaced by argmax match. The
EAGLE line, EAGLE-3 ([LIT-185](../literature.d/LIT-185.md)) among it, and DeepSeek-V3's multi-token
prediction module ([LIT-160](../literature.d/LIT-160.md)) are placed in Table 1 as drafters of middling
capacity that run in sequence with verification. Medusa ([LIT-912](../literature.d/LIT-912.md)), EAGLE-1 ([LIT-939](../literature.d/LIT-939.md)) and EAGLE-2 ([LIT-936](../literature.d/LIT-936.md)) are cited, as is Apple's parallel MTP, which is not in the record. Gloeckle et al.'s
multi-token prediction ([LIT-163](../literature.d/LIT-163.md)) is cited as a related way of producing
several tokens per pass. On the diffusion side, the dLM baselines are
LLaDA ([LIT-217](../literature.d/LIT-217.md)) and Dream, the masked-diffusion objective is MDLM's
([LIT-702](../literature.d/LIT-702.md)), and the architecture modifies Block Diffusion ([LIT-942](../literature.d/LIT-942.md)) by keeping only the last block bidirectional so
that next-token loss can be computed on the prefix. Set Block Decoding,
APD, Fast-dLLM and d-KV cache are cited as related and not in the record.
The models are initialized from Qwen2.5 ([LIT-406](../literature.d/LIT-406.md)) and Qwen3 ([LIT-182](../literature.d/LIT-182.md)), and
the latency profile uses FlashAttention-2 ([LIT-106](../literature.d/LIT-106.md)).

## Recommendations

- **R1** — To decode a single stream faster without a separate drafter,
  convert the model by continual pretraining into a causal-plus-one-step-
  diffusion hybrid and draft and check in the same forward pass.
  *Topic:* inference-optimization. *Status:* experimental. *Strength:*
  weak to moderate (C2, C3). *Applies when:* batch 1, greedy decoding, and
  you can accept a model that is not the original, with a measured quality
  loss at 8B
- **R2** — When training a diffusion drafter that is decoded in one step,
  train it on fully masked inputs rather than randomly corrupted ones.
  *Strength:* moderate (C6), one 1.5B pair
- **R3** — Report speculative and parallel decoders in tokens per second,
  not only tokens per forward, since the conversion between them differs
  by drafter design. *Strength:* an argument the paper makes and
  illustrates (C4), not a controlled result

## Bearing on the record

**[SOTA-227](../practices.d/SOTA-227.md) (draft and accept-reject, exactly lossless).** TiDAR is not an
instance of it and does not contradict it. [SOTA-227](../practices.d/SOTA-227.md)'s content is that the
composite sampler is exactly the target's distribution. TiDAR has no
separate target, accepts by argmax match, and at β < 1 accepts against its
own diffusion logits, so its output is not any fixed model's distribution.
With β = 1 under greedy decoding it should reproduce its own causal head's
greedy output, but the paper never states that. The authors draw the line
themselves in §4.3: speculative decoding "is able to guarantee exactly the
same output as the base model". What TiDAR adds to [SOTA-227](../practices.d/SOTA-227.md) is evidence
for its premise, that compute is idle at batch 1. Figure 1 measures it on
one configuration, for a 32B model on an H100. It adds nothing to
[SOTA-227](../practices.d/SOTA-227.md)'s batch-size condition. §5's statement that large batches still
work is unmeasured, and the free-slot argument says the advantage should
shrink as batch grows.

**[SOTA-229](../practices.d/SOTA-229.md) (scale the draft's training data).** No bearing on the claim. The
EAGLE-3 points in Figure 4 are third-party weights for Qwen3 8B Instruct,
with no information about their training data. They are an outside
reading of public EAGLE-3 drafts, roughly 3.3 to 4.5 tokens per target
forward on few-shot code and math prompts, and nothing more.

**[SOTA-162](../practices.d/SOTA-162.md) (MTP heads, drafts as a by-product).** An alternative, not a
test. Both make drafting a property of the trained model, but TiDAR's
draft is the whole model in diffusion mode, trained by a second loss on a
doubled sequence, not extra heads. Table 1 classes DeepSeek-V3's MTP
([LIT-160](../literature.d/LIT-160.md)) and EAGLE-3 as of middling drafting capacity, which is a design
argument. No experiment compares them.

**[SOTA-157](../practices.d/SOTA-157.md) (train as masked diffusion rather than AR).** Weak evidence
against "rather than autoregressively", in the conversion setting. At
1.5B with training held fixed, continuing Qwen2.5 1.5B as AR beat TiDAR,
and TiDAR beat Block Diffusion, 44.03 against 38.41. Block Diffusion
also fell below the Qwen2.5 base it started from, 41.64. That is one run
per arm, starting from an AR checkpoint, not from scratch, and the AR arm's
values are only in a figure. The LLaDA comparison at 8B ([LIT-217](../literature.d/LIT-217.md), 41.78
against Qwen3 8B's 68.09) is between published models with different
training and is not evidence for or against the factorization. The paper
also makes [SOTA-157](../practices.d/SOTA-157.md)'s adoption-cost paragraph incomplete. That paragraph
sorts speculative decoding and the KV cache under "does not carry over",
as "unnecessary" or "incoherent" under a masked-diffusion decoder. TiDAR
is a model trained in part with a masked-diffusion loss that keeps an exact
KV cache and self-speculates, because it keeps a causal half. The sort
holds for pure masked diffusion and not for hybrids.

**[LIT-185](../literature.d/LIT-185.md) (EAGLE-3).** The paper is the first in the record to compare
against EAGLE-3 from outside its group. The comparison is unmatched on
target, drafter training and serving stack, as described above.

## Limitations

- Batch 1 only. The free-slot regime is the whole mechanism, and where it
  ends is not measured for either trained model
- Native PyTorch with Flex Attention for every speed number. The ratios
  could move in either direction under an optimized serving stack
- Greedy acceptance only. No result under sampling, and no accept-reject
  rule that would preserve a distribution
- The served model is not the base model. 150B tokens of continual
  pretraining on undisclosed data, and 2.8 points lost on the generative
  average at 8B
- EAGLE-3 compared through third-party weights on a different target, with
  its speeds only plotted. No drafter trained under matched conditions
- At 8B, Block Diffusion is 4B, and LLaDA and Dream are published models.
  Only 1.5B has a same-recipe comparison, and its AR arm is only in a figure
- Single runs throughout. The quality differences in the ablations are 1 to
  3 points on 164-problem HumanEval and similar suites
- Likelihood is scored differently for TiDAR (exact, causal) and for the
  diffusion baselines (Monte Carlo, 128 steps)
- Training costs a doubled sequence and the context is 4,096. Long context
  is deferred (§5)
- Of this note: the figures were not inspected, so Figure 1's flat region,
  Figure 5's AR arms, Figure 6's curves and the speedup of each point in
  Figure 4 are recorded only as the text describes them

## Open questions

- Does the speedup survive batch sizes above 1, and where does it cross
  below plain AR serving?
- Against an EAGLE-3 draft trained on the same base model and data, in the
  same serving stack, which wins in tokens per second?
- Does the 8B quality gap close with more continual pretraining, as §4.4.1
  expects, or is it the cost of sharing the model with a diffusion loss?
- Under sampling, what acceptance rule keeps a known output distribution,
  and what does it cost in tokens per forward?
- Is TiDAR at β = 1 exactly its own causal head's greedy output, as the
  construction suggests?
