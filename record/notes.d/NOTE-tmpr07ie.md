---
status: Read
paper: LIT-tmpeien5
title: 'DFlash: Block Diffusion for Flash Speculative Decoding'
version: 1
date: '2026-12-09'
summary: >-
  A 5-layer block-diffusion drafter drafts 16 tokens in one pass, reading
  five target layers' hidden states as extra keys and values in every
  layer. 4.9× average at temperature 0 against 2.0× for third-party EAGLE-3
  checkpoints in the Transformers backend. At matched training data in
  SGLang the margin is 1.2–1.4× at concurrency 1. The cleanest result is
  Table 9: with conditioning fixed, parallel drafting accepts fewer tokens
  than autoregressive drafting and is still 1.4× faster. Single runs
  throughout. Read in full at arXiv v2, appendix included.
---
<!-- inactive-ok-file: SOTA-157, SOTA-229 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-tmpr07ie: DFlash: Block Diffusion for Flash Speculative Decoding

Read in full from the arXiv v2 PDF (28 May 2026, the ICML 2026 version) as
extracted text: six sections, references and Appendix A (training details,
the unconditioned drafter, the KV-injection equations, more models and
vLLM, two further ablations). v1 (5 February 2026) was not compared. The
bar values of Figure 1 survived extraction and match Table 1's Qwen3-8B
rows. The latency curves of Figure 3 and the training curves of Figure 5
were not inspected, and are recorded only as the text describes them.

## Contribution

A drafter for speculative decoding that is both small and parallel. Earlier
diffusion drafters were pretrained 7B diffusion models (DiffuSpec, arXiv
2510.02358, and SpecDiff-2, arXiv 2511.00606), and earlier small drafters
were autoregressive (EAGLE-3) or imitated parallel generation without the
target's features (PARD). DFlash trains a 5-layer block-diffusion model
from scratch per target, conditions it on the target's hidden states, and
drafts a whole block in one forward pass.

## Key insight

**When drafting is one pass, draft depth stops costing latency per token,
so spend it on a deeper drafter, and make the depth useful by giving every
layer the target's features.** An autoregressive drafter pays γ forward
passes for γ tokens (Eq. 2), which is why EAGLE-3 keeps it to one layer.
A block-diffusion drafter pays one (Eq. 3), so five or eight layers are
affordable (§3.2). The paper's argument for KV injection is that features
fed in once at the input are "diluted" as depth grows (§4.1). Table 9 tests
the injection and Table 6 tests depth. The paper's slogan is "the target
knows best": the drafter is an adapter on the target's representation,
not a language model of its own.

## Assumptions

- White-box access to the target: its hidden states at 5 layers, its
  embedding and its LM head, all at serving time
- One drafter per target, trained on that target's regenerated responses
  (about 800K samples). Drafters are released for Qwen3, Qwen3.5,
  Qwen3-Coder, LLaMA-3.1 and GPT-OSS targets (§5, Table 11)
- A linear draft of block − 1 tokens after the anchor, verified in one
  target pass. There is no draft tree. τ is at most the block size, 16
- Generation is capped at 2,048 tokens in Table 1. Drafters train on
  sequences up to 3,072 tokens, and Table 4 shows their acceptance falling
  beyond 4K context unless fine-tuned
- The paper says the output is lossless because the target verifies it
  (§1, §6). It does not state the acceptance rule, how draft tokens are
  chosen at temperature 1, or any check that output quality is unchanged
- Batch size for Tables 1, 2 and 6–10 is not stated. The Transformers runs
  read as single-stream. Concurrency is given only for the SGLang and vLLM
  tables
- Every result is one run. No seeds, variance or confidence intervals

## Key results

