---
number: 445
status: Read
formerly:
- NOTE-tmppgo9u
paper: LIT-885
title: 'FlexGen: High-Throughput Generative Inference of Large Language Models with a Single GPU'
version: 1
date: '2026-12-09'
summary: >-
  Offloaded batch generation on one T4: KV cache to CPU, one weight load per
  block of GPU batches, attention on the CPU, an LP-chosen placement. OPT-175B
  0.69 token/s (1.12 at 4 bits) against 0.01 for FP16 baselines at batch
  1–2; in-runtime, DeepSpeed's policy gives 1.57 against 7.32 on OPT-30B.
  Read in full at arXiv v2, appendices included. Figure plots were not
  inspected.
---

<!-- pattern-ok-file: retired-citations SOTA-340, SOTA-477, SOTA-579 — Proposed. The first is filed from this reading; the second is named as the practice this paper adds an offloading condition to -->

# NOTE-445: FlexGen: High-Throughput Generative Inference of Large Language Models with a Single GPU

Read in full from the arXiv v2 PDF (12 June 2023), as extracted text: seven
sections, references and Appendix A (notation, the schedule-optimality
proof, the full cost model, Tables 8–25). The plots in Figures 1 and 4 did
not survive extraction; their numbers are taken from the tables that list
them (Tables 19, 20 and 13). v1 (13 March 2023) was not compared against v2.
The v2 front matter says only that its author list is extended relative to
the ICML version.

## Contribution

A system and a search space for throughput-oriented generation when the
model does not fit on the GPU. Offloaders before it (DeepSpeed
ZeRO-Inference, Hugging Face Accelerate) inherited training-time strategies:
they kept the KV cache on the GPU and ran one batch through all layers per
token, so OPT-175B ran at batch 1–2 on a 16 GB GPU. FlexGen places the
weights, activations and KV cache across GPU, CPU and disk, schedules a
block of batches per weight load, and shows OPT-175B at 0.69 token/s on one
T4.

## Key insight

**When the weights stream in, the batch exists to amortize the weight load,
and the KV cache is what limits the batch.** Move the cache off the GPU,
reuse each loaded layer across as many batches as host memory can hold
caches for, and compute attention where the cache already is. Latency is
given up deliberately: the best OPT-175B block takes 11,916 s.

## Assumptions

- One GPU with far less memory than the model. Host DRAM and disk are large.
  The main runs use a T4 (16 GB), 208 GB DRAM and a 1.5 TB NVMe SSD, with
  about 12 GB/s CPU–GPU and 2 GB/s disk-read bandwidth
- Latency-insensitive work with an effectively unlimited queue of prompts
  (§4.1). Prompts padded to one length, 32 output tokens in the main tables
- OPT models only (6.7B–175B), ReLU MLP and multi-head attention. The
  KV-cache size formula 4·b·l·h₁·(s+n) bytes assumes full multi-head K
  and V
- Throughput runs use dummy weights. Accuracy runs use real weights
- The cost model assumes perfect overlap and constant bandwidths, linearized
  with piecewise terms. Peak memory is modelled approximately, and the
  authors adjust policies by hand when the search's choice runs out of memory
  (§4.3)

## Key results

- **Memory** (§3): OPT-175B weights 325 GB in FP16. KV cache at b = 512,
  s = 512, n = 32 is 1.2 TB, 3.8× the weights
- **Single GPU** (Table 2, token/s): prompt 512 — 6.7B: Accelerate 25.12,
  DeepSpeed 9.28, FlexGen 25.26, 4-bit 29.12; 30B: 0.62, 0.60, 7.32, 8.70;
  175B: 0.01, 0.01, 0.69, 1.12. Prompt 1024 — 175B: 0.01, OOM, 0.35, 0.42.
  Petals (INT8, 24 GPUs, per-GPU) 0.08 at 175B
- **Policies** (Table 15): FlexGen's 175B run is GPU batch 32 × 8 batches,
  weights 50% CPU and 50% disk, KV cache entirely on disk, activations on
  CPU. The 4-bit run is 48 × 3 with everything on the CPU. The baselines
  run 175B at batch 1–2 with weights on disk
- **Ablation** (Table 4, 30B / 175B): all 7.32 / 0.69; no CPU attention
  4.03 / 0.62; no overlap 5.86 / 0.59; DeepSpeed's policy in FlexGen's
  runtime 1.57 / 0.01. "No policy search" means a hand-changed policy:
  weights 0/100 instead of 20/80 at 30B (7.26), one GPU batch per block
  instead of eight at 175B (0.27)
