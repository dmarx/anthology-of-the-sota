---
status: Active
title: 'The Unreasonable Ineffectiveness of the Deeper Layers'
version: 1
tags:
- inference-optimization
- model-architecture
- analysis-and-evaluation
- adaptation-and-tuning
- capability-thresholds
date: '2026-12-09'
published: '2024-03-26'
arxiv: '2403.17887'
first_author: 'Gromov'
keywords:
- 'layer-pruning'
- 'depth-pruning'
- 'angular-distance'
- 'representation-similarity'
- 'healing'
- 'qlora'
- 'knowledge-storage'
- 'phase-transition'
implementations: []
summary: >-
  Gromov, Tirumala et al. (ICLR 2025), [ARXIV-2403.17887](https://arxiv.org/abs/2403.17887). Remove the
  contiguous block of n layers whose input and output are closest in angular
  distance, then "heal" with QLoRA on 164M or 328M tokens of C4. Seven
  open-weight models, 2.7B to 70B. MMLU and BoolQ hold until a
  family-dependent fraction of layers is gone, then fall to chance: about
  45–55% for Llama-2, 35% Mistral-7B, 25% Phi-2, 20% Qwen. Healed C4 loss
  rises from the first layer removed, and on Llama-2-70B GSM8K and HellaSwag
  fall from the first layer removed. One healing run per point, every value
  read from a plot, and no latency or memory measured.
---
<!-- inactive-ok-file: SOTA-190, SOTA-322, SOTA-tmpjhp18 — Proposed; cited as related work, its status noted where it bears -->

# LIT-tmpd6yvy: The Unreasonable Ineffectiveness of the Deeper Layers

Gromov, Tirumala, Shapourian, Glorioso and Roberts (2024), [ARXIV-2403.17887](https://arxiv.org/abs/2403.17887),
submitted 26 March 2024. v2 (3 March 2025) is the ICLR 2025 camera-ready,
and its arXiv comment says it adds "additional experiments in an extended
discussion", which is where the reasoning results sit. Meta FAIR, UMD,
Cisco, Zyphra, MIT. No code released.

## Key takeaways

- **The method** (§3.2, Figure 1). For a chosen n, compute the angular
  distance between the input to layer ℓ and the input to layer ℓ + n, on the
  final token of each sequence, averaged over 10k C4 validation samples
  (§4.3). Drop the n contiguous layers starting at the ℓ that minimizes it.
  Then, optionally, heal. Non-contiguous removal is argued against, not
  tried (A.1)
- **A simpler variant** (§4.4). Drop the n layers just before the final
  layer, without measuring anything, and heal. Healing is mandatory here
- **Healing** (§4, B.1). QLoRA ([LIT-378](LIT-378.md)): the pruned model quantized to 4
  bits, LoRA adapters on the feed-forward modules only, 5,000 steps at
  batch 16 on C4. That is 164M tokens at 2,048 context for models of 7B or
  less, and 328M at 4,096 for 13B and up. LoRA rank is 64 except
  Llama-2-7B (2), Mistral-7B (4) and Llama-2-70B (8). Peak learning rate is
  the model's pretraining peak where known, and 3e-5 and 3e-6 from sweeps
  for Llama-2-70B and Mistral-7B. Whether evaluation ran on the 4-bit base
  is not said
- **Models** (§4, B.1): Llama-2 7B, 13B and 70B (32, 40 and 80 layers),
  Qwen 7B and 14B (32, 40), Mistral-7B (32) and Phi-2 2.7B (32). All base
  models, none instruction-tuned
- **Evaluations** (§4, B.2, §5). MMLU, BoolQ (0-shot) and C4 validation
  loss on 60k fixed sequences, normalized by log V. Then, for Llama-2-70B
  only, CoT-MMLU, GSM8K (pass@1, one generation with CoT) and HellaSwag,
  all through the EleutherAI harness. The shot count for MMLU is stated
  both ways: "5-shot" in §4.1 and in Figures 2 and 10, "0 few-shot
  examples" in B.2
- **The QA transition** (§4.1, Figure 2). MMLU stays roughly flat, then
  drops to chance "at a pruning fraction around 45%-55% for models in the
  Llama-2 family, 35% for Mistral 7B, 25% for Phi-2, and 20% for models from
  the Qwen family". Read off the plot, healed Llama-2-70B holds about 0.68
  against 0.69 unpruned out to about 40% of its 80 layers. Llama-2-7B
  starts at about 0.42, only 17 points above chance, and its healed curve
  wanders between about 0.30 and 0.41 before it collapses. It sits below
  the unhealed curve over much of the range
- **Healing barely moves MMLU and does move BoolQ** (§4.1, B.2). The paper
  calls the MMLU effect "modest". BoolQ needs healing to keep a flat region
  at all. After collapse, healed BoolQ sits at about 0.62 and unhealed at
  about 0.38 (Figures 5 and 7, read off the plot). Those are BoolQ's
  constant-answer rates, not the 0.5 line the figures draw as random
- **The loss never plateaus** (§4.2, Figures 3 and 5). Unhealed, C4 loss
  reaches the uniform-guessing level at about the fraction where QA
  collapses. Healed, it rises "slowly and linearly" from the first layer
  removed. Read off Figure 5 for Llama-2-70B, healed loss goes from about
  1.8 nats unpruned to about 2.4 at 40% removed. The caption's
  "near-unpruned levels" is relative to the unhealed curve, which reaches
  about 10
- **Similarity locates the prunable block deep** (§4.3, Figure 4). Across
  the seven models the smallest distances are among the deeper layers. The
  blocks that include the final layer are at or near the maximum, so the
  final layer should never be dropped. The exceptions the paper names are
  Phi-2's last few layers, the largest blocks of Llama-2-7B, and "islands"
  of high similarity among Qwen's shallow layers, which it offers as the
  likely reason Qwen collapses at 20%
- **Similarity against the simple heuristic** (§4.4, Figure 5, Llama-2-70B
  only). Unhealed, the simple heuristic loses MMLU and BoolQ quickly and C4
  loss rises sharply. Healed, the two "are quite comparable", with
  similarity "marginally" better on loss at every fraction
- **Against random and shallow layers** (C.4, Figure 11, one plot).
  Llama-2-7B, healed at LoRA rank 64 rather than the rank 2 used elsewhere
  for that model. Similarity-informed pruning holds about 0.29 to 0.43 MMLU
  out to about 40% removed. Random-layer pruning is near chance by about
  25%, and shallow-layer pruning is at chance by about 5% (read off the
  plot)
- **Reasoning and generation** (§5, Figure 6, Llama-2-70B,
  similarity-informed, healing not stated). GSM8K and HellaSwag "exhibit
  immediate degradation in performance with any amount of pruning". Read
  off the plot, GSM8K pass@1 is about 52% unpruned, about 30 at 10%
  removed, about 10 at 20% and near zero past 30%. CoT-MMLU, which starts at
  about 43% against 69% for MMLU without CoT, stays roughly flat to about
  45% removed
- **Ablations** (Appendix C). Few-shot order, three seeds, and shot counts
  1 to 5, all on Llama-2-13B (Figure 8). Three healing seeds on Llama-2-13B
  (Figure 9). LoRA rank on Mistral-7B, Llama-2-7B and Llama-2-70B
  (Figure 10): lower rank gives better MMLU and worse C4 loss on
  Mistral-7B, which the paper reads as overfitting to C4. Every other
  point in the paper is one healing run at seed 0

## Standing in the anthology

**Filed as the first paper in the record that prunes depth to keep the
smaller model, repaired by a general-purpose fine-tune rather than a task
one.** The two measurements already held are frozen interventions: [LIT-417](LIT-417.md)
deletes or swaps one layer at a time in GPT-2 and Pythia without
fine-tuning, and [LIT-tmp5deos](LIT-tmp5deos.md) applies block-wise rewirings to frozen Llama2
up to 70B, fine-tuning only in one appendix, on ARC's training set. This
paper predates both, and no comparison between them has been run, so no
relation is declared. It agrees with them that the final layer is
fragile. Its shallow-layer arm (Figure 11) is a block-level, healed
version of their finding that early layers are the costly ones to remove:
one 7B model, one run. It differs on where tolerance sits. Here the
prunable block is in the deep half, ending just before the last layer,
rather than in the middle. The sibling filing [ARXIV-2403.03853](https://arxiv.org/abs/2403.03853) (Men et al.)
is the concurrent paper §A.1 names as independent support. It is cited,
not compared against.

**What the abstract omits** ([DP-010](../../docs/design-principles.md#dp-10)). "Minimal degradation of performance
until after a large fraction (up to half) of the layers are removed" is
measured on MMLU and BoolQ. The paper's own §5 finds GSM8K and HellaSwag
degrade "with any amount of pruning". C4 loss rises with every layer
removed, healed or not. "Up to half" is the Llama-2 family. Qwen collapses
at 20% and Phi-2 at 25%. The abstract's "implies either that current
pretraining methods are not properly leveraging the parameters in the
deeper layers ... or that the shallow layers play a critical role in
storing knowledge" is an interpretation that no experiment in the paper
tests. Nothing here measures a pruned model's speed or memory, and the
title's "ineffectiveness" is about MMLU and BoolQ. §4.4's sentence that the
similar healed curves are "strong evidence that the purpose of post-pruning
finetuning is the healing of damage at the pruning interface and not the
acquisition of additional knowledge" compares two pruning strategies. It
does not compare healing with any knowledge-acquisition alternative, so it
is not evidence for that claim. Read in full: [NOTE-tmpo8jjs](../notes.d/NOTE-tmpo8jjs.md).

**What it does not move.** The paper prunes depth from models trained at
full depth. That says nothing about whether those layers were worth
training. So [SOTA-190](../practices.d/SOTA-190.md) (spend parameters on depth first) and [SOTA-322](../practices.d/SOTA-322.md)
(trade depth for heads before training) are untouched, and §4.1's own
hypothesis is that deeper models "can afford to lose more layers in an
absolute sense". The healing uses QLoRA with FFN-only adapters and ranks
chosen by MMLU accuracy. It tests neither [SOTA-230](../practices.d/SOTA-230.md) nor [SOTA-231](../practices.d/SOTA-231.md).

Its R1 is filed as [SOTA-tmpjhp18](../practices.d/SOTA-tmpjhp18.md), at `Proposed` and limited to short-answer use, with this paper as primary source and first statement; its §5 GSM8K and §4.2 loss results are evidence for [SOTA-tmpzi71g](../practices.d/SOTA-tmpzi71g.md).
