---
number: 434
status: Read
formerly:
- NOTE-tmp5ju11
paper: LIT-143
title: 'Native Sparse Attention: Hardware-Aligned and Natively Trainable Sparse Attention'
version: 1
date: '2026-12-09'
summary: >-
  Three gated branches (compressed blocks, top-16 selected 64-token blocks,
  a 512 window), with selection scored by the compression branch's own
  attention, so there is no separate indexer and no auxiliary loss. Trained
  from scratch with no dense warm-up on a 27B-total, 3B-active MoE for 270B
  tokens at 8k, single runs: Table 1 average 0.456 against 0.443, LongBench
  0.469 against 0.437. The decoding 11.6× is computed from memory access,
  not timed. Read in full at arXiv v2, appendix included.
---

# NOTE-434: Native Sparse Attention: Hardware-Aligned and Natively Trainable Sparse Attention

Read in full from the arXiv v2 PDF (27 February 2025) as extracted text:
eight sections, references and Appendix A (two AIME transcripts). v2 is
the latest arXiv version. The paper appeared at ACL 2025 (long papers,
`2025.acl-long.1126`), and that version was not compared against v2. The
plots in Figures 1, 4, 5, 7 and 8 were not inspected. The speedup labels
in Figure 6 survived extraction and are recorded below. No loss value
appears anywhere in the text, so every loss comparison here is the
paper's description of a curve.

## Contribution

A sparse attention trained into the model from the first step, with
kernels that make the sparsity faster in training as well as at
inference. Earlier sparse attention was mostly applied at inference to a
model trained dense. Of the trainable methods, some broke the gradient
with discrete clustering or hashing, and some selected single tokens,
which FlashAttention-style kernels cannot load efficiently. NSA selects
contiguous blocks, shares the selection across each GQA group, and gets
its selection scores from a branch it already computes.

## Key insight

**Let a coarse attention decide where the fine attention looks.** Each
query attends to compressed summaries of key blocks, and that attention
is a block-importance score at no extra cost. The top blocks are then
read at full resolution. The scorer is trained by the language-model loss
through the compression branch's own output, so the selection step needs
no gradient and no auxiliary loss. The paper never puts the argument this
way. It says the scores are reused because computing new ones "could
introduce significant overhead" (§3.3.2), and §6.1 reports that the two
alternatives, a learned scorer with an auxiliary loss and a
parameter-free heuristic, trained to higher loss.

## Assumptions

- A GQA/MQA backbone with KV shared across query heads. The kernel is
  built for it, and MHA is set aside as "memory-intensive and inefficient
  for decoding" (§3.4). It is not MLA
- 27B total and 3B active parameters: 30 layers, hidden size 2560, GQA
  with 4 groups and 64 heads, d_q = d_k = 192, d_v = 128, DeepSeekMoE
  with 72 routed and 2 shared experts, top-6, a SwiGLU MLP in layer 1
  (§4.1)
- NSA settings: compression block l = 32, stride d = 16, selection block
  l′ = 64, n = 16 selected blocks including the initial block and 2
  local blocks, which are always on, and window w = 512 (§4.1)
- Pretraining is at 8k. At 8,192 tokens NSA loads at most 2,048 tokens'
  worth of KV per query (Table 4), so most of training runs at up to 4×
  sparsity, not the 11.6× quoted for 64k. Below about 1.5k tokens the
  window and the selected blocks cover the whole context. The general
  benchmarks are mostly in that regime, as the paper notes (§4.2)
- NSA adds parameters: an MLP φ per compression, a gate MLP, and
  separate keys and values for each of the three branches (§3.3.3). The
  parameter difference from the Full Attention baseline is not reported,
  so the comparison is not shown to be parameter-matched
- Every comparison is one run per arm. No seeds, error bars or
  significance tests are reported. Optimizer, learning rate, batch size
  and the token count of the 32k stage are not given

## Key results

