---
number: 426
status: Read
formerly:
- NOTE-tmp0j1iw
paper: LIT-874
title: 'EdgeMoE: Empowering Sparse Large Language Models on Mobile Devices'
version: 1
date: '2026-12-09'
summary: >-
  Dense weights resident, experts paged from storage with per-expert
  INT2/INT4 bitwidths, a buffer, and a prefetch keyed on the two previous
  layers' routing. On Switch Transformers at batch 1 on a Jetson TX2,
  2.6–3.0× faster than on-demand expert loading; quantization is 73% of the
  ablation's gain. Read in full at v2, appendix included; plots read only
  where the text gives values. The introduction's memory figure contradicts
  the body, and Figure 11's bars are "theoretically predicted".
---

<!-- pattern-ok-file: retired-citations SOTA-475, THEORY-135, SOTA-326 — SOTA-326 is named as the deterministic-address contrast; Proposed, named in Bearing on the record as the practice and the account this reading files -->

# NOTE-426: EdgeMoE: Empowering Sparse Large Language Models on Mobile Devices

Read in full from the arXiv v2 PDF (7 March 2025) as extracted text: six
sections, references, Appendix A and the author biographies. The plots in
Figures 2–18 did not survive extraction, so anything shown only in a
figure is recorded as the text states it. Table values were read from the
extracted tables. The v1 PDF (28 August 2023) was checked for the
introduction's summary numbers and the end-to-end results, which changed
between versions (see Limitations). The MiniCPM-MoE and phone experiments
are in v2 only.

## Contribution

An inference engine for mixture-of-experts language models on devices that
cannot hold the experts in memory. Experts live in storage and are paged in.
Two additions hide the paging: per-expert bitwidths chosen offline against
a tolerated accuracy loss, and a prefetch of the next layer's experts
predicted from a table of routing statistics. Expert caching and ahead-of-
time expert prediction both appeared in other work in 2023 (see
Connections). The training-free predictor and the per-expert bitwidths are
this paper's.

## Key insight

**In an MoE the bytes and the FLOPs sit in different weights.** The
experts are most of the memory and little of the compute, so they belong
further down the storage hierarchy. The second half: routing is
load-balanced one layer at a time but not along a token's path through the
layers, so the path so far predicts the next expert.

## Assumptions

- One request, decode only. Prefill and multiple requests are excluded by
  the authors
- Experts are fetched whole from local storage (SSD, HDD or SD card).
  Non-expert weights fit in memory. The memory budget is 1.5–3.5 GB
- Top-1 or top-2 routing. Every main-evaluation model is Switch
  Transformers or GPTSAN; prediction and eviction were designed and tuned
  on them
- Accuracy is relative Rouge-2 on summarization (Xsum, SAMsum), against a
  user tolerance P, 2% by default. The MiniCPM-MoE results add Winogrande,
  HellaSwag, MMLU and PIQA
- Quantization is post-training and data-dependent only through the
  profiling set. No retraining
- Results are averages of "multiple repetitions". Their number and spread
  are not given

## Key results

- **Characterization** (§II-B): ST-base-16 experts are 86.5% of memory,
  26.4% of compute. On-demand expert loading makes per-token decoding
  3.2–3.9× slower than an all-in-memory oracle on a TX2, 3.3–3.8× on a
  Pi 4B (the introduction says "up to 4.1×"). Layer-by-layer swapping
  (STI) spends up to 30.9× as long on I/O as on compute. The decoder is up
  to 93% of inference time
- **Path skew** (Figure 4): the 20% most frequent routing paths cover over
  99% of tokens, on ST-base-8 and -16 with SAMsum and GLUE training data.
  Given experts 3 and 1 at the first two decoder layers, expert 5 is chosen
  at the third 87.1% of the time (Figure 8)
- **Quantization** (§III-B): all experts at INT4 lose 1.30–1.44%. INT2 on
  SAMsum loses 5.82%. Channel-wise linear decompresses 1.1–2.5× faster
  than Gaussian outlier-aware quantization; dequantization is 2.7% of I/O
  time on the TX2. In the two examples given, quantizing one expert to INT2
  costs 0.44% and 0.59%. Offline time 7.7–28.7 minutes on 8 A40s
  (Table I)
- **Memory** (§IV-B, Figure 10): 2.1× to 38.6× less than the whole model
  in memory, and "0.8× to 24.3×" against the whole INT8 model in memory, the low
  end being an increase. About
  180 MB more than on-demand loading, for the 10-expert buffer
- **Per-token latency** (§IV-B, Figure 11): against on-demand loading,
  2.64–3.03× on the TX2 with SSD, 2.55–3.25× on the Pi, 4.49–4.76× on the
  TX2 with HDD. Against on-demand INT4 experts (IO-QEXP), 1.19–2.12×.
  Against STI at equal memory, 1.22–2.77×. Still slower than the whole
  model in memory. On the Pi the whole INT8 model in memory is faster than
  EdgeMoE; on the TX2 it is slower, which the authors put down to the old
  GPU's slow dequantization
