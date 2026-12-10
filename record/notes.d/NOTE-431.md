---
number: 431
status: Read
formerly:
- NOTE-tmp3okgn
paper: LIT-869
title: 'Conditional Memory via Scalable Lookup: A New Axis of Sparsity for Large Language Models'
version: 2
history:
- version: 2
  date: '2026-12-10'
  note: >-
    Figure 5 rendered from the v2 PDF and read; Table 2's three Engram
    checkpoints and §2.5's training sharding checked. Added as readings
    marked approximate; nothing earlier changed except the Limitations
    line saying the figures were not inspected.
date: '2026-12-09'
summary: >-
  Engram: hashed 2/3-gram tables gated by the hidden state, on an mHC MoE.
  At 26.7B total and 3.8B active, trading 17 of 72 routed experts for a
  5.7B table wins all 27 benchmarks in single runs. Loss over the trade is
  U-shaped, lowest at 20–25% table. Read in full at arXiv v2, appendices
  included. Numbers shown only in figures were not inspected. The headline
  "MMLU +3.4" is the MMLU-Redux margin; MMLU is +3.0.
---

<!-- inactive-ok-file: SOTA-326, SOTA-471, SOTA-tmp8bk59, SOTA-tmpifitm, SOTA-tmps97y0, THEORY-136 — Proposed. Named in Bearing on the record as the practice this reading contests and the two it files -->

# NOTE-431: Conditional Memory via Scalable Lookup: A New Axis of Sparsity for Large Language Models

Read in full from the arXiv v2 HTML (12 July 2026): eight sections,
references and Appendices A–C. The plots in Figures 3–8 were not
inspected, so anything shown only in a figure is recorded here as the text
states it. The v1 PDF (12 January 2026) was checked against v2 for the
abstract, the allocation ratio, the layer choices and the ablation
reference, and agrees on all of them.

## Contribution

A gated, hashed n-gram embedding module (Engram) for MoE language models,
and the first published comparison of n-gram memory against an MoE at
**equal total and equal active parameters**. Earlier n-gram embedding work
added the table on top of the model (OverEncoding, SCONE) or reported no
gain on MoE backbones. This paper measures the split of a fixed sparse
budget between experts and table, and shows host-memory offloading of a
100B table at under 3% inference throughput.

## Key insight

**Static multi-token patterns are cheaper to look up than to compute.** A
table keyed on the last two or three tokens can hold what the early layers
otherwise spend depth reconstructing: entities, set phrases. Its addresses
depend only on token ids, so it can live off the accelerator. The paper's
bet is that this is a separate axis of sparsity from MoE, so the best
model holds some of each.

## Assumptions

- An MoE backbone with mHC (four residual branches), MLA attention, Muon,
  and DeepSeek-V3's 128k tokenizer. Every experiment uses mHC unless
  stated. Engram's per-branch gating is ablated only inside it
- Compute-matching means equal activated parameters. The lookup, gate,
  convolution and All-to-All are counted neither as FLOPs nor as time
- Sparsity ratio (total / active) held at about 10 in the allocation sweep.
  The optimum is claimed "under fixed sparsity"
- Every comparison is one training run per arm. No seeds, error bars or
  significance tests are reported

## Key results

- **Allocation** (§3.1): validation loss is U-shaped in ρ, the share of
  inactive parameters left to routed experts, at C = 2×10²⁰ (5.7B total,
  568M active) and 6×10²⁰ FLOPs (9.9B total, 993M active). At the larger
  budget, 1.7248 at ρ = 100% against 1.7109 near ρ = 80%. Optimum
  ρ ≈ 75–80% at both. ρ ≈ 40% matches pure MoE
- **Memory on top** (§3.2): on a fixed 3B MoE trained for 100B tokens,
  adding 2.58×10⁵ to 10⁷ slots (up to ≈13B parameters) lowers loss
  log-linearly in the slot count. OverEncoding gains less from the same
  memory
- **27B** (§4, Table 1, 262B tokens, 3.8B active): validation loss 1.768
  dense, 1.634 MoE-27B, 1.622 Engram-27B, 1.610 Engram-40B. Engram-27B
  over MoE-27B on all 27 rows: MMLU 57.4 → 60.4, MMLU-Redux 60.6 → 64.0,
  CMMLU 57.9 → 61.9, C-Eval 58.0 → 62.7, CCPM 79.6 → 87.1, BBH 50.9 →
  55.9, ARC-C 70.1 → 73.8, DROP 55.7 → 59.0, HumanEval 37.8 → 40.8, GSM8K
  58.4 → 60.6, MATH 28.3 → 30.7. Smallest: WinoGrande and PopQA, +0.2
- **Engram-40B** (18.5B table): lower loss and higher on most rows, but
  below Engram-27B on HumanEval, MBPP, C3 and MATH