- **Pretraining** (§4.1, Figure 4): both models pretrained on 270B
  tokens at 8k, then continued training and SFT at 32k with YaRN. The
  introduction says 260B (§1). NSA's loss curve is described as below
  Full Attention throughout, to about 60k steps by the axis. "Both
  models are trained to full convergence" is asserted and not shown
- **General** (Table 1): average 0.456 against 0.443. NSA is higher on 7
  of 9: MMLU-PRO 0.279 → 0.286, CMMLU 0.576 → 0.587, BBH 0.497 → 0.521,
  GSM8K 0.486 → 0.520, MATH 0.263 → 0.264, DROP F1 0.503 → 0.545,
  HumanEval 0.335 → 0.348. Lower on MMLU, 0.567 → 0.565, and MBPP,
  0.482 → 0.466
- **LongBench** (Table 2, 32k): average 0.469 against 0.437 for Full
  Attention and 0.423 for Exact-Top. Sparse baselines get 2,560 tokens
  per query, NSA's average at 32k, including 128 leading and 512 local
  tokens. Gains include HotpotQA 0.350 → 0.437, 2Wiki 0.305 → 0.356,
  LCC 0.163 → 0.232, PassR-en 0.830 → 0.905. NSA is below Full Attention
  on MFQA-en (0.503 against 0.512), GovReport (0.307 against 0.324) and
  PassR-zh (0.550 against 0.560). Some subsets were left out "due to
  their low scores across all models"
- **NIAH** (Figure 5): "perfect retrieval accuracy across all positions"
  at 64k. Full Attention's result is not shown
- **AIME 24** (Table 3, after 10B tokens of distilled R1 traces at 32k,
  16 samples per question): 0.121 against 0.046 at an 8k generation
  limit, and 0.146 against 0.092 at 16k
- **Kernels** (§5.1, Figure 6, 8×A100, Triton NSA against Triton
  FlashAttention-2): forward 2.1×, 3.8×, 6.3×, 9.0× and backward 1.1×,
  2.0×, 3.4×, 6.0× at 8k, 16k, 32k and 64k. These are attention kernel
  times, not end-to-end training throughput
- **Decoding** (§5.2, Table 4): NSA loads 2,048, 2,560, 3,584 and 5,632
  tokens against 8,192 to 65,536. The "Expected Speedup" of 4×, 6.4×,
  9.1× and 11.6× is this ratio. No decoding latency is measured
