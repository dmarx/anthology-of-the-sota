---
status: 'Read'
paper: 'LIT-tmpjf0g5'
title: 'Medusa: Simple LLM Inference Acceleration Framework with Multiple Decoding Heads'
version: 1
date: '2026-12-09'
summary: >-
  K one-layer heads on the target's last hidden state each guess one
  future position, and a 64-node tree of their top guesses is verified in
  one pass. At batch 1 against the default Hugging Face implementation:
  frozen-backbone heads 2.18× (Vicuna-7B) and 2.33× (13B), jointly trained
  heads 2.35–2.83× on four 7B–33B chat models. Single runs, quality from
  one GPT-4-judged MT-Bench average, the headline's temperature and
  acceptance rule unstated, batch above 1 only simulated. Read in full at
  arXiv v3, appendix included.
---
<!-- inactive-ok-file: SOTA-157, SOTA-229, SOTA-tmpo8yhr — Proposed; cited as related work, its status noted where it bears -->

# NOTE-tmp0b84m: Medusa: Simple LLM Inference Acceleration Framework with Multiple Decoding Heads

Read in full from the arXiv v3 PDF (14 June 2024, the ICML 2024 version)
as extracted text: four sections, the impact statement, references and
Appendices A to G. The plots in Figures 3, 4, 5, 7 and 8 were not
inspected; the bar labels in Figures 3 and 8 survived extraction and are
recorded below, the scatter points of Figures 4, 5 and 7 did not. Figure 6
(the 64-node tree) and Figures 9 to 23 (rooflines and simulations) are
recorded as the text describes them. Tables 1 to 8 survived extraction.

## Contribution

Speculative decoding without a separate draft model. Extra decoding heads
on the target's last hidden state guess several future tokens in the same
forward pass that produces the next one, so drafting costs no extra
serial pass and nothing has to be served beside the target. A tree of the
heads' top guesses is verified at once under a tree attention mask. The
paper adds a fine-tuning recipe that trains the heads and the backbone
together without degrading it, a self-distillation recipe for targets
whose training data is unavailable, and a lossy acceptance rule.

## Key insight

**The target's last hidden state already holds a usable guess at several
tokens ahead, and a tree turns a weak guess into many chances.** One head
per future position, each reading the same h_t, gives low accuracy deep
in the draft. Taking each head's top few guesses and checking every
combination in one pass raises the chance that some path survives, and
the pass costs little more than a single decoding step because decoding
is memory-bound. Table 3 puts most of the gain in the tree and its
pruning (1.5× to 2.2×) rather than in the heads.

## Assumptions

- Batch size 1, "representative of the use case where LLMs are locally
  hosted for personal use" (§1). Everything measured is at batch 1
- Targets: Vicuna-7B and 13B v1.5 (Llama-2, ShareGPT, 4096 context),
  Vicuna-33B (an experimental model trained on private data) and
  Zephyr-7B (SFT plus alignment)
- A training set that matches the target's output distribution, such as
  its own SFT data. Where there is none, self-distillation (§2.3.2)
- Heads: five, each W2·SiLU(W1·h_t) + h_t with W1 ∈ R^{d×d} set to zero
  and W2 ∈ R^{d×V} copied from the LM head, so every head starts as the
  next-token head. Loss weight λ_k = 0.8^k (Appendix B.2)
- Training: Axolotl, 8-bit AdamW, cosine schedule. Medusa-1 on 7B and
  13B: 2 epochs of ShareGPT, global batch 64, heads at learning rate
  2e−3, 4-bit backbone. Medusa-2: QLoRA rank 32, α 16, on all linear
  layers including the LM head, backbone at 5e−4, λ0 = 0.2, initialised
  from Medusa-1 (Appendix B.3). For Vicuna-33B and Zephyr-7B, Medusa-2 in
  one stage with λ0 = 0.01 ramped by a sine schedule, sequence length
  2048, batch 128 (§3.2, Appendix B.4)
- Baseline: "the default Huggingface implementation" (§3.1). No
  optimised serving engine, no CUDA graphs stated
- Not stated for the headline numbers: GPU, sampling temperature, and
  whether typical acceptance, rejection sampling or greedy verification
  was used
- One run per configuration. No seeds, error bars or repeated quality
  judgements

## Key results