- **Long context** (§5, Table 2, 32k YaRN, 5,000 steps): at matched
  pre-training loss (Engram 46k steps, MoE 50k), Multi-Query NIAH 97.0
  against 84.2, variable tracking 87.2 against 77.0, all four LongPPL sets
  better. Single-needle NIAH 97.6 against 100.0 and common-word extraction
  4.3 against 4.5 are worse. At matched steps (50k) single-needle is still
  worse, 99.3
- **Placement** (§6.2, 12-layer 3B MoE, 0.56B active, 100B tokens, 1.6B
  table): no table 1.808. Best single layer is layer 2, 1.770, worse at
  layer 1 and worsening with depth. Split over layers 2 and 6, 1.768
- **Components** (§6.2): removing per-branch gating, the context gate or
  tokenizer compression gives the largest regressions. Removing the
  convolution is marginal. Adding 4-grams at the same budget is slightly
  worse
- **Component ablation, read from the rendered Figure 5** (added
  2026-12-10, plot readings, approximate): the ablations are relative to
  the **two-module reference** (layers 2 and 6, 1.768), not to the single
  layer-2 table. Without per-branch gating about 1.775, without tokenizer
  compression about 1.774, without the context gate about 1.773, with
  4-grams about 1.770, without the convolution about 1.769. Against the
  no-table 1.808, each removal costs an eighth to a seventh of the
  table's gain at most. The single-layer sweep reads about 1.773 at layer
  1, 1.770 at 2, then rising to about 1.783 at layer 11. The text prints
  only 1.808, 1.770 and 1.768. What replaces the gate in "w/o gating" is
  not stated
- **Long-context checkpoint trend** (Table 2, checked 2026-12-10): across
  Engram-27B at 41k, 46k and 50k steps (loss 1.66, 1.63, 1.62), LongPPL
  improves on all four sets and RULER MK, MV, MQ and VT rise, but
  single-needle NIAH (99.6, 97.6, 99.3), FWE (99.6, 98.6, 99.3) and QA
  (44.0, 37.5, 40.5) do not. §5.2's "improves monotonically" holds for
  perplexity and four of eight RULER categories. The matched-loss and
  matched-step comparisons with MoE-27B reach the same verdict
- **Training-time sharding** (§2.5, checked 2026-12-10): tables are sharded
  across GPUs and active rows gathered by All-to-All. No training
  throughput is reported
- **Ablation at inference** (§6.3): zeroing the table keeps 29–44% of
  factual-QA scores and 81–93% of reading-comprehension scores
- **Throughput** (§6.4, Table 4): 100B table in host DRAM at block 2,
  dense 4B 9,031.62 → 8,858.28 tok/s, dense 8B 6,315.52 → 6,140.02 tok/s
- **Training configuration** (Table 5, §4.1; added 2026-12-10 from a
  reading of those two passages only): base learning rate 4e-4 with step
  decay, weight decay 0.1, 50,000 steps at batch 1,280 × 4,096, backbone on
  Muon, token embedding on Adam. The Engram table alone has a 5× learning
  rate and weight decay 0.0, and its convolution is zero-initialized

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | At a fixed total, moving about a quarter of the inactive parameters from experts to n-gram memory lowers loss | moderate | §3.1, two budgets, one run per ρ. Independently matched by [LIT-152](../literature.d/LIT-152.md)'s Table 8 (25% best) |
| C2 | The same trade improves downstream benchmarks across knowledge, reasoning, code and math | weak to moderate | §4, one pair of single runs at one scale. Every row moves the same way, but [LIT-152](../literature.d/LIT-152.md) ran the trade and found no clear downstream gain |
| C3 | The allocation optimum is "a U-shaped scaling law" stable across scale | weak | Two budgets 3× apart, fixed sparsity, no fitted form |
| C4 | Memory added on top keeps lowering loss log-linearly | moderate | §3.2, one backbone, loss only. Engram-40B shows loss and benchmarks parting |
| C5 | Early placement is best, layer 2 for one module | moderate | §6.2 sweep at 3B, loss only. Agrees with [LIT-152](../literature.d/LIT-152.md) Table 7 |
| C6 | Splitting the table across layers 2 and 6 "performs even better" | unsupported | 1.768 against 1.770, single runs |
| C7 | Engram deepens the network by relieving early layers of feature composition | weak | §6.1, LogitLens and CKA on one model pair, entity tokens only, no depth-matched control |
| C8 | It frees attention for global context, which is why long context improves | unsupported | §5 measures the outcome. No attention analysis is reported |
| C9 | The table is the main store of factual knowledge | moderate | §6.3. The authors note the zeroing ablation is off-distribution for the backbone |
| C10 | Offloading a 100B table costs under 3% | moderate for inference | §6.4, dense backbones, one workload. Training overhead is not measured |
| C11 | Architecture comparisons over long-context extension should match base loss, not steps | moderate | §5.2, the 41k→50k trend on Engram. Argued, and used once |

