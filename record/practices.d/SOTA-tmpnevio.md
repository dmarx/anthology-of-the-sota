---
status: Proposed
promote_when: >-
  A group other than the EdgeMoE authors runs batch-1 decoding of a modern
  decoder-only MoE with fine-grained experts (top-k of 64 or more) from
  storage on a device, and separates the three parts against a baseline
  holding the same expert bitwidths: on-demand loading alone, plus a cache,
  plus prediction. It must report the predictor's hit rate and measured,
  not modelled, per-token latency with its spread. Promotes if prediction
  still buys a clear share of the latency there. A system that adopts
  expert offloading without that ablation does not count. Demotes the
  prediction instruction if the hit rate on fine-grained routing is too low
  for the prefetch to beat the cache alone.
title: "To run a mixture of experts that does not fit in device memory, keep the dense weights resident and page the experts: quantize them, cache them, and prefetch the next layer's from the routing so far"
version: 1
tags:
- inference-optimization
- systems-optimization
- numerics-and-precision
- model-architecture
date: '2026-12-09'
source:
- LIT-tmpo985u
# The predict-from-routing-history prefetcher and the per-expert bitwidths
# are first stated here. Keeping hot experts in fast memory and the rest
# further out is older: Huang et al., "Towards MoE Deployment" (arXiv
# 2303.06182, March 2023), not in the record. Pre-gated MoE (arXiv
# 2308.12066) predicted the next layer's experts five days earlier, with a
# retrained gate. Neither is in the record; the body says so.
introduced_by:
- LIT-tmpo985u
extends:
- SOTA-150
consensus: unreplicated
consensus_note: >-
  Unreplicated for the instruction as stated, following SOTA-326's
  precedent: the broad idea has independent adopters, the instruction one
  source. Holding experts outside fast memory and paging them in is something
  several groups did independently in 2023: Huang et al. (expert
  buffering, March), Pre-gated MoE (August), this paper and SwapMoE (both
  late August), and Eliseev and Mazur's Mixtral offloading (December).
  None of them is in the record. They agree on paging and differ on how to
  hide the fetch. The training-free predictor and the per-expert bitwidths
  recommended here rest on this paper alone.
implementations:
- mllm
summary: >-
  Yi, Guo et al. (2023), [LIT-tmpo985u](../literature.d/LIT-tmpo985u.md). On Switch Transformers decoded at
  batch 1 on a Jetson TX2, keeping the dense weights resident and paging
  experts, with per-expert INT2/INT4 bitwidths, a 10-expert buffer and a
  prefetch guessed from the two previous layers' routing, decodes 2.6–3.0×
  faster than loading experts on demand at a set 2% Rouge-2 loss. In the
  one ablation (ST-base-8) quantizing the experts gives about three
  quarters of the gain, prediction about a sixth, the buffer the rest.
  Single request, decode only; old, small, top-1 models; latencies partly
  modelled.
explained_by:
- THEORY-tmpxasm3
---

<!-- inactive-ok-file: THEORY-tmpxasm3, SOTA-326 — SOTA-326 is cited as the deterministic-address case this practice differs from; Proposed, filed from the same paper in this contribution as the account of why the prefetch works -->

# SOTA-tmpnevio: To run a mixture of experts that does not fit in device memory, keep the dense weights resident and page the experts: quantize them, cache them, and prefetch the next layer's from the routing so far

## Source

Yi, Guo, Wei, Zhou et al. (2023), [LIT-tmpo985u](../literature.d/LIT-tmpo985u.md) — §II-B, §III-B, §III-C,
§IV-B (Figure 11, Table II), §IV-D (Figure 18). Read at arXiv v2.

## The practice

This only exists because the feed-forward layers were made sparse
([SOTA-150](SOTA-150.md)). A mixture of experts keeps per-token compute low by holding
many experts and running few. On a device, the experts nobody is using still
have to be stored somewhere. [LIT-tmpo985u](../literature.d/LIT-tmpo985u.md) measured the imbalance on
Switch Transformers base-16: the experts are 86.5% of the memory and 26.4%
of the compute. So split by that line, and work in this order:

1. **Keep the non-expert weights in memory and the experts in storage.**
   Attention, embeddings and norms run for every token. An expert runs only
   when routed to. Fetch an expert when it is needed and keep a buffer of
   recent ones. On its own this is slow: on-demand expert loading made
   per-token decoding 3.2–3.9× slower than an all-in-memory oracle on a
   Jetson TX2, and 3.3–3.8× on a Raspberry Pi 4B.
