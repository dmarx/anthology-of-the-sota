---
status: Active
title: 'Conditional Memory via Scalable Lookup: A New Axis of Sparsity for Large Language Models'
version: 1
tags:
- model-architecture
- systems-optimization
- inference-optimization
- representation-and-encoding
- analysis-and-evaluation
date: '2026-12-09'
published: '2026-01-12'
arxiv: '2601.07372'
first_author: 'Cheng'
keywords:
- 'conditional-memory'
- 'engram'
- 'n-gram-embedding'
- 'hashed-embedding'
- 'mixture-of-experts'
- 'sparsity-allocation'
- 'host-memory-offloading'
- 'tokenizer-compression'
- 'context-aware-gating'
- 'mhc'
implementations:
- github.com/deepseek-ai/Engram
summary: >-
  Cheng, Tian et al. (Peking University and DeepSeek-AI, 2026),
  [ARXIV-2601.07372](https://arxiv.org/abs/2601.07372). Engram adds hashed 2- and 3-gram embedding tables to
  an MoE, read through a gate keyed on the hidden state. At a fixed total of
  26.7B parameters and 3.8B active, moving 5.7B parameters from routed
  experts (72 to 55) into the table beats the pure-MoE model on all 27
  benchmarks, by 0.2 to 7.5 points and on 15 of them by 2 to 5, in single
  runs at 262B tokens.
  Loss over the expert/table split is U-shaped at two compute budgets, lowest
  with 20–25% of the inactive parameters in the table. A 100B-parameter table
  held in host memory costs 1.9–2.8% inference throughput on dense 4B and
  8B models.
extended_by:
- LIT-152
- LIT-tmpqqtcd
compared_against:
- LIT-tmpgswbk
---

<!-- inactive-ok-file: SOTA-326, SOTA-tmpeitjy, THEORY-tmpyj4as — Proposed. The first is the practice this paper contests; the other two are filed from it in this contribution -->

# LIT-tmpco7id: Conditional Memory via Scalable Lookup: A New Axis of Sparsity for Large Language Models

Cheng, Tian, Zeng, Dai et al., Peking University and DeepSeek-AI (2026) —
[ARXIV-2601.07372](https://arxiv.org/abs/2601.07372). The Qwen report [LIT-152](LIT-152.md) cites it as ACL 2026 (long
papers). The arXiv page carries no venue. Code at
github.com/deepseek-ai/Engram.

## Key takeaways

- **The module** (§2): for each token, the suffix 2- and 3-grams of a
  *compressed* token sequence are hashed by 8 heads per order into
  prime-sized tables. The compression collapses token ids that normalize to
  the same text (NFKC, lowercasing). It shrinks a 128k vocabulary by 23%.
  The concatenated embedding is projected to a key and a value. A scalar
  gate, the sigmoid of the dot product of the normalized hidden state and
  key, scales the value. A short causal convolution follows, and the result
  is added to the residual stream. On an mHC backbone each of the four
  branches gets its own key projection and gate
- **The allocation sweep** (§3.1, Figure 3 left): at fixed total and active
  parameters, routed experts are traded for table slots. Validation loss is
  U-shaped in the share left to experts, ρ, at both 2×10²⁰ and 6×10²⁰
  FLOPs. The minimum is at ρ ≈ 75–80%. At the larger budget, loss goes from
  1.7248 at ρ = 100% to 1.7109 near ρ = 80%. Pure MoE is matched with only
  ρ ≈ 40% of the inactive parameters in experts
- **The 27B comparison** (§4, Table 1): Engram-27B and MoE-27B have 26.7B
  total and 3.8B active parameters, the same 262B tokens in the same order,
  and the same backbone (30 layers, MLA, mHC, Muon). Engram-27B cuts routed
  experts from 72 to 55 and puts 5.7B parameters in tables at layers 2 and
  15. Validation loss is 1.622 against 1.634. Engram-27B scores higher on
  all 27 benchmark rows: MMLU +3.0, BBH +5.0, ARC-Challenge +3.7, CCPM
  +7.5, C-Eval +4.7, HumanEval +3.0, MATH +2.4. The smallest margins are
  +0.2, on WinoGrande and PopQA
- **More table on top** (Engram-40B, 18.5B of table, same active
  parameters): loss falls further (1.610), and most benchmarks rise. It is
  below Engram-27B on HumanEval (38.4 against 40.8), MBPP, C3 and MATH. The
  authors attribute this to under-training
- **Long context** (§5, Table 2): after the same 32k YaRN extension,
  Engram-27B beats MoE-27B on RULER at matched pre-training steps and at
  matched pre-training loss (Multi-Query NIAH 97.0 against 84.2 at both),
  and on all four LongPPL sets at matched loss. It is lower on single-needle
  NIAH at both (97.6 and 99.3 against 100.0), and on common-word extraction
  at matched loss. The Table 2 caption says it wins "across all metrics"
- **Placement** (§6.2, Figure 5, 3B MoE, 100B tokens, a 1.6B table): one
  table at layer 2 is the best single layer (1.770, against 1.808 with no
  table). It degrades as it moves deeper. The same budget split over layers
  2 and 6 gives 1.768. Of the components, removing the per-branch gating,
  the context gate or the tokenizer compression costs most. Removing the
  convolution costs little. 4-grams were slightly worse at this budget
- **What the table holds** (§6.3, Figure 6): zeroing the table at inference
  leaves 29–44% of factual-QA performance (TriviaQA 29%) and 81–93% of
  reading comprehension (C3 93%)
- **Offloading** (§6.4, Table 4): a 100B-parameter table in host DRAM,
  inserted at block 2 of dense 4B and 8B models, prefetched over PCIe while
  block 1 runs, costs 1.9% and 2.8% throughput on an H800 serving 512
  sequences
- **Optimization detail** (§4.1, Table 5): the table trains with Adam at a
  5× learning rate and no weight decay, while the backbone uses Muon. The
  convolution is zero-initialized so the module starts as the identity. No
  reason is given for the optimizer split

## Standing in the anthology

**Filed as the origin of the n-gram memory design [LIT-152](LIT-152.md) builds on, and
as the paper that contests half of [SOTA-326](../practices.d/SOTA-326.md).** The record queued it on
2026-09-22, when [SOTA-326](../practices.d/SOTA-326.md) was filed from the Qwen report. The Qwen report
takes the context-aware gate from this paper, runs the expert-for-table trade
"following prior work", and names this paper for the 25% loss optimum.

**The disagreement is about downstream benchmarks, not loss.** Both groups
traded routed experts for table parameters at a fixed total, and both found
loss lowest with about a quarter of the inactive parameters in the table. [LIT-152](LIT-152.md)
then found "no clear improvement over the MoE-only baseline" downstream,
and [SOTA-326](../practices.d/SOTA-326.md) says not to pay for the table with experts. This paper finds
gains on all 27 benchmarks from the same trade, 15 of them by 2 to 5
points. It is filed as the
source of [SOTA-tmpeitjy](../practices.d/SOTA-tmpeitjy.md), and the two practices now contest each other. The
runs differ in more than the team: this paper trains to about 69 tokens per
active parameter on an mHC backbone. The Qwen runs use 300, on a
Gated-DeltaNet hybrid. The Qwen report also tried this paper's tokenizer
compression and saw no consistent gain, where this paper ranks it among
its three most important components.

**What the headline omits** ([DP-010](../../docs/design-principles.md#dp-10)). The abstract's "MMLU +3.4" is the
MMLU-Redux margin. Table 1 and §4.2 give MMLU +3.0. The "U-shaped scaling
law" is two loss curves at two budgets, with no fitted form and a minimum
0.014 below pure MoE. "Iso-FLOPs" means equal activated parameters.
Training cost of the lookup, the gate and the All-to-All is not measured.
None of the comparisons reports seeds or error bars. The paper offers the
Appendix B training curves as its answer to benchmark noise.

**The mechanism is the paper's hypothesis, not its result.** The abstract
says Engram "effectively" deepens the network. §6.1 calls this "our central
hypothesis" and supports it with LogitLens and CKA on one pair of models,
probed only on the final tokens of named entities. Filed as
[THEORY-tmpyj4as](../theory.d/THEORY-tmpyj4as.md), `Proposed`, with what would test it.

Read — [NOTE-tmp3okgn](../notes.d/NOTE-tmp3okgn.md).

Its §3.2 baseline, OverEncoding, is now in the record as [LIT-tmpgswbk](LIT-tmpgswbk.md): a gateless hashed n-gram table summed into the input embedding, which gained less than Engram from the same table parameters on top of the fixed 3B MoE.