- **Per-sample latency** (Figure 12): median under 46 s against 106 s for
  on-demand loading, ST-base-8 on the Pi
- **Storage and accuracy** (Table II): ST-base-8, 0.81 GB at 0.89% loss
  (Rouge-2 0.219), against 0.85 GB at 2.04% (0.215) for IO-QEXP, 0.85 GB at
  20.0% (0.176) for STI, and 2.43 GB at 0.221 for the full model.
  ST-base-16, 0.95 GB at 1.95% (0.240), against 1.03 GB at 3.15% for
  IO-QEXP and 25.1% for STI
- **Energy** (Figure 13): per-token energy 17% above the all-in-memory
  model on average, 1.1% at best
- **Eviction** (Figure 14): with prefetching off, the frequency-and-
  distance policy has the highest hit rate of five, against random, FIFO,
  LRU and LFU. Values are in the figure only
- **Phone** (Figure 15): MiniCPM-MoE 8x2B on a Xiaomi 14 (Snapdragon 8 Gen
  3, 16 GB), non-experts INT4 in groups of 32, 4 big cores. 63% less memory
  than the whole INT4 model in memory, 25% faster than IO-QEXP
- **Offline data** (Table IV): the Xsum and SAMsum profiles give Switch
  Rouge-2 within 0.003 of each other and within 0.005 of the full model. MiniCPM-MoE: MMLU 50.2 → 49.1 (RefinedWeb
  profile) or 48.9 (C4), Winogrande 66.0 → 65.8 or 64.8
- **Ablation** (Figure 18, ST-base-8, TX2): 0.789 s and 2.5 GB, → 0.392 s
  and 1.21 GB with expert quantization, → 0.305 s and 0.78 GB with
  prefetching, → 0.245 s and 0.81 GB with the buffer

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Experts are most of an MoE's memory and little of its compute | strong | §II-B, one model given (86.5% / 26.4%); follows from top-1 routing |
| C2 | On a device, paging experts on demand is dominated by I/O | moderate | §II-B, Figure 3, three Switch models on two devices |
| C3 | Routing paths are concentrated although per-expert load is balanced | moderate | Figure 4 and Figure 8, two Switch models, training data, no control for token identity |
| C4 | Predicting the next layer's experts from the previous two and prefetching cuts latency | weak to moderate | one ablation on ST-base-8 (0.392 → 0.305 s). No hit rate reported |
| C5 | Per-expert bitwidths beat uniform expert quantization at equal loss | weak to moderate | Table II on two models: smaller and more accurate than IO-QEXP. IO-QEXP uses MoQE's quantizer, so the quantizer differs too |
| C6 | Expert quantization is the largest single gain | moderate for the setting | Figure 18, one model, one device: 73% of the latency reduction |
| C7 | 1.19–2.77× faster than memory-optimized baselines | weak as stated | Figure 11 bars are "theoretically predicted values"; the STI comparison is memory-matched but STI loses 20–25% accuracy |
| C8 | Memory falls 1.05–1.18× against the whole model in memory | contradicted | Introduction only. §IV-B gives 2.1–38.6× |
| C9 | Accuracy loss is negligible (≤2%) | weak | The 2% is the user's tolerance. MiniCPM-MoE MMLU loses 2.6% relative under one profile |
| C10 | Frequency-plus-distance eviction beats LRU, LFU and FIFO | weak | Figure 14, two models, values not in the text |
| C11 | First on-device inference engine for MoE LLMs | weak | Not checked against Huang et al. (March 2023, server) or SwapMoE (one day later, edge), the latter cited in v2 |

## Concepts

- **Hot and cold weights** — non-expert weights, used for every token, and
  expert weights, used only when routed to
- **Expert activation path** — the vector of experts one token is routed to
  across all MoE layers
- **Expert buffer** — the in-memory cache of expert weights, sized by the
  memory budget M; 10 experts by default
- **Tolerable accuracy loss P** — the user's bound on relative accuracy
  loss, which the offline bitwidth search targets. A "soft goal"
- **Eviction score** — L = −f / ((S − i + I) mod S) for an expert at layer i
  with frequency f, current layer I, S MoE layers. Highest evicted first.
  Encoder experts get f = 0

## Connections