- **Medusa-1 vs Medusa-2** (Figure 3a, MT-Bench, batch 1): Vicuna-7B
  2.18× and 2.83×, Vicuna-13B 2.33× and 2.83×
- **Per category** (Figure 3b, Medusa-2 Vicuna-7B): 2.58× to 3.62×.
  Extraction 3.62×, coding 3.29×. The category labels are garbled in
  extraction; the paper's text names these two
- **Medusa-2 across models** (Table 1): tokens per step 3.47, 3.14, 3.51
  and 3.01 for Vicuna-7B, Zephyr-7B, Vicuna-13B and Vicuna-33B. Per-step
  cost 1.22, 1.18, 1.23 and 1.27 times a plain decoding step. Speedup
  2.83, 2.66, 2.83 and 2.35. Speedup is tokens per step divided by step
  cost (Appendix B.1), and the rows agree (3.47 / 1.22 = 2.84). MT-Bench
  change from the original: +0.01, −0.07, −0.14, +0.05
- **Speculative decoding baseline** (Table 1, Appendix D, Figure 7):
  1.47×, 1.56× and 1.60× on Vicuna-7B, 13B and 33B with off-the-shelf
  drafters (Llama-68M at γ = 4 and 3, Tiny-Vicuna-1B at γ = 3), the best
  of four drafters and a γ sweep, with torch.compile on the drafter. The
  drafters are not trained or distilled for the targets
- **Training recipe** (Table 2, Vicuna-7B MT-Bench): baseline 6.17,
  backbone and heads fine-tuned together without the recipe 5.925,
  Medusa-1 6.23, Medusa-2 6.18. Medusa-1's +0.06 over the baseline is
  noise or a sign that verification was not exact; the paper does not say
- **What each part buys** (Table 3, setting not stated): heads alone
  ∼1.5×, plus a Cartesian-product tree ∼1.9×, plus the pruned tree ∼2.2×,
  plus Medusa-2 ∼2.8×
- **Tree size** (§3.3.1, Figure 4, Medusa-2 Vicuna-7B, writing and
  roleplay): the pruned 64-node tree accepts more per step than random
  dense trees of 256 nodes. Acceptance grows roughly logarithmically
  with tree size and speed falls as the tree grows. Values plotted only
- **Typical acceptance** (§3.3.2, Figure 5, Medusa-2 Vicuna-7B, writing
  and roleplay, temperature 0.7, ε 0.01 to 0.25): higher ε, higher
  quality, lower acceptance; random sampling scores above greedy on these
  categories, and typical acceptance approaches random sampling as ε
  rises. Values plotted only, on a quality axis of about 7.0 to 7.6
- **AlpacaEval** (Appendix F, Table 4, Medusa-2): 2.88× (Vicuna-7B, 37.07
  → 106.76 tokens/s), 3.16× (13B, 29.01 → 91.54), 2.26× (33B, 17.87 →
  40.43), 2.91× (Zephyr-7B, 34.21 → 99.50). The tree was pruned on
  AlpacaEval statistics (Appendix C)
- **Batch above 1** (Appendix G.3, simulated): a latency model for one
  Llama-7B block on A100, with tokens per step set to 0.477·log(number of
  candidates) from Figure 4a and verification cost omitted. Speedup peaks
  near 64 candidates; at sequence length 1024 it falls once the batch
  exceeds 32 and "may even have a negative effect". Longer sequences
  lower the speedup through attention cost
