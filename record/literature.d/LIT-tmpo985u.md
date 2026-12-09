---
status: Active
title: 'EdgeMoE: Empowering Sparse Large Language Models on Mobile Devices'
version: 1
tags:
- inference-optimization
- systems-optimization
- numerics-and-precision
- model-architecture
date: '2026-12-09'
published: '2023-08-28'
arxiv: '2308.14352'
first_author: 'Yi'
keywords:
- 'mixture-of-experts'
- 'on-device-inference'
- 'edge-devices'
- 'expert-offloading'
- 'expert-prefetching'
- 'expert-caching'
- 'cache-eviction'
- 'mixed-precision-quantization'
- 'switch-transformers'
implementations:
- github.com/UbiquitousLearning/mllm
summary: >-
  Yi, Guo, Wei, Zhou et al. (BUPT, 2023; v2 2025 under an IEEE Transactions
  on Mobile Computing header), [ARXIV-2308.14352](https://arxiv.org/abs/2308.14352). Run an MoE on a device by
  keeping the non-expert weights in memory and paging experts from storage.
  Experts get per-expert bitwidths chosen offline against a tolerated
  accuracy loss, and the next layer's experts are guessed from the two
  previous layers' routing and prefetched while the current layer computes.
  On Switch Transformers at batch 1 on a Jetson TX2, the paper reports 2.6–3.0×
  faster decoding than loading experts on demand and 1.19–2.12× faster than
  on-demand INT4 experts, at a set 2% relative Rouge-2 loss. In its one
  ablation, quantization gives three quarters of the gain and prediction a
  sixth. The latency bars are captioned "theoretically predicted values".
---

<!-- inactive-ok-file: SOTA-tmpnevio, THEORY-tmpxasm3 — Proposed, filed from this paper in this contribution -->

# LIT-tmpo985u: EdgeMoE: Empowering Sparse Large Language Models on Mobile Devices

Yi, Guo, Wei, Zhou, Wang and Xu, Beijing University of Posts and
Telecommunications and others (2023) — [ARXIV-2308.14352](https://arxiv.org/abs/2308.14352). v1 is from 28
August 2023. v2 (7 March 2025) carries an IEEE Transactions on Mobile
Computing running header. The arXiv page gives no journal reference. Code
in the mllm engine, github.com/UbiquitousLearning/mllm.

## Key takeaways

- **The split** (§II-B): on Switch Transformers base-16, experts are 86.5%
  of the memory and 26.4% of the compute. So the dense ("hot") weights stay
  resident and the experts ("cold") live on disk or SD card, with a buffer
  of recently used ones in memory. Loading the activated expert on demand
  still makes per-token decoding 3.2–3.9× slower than an all-in-memory
  oracle on a Jetson TX2, and 3.3–3.8× on a Raspberry Pi 4B
- **Per-expert bitwidths** (§III-B): each expert is quantized alone to INT2
  with the rest at INT4, and the accuracy loss is profiled. The least
  sensitive experts then go to INT2 until a user-set loss is reached. The
  quantizer is channel-wise linear, picked because it decompresses fast:
  dequantization costs 2.7% of the I/O time on the TX2. All experts at INT4
  lose 1.30–1.44%. The offline search takes 7.7–28.7 minutes on eight A40s
- **Predict and prefetch** (§III-C): an offline table maps the experts
  chosen at the two previous MoE layers to a distribution over the next
  layer's experts. At run time the most likely 1–3 experts are fetched
  while the current layer computes, until the router decides. A miss falls
  back to an on-demand load. The motivation is that per-expert load is
  balanced, but whole routing paths are skewed: the 20% most frequent paths
  cover over 99% of tokens (Figure 4, on training data)
- **Eviction** (§III-C2): evict experts that are rarely used and whose
  layer is furthest from the current one. Encoder experts are evicted first
- **Static routing needs no prediction** (§III-A): for hash-routed or other
  token-determined layers, "expert activation only depends on the original
  input tokens", so the experts are prefetched by token without a model
- **End to end** (§IV-B, Figure 11, Table II): per-token decoding against
  on-demand expert loading is 2.64–3.03× faster on the TX2 with an SSD and
  2.55–3.25× faster on the Pi. Against on-demand INT4 experts it is
  1.19–2.12× faster, and 1.22–2.77× against STI at equal memory. On an HDD
  the gain over on-demand loading grows to 4.49–4.76×. On ST-base-8 the
  model takes 0.81 GB of storage at 0.89% loss, against 0.85 GB at 2.04% for
  uniform INT4 experts. Energy per token is 17% above the all-in-memory
  baseline on average
- **Ablation** (§IV-D, Figure 18, ST-base-8 on the TX2): per-token latency
  0.789 s → 0.392 s with expert quantization, → 0.305 s adding
  prefetching, → 0.245 s adding the expert buffer
- **Phone** (§IV-B, Figure 15, v2 only): MiniCPM-MoE-8x2B on a Xiaomi 14,
  non-expert weights in INT4 groups of 32. 63% less memory than the
  all-in-memory INT4 model and 25% faster than on-demand INT4 experts. The
  authors say the gain is smaller than on the Jetson because the phone's
  compute is fast and I/O dominates more
- **Scope** (§III-A): one request, decode only. "For scenarios where the
  number of tokens in a single inference is greater than 1, which includes
  two scenarios: the prefiling stage and multiple input requests, EdgeMoE is
  not applicable"

## Standing in the anthology

**Filed as the record's first paper on running an MoE where the experts do
not fit in memory.** The record argues for sparse layers ([SOTA-150](../practices.d/SOTA-150.md)) and
for many small experts ([SOTA-149](../practices.d/SOTA-149.md)), and had nothing on what holding them
costs on a device. It is the source of [SOTA-tmpnevio](../practices.d/SOTA-tmpnevio.md), `Proposed`, and its
routing-path observation is filed as [THEORY-tmpxasm3](../theory.d/THEORY-tmpxasm3.md), `Proposed`.

**It is the routed half of the pattern Engram ([LIT-tmpco7id](LIT-tmpco7id.md)) shows for
tables.** Both keep sparse parameters off the fast memory and fetch them
while earlier layers run. The difference is the address. Engram's n-gram
table is keyed on token ids, so the rows needed are known exactly before
any layer runs, and the fetch can be scheduled with certainty. A routed
expert is keyed on a hidden state, so EdgeMoE has to *guess*, from the
routing so far, and pays for a wrong guess with an on-demand load. The
paper states the boundary itself: for static-routing layers it prefetches
by token without prediction, which is Engram's and Gemma 3n's ([LIT-545](LIT-545.md))
deterministic addressing applied to experts.

**It is not the first expert cache, and not the first expert predictor.**
Huang et al.'s *Towards MoE Deployment* (arXiv 2303.06182, March 2023)
proposed Expert Buffering, keeping hot experts in GPU memory and the rest in
CPU memory. Pre-gated MoE (arXiv 2308.12066, five days before this paper)
predicts the next layer's experts with a retrained gate. Neither is in the
record, and neither is cited here. What this paper adds is the
training-free statistical predictor, per-expert bitwidths, and the device
setting.

**The models are old and small.** All seven in the main evaluation are
Switch Transformers checkpoints ([LIT-189](LIT-189.md)), encoder-decoder with top-1
routing over 8–128 experts, or GPTSAN, a 0.6B top-2 decoder. The abstract
opens with Mixtral-8x7B, which is never run. The one modern MoE, MiniCPM-MoE
8x2B, appears only in the v2 phone experiment and the offline-dataset table.

**What the headline omits** ([DP-010](../../docs/design-principles.md#dp-10)). The abstract gives no numbers.
The introduction's summary disagrees with the body in both versions.
Against the all-in-memory model it says memory falls "by 1.05×–1.18×"; §IV-B
says 2.1× to 38.6×. v1's body said 2.6× to 3.2×, and its speedups over
IO-QEXP were 1.35–1.5×, where v2 says 1.19–2.12×. The Figure 11 caption
says "the height of the bars represents the theoretically predicted values"
and does not say which numbers were measured. The prefetch's hit rate is
never reported; the worst case is described as one "we have never
observed". "Negligible accuracy loss (≤2%)" is the tolerance the user sets,
measured as relative Rouge-2. On MiniCPM-MoE, MMLU falls 50.2 → 48.9 with
the C4 profile, a 2.6% relative loss. The repetitions behind the averages
are not counted and no spread is given.

Read — [NOTE-tmp0j1iw](../notes.d/NOTE-tmp0j1iw.md).