- **Block size alone** (Table 21, page cache off): at 30B, 48×3 → 48×1
  gives 7.32 → 5.40. At 175B, 32×8 → 32×1 gives 0.49 → 0.23
- **Runtime** (Table 8, 175B, overlap off): decoding 11,315 s, of which
  7,046 s is KV-cache reads and 3,047 s weight reads; compute 1,498 s. GPU
  utilization 82% in prefill and 13% in decoding (§6.1)
- **Latency–throughput** (Tables 19–20): 175B FlexGen 0.687 token/s at
  11,916 s (block 256); 4-bit 1.122 at 4,072 s (block 144); Accelerate's
  best 0.008 at 7,633 s, DeepSpeed's 0.006 at 5,024 s. At about 5,000 s
  FlexGen gives 0.421 (block 64)
- **Accuracy** (Table 5): OPT-30B Lambada 0.725 → 0.724, WikiText 12.72 →
  12.90; OPT-175B 0.758 → 0.756, 10.82 → 10.94. Adding top-10% sparse
  attention over the value cache changes 30B Lambada to 0.718 and leaves
  the rest equal. 3-bit fails (§6.2, no numbers)
- **Disk and page cache** (Table 24, 175B): 0.69 on a 1.6 GB/s local SSD,
  0.49 with the OS page cache disabled, 0.30 on a 0.5 GB/s persistent disk.
  30B never touches the disk
- **Four GPUs** (Table 3, pipeline parallel): 175B generation 2.33,
  decoding 3.86 against 0.83 on one GPU; DeepSpeed on four 0.05. In full
  (prompt 512, 32 output tokens, one T4 per machine), generation 25.26 →
  201.12, 7.32 → 23.61 and 0.69 → 2.33 for 6.7B, 30B and 175B; decoding
  38.28 → 764.65, 11.52 → 48.94 and 0.83 → 3.86. DeepSpeed (4), ZeRO data
  parallel with the cache on the GPU: 50.00, 6.40, 0.05. By the record's
  arithmetic, generation scales 8.0×, 3.2× and 3.4×, decoding 20.0×, 4.25×
  and 4.65×. §4.4 partitions the layers equally and reuses the one-GPU
  policy search per stage, choosing pipeline over tensor parallelism for its
  low communication cost. The data-parallel alternative (four independent
  copies) is called linear and not run, so against it the pipeline loses on
  generation at 30B and 175B. The interconnect and per-stage policies are
  not given (checked against the extracted text, 2026-12-10, while filing
  [SOTA-579](../practices.d/SOTA-579.md))
- **Other hardware** (Table 12, RTX 3090, 125 GB DRAM): 175B FlexGen 0.384,
  4-bit 1.114, Accelerate 0.026, DeepSpeed 0.019. 6.7B 4-bit 120.2
  against 233.8 uncompressed
- **HELM** (Table 9): seven sub-scenarios on OPT-IML-30B in 21 hours,
  dominated by XSum (902 of 1,249 minutes)

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | For offloaded batch generation, a block schedule with the KV cache off the GPU raises throughput several-fold over the training-derived row-by-row policy | moderate | Table 4: 7.32 against 1.57 on 30B in one runtime. One group, OPT only, T4 and 3090, dummy weights |
| C2 | FlexGen is 69× (100× compressed) faster than state-of-the-art offloaders on 175B | weak as a number | Baselines at 0.01 token/s, rounded, in FP16 with their quantization off. Table 19 gives 0.006–0.008, so the ratio's precision is about one figure |
| C3 | Weights and KV cache can go to 4 bits "with negligible accuracy loss" | weak to moderate | Two metrics (Lambada, WikiText) on two models, weights and cache compressed together. No generation task, no cache-only arm |
| C4 | Compression raises throughput by avoiding disk | moderate | 175B: 1.12 against 0.69, and the 4-bit policy holds everything in DRAM. At 6.7B it lowers throughput in four of six settings |
| C5 | The zig-zag block schedule's I/O is within 2× of optimal | proved under stated simplifications | Appendix A.2: activation I/O ignored, no CPU compute, theoretical I/O only. The optimal diagonal schedule is not implemented |
| C6 | The LP policy search finds good policies | weak | §4.3: policies are adjusted by hand when they run out of memory, and "a better policy can be obtained by tuning manually". The ablation compares hand-picked alternatives, not search against no search |
| C7 | Computing attention on the CPU, where the cache is, reduces I/O s-fold and helps | moderate | §4.2 arithmetic; Table 4, 7.32 against 4.03 on 30B. Turned off whenever quantization is on |
| C8 | Pipeline parallelism over offloading GPUs scales decoding super-linearly | moderate | Table 3, four T4 machines. Generation throughput, prefill included, is sub-linear at 32 output tokens |
| C9 | Offloading beats decentralized collaborative inference (Petals) on per-GPU throughput | weak | §6.3 and Figure 4, one 30B workload, Petals in INT8 at batch 2, normalized by GPU count |