## Concepts

- **Conditional memory** — sparsely reading static parameters by a
  deterministic key, as opposed to conditional computation (MoE), which
  routes on the hidden state
- **Allocation ratio ρ** — the fraction of the inactive parameter budget
  (total minus active, embeddings excluded) given to routed experts. The
  rest is table
- **Tokenizer compression** — a fixed surjection from token ids to
  canonical ids by normalized text, applied before forming n-grams
- **Iso-loss setting** — comparing an earlier checkpoint of one model with
  the final checkpoint of another at equal pre-training loss

## Connections

The hashing follows hash embeddings (Tito Svenstrup et al., 2017). The
n-gram embedding line runs through N-Grammer (Roy et al., 2022),
OverEncoding (Huang et al., 2025; since filed as [LIT-872](../literature.d/LIT-872.md)) and SCONE
(Yu et al., 2025), the second not in the record. OverEncoding is the only baseline run (§3.2). SCONE is
excluded for using extra training compute. The backbone is DeepSeekMoE
([LIT-170](../literature.d/LIT-170.md)) with mHC ([LIT-140](../literature.d/LIT-140.md)). The paper puts per-layer embeddings (Gemma
3n, [LIT-545](../literature.d/LIT-545.md)) and RWKV's DeepEmbed in the token-keyed branch of the same
family. Qwen3.8-Next ([LIT-152](../literature.d/LIT-152.md)) takes the gate and the allocation protocol
from it.

## Recommendations

- **R1** — When adding n-gram memory to an MoE at a fixed total, give the
  table about 20–25% of the inactive parameters, taken from routed
  experts. *Topic:* model-architecture. *Status:* experimental.
  *Strength:* weak for downstream quality (C2), moderate for loss (C1)
- **R2** — Read the table early, at layer 2 if only one module is used,
  and overlap its host-memory fetch with layer 1. *Strength:* moderate
  (C5, C10)
- **R3** — Gate the retrieved vector with the hidden state, and normalize
  token ids before hashing. *Strength:* weak. Loss-only ablations at 3B,
  and [LIT-152](../literature.d/LIT-152.md) found the normalization gave no consistent gain
- **R4** — Train the table with Adam, a 5× learning rate and no weight
  decay. *Strength:* none. A configuration, not an ablation

## Bearing on the record

R1 is filed as [SOTA-471](../practices.d/SOTA-471.md), `Proposed`, contested by [LIT-152](../literature.d/LIT-152.md). [SOTA-326](../practices.d/SOTA-326.md)'s
second instruction, not to fund the table from experts, is contested by
this paper. Its first instruction, one early table, agrees with R2: the
split this paper calls better is within single-run noise. R3's
normalization half is recorded on [SOTA-326](../practices.d/SOTA-326.md) as a disagreement between the
two papers. R4 is recorded on [SOTA-326](../practices.d/SOTA-326.md) as the origin of the optimizer split
it describes, still unexplained. C7 is filed as [THEORY-136](../theory.d/THEORY-136.md),
`Proposed`. R3 is filed as two practices, each
`Proposed` on the Figure 5 readings above: [SOTA-tmpifitm](../practices.d/SOTA-tmpifitm.md) (the gate) and
[SOTA-tmp8bk59](../practices.d/SOTA-tmp8bk59.md) (the normalization, contested by [LIT-152](../literature.d/LIT-152.md)). C11 is filed as
[SOTA-tmps97y0](../practices.d/SOTA-tmps97y0.md).

## Limitations

- Single runs throughout. The 27B comparison is one pair of models
- 262B tokens on 3.8B active parameters is about 69 tokens per active
  parameter. The Qwen runs that disagree on C2 used 300. Whether the
  gain survives longer training is open, and the paper's own Engram-40B
  result (under-trained, by its account) does not answer it
- Training cost is reported as activated parameters only
- Everything is on mHC. The component the paper ranks first, per-branch
  gating, cannot exist without it
- The effective-depth evidence probes named-entity tokens, the case a
  lookup table is built for. A general depth claim would need other tokens
- The tokenizer-compression ablation is loss-only at 3B
- Of this note: Figure 5 was rendered and read on 2026-12-10 (readings
  above, approximate). The other figures were not inspected, so the
  U-shape's width and the per-benchmark ablation bars are recorded only
  as the text describes them

## Open questions

- Does the downstream gain from reallocating experts survive at 300 tokens
  per active parameter, on a non-mHC backbone, with seed variance? That is
  the result that would decide between this paper and [LIT-152](../literature.d/LIT-152.md)
- Does an MoE given the same extra depth the CKA analysis implies (about
  seven layers at layer 5) close the gap? That would test C7 directly
- What does the lookup cost in training wall-clock, with the All-to-All?