- **Rooflines** (Appendix G.1–G.2, measured per operator, Llama-33B on
  A100-80GB-PCIe): at batch 16 and sequence 1024, 64 candidates raise
  attention throughput 44× and operational intensity 41× over one-token
  decoding (Table 6: 54.8 against 1.24 TFLOP/s). The MLP layers reach
  about 220–245 TFLOP/s, near compute-bound, from batch 8 with 32
  candidates and beyond (Table 8)

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Heads on a frozen target, trained for hours, give over 2× wall-clock at batch 1 | moderate | Figure 3a: 2.18× and 2.33× on two Vicunas, single runs, against the default Hugging Face implementation, hardware unstated |
| C2 | Medusa-1 is lossless | moderate, conditional | Holds by construction only with the accept-reject rule or greedy decoding. The acceptance rule behind C1 is not stated. How rejection sampling runs over a tree of candidates is not described |
| C3 | Training the backbone with the heads (Medusa-2) raises the speedup without hurting quality | moderate for speed, weak for quality | Table 1, Table 2: 2.18× → 2.83× at 7B. Quality from one GPT-4-judged MT-Bench average per model, differences of −0.14 to +0.05, no variance |
| C4 | Without the Medusa-2 recipe, joint training degrades the model | weak | Table 2: 6.17 → 5.925, one run. The three parts of the recipe are not ablated apart |
| C5 | A tree, pruned by measured per-head accuracy, is the main source of the gain | moderate | Table 3 (approximate, setting unstated) and Figure 4 (64 pruned nodes beat 256 dense). Only plotted values |
| C6 | Typical acceptance gives a better speedup "while maintaining a similar generation quality" | weak | Figure 5: one model, two MT-Bench categories, one temperature, plotted only. No quality measure beyond the judged score |
| C7 | Medusa beats speculative decoding | weak | Table 1: 2.35–2.83× against 1.47–1.60×, but the drafters were untrained for the targets and Medusa-2 changes the target |
| C8 | Self-distillation lets Medusa-2 train on targets with no public data | moderate | §3.2, Table 1: Zephyr-7B 2.66×, Vicuna-33B 2.35×, quality within 0.07 by judged average. The KL-to-original backbone loss is argued from one observation, not ablated |
| C9 | Five heads are "sufficient at most" | unsupported | §2.2.3: "Empirically, we found". No experiment shown; the pruned tree uses four |
| C10 | The ideas generalise to batch above 1 | weak | Appendix G: per-operator measurement plus a simulation that predicts a loss above batch 32. Engine support is cited, which is adoption |

## Method

1. **Heads.** For K = 5 heads, p_t^(k) = softmax(W2^(k)·(SiLU(W1^(k)·h_t)
   + h_t)), predicting the token at t+k+1 from the last hidden state h_t.
   The target's LM head gives t+1
2. **Candidates.** Take each head's top-s_k tokens. The Cartesian product
   of those lists gives a tree with s_k branches at depth k
3. **Pruned tree** (§2.3.3, Appendix C). On a calibration set, measure
   a_k^(i), the accuracy of head k's i-th guess. Assuming independence, a
   path's chance is the product of its nodes' accuracies, and the
   expected acceptance length is the sum over all nodes. Add nodes
   greedily by highest accuracy until the budget (64 nodes, depth 4) is
   reached
4. **Verify.** One target pass over all tree nodes, with an attention
   mask that lets each node see only its ancestors and position indices
   set by depth. The target's logits at each node both check the draft
   and feed the heads for the next step
5. **Accept.** Either the rejection rule of [LIT-376](../literature.d/LIT-376.md) and [LIT-375](../literature.d/LIT-375.md), or typical
   acceptance: take the greedy first token unconditionally, then accept a
   drafted token x when p_original(x | prefix) > min(ε, δ·exp(−H(p_original(·|prefix)))).
   Keep the longest accepted prefix across all candidates
6. **Train.** Medusa-1: L = Σ_k −λ_k log p_t^(k)(y_{t+k+1}), backbone
   frozen. Medusa-2: L_LM + λ0·L_Medusa-1 with heads trained first,
   different learning rates, and λ0 warmed up. With self-distilled data,
   L_LM becomes KL(p_original || p) with the original obtained by
   switching the LoRA off

## Concepts

- **Acceleration rate** — mean tokens accepted per decoding step; 1.0 for
  plain decoding (Appendix B.1)
- **Overhead** — per-step latency of the Medusa model over the plain
  model's
- **Speedup** — wall-clock acceleration; equal to acceleration rate over
  overhead
- **Medusa-1 / Medusa-2** — heads trained on a frozen backbone, and heads
  trained jointly with the backbone
- **Typical acceptance** — the paper's acceptance rule, adapted from
  truncation sampling (Hewitt et al.): accept any drafted token the
  target does not find too improbable, with a threshold that loosens as
  the target's entropy rises
- **Sparse tree** — a tree of candidate continuations chosen node by node
  by measured head accuracy, as opposed to the full Cartesian product

## Connections