- **Instruct models** (Table 1, Transformers backend, H200, thinking off,
  2,048-token cap). Average speedup and τ over seven benchmarks:

  | target | temp | EAGLE-3 (16) | EAGLE-3 (60) | DFlash (16) |
  |---|---|---|---|---|
  | Qwen3-4B | 0 | 1.81×, 3.05 | 2.08×, 3.48 | 4.91×, 6.54 |
  | Qwen3-8B | 0 | 1.76×, 2.96 | 2.02×, 3.40 | 4.86×, 6.49 |
  | Qwen3-4B | 1 | 1.72×, 2.95 | 1.93×, 3.36 | 4.24×, 5.69 |
  | Qwen3-8B | 1 | 1.68×, 2.83 | 1.88×, 3.26 | 4.03×, 5.48 |

  The best cell is 6.09× on MATH-500 (Qwen3-4B, temperature 0). MT-Bench
  is the worst, 2.47–2.85×. EAGLE-3 uses 7 draft steps and top-k 10 with
  tree size 16 or 60. Its Qwen3 checkpoints are AngelSlim's
- **Reasoning models** (Table 2, thinking on, GPQA, MATH-500, AIME25):
  4.2–4.6× at temperature 0 and 3.6–4.0× at temperature 1, τ 4.7–5.8.
  There is no EAGLE-3 arm and the generation cap is not stated
- **SGLang** (Table 3, one B200, FA4, Spec-v2 overlap): DFlash only, against
  plain decoding. At concurrency 1 → 32: Qwen3-4B MATH-500 4.8× → 2.9×,
  Qwen3-8B MATH-500 5.1× → 2.8×, HumanEval 4.2× → 2.4×, Qwen3-Coder-30B-A3B
  roughly flat at 2.3–3.5×. Temperature not stated
- **Matched training data** (Table 5): LLaMA-3.1-8B-Instruct, DFlash
  trained on the UltraChat and ShareGPT data EAGLE-3 used, against the
  official EAGLE-3 checkpoint. SGLang Spec-v1 (no overlap, which EAGLE-3's
  trees need), one B200, block 10, tree 10 or 60:

  | task | conc. 1 | conc. 8 | conc. 32 | τ |
  |---|---|---|---|---|
  | GSM8K, EAGLE-3 (10 / 60) | 1.6× / 1.9× | 1.4× / 1.3× | 1.0× / 0.6× | 3.49 / 4.55 |
  | GSM8K, DFlash | 2.4× | 2.1× | 1.6× | 4.32 |
  | HumanEval, EAGLE-3 (10 / 60) | 2.0× / 2.0× | 1.8× / 1.3× | 1.2× / 0.6× | 3.62 / 4.65 |
  | HumanEval, DFlash | 2.8× | 2.5× | 1.8× | 4.91 |
  | Alpaca, EAGLE-3 (10 / 60) | 1.5× / 1.8× | 1.4× / 1.2× | 0.9× / 0.5× | 3.11 / 4.07 |
  | Alpaca, DFlash | 2.2× | 1.8× | 1.4× | 3.73 |

- **Conditioning and drafting mode** (Table 9, Qwen3-4B, 5-layer drafters,
  block 8; τ / speedup on GSM8K, HumanEval, MT-Bench):
  - autoregressive, input fusion (EAGLE-3-5L): 4.2 / 2.1×, 4.3 / 2.2×,
    3.1 / 1.4×
  - autoregressive, KV injection (DFlash-AR): 4.8 / 2.4×, 4.6 / 2.3×,
    3.4 / 1.5×
  - block diffusion, input fusion: 3.5 / 2.9×, 3.5 / 2.9×, 2.6 / 2.0×
  - block diffusion, KV injection (DFlash): 4.2 / 3.3×, 4.0 / 3.2×,
    3.0 / 2.2×
- **No target features** (Table 10, 5-layer drafter): 2.83× / τ 3.38 on
  GSM8K, 3.73× / 4.61 on MATH-500 at temperature 0. Target and data not
  stated
- **Draft depth** (Table 6, block 16, 100K samples): 3, 5 and 8 layers give
  MATH-500 τ 5.64, 5.99, 6.33 and speedup 4.69×, 4.71×, 4.64×. The paper
  picks 5 for the best average speedup. The spread is within 1.5%