- **Alternative selectors** (§6.1, Figure 7, a 3B model "with similar
  architecture"): a learned block scorer trained with a KL auxiliary
  loss, a Quest-style parameter-free scorer, and the parameter-free
  scorer after 1,000 Full Attention steps. "Both methods exhibited
  inferior loss". No numbers, tokens, context length or run count are
  given

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Sparse attention trained from scratch, with no dense warm-up, can match or beat Full Attention | moderate | §4: one pair of runs at 27B/3B MoE, 270B tokens. Holds on most of 9 general and 10 LongBench rows. No variance reported, parameter count not matched |
| C2 | NSA improves reasoning, from filtering "noise from irrelevant attention pathways" | unsupported | §4.3. The mechanism is hedged ("potentially") and nothing measures it. The gains are single runs, and on short inputs NSA is close to dense |
| C3 | Natively trained sparsity beats inference-time sparsity at equal budget | moderate | Table 2: H2O, InfLLM, Quest, Exact-Top at 2,560 tokens, all below NSA and below Full Attention. The baselines are applied to a dense model at inference, which is the paper's point |
| C4 | NSA speeds up forward, backward and decoding at 64k | strong for the kernels, none for decoding latency | Figure 6 times the kernels. The 11.6× decoding figure is a memory-access count (Table 4) |
| C5 | NSA reduces pretraining cost "without sacrificing model performance" | weak | Abstract. No end-to-end training time or FLOPs are reported, and pretraining was at 8k, where the forward kernel gain is 2.1× and backward 1.1× |
| C6 | A learned selector with an auxiliary loss, or a heuristic one with or without 1,000 dense steps first, trains worse than NSA | weak | §6.1, Figure 7: loss curves at 3B, single runs. The text gives no values and does not say which curve is the warm-started one |
| C7 | Attention scores cluster in contiguous blocks, which justifies block selection | weak | §6.2: one attention map from the 27B Full Attention model, inspected by eye |
| C8 | A separate sliding-window branch stops local patterns from shortcutting compression and selection | unsupported | §3.3.3: a design argument. No ablation removes the window or shares its keys |

## Method

For each query q_t, NSA computes three attentions and mixes them with
sigmoid gates g ∈ [0, 1] from an MLP on the input (Eq. 5):

1. **Compression.** Keys in blocks of l = 32 at stride 16 are mapped by
   a learned MLP φ, with intra-block position encoding, to one key per
   block (Eq. 7). Values likewise. q_t attends to these
2. **Selection scores.** The compression attention probabilities
   p_t^cmp = Softmax(q_tᵀ K̃_t^cmp) (Eq. 8) are mapped onto the 64-token
   selection blocks by summing the overlapping compression blocks
   (Eq. 9). They are then summed over the heads of a GQA group (Eq. 10),
   so the group shares one selection and one KV load
3. **Selection.** The top n = 16 blocks by that score are kept (Eq. 11),
   with the first block and the 2 local blocks always among them. q_t
   attends to their tokens at full resolution (Eq. 12)
4. **Window.** q_t attends to the last w = 512 tokens

The three branches have their own key and value projections. Top-n is
not differentiated. The scores come from compressed keys that the
compression branch's output trains, so no auxiliary objective is needed.
The kernel loads all heads of a GQA group at one position together and
streams their shared selected blocks into SRAM. That is what makes the
selection fast (§3.4).

## Concepts

- **Native sparsity** — sparsity present in training from the first
  step, as opposed to applied to a model trained dense. In this paper it
  means from scratch, with no dense phase
- **Compression token** — one key-value pair summarizing a block of l
  consecutive tokens, produced by a learned MLP
- **Selection block** — a contiguous block of l′ tokens, the unit that
  is chosen and read whole
- **Group-consistent selection** — one set of selected blocks shared by
  all query heads in a GQA group, so the KV read is not the union of
  per-head choices
- **Cold-start** (§6.1) — the paper's name for Full Attention for the
  first 1,000 steps, then a switch to sparse selection

## Connections

The selection that NSA trains is the inference-time blockwise selection of
Quest and InfLLM, neither in the record. The auxiliary-loss selector in
§6.1 is described as close to SeerAttention, also not in the record. The
backbone is GQA ([LIT-100](../literature.d/LIT-100.md)) with DeepSeekMoE ([LIT-170](../literature.d/LIT-170.md)), the kernel baseline is
FlashAttention-2 ([LIT-106](../literature.d/LIT-106.md)), the long-context stage uses YaRN ([LIT-193](../literature.d/LIT-193.md)), and the
reasoning traces are distilled from DeepSeek-R1 ([LIT-164](../literature.d/LIT-164.md)). The always-on
first block and window follow StreamingLLM's sink-plus-local budget
([LIT-191](../literature.d/LIT-191.md)). Longformer ([LIT-033](../literature.d/LIT-033.md)) and the fixed patterns of Child et al.
([LIT-225](../literature.d/LIT-225.md)) are the predefined patterns NSA learns instead of. DeepSeek-V3.2
([LIT-142](../literature.d/LIT-142.md)) is the lab's next step, and it chose a separate learned indexer warmed
up under dense attention, the option §6.1 reports as worse for NSA's
block selection.

## Recommendations

- **R1** — When training sparse attention from scratch, derive the
  selection scores from an attention the loss already trains, such as a
  compressed-key branch, rather than a scorer fitted by an auxiliary
  loss. *Topic:* attention-techniques. *Status:* experimental.
  *Strength:* weak (C6, C1)
- **R2** — Select contiguous blocks and share one selection across each
  GQA group, so sparsity reduces KV reads and works with FlashAttention
  kernels. *Strength:* moderate for speed (C4), untested for quality
- **R3** — Give the local window its own branch and its own keys and
  values. *Strength:* none. A design argument with no ablation (C8)
- **R4** — Report decoding speedups measured, not computed from memory
  traffic. *Strength:* not from this paper. It is what C4 lacks

## Bearing on the record

[SOTA-138](../practices.d/SOTA-138.md) names this paper as a source, and C1 is the evidence it uses: a
natively trained sparse attention matched Full Attention. That holds, but
only for training sparse from the start. NSA supports neither half of
[SOTA-138](../practices.d/SOTA-138.md)'s title. It has no separate learned indexer, since its scores
come from the compression branch, and it has no dense warm-up, since it
was trained sparse from step one. Its from-scratch result is evidence
that the warm-up is not necessary, not that it helps. That is the same
reading [SOTA-138](../practices.d/SOTA-138.md) already gives DeepSeek-V4.1-Flash ([LIT-877](../literature.d/LIT-877.md)), and here
it is one controlled pair against Full Attention instead of a run with no
comparison.

§6.1 is the record's only comparison that comes near a dense warm-up, and
it does not test the warm-up [SOTA-138](../practices.d/SOTA-138.md) recommends. The warm-started arm put
1,000 Full Attention steps before a *parameter-free* Quest-style scorer,
so the warm-up had no indexer to train. The arm closest to DSA's
indexer, a learned scorer with a KL loss against pooled attention, is
not said to have been warm-started. Both arms were block-level, on a 3B
model, compared by loss curves only. What §6.1 does show is that a
KL-supervised learned selector trained worse than NSA's borrowed scores
at that scale. V3.2 then adopted a learned indexer with a warm-up
([LIT-142](../literature.d/LIT-142.md)). No paper in the record compares the two designs, warmed-up
indexer against NSA-style borrowed scores.

[SOTA-138](../practices.d/SOTA-138.md)'s condition "below that the KV cache is not the bottleneck and
the indexer is overhead" is about DSA's indexer. NSA has no indexer, and
its forward kernel is 2.1× faster than FlashAttention-2 at 8k (Figure 6),
so the condition does not apply to it.

## Limitations

- Single runs throughout: one 27B pair, one SFT pair, one 3B sweep
- The "full convergence" sentence has no evidence. 270B tokens on 3B
  active parameters is 90 tokens per active parameter, and the token
  count differs between §1 and §4.1
- Parameter counts of NSA and the baseline are not reported. NSA adds
  three sets of key and value projections, compression MLPs and gates
- Pretraining at 8k means the native sparsity was trained at up to 4×.
  The 64k behaviour comes from 32k continued training and NIAH at 64k
- Speed is measured per attention kernel against a Triton
  FlashAttention-2, not end to end, and decoding speed is not measured
- §6.1 has no numbers, and the training setup of the 3B model is not
  described
- LongBench subsets were dropped for low scores, after the results were
  seen
- Of this note: the figures were not inspected, so the loss curves, the
  NIAH heatmap and the §6.1 curves are recorded only as the text
  describes them. The ACL 2025 version was not compared with arXiv v2

## Open questions

- Would DSA's learned indexer, warmed up under dense attention, beat
  NSA's borrowed scores at equal compute? That is the comparison that
  would decide [SOTA-138](../practices.d/SOTA-138.md)'s title
- In §6.1, does a dense warm-up help the *learned* auxiliary-loss
  scorer, the arm that has parameters to warm up?
- Does the 27B gain over Full Attention survive seed variance and a
  parameter-matched baseline?
- What is the end-to-end training speedup at 8k, where the backward
  kernel gain is 1.1×?