The loop is speculative decoding as [LIT-376](../literature.d/LIT-376.md) and [LIT-375](../literature.d/LIT-375.md) defined it, and
their rejection rule is Medusa's exact mode; their method with untrained
small drafters is its baseline. The heads come from Stern et al.'s
blockwise parallel decoding (2018), not in the record. Tree verification
is shared with SpecInfer and staged speculative decoding, which built
their trees bottom-up from draft models; neither is in the record.
Typical acceptance adapts the truncation sampling of Hewitt et al.
(2022), not in the record. Medusa-2 trains through QLoRA and LoRA, and
its warm-up follows Kumar et al. on feature distortion.

Gloeckle et al.'s multi-token prediction ([LIT-163](../literature.d/LIT-163.md)), filed as the source
of [SOTA-162](../practices.d/SOTA-162.md), trains independent heads on a shared trunk during
pretraining. Medusa trains the same shape of heads after the fact, on one
GPU. Later drafters in the record are measured against Medusa or name it.
EAGLE-3 ([LIT-185](../literature.d/LIT-185.md)) descends from EAGLE, which arXiv 2401.15077 (filed
concurrently) proposes and compares with Medusa. DiffuSpec
([LIT-tmpjs8q8](../literature.d/LIT-tmpjs8q8.md)) quotes Medusa's 2.02× on Vicuna-33B as a published number,
which is not the 2.35× in this paper's Table 1, and on a different target
from its own. SpecDiff ([LIT-tmpltvjx](../literature.d/LIT-tmpltvjx.md)), DFlash ([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md)) and TiDAR
([LIT-tmps4rqw](../literature.d/LIT-tmps4rqw.md)) cite Medusa and do not run it, and SpecDiff-2
([LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md)) and [LIT-tmpu956o](../literature.d/LIT-tmpu956o.md) compare no Medusa-style drafter.

## Recommendations

- **R1** — To speed up batch-1 decoding of a model you can fine-tune, add
  one-layer heads on its last hidden state and verify a tree of their top
  guesses in one pass. *Topic:* inference-optimization. *Status:*
  experimental. *Strength:* moderate (C1, C5). *Applies when:* batch 1,
  you control the serving code, and a matching training set or
  self-distilled one is available
- **R2** — Choose the verification tree by measured per-head accuracy
  under a node budget, rather than as a full Cartesian product.
  *Strength:* moderate (C5), plotted values only
- **R3** — When training heads on generated data together with the
  backbone, train the backbone against the original model's distribution
  (KL), not the generated tokens. *Strength:* weak (C8, one observation)
- **R4** — Do not call a typical-acceptance deployment lossless, and
  measure quality at the temperature you serve at. *Strength:* follows
  from the rule's definition; the paper's quality measurement is one
  judged score on two categories (C6)

## Bearing on the record

**[SOTA-227](../practices.d/SOTA-227.md) (draft and accept-reject): evidence, with two additions.** The
practice admits "any model that exposes logits over the same vocabulary"
as the draft, and Medusa's heads qualify; Medusa-1 under the reused rule
is an instance. Two of its conditions want this paper. "Lossy
relaxations exist, and are a different practice" cites only
[LIT-tmpu956o](../literature.d/LIT-tmpu956o.md); typical acceptance is the relaxation that shipped widely,
and it fixes the first token to the greedy choice, so at any temperature
above 0 it is not the target's sampler. And "Count target evaluations
only where a verify pass costs one decoding step" now has a measured
batch-1 figure: verifying a 64-node tree cost 1.18–1.27× a decoding step
at 7B–33B (Table 1). The practice's "Acceptance ... drifts" condition says
neither of its sources addresses keeping a drafter matched to the target.
Medusa's self-distillation addresses the training-time half: regenerate
the training data with the target.