- **Target features** (Table 7, 3-layer drafter): 3 against 5 layers of
  target features, MATH-500 τ 5.38 → 5.64, 4.49× → 4.69×. Storage for
  offline training grows linearly with the count
- **Block size** (Table 8, 8-layer drafters): train 16 / test 16 gives
  MATH-500 τ 6.33. Train 8 / test 8 gives 5.21. Train 16 / test 8 gives
  5.09, and train 8 / test 16 gives 5.02. The block-8 model accepts the
  whole block 35.7% of the time on MATH-500
- **Anchor sampling** (Table 13, 3-layer, 100K): standard block masking
  against sampled anchors. MATH-500 τ 4.94 → 5.64 and 4.13× → 4.69×,
  HumanEval 3.86 → 4.61, MT-Bench 2.80 → 3.18
- **Long context** (Table 4, Qwen3.5-27B drafter, τ only): the base
  drafter's τ on HotpotQA falls from 4.91 at 1K to 3.61 at 16K, and on
  GovReport from 4.53 to 2.09 at 32K. After 3 epochs on 1.6K LongAlign
  samples it is 6.05 at 16K and 3.56 at 32K. No speedup is reported
- **More models** (Table 11, SGLang, concurrency 8): against native MTP on
  Qwen3.5-4B, 9B and 35B-A3B, τ 5.2–7.1 against 5.4–7.9 and speedup
  1.2–1.7× against 1.7–3.5×. GPT-OSS-120B 1.3–1.7×, Qwen3-Coder-Next
  1.2–1.9×
- **vLLM** (Table 12, Qwen3.5-9B): 4.0×, 4.6× and 3.0× at concurrency 1
  on MATH-500, HumanEval and MT-Bench, falling to 1.9×, 2.1× and 1.3× at 32
- **Memory** (A.3): the fusion projection for Qwen3.5-35B-A3B is about 42
  MB in BF16. Draft-time activations at block 16 are under 400 KB

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Drafting a block in one parallel pass gives a higher end-to-end speedup than drafting it autoregressively, even at lower acceptance | moderate | Table 9: same size, data and conditioning, AR against diffusion, 2.4× → 3.3× on GSM8K at τ 4.8 → 4.2. One target, block 8, single runs |
| C2 | Injecting target features into every draft layer's keys and values beats feeding them in once at the input | moderate | Table 9, both drafting modes, three tasks: τ +0.3 to +0.7. Single runs at 100K-scale data on one target |
| C3 | DFlash is about 2.5× faster than EAGLE-3 | weak as stated | Table 1, but against third-party 1-layer checkpoints with undescribed training data, in the Transformers backend. Matched data in SGLang (Table 5) gives 1.2–1.6× |
| C4 | DFlash achieves higher acceptance than EAGLE-3 | mixed | True in Table 1. In Table 5, EAGLE-3-60's τ is higher on GSM8K and Alpaca |
| C5 | The acceleration is lossless | asserted | §1, §6. Verification by the target is invoked. The acceptance rule and the drafting rule at temperature 1 are not given, and no output-quality check is reported |
| C6 | Acceptance length scales with draft depth under KV injection | weak | Table 6: τ 5.64 → 5.99 → 6.33 for 3, 5, 8 layers on MATH-500. Speedup does not move. The "dilution" mechanism is not measured |
| C7 | Conditioning on target features is what makes a small diffusion drafter work | weak | Table 10 against Table 1: τ about 3.4 against 6.5 on GSM8K, but the target and training data of the Table 10 drafter are unstated |
| C8 | Speedups survive serving load | moderate | Tables 3, 5, 12: every DFlash cell is above 1× to concurrency 32, at about half the concurrency-1 figure. EAGLE-3-60 falls below 1× at 16 |
| C9 | Sampled anchors and the decaying loss weight improve training | moderate for anchors, weak for the decay | Table 13 for anchors. Figure 5, a single curve pair, for the decay |
| C10 | Autoregressive drafting "effectively caps achievable speedups at approximately 2−3×" | unsupported | §1, with no citation. The record's EAGLE-3 reading ([NOTE-163](NOTE-163.md)) has up to 6.5× in EAGLE-3's own setup. This paper's own autoregressive runs top out at 2.27× (Table 1) and 2.4× (Table 9), in its own setups |

