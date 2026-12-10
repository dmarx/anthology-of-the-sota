---
status: Active
title: 'Medusa: Simple LLM Inference Acceleration Framework with Multiple Decoding Heads'
version: 1
tags:
- inference-optimization
- adaptation-and-tuning
- systems-optimization
- attention-techniques
date: '2026-12-09'
published: '2024-01-19'
arxiv: '2401.10774'
first_author: 'Cai'
keywords:
- 'speculative-decoding'
- 'decoding-heads'
- 'tree-attention'
- 'typical-acceptance'
- 'self-distillation'
- 'parameter-efficient-fine-tuning'
- 'memory-bandwidth'
implementations:
- github.com/FasterDecoding/Medusa
- TensorRT-LLM
- Hugging Face TGI
extends:
- LIT-376
- LIT-375
summary: >-
  Cai et al. (2024), [ARXIV-2401.10774](https://arxiv.org/abs/2401.10774). Put K extra heads on the target's
  last hidden state, head k guessing the token k+1 ahead, and verify a
  64-node tree built from their top predictions in one target pass. At
  batch 1 against the default Hugging Face implementation, heads trained on
  a frozen Vicuna (Medusa-1) give 2.18× at 7B and 2.33× at 13B, and heads
  trained jointly with a LoRA on the backbone (Medusa-2) 2.35–2.83× across
  four 7B–33B chat models. Medusa-2 changes the served model, and the
  "typical acceptance" rule it is built to use is not lossless. Single runs,
  one GPT-4-judged MT-Bench score for quality, temperature and acceptance
  rule of the headline numbers unstated, batch above 1 only simulated.
---
<!-- inactive-ok-file: SOTA-229, SOTA-tmpbhwv4, SOTA-tmpdco7u, SOTA-tmpf5nsz, SOTA-tmpo8yhr, SOTA-tmprdsf8, SOTA-tmptxr94 — Deferred/Proposed/Superseded; cited as related work, its status noted where it bears -->

# LIT-tmpjf0g5: Medusa: Simple LLM Inference Acceleration Framework with Multiple Decoding Heads

Cai, Li, Geng, Peng, Lee, Chen and Dao (2024), [ARXIV-2401.10774](https://arxiv.org/abs/2401.10774), ICML
2024. Submitted 19 January 2024; read at v3 (14 June 2024). Reading:
[NOTE-tmp0b84m](../notes.d/NOTE-tmp0b84m.md).

## Key takeaways

- **The drafter is a set of heads on the target, not a second model.**
  Each head is one SiLU feed-forward layer with a residual connection,
  reading the target's last hidden state at position t and predicting
  position t+k+1. Its output matrix is a full copy of the LM head,
  initialised from it. With five heads on Llama-2-7B that is about 740M
  parameters by the record's arithmetic (5 × (4096² + 4096 × 32,000)),
  about 11% of the target. The paper calls the method "parameter
  efficient" and never gives the count. A head does not see the tokens
  the earlier heads guessed: all K are computed from the same h_t in the
  target's own forward pass, so drafting costs no extra serial pass
- **Tree verification is the larger lever.** The top-s_k guesses of each
  head are combined into a tree, verified at once under a tree attention
  mask. Table 3 attributes about 1.5× to heads alone, 1.9× with a
  Cartesian-product tree, 2.2× with a tree pruned to 64 nodes by
  per-head top-i accuracies on a calibration set, and 2.8× with Medusa-2.
  The table's values are approximate ("∼") and its setting is not stated.
  The pruned 64-node tree accepts more tokens per step than random dense
  trees of 256 nodes (Figure 4), while per-step latency rises with tree
  size
- **Two training levels.** Medusa-1 trains only the heads on a frozen,
  4-bit-quantised backbone: 5 hours on one A100 PCIe for Vicuna-7B on 60k
  ShareGPT samples. Medusa-2 then trains heads and a QLoRA adapter on the
  backbone together, with the backbone's own loss added (λ0 = 0.2), heads
  at 4× the backbone's learning rate, and a heads-first warm-up. Training
  backbone and heads together without that recipe drops MT-Bench from
  6.17 to 5.925 (Table 2)
- **Speedups** (Figure 3, Table 1, MT-Bench, batch 1). Baseline: "the
  default Huggingface implementation". Medusa-1: 2.18× at Vicuna-7B and
  2.33× at Vicuna-13B. Medusa-2: 2.83× at Vicuna-7B and 13B, 2.66× at
  Zephyr-7B, 2.35× at Vicuna-33B. Speedup is defined as tokens per step
  over per-step latency ratio (Appendix B.1), and Table 1 gives both:
  for Vicuna-7B 3.47 tokens per step at 1.22× step cost. Per category on
  Vicuna-7B, 2.58× to 3.62× (extraction), coding 3.29×. Hardware for
  these is not stated, nor is the temperature or acceptance rule
- **Quality** is one MT-Bench average per model, scored by GPT-4, with no
  variance: Medusa-2 differs from the original by +0.01, −0.07, −0.14 and
  +0.05 (Table 1). The appendix's AlpacaEval speedups (2.26–3.16×,
  Table 4) are measured on the dataset the tree was pruned on (Appendix C)
- **Exact only in one configuration.** Medusa-1 with the reused
  accept-reject rule of [LIT-376](LIT-376.md) and [LIT-375](LIT-375.md), or greedy decoding, keeps the
  target's output. Medusa-2 fine-tunes the target, so its output is a new
  model's whatever the rule. Typical acceptance, the paper's own rule,
  accepts a drafted token when the target gives it probability above
  min(ε, δ·exp(−entropy)) and always takes the greedy token first; the
  authors write that "it is typically unnecessary to match the
  distribution of the original model" (§2.3.1)
- **Typical acceptance is measured once**: Medusa-2 Vicuna-7B on MT-Bench's
  writing and roleplay categories at temperature 0.7, ε from 0.01 to 0.25
  (Figure 5). Raising ε buys quality at the cost of acceptance. The values
  are plotted only
- **Self-distillation** (§2.3.2) for targets whose training data is private
  or that went through RLHF: regenerate about 100k conversations from
  ShareGPT or UltraChat prompts with the target itself. For Medusa-2 the
  backbone's loss must then be a KL to the original model's
  distribution (the LoRA switched off), because training on the
  regenerated text with hard labels degrades it. Vicuna-33B's lower
  speedup is put down, as a hypothesis, to a mismatch with its private
  training data
- **Batch above 1 is simulated, not measured** (Appendix G). Operator
  rooflines on A100, A40 and A6000 are measured; a latency model built on
  them and on a logarithmic fit of Figure 4a predicts that the speedup
  falls past 64 candidates and, above batch 32, "may even have a negative
  effect". §4 says larger batches are "now supported by libraries like
  TensorRT and Huggingface TGI", which is adoption

## Standing in the anthology

**Filed as the middle generation of speculative decoding that the record
had skipped.** It extends [LIT-376](LIT-376.md) and [LIT-375](LIT-375.md) in design: it keeps their
loop of drafting, one parallel verification pass and an accept-reject
step, reuses their rejection rule for its exact mode, and replaces the
separate draft model with heads on the target and a single draft with a
tree. It also runs their method as its baseline: Appendix D builds
speculative decoding with off-the-shelf drafters of 68M to 1B parameters,
which reach 1.47–1.60× on the Vicuna models against Medusa-2's
2.35–2.83× (Table 1). Those drafters were not trained for the targets and
the comparison is not matched.

**What the abstract omits** ([DP-010](../../docs/design-principles.md#dp-10)). "Medusa-1 can achieve over 2.2×
speedup without compromising generation quality" is 2.18× on Vicuna-7B
in the body and 2.33× on 13B. "Lossless" holds for Medusa-1 only under
the accept-reject rule or greedy decoding, and which rule produced the
headline numbers is never stated. Medusa-2's "2.3–2.8×" comes from a
fine-tuned target whose quality was checked by one judged average per
model. Figure 8's caption counts Vicuna-13B among the self-distilled
models; §3.1 says it was trained on ShareGPT.

**What it means for the practices.** It is the first drafter in the record
that drafts a whole block in the target's own forward pass, from the
target's own hidden state. That bears on [SOTA-tmpo8yhr](../practices.d/SOTA-tmpo8yhr.md), whose mechanism
is drafting cost that does not grow with draft length. It is evidence
against the claim in [SOTA-229](../practices.d/SOTA-229.md) that the top-layer feature "provably does
not carry" information about the token after next. Medusa-1's frozen
heads read nothing else and still accept enough for 2.18–2.33×. It is
also the earlier and cheaper route to [SOTA-162](../practices.d/SOTA-162.md)'s "the extra heads are a
draft model", reached without multi-token pretraining. The detail is in
[NOTE-tmp0b84m](../notes.d/NOTE-tmp0b84m.md).

Its frozen-backbone instruction is filed as [SOTA-tmpdco7u](../practices.d/SOTA-tmpdco7u.md), at Superseded, with Medusa-2 and typical acceptance kept out of it. [SOTA-tmpbhwv4](../practices.d/SOTA-tmpbhwv4.md) reads its pruned tree as the static form of EAGLE-2's criterion: the same product of per-node accuracies, averaged over a calibration set rather than computed for each context. [SOTA-tmpf5nsz](../practices.d/SOTA-tmpf5nsz.md) files Medusa-2's joint-training recipe from §2.2.2, §2.3.2 and Appendix B, on the 2.18× → 2.83× of Figure 3a and the one-run quality loss without it in Table 2, and states that the served model becomes a fine-tune.

Its Table 3 ladder and Figure 4 are evidence for [SOTA-tmp4ix89](../practices.d/SOTA-tmp4ix89.md) (a tree over a chain at batch 1) and [SOTA-tmprdsf8](../practices.d/SOTA-tmprdsf8.md) (tokens per second falling as the tree grows), and Medusa-2's joint fine-tuning is the opposite of [SOTA-tmptxr94](../practices.d/SOTA-tmptxr94.md)'s stop-gradient drafter.