**[SOTA-229](../practices.d/SOTA-229.md) (scale the drafter's data): contradicts one sentence, no
bearing on the claim.** The practice says the top-layer feature is
information-equivalent to the next token's logits and "predicting the
next-next token from it is asking for information it provably does not
carry". Medusa-1's heads read nothing but the frozen top-layer state and
still guess positions t+2 onwards well enough for 2.18–2.33× wall-clock
with a tree. Medusa-1's tokens per step are not reported; at the
1.2× step cost Table 1 measures for Medusa-2's same tree, 2.18× would
mean about 2.6 tokens per step, by the record's arithmetic. Information-equivalence to the
logits does not make the feature empty about later tokens; the logit
vector is itself a rich summary. [NOTE-163](NOTE-163.md) says only that it makes the
prediction "hard", which Medusa is consistent with. On the data-scaling
claim Medusa has nothing: it trains on 60k–100k conversations and varies
no data volume. It does not predict features, so it is not the EAGLE-1
objective the practice diagnoses either. Medusa-2's gain from adapting
the backbone (2.18× → 2.83× at 7B) is consistent with the practice's
reading that a frozen top layer is the limit, but it buys that gain by
changing the target, which [SOTA-229](../practices.d/SOTA-229.md)'s drafters do not.

**[SOTA-162](../practices.d/SOTA-162.md) (MTP heads, drafts as a by-product): evidence that weakens the
inference motive.** The practice's "the extra heads are a draft model you
did not have to train separately" presents the draft as something MTP
pretraining gives for free. Medusa shows the same kind of heads can be
added after the fact, to a frozen target, in about 5 GPU-hours, for
2.18–2.33× at batch 1. So the inference benefit alone does not argue for
MTP in pretraining; what pretraining could add is better heads, and no
paper in the record compares pretrained MTP heads with post-hoc heads on
one target. Medusa-2 is a partial answer from the other side: letting the
backbone adapt to the heads raises the speedup to 2.83×, at the cost of
changing the model and with a recipe whose omission cost 0.25 MT-Bench
points.

**[SOTA-tmpo8yhr](../practices.d/SOTA-tmpo8yhr.md) (one-pass diffusion drafter): its mechanism predates it.**
The practice's "Why" is that "the drafting cost stops depending on the
draft length" because the drafter fills the block in one pass. Medusa did
that in 2024, conditioned on the target's hidden state, with zero extra
passes: the heads ride on the target's own verification pass. What the
diffusion drafters add over Medusa is that tokens in a block are drafted
jointly rather than independently, and from several layers rather than
the last. The practice's controlled evidence ([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md), Table 9)
compares block diffusion against autoregressive drafting, not against
independent one-pass heads, so it does not show that the diffusion part
beats Medusa at matched size and data. None of the diffusion papers runs
Medusa. Its `promote_when` asks for a comparison with an autoregressive
drafter; a comparison with Medusa-style heads is the other one missing.

**[SOTA-157](../practices.d/SOTA-157.md) (masked diffusion LM): no bearing.**

**Adoption.** TensorRT-LLM and TGI support Medusa by the paper's own
account (§4), which is adoption, not a measurement at batch above 1
([DP-005](../../docs/design-principles.md#dp-5)).

## Limitations

- Single runs throughout, and quality is one GPT-4-judged MT-Bench
  average per model
- The headline numbers do not state the GPU, the temperature or the
  acceptance rule, so whether they are lossless is unknown
- Baseline is the default Hugging Face implementation, not an optimised
  engine; speedups against an engine with CUDA graphs and fused kernels
  may differ
- The speculative-decoding baseline uses untrained off-the-shelf drafters
  and is not matched in training data or cost
- Batch above 1 is a simulation built on a log fit of one plot, with
  verification cost omitted, and it predicts the method's gain disappears
  past batch 32
- The tree is pruned on AlpacaEval and the appendix then reports
  AlpacaEval speedups
- Table 3's breakdown is approximate and gives no model or setting
- The three parts of the Medusa-2 recipe, the number of heads and the
  loss weights are not ablated
- How rejection sampling is applied over a tree of candidates is not
  described
- Figure 8's caption calls Vicuna-13B self-distilled; §3.1 says it was
  trained on ShareGPT
- Of this note: the scatter plots of Figures 4, 5 and 7 were not read, so
  typical acceptance and tree size are recorded only as the text
  describes them

## Open questions

- Which acceptance rule and temperature produced Figure 3 and Table 1, and
  does Medusa-1 keep 2.18× under exact rejection sampling at
  temperature 1?
- Do pretrained MTP heads ([LIT-163](../literature.d/LIT-163.md)) draft better than post-hoc Medusa
  heads on the same target?
- At matched size, data and conditioning, does a one-pass diffusion
  drafter beat independent one-pass heads?
- What is the measured speedup at batch 8, 32 and 64 in a serving engine?