## Method

**Inference.** The target prefills the prompt and emits the first token.
Hidden states from 5 target layers are concatenated and projected,
Ht = RMSNorm(Wc [H(l1); …; H(l5)]), and cached. Each draft cycle takes the
last verified token as a clean anchor, appends block − 1 mask tokens, and
runs the drafter once. In layer i, queries come from the draft tokens only.
Keys and values are the concatenation [W_K Ht; W_K Hd] and [W_V Ht; W_V Hd]
(A.3), so the target context enters as extra attention entries in every
layer and the block attends bidirectionally within itself. The shared,
frozen LM head turns the outputs into tokens. The target verifies the block
in one pass and contributes a bonus token, which anchors the next block.

**Training.** Each sequence is a prompt with a target-generated response.
The target runs once over it to produce the features. 512 anchors are
sampled in the response. Each anchor opens a block in which all later
positions are masked. All blocks are packed into one sequence with a
FlexAttention mask: bidirectional within a block, open to that block's
target context, closed between blocks. The loss is cross-entropy against
the response tokens, with weight exp(−(k−1)/γ) at block position k, and γ
set to 7, 5 or 4 for block 16, 10 or 8. Only the draft layers train.
Features can be computed online or cached offline. The fixed anchor count
keeps long-sequence training bounded, which the paper contrasts with
EAGLE-3's training-time test.

## Concepts

- **Block diffusion** — here, filling a block of masked positions in one
  forward pass, conditioned on a clean prefix. DFlash uses a single
  denoising step. The paper's block-diffusion lineage (Arriola et al.,
  Fast-dLLM v2, SDAR) uses iterative steps
- **KV injection** — target features projected into each draft layer's
  keys and values and cached there, as against *input fusion*, mixing
  them into the draft's input embedding once
- **Anchor** — a clean response token that opens a training block. It
  stands in for the verified bonus token at inference
- **Acceptance length τ** — tokens produced per draft-verify cycle,
  bonus token included, τ ∈ [1, γ + 1]
- **γ** — used twice. In §3 it is the number of draft tokens. In Eq. 4 it
  is the loss-decay constant

## Connections

The verification framework is speculative decoding ([LIT-376](../literature.d/LIT-376.md), and [LIT-375](../literature.d/LIT-375.md)
for sampling), which the paper cites through Leviathan et al. and relies on
for its "lossless" claim. The conditioning comes from the EAGLE line, and
EAGLE-3 ([LIT-185](../literature.d/LIT-185.md), read as [NOTE-163](NOTE-163.md)) is the only method compared: DFlash
keeps its multi-layer feature fusion and direct token prediction, moves the
fusion from the input into every layer's keys and values, and replaces
training-time test with anchor sampling. Medusa ([LIT-tmpjf0g5](../literature.d/LIT-tmpjf0g5.md)), EAGLE-1 ([LIT-tmpxdztf](../literature.d/LIT-tmpxdztf.md)) and EAGLE-2 ([LIT-tmptzjb3](../literature.d/LIT-tmptzjb3.md)) are cited and not compared. The diffusion side cites LLaDA ([LIT-217](../literature.d/LIT-217.md)) as the
first diffusion LM at scale, and block diffusion ([LIT-tmpyzx4l](../literature.d/LIT-tmpyzx4l.md)), Fast-dLLM v2 and SDAR as its precedents; the last two are not in the record. The targets are Qwen3 ([LIT-182](../literature.d/LIT-182.md)), Qwen3.5, LLaMA-3.1 and
GPT-OSS.