2. **Quantize the experts, and pick each one's bitwidth.** The cost being
   cut is bytes read from storage, so the quantizer should be cheap to
   undo. The paper chose channel-wise linear quantization, whose
   dequantization cost 2.7% of the I/O time. Quantize each expert alone to
   INT2, rank the experts by the accuracy lost, and move the least
   sensitive to INT2 until a tolerated loss is reached. The rest stay at
   INT4. On ST-base-8 this gave a smaller model than uniform INT4 experts
   (0.81 GB against 0.85 GB) at under half the loss (0.89% against 2.04%
   relative Rouge-2). This was the largest single gain in the ablation.
3. **Prefetch the next layer's experts while this layer computes.** A
   router decides only once its layer's input exists, so you cannot load
   the right expert early by waiting. Guess it instead. Offline, record
   which experts the next layer chose given the choices at the two layers
   before. At run time, load the 1–3 most likely while the current layer
   runs, and fall back to an on-demand load on a miss. The paper also
   evicts by usage frequency weighted by how far the expert's layer is from
   the current one.

The evidence is one ablation, on ST-base-8 on the TX2. Per-token latency
fell from 0.789 s to 0.392 s when the experts were quantized, to 0.305 s
with prefetching, and to 0.245 s with the expert buffer. That makes
quantization about 73% of the gain, prediction about 16%, the buffer about
11%. Across the seven Switch and GPTSAN models, [LIT-tmpo985u](../literature.d/LIT-tmpo985u.md) reports
2.64–3.03× faster decoding than on-demand loading on the TX2, 2.55–3.25× on
the Pi, and 1.19–2.12× faster than on-demand experts held uniformly at
INT4. On a 50 MB/s hard drive the gain over on-demand loading grew to
4.49–4.76×, so the slower the storage, the more this is worth.

**If the routing does not depend on the hidden state, do not predict.** For
hash-routed and other token-determined layers, the paper notes that the
experts can be fetched straight from the input tokens. That is the same
property that lets an n-gram table be held in host memory and prefetched
exactly ([SOTA-326](SOTA-326.md), from Engram and Qwen). Prediction is only needed
because a learned router's address is not known in advance.

## Conditions

- **One request, decode only.** The paper says outright that the method
  does not apply to prefill or to more than one request. With a batch,
  each layer needs the union of many tokens' experts, and the
  weight-loading arithmetic of [SOTA-228](SOTA-228.md) takes over
- **Old, small, top-1 models.** The main evaluation is Switch Transformers
  (0.4B to 26B, encoder-decoder, top-1 over 8–128 experts) and GPTSAN (0.6B,
  top-2). The one modern MoE, MiniCPM-MoE 8x2B on a Xiaomi 14 phone, got
  25% faster than on-demand INT4 experts and 63% less memory than the whole
  INT4 model in memory, with no ablation. The authors say the phone gains
  less because its compute is fast and I/O dominates more
- **Fine-grained experts are the untested case.** [SOTA-149](SOTA-149.md) recommends
  many small experts with several active. That makes each fetch smaller but
  the set of possible paths far larger, and the path skew the predictor
  relies on was measured on top-1 routing over 8 and 16 experts
  ([THEORY-tmpxasm3](../theory.d/THEORY-tmpxasm3.md))
- **The predictor's hit rate is not reported.** The paper calls a total
  miss a worst case "we have never observed" and gives no rate. Its 16%
  share of the ablation is the only measure of what prediction buys
- **Latencies are partly modelled.** Figure 11's caption says the bar
  heights are "the theoretically predicted values"; which numbers were
  measured is not said. The ablation's starting point (0.789 s at 2.5 GB)
  is also not defined, and adding prefetching lowers memory from 1.21 GB
  to 0.78 GB without explanation
- **Accuracy is a tolerance, not a result.** The 2% is set by the user and
  measured as relative Rouge-2 on summarization. On MiniCPM-MoE, MMLU fell
  50.2 → 49.1 or 48.9, depending on the profiling dataset (2.2–2.6%
  relative)
- **Old hardware.** Jetson TX2 and Raspberry Pi 4B, with an SSD, an HDD and
  an SD card. On the TX2 dequantization ran on the CPU because the GPU was
  slower at it

## Precedents not in the record

Expert caching is older than this paper. Huang et al.'s *Towards MoE
Deployment* (arXiv 2303.06182) kept hot experts in GPU memory and the rest
in CPU memory five months earlier. Pre-gated MoE (arXiv 2308.12066)
predicted the next layer's experts five days earlier, by retraining the
gate. EdgeMoE cites neither. The parts first stated here are the
training-free predictor and the per-expert bitwidths. Filing those two
papers would let this practice say whether a retrained predictor beats a
table of routing statistics.

## Known implementations

- mllm, the authors' C++ engine for mobile devices, which carries the
  phone implementation