The models are Switch Transformers checkpoints ([LIT-189](../literature.d/LIT-189.md)), and Figure 2's
loss-versus-expert-count curve is taken from that paper. GShard
([LIT-187](../literature.d/LIT-187.md)) and the original sparsely-gated layer ([LIT-188](../literature.d/LIT-188.md)) are cited
as background. GPTQ ([LIT-081](../literature.d/LIT-081.md)) is the tool used to decide whether to
quantize the non-expert weights. AWQ ([LIT-585](../literature.d/LIT-585.md)) is named as compatible on the
phone. Baselines not in the record: STI (Guo et al., ASPLOS 2023), a
layer-wise swap-and-pipeline engine for dense models by the second author,
and MoQE (Kim et al., 2022), uniform low-bit expert quantization.
SwapMoE (Kong et al., arXiv 2308.15030), cited in v2's related work, swaps
experts on edge devices under a memory budget.

Uncited and earlier: Huang et al.'s Expert Buffering (arXiv 2303.06182),
which keeps hot experts in GPU memory and the rest in CPU memory, and
Pre-gated MoE (arXiv 2308.12066), which retrains the gate to choose the
next layer's experts one layer early. Later, Eliseev and Mazur
(arXiv 2312.17238) did the same for Mixtral.

The nearest work in the record is Engram ([LIT-869](../literature.d/LIT-869.md)) and the
practice built on it and Qwen's report ([SOTA-326](../practices.d/SOTA-326.md)): n-gram tables held in
host memory and prefetched while the first layer runs. There the address
is the token ids, so the prefetch is exact. Here the address is a router's
output, so it must be predicted. The paper's own remark on hash-routed
layers, that their experts can be prefetched from the tokens, is the point
where the two meet.

## Recommendations

- **R1** — To run an MoE whose experts do not fit in device memory, keep
  the non-expert weights resident, page experts from storage, quantize the
  experts first, and prefetch the next layer's experts predicted from the
  routing so far. *Topic:* inference-optimization. *Status:* experimental.
  *Strength:* weak to moderate (C2, C4, C6). *Applies when:* one request,
  decode, storage much slower than compute
- **R2** — Choose expert bitwidths per expert by profiling each expert's
  sensitivity at the lowest bitwidth, and prefer a quantizer that is cheap
  to dequantize over one with a better compression ratio. *Strength:* weak
  (C5)
- **R3** — For token-determined routing, prefetch from the tokens and do
  not predict. *Strength:* argued, not measured

## Bearing on the record

R1 is filed as [SOTA-475](../practices.d/SOTA-475.md), `Proposed`, extending [SOTA-150](../practices.d/SOTA-150.md), with R2
and R3 inside it. C3 is filed as [THEORY-135](../theory.d/THEORY-135.md), `Proposed`, with the
token-identity control as its test. [SOTA-149](../practices.d/SOTA-149.md)'s fine-grained experts are
named in the practice as the case this evidence does not reach. [SOTA-228](../practices.d/SOTA-228.md)
excludes MoE; this paper is the batch-1, device end of the weight-loading
question that practice raises, and does not touch its partitioning claim.

## Limitations

- **The introduction contradicts the body.** "Compared to holding the
  whole model in device memory, EdgeMoE reduces memory footprint by
  1.05×–1.18×" is in both v1 and v2. §IV-B says 2.1–38.6× in v2 and
  2.6–3.2× in v1
- **Numbers moved between versions without comment.** Speedup over
  IO-QEXP is 1.35–1.5× in v1 and 1.19–2.12× in v2; over STI, 1.11–2.78×
  and 1.22–2.77×. The introduction's speedup range moved from 1.11–2.78×
  to 1.19–2.77×
- **Some latencies are modelled.** Figure 11's caption, in both versions:
  "The height of the bars represents the theoretically predicted values"
- **The ablation's baseline is undefined.** "None" takes 0.789 s at
  2.5 GB. 2.5 GB matches the whole model in memory, but the paper says
  EdgeMoE stays slower than that configuration, and EdgeMoE ends at
  0.245 s. Adding prefetching also lowers memory, which is not explained
- **No prediction accuracy is reported.** The 87.1% is one conditional,
  chosen as an example
- **Baselines are not accuracy-matched.** STI loses 20–25% Rouge-2;
  IO-QEXP loses 2–3%; EdgeMoE is tuned to 2%
- **Small, top-1, encoder-decoder models.** Mixtral-8x7B is in the abstract
  and never run
- **Minor errors.** Table I gives ST-b-64 32 experts. Table III's caption
  says base-8 while its header and 96-expert total are base-16. §III-B
  calls the quantizer "dictionary-based" and then channel-wise linear
- Of this note: figures were not inspected, so Figure 8's right panel,
  Figure 14's hit rates and Figure 11's per-model bars are recorded only as
  the text describes them

## Open questions

- What is the predictor's hit rate on held-out text, and how much of it
  does the current token's id alone explain? That decides between
  prefetching by routing history and prefetching by token
- Does the path skew survive fine-grained routing, say 8 of 128 experts?
- With prefetch and buffer held fixed, how much of the gain is the
  per-expert bitwidth rather than INT4-versus-INT2 overall?
- Does any of it hold with batched requests, where each layer needs the
  union of many tokens' experts?