The sibling diffusion-drafter papers being filed alongside this one are
named by arXiv id. DiffuSpec (2510.02358) and SpecDiff-2 (2511.00606) are
dismissed for 7B drafters, and TiDAR (2511.08923) because "final generation
quality is not yet lossless". None of them is compared, "due to lack of
open-source implementation". PARD and Samragh et al.'s "Your LLM knows the
future" (arXiv 2507.11851), the source of the claim that target hidden
states encode future tokens, are not in the record. Gemma 4's drafter
([LIT-tmp6ag2m](../literature.d/LIT-tmp6ag2m.md), [NOTE-tmp0u60d](NOTE-tmp0u60d.md)) is a nearby design: it is autoregressive but
cross-attends to the target's cached keys and values, much as DFlash's
layers attend to injected target features. DeepSeek-V4.1-Flash
([LIT-tmpqqtcd](../literature.d/LIT-tmpqqtcd.md)) ships a separately trained block drafter, DSpark (arXiv
2607.05147), which is not in the record and whose relation to DFlash this
reading could not check.

## Recommendations

- **R1** — When the target's hidden states are available, draft with a
  small block-parallel model that fills the whole draft in one forward
  pass, rather than an autoregressive drafter. *Topic:* inference.
  *Status:* experimental. *Strength:* moderate (C1, and C3 as corrected).
  *Applies when:* a white-box target and a drafter you train per target.
  The matched gain over EAGLE-3 is 1.2–1.6×, not 2.5×
- **R2** — Condition every draft layer on the target's multi-layer
  features through extra keys and values, not only at the input.
  *Strength:* moderate (C2). One target, small-data drafters
- **R3** — Train a block drafter on blocks opened at randomly sampled
  anchors, so each block starts from a clean token as it will at
  inference. *Strength:* moderate (Table 13, one target, single run)
- **R4** — Train the drafter at the largest block you might serve and
  shrink the block at high load. *Strength:* weak. Table 8 shows the
  shrink costs little in τ. The schedule itself is left to future work
- **R5** — Report the speculative baseline's training data, depth and
  serving backend alongside the speedup ratio. *Strength:* not from this
  paper. It is what C3 lacks

## Bearing on the record

**[SOTA-227](../practices.d/SOTA-227.md) (decode with a draft model and an accept-reject rule).** Use,
not evidence for the rule itself, and two additions to the practice. First,
its step 1 says to draft "by running the small model autoregressively",
and its walltime formula charges γ·c for drafting. DFlash is a drafter
that pays c once per block (Eq. 3, Figure 3), and Table 9 shows that this
alone is worth 1.4× at fixed conditioning. Second, the practice says the
throughput crossover is unmeasured beyond EAGLE-3's +40% at batch 64
([LIT-185](../literature.d/LIT-185.md)). Table 5 measures it: in SGLang without scheduling overlap,
EAGLE-3 with a 60-node tree is slower than plain decoding at concurrency 16
(0.8–0.9×) and 32 (0.5–0.6×). Its 10-node tree holds 0.9–1.5× there, and
DFlash 1.4–2.1×. The sign depends on how many tokens each cycle verifies, which
supports the practice's "measure it rather than assuming its sign". The
losslessness this paper claims is the practice's guarantee, inherited. The
paper never states the rule it uses under sampling, so it is not
independent evidence for the guarantee.