## Concepts

- **Throughput-oriented generative inference** — batch jobs where the
  figure of merit is generated tokens per second over the whole job, not
  per-request latency
- **Effective batch size (block size)** — GPU batch size times the number
  of GPU batches that share one load of each layer's weights
- **Zig-zag block schedule** — traverse the layer × token graph a column at
  a time for a block of batches, then advance to the next token
- **Computation delegation** — running decode-time attention on the CPU
  when the KV cache lives there

## Connections

It cites Pope et al. ([LIT-110](../literature.d/LIT-110.md)) for multi-chip inference partitioning and
Orca ([LIT-224](../literature.d/LIT-224.md)) for iteration-level scheduling, which it suggests for mixed
prompt lengths (Appendix A.4). Its offloading lineage is ZeRO-Offload and
ZeRO-Infinity ([LIT-367](../literature.d/LIT-367.md)), which it calls training strategies "suboptimal for
inference". It compares against DeepSpeed ZeRO-Inference (Aminabadi et al.,
2022), Hugging Face Accelerate and Petals (Borzunov et al., 2022), none of
them in the record as papers. Its quantization is group-wise min–max from
Q-BERT, and it places itself beside LLM.int8() ([LIT-586](../literature.d/LIT-586.md)), GPTQ ([LIT-081](../literature.d/LIT-081.md)) and
Dettmers and Zettlemoyer's 4-bit scaling laws, which it calls concurrent.
vLLM's PagedAttention ([LIT-112](../literature.d/LIT-112.md)) appeared six months later and serves the
opposite regime, weights resident.

## Recommendations

- **R1** — For latency-insensitive batch generation with a model larger than
  GPU memory, keep the KV cache and activations in host memory, and load
  each layer once per block of GPU batches rather than once per batch.
  Overlap the next layer's weight load with the current compute.
  *Topic:* inference-optimization. *Status:* experimental. *Strength:*
  moderate (C1). *Applies when:* the weights cannot stay resident and
  latency of hours per block is acceptable
- **R2** — With the KV cache on the CPU and long prompts (s ≥ 512), run
  decode attention on the CPU. *Strength:* moderate (C7). Not compatible
  with this paper's quantization
- **R3** — When offloading spills to disk, compress weights and KV cache to
  4 bits group-wise (g = 64) to fit in DRAM. *Strength:* weak for accuracy
  (C3), moderate for throughput at 175B (C4). Not for models that fit
- **R4** — Choose the placement with a cost model of the actual bandwidths
  and capacities. *Strength:* weak (C6)

## Bearing on the record

R1, with R2 and R3 as its conditions, is filed as [SOTA-477](../practices.d/SOTA-477.md), `Proposed`.
R4 agrees with [SOTA-228](../practices.d/SOTA-228.md)'s instruction to choose a layout from a cost model,
in a regime that paper does not cover: one GPU, three memory tiers. R3
bears on [SOTA-340](../practices.d/SOTA-340.md), which says weight-only 4-bit buys little at high batch:
that holds when the weights are resident and the matmul is the cost. Here
the cost is bytes over PCIe and disk, and 4-bit weights plus cache raised
175B throughput at block 144. That is a condition worth adding there, not
a contest. No record practice covers KV-cache quantization, and C3 is too
thin to start one.

## Limitations

- One group, OPT models only, two GPU types, dummy weights for throughput
- Baselines run in FP16 with quantization disabled, so every compressed
  comparison against them is unmatched in precision
- Headline 175B throughput benefits from the OS page cache (0.69 against
  0.49)
- 32 output tokens in the main tables; equal-length synthetic prompts;
  variable lengths handled by padding, 75–79% efficient on two HELM tasks
  (Table 25)
- The accuracy evaluation is perplexity and one next-word task
- Sparse attention is "preliminary" (§5)
- Of this note: plots were not inspected

## Open questions

- Does the block schedule's gain survive against a modern baseline that
  also offloads the KV cache, on real weights and variable prompt lengths?
- How much of the 4-bit KV cache's accuracy cost is hidden by compressing
  it together with the weights and scoring only perplexity?
- With grouped-query or latent attention shrinking the cache ([SOTA-109](../practices.d/SOTA-109.md),
  [SOTA-147](../practices.d/SOTA-147.md)), does the bottleneck return to the weights and change the best
  placement?