**[SOTA-229](../practices.d/SOTA-229.md) (scale the draft's training data).** Partial support and one
scope correction. DFlash keeps two of the practice's three prescriptions,
direct token prediction and multi-depth fusion, and Table 7 is a small
controlled point for the second: five target layers beat three. It drops
the third, training-time test, which the practice calls "not optional once
the feature loss is gone", because a single-pass drafter has no step two to
collapse. The anchor sampling of Table 13 does the corresponding job of
matching training to inference. So "not optional" holds for multi-step
drafters, and this paper is the counterexample for a parallel one. It does
not test data scaling. Its ablation drafters see 100K samples and its main
drafters 800K, but the ablation target is not named, so the gap between
Table 6's τ 5.99 and Table 1's 7.84–7.87 on MATH-500 is not a scaling
measurement.

**[SOTA-162](../practices.d/SOTA-162.md) (MTP heads, drafts as a by-product).** A weak counterpoint to
"a draft model you did not have to train separately". On three Qwen3.5
models (Table 11), the native MTP heads reach similar τ to DFlash's
separately trained drafter (5.2–7.1 against 5.4–7.9) and roughly half its
speedup (1.2–1.7× against 1.7–3.5×). The MTP setup (draft length, scheduling) is not described, and a
τ near DFlash's with half the speedup needs that explanation. This is
evidence only that a drafter trained after the fact can beat the shipped
heads on speed. It is not about MTP as a training objective.

**[SOTA-157](../practices.d/SOTA-157.md) (train the language model as masked diffusion) and [LIT-217](../literature.d/LIT-217.md)
(LLaDA).** No evidence either way. The paper's premise is the opposite
role for diffusion: diffusion models "typically underperform" as
generators (§1, cited, not measured), so it confines them to drafting. It
trains no standalone diffusion LM.

**[LIT-185](../literature.d/LIT-185.md) and [NOTE-163](NOTE-163.md) (EAGLE-3).** [NOTE-163](NOTE-163.md) records up to 6.5× for
EAGLE-3 in its own setup. Here, with third-party Qwen3 checkpoints in the
Transformers backend, EAGLE-3 reaches at most 2.27×, and the paper's §1
says autoregressive drafting caps at "approximately 2−3×". That cap is not
shown here. It comes from this paper's own runs of EAGLE-3 in one backend.

**No theory in the record is touched.** The paper's explanation for KV
injection, that input-fused features are "diluted" with depth, is a
hypothesis that no experiment measures.

## Limitations

- Single runs throughout, with no variance. Several ablation differences
  are smaller than run-to-run noise would plausibly be, such as Table 6's
  4.64–4.71×
- The headline EAGLE-3 comparison is unmatched in drafter depth (1 against
  5 layers), training data (undescribed third-party checkpoints against
  800K target-regenerated samples) and backend suitability. The matched
  comparison is one target, three tasks, block 10
- The drafter's parameter count and training compute are not reported
- "Lossless" is asserted. There is no acceptance rule for temperature 1, no
  account of how draft tokens are drawn, and no quality comparison
- Batch size is unstated for the Transformers tables. Temperature is
  unstated for the SGLang and vLLM tables
- The target model is unstated for Tables 6, 7, 8, 10 and 13
- Table 1 caps generation at 2,048 tokens. Acceptance falls beyond 4K
  without long-context fine-tuning (Table 4), and the long-context table
  reports τ only
- Weakest on chat. MT-Bench is 2.5–2.9× in Table 1 and 1.3× at
  concurrency 32 in vLLM. GPT-OSS-120B gets 1.3–1.7×
- Of this note: Figures 3 and 5 were not inspected. v1 was not compared
  with v2

## Open questions

- Against an EAGLE-3 trained by the same group on the same 800K
  target-regenerated samples, at five layers, in SGLang: how much of the
  4.9× remains? Table 9's EAGLE-3-5L at 100K samples is the nearest arm
- What is the acceptance rule at temperature 1, and is the sampled output
  distributed as the target's? A distributional or downstream-quality
  check would settle it
- Why does a native MTP head with τ near DFlash's give half the speedup
  (Table 11)?
- Does multi-step denoising, or a draft tree over the block's marginals,
  raise τ enough to pay for itself? The paper drafts once and linearly
- Does the speedup hold beyond 2,048 generated tokens at temperature 1,
  where reasoning models spend most of their decode?
