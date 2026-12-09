---
status: Active
title: 'DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression'
version: 1
tags:
- inference-optimization
- attention-techniques
- model-architecture
- numerics-and-precision
- systems-optimization
- training-optimization
- multimodal-learning
- adaptation-and-tuning
- agents-and-environments
date: '2026-12-09'
published: '2026-09-17'
arxiv: '2609.19969'
first_author: 'Xu'
keywords:
- 'kv-cache-compression'
- 'cross-layer-kv-sharing'
- 'sparse-attention'
- 'causal-encoder-decoder'
- 'fp4-kv-cache'
- 'sliding-window-attention'
- 'mixture-of-experts'
- 'engram'
- 'hyper-connections'
- 'speculative-decoding'
- 'reasoning-effort-control'
- 'multimodal'
- 'agentic-rl'
implementations:
- huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash
extends:
- LIT-139
- LIT-tmpco7id
- LIT-140
summary: >-
  DeepSeek-AI (2026), [ARXIV-2609.19969](https://arxiv.org/abs/2609.19969). A multimodal MoE with 552B backbone
  and 196B Engram parameters, activating 8B per token in prefill and 16B in
  decode, trained on 45T tokens. Layer-shared sparse attention (CSA2) and an
  FP4 cache bring the global KV cache to 890 bytes per token, about a
  quarter of DeepSeek-V4-Flash's. The report credits the model with
  "substantially better performance" than V4-Flash, but no isolated
  component is measured. Every architectural change is reported in words
  ("comparable", "negligible", "marginal"), never with a number. At the base
  model, long-context LongBench-V2 moves from 44.7 to 45.2.
---

<!-- inactive-ok-file: SOTA-tmpih9oi, SOTA-tmpzl9pt, SOTA-tmple5w7, SOTA-326, SOTA-tmpeitjy — Proposed. The first three are filed from this paper in this contribution; the last two are the Engram contest this paper is named as not moving -->

# LIT-tmpqqtcd: DeepSeek-V4.1-Flash: Pushing the Limits of KV Cache Compression

DeepSeek-AI (2026), first listed author Anyi Xu (authors alphabetical by
first name), [ARXIV-2609.19969](https://arxiv.org/abs/2609.19969), submitted 17 September 2026. Weights on
Hugging Face. The successor to DeepSeek-V4-Flash, from the V4 report
[LIT-139](LIT-139.md).

## Key takeaways

- **The model** (§2.1, §4.2.1): 40 layers at d = 5120, split into a
  20-layer causal encoder and a 20-layer decoder, 1 shared and 384 routed
  experts with 6 active, mHC with 4 streams. 552B backbone parameters plus
  196B of Engram tables. Native image input through a ViT trained from
  scratch, with multimodal data in pretraining from the start (7:1 text to
  multimodal tokens). 45T tokens at a fixed 100.6M-token batch
- **Three axes of KV compression, and this model moves along the third**
  (§2.3). The paper names three multiplicative axes: the size of each entry
  (GQA, MLA), the sequence (pool every m tokens into one entry, as CSA and
  HCA did in V4) and the layer (reuse another layer's cache). V4.1 drops
  HCA. Its encoder compresses the sequence only 2:1 and its decoder not at
  all (m = 1). Most of the saving comes from sharing instead: 38 global-attention
  layers read 4 distinct caches. Each group of layers computes main KV and
  indexer keys once, in a *Full* layer. *Reindex* layers rescore those keys
  with their own indexer query and pick a fresh top-512. *Reuse* layers take
  both the cache and the selection
- **The Causal Encoder-Decoder** (§2.2): after YOCO ([LIT-tmplw6hm](LIT-tmplw6hm.md)), the decoder's global KV
  is projected from the encoder's last hidden state, so prefill runs only
  the encoder for global attention. That is why prefill activates 8B
  parameters and decode 16B, and why prefill compute roughly halves. Every
  layer keeps its own sliding-window (SWA) branch
- **FP4 main KV cache** (§2.4.4): E2M1 values with one E4M3 scale per 16
  channels (NVFP4 without its global scale), learned by QAT in
  post-training, quantized after RoPE. The SWA cache stays FP8 "due to its
  sensitivity to quantization". The magnitude argument for dropping the
  global scale: the 512-channel latent is bounded near √512 ≈ 22.6, observed
  near 10, against a format maximum of 2688
- **890 bytes per token** of global KV, about 1/4 of V4-Flash, and 1/437 of
  DeepSeek-V1 (Figure 1b). The record checked this against §4.2.1: three
  encoder caches at m = 2 and one decoder cache at m = 1, each entry 288
  bytes of FP4 main KV plus 68 of FP4 indexer key, gives exactly 890 if the
  indexer key is 128-dimensional MXFP4. The paper does not show that
  arithmetic
- **SWA Bounded Replay** (§3.2): rebuild a missing sliding-window cache by
  replaying only the last n_win = 128 tokens rather than the L × n_win an
  exact rebuild needs. That lets the persistent prefix cache on SSD drop SWA
  KV entirely, for about 1/8 of V4-Flash's persistent footprint. The rebuilt
  state is not the exact state, and the paper says so
- **Single-Pass mHC** (§2.4.1): each block uses the input-mixing
  coefficients its predecessor computed, which removes a data dependency.
  A fused kernel then reads and writes the residual once. Activation traffic
  falls from (4n+4)d to the (2n+2)d lower bound, half the original. That is
  an analytical count, not a timing
- **Engram adopted, changed, not ablated** (§2.4.2, §2.5, §4.2.2): 196B in
  two modules at zero-indexed layers 1 and 14, n-gram orders 2, 3 and 4, 8
  hash heads, about 16M rows per head, FP8 tables. The short convolution is
  dropped as not worth its complexity. The tables train with a
  Sinkhorn-balanced momentum update instead of Adam, still at 5× the base
  learning rate and still without weight decay. Placement is chosen "to
  balance memory usage across training pipeline stages"
- **Other changes, all stated rather than measured**: sparse attention
  trained from scratch at 64K "without any dense attention warmup stages",
  then 1M at 34T tokens. No MTP in pretraining. Speculative decoding instead
  by DSpark, a separately trained 3-block drafter. Head-wise Muon for query
  and key weights. A Sinkhorn-balanced update replaces AdamW for all
  embeddings and the output head. Separate load-balancing biases for image and
  text tokens. A hierarchical indexer (introduced in post-training) restricts
  later decoder indexers to 16,384 candidates chosen by the first
- **Base model** (Table 1, internal harness, single evaluation): against
  V4-Flash-Base and V4-Pro-Base. MMLU-Pro 74.1 against 68.3 and 73.5;
  HumanEval 79.4 against 69.5 and 76.8; SimpleQA-Verified 42.3 against
  30.1 and 55.2; LongBench-V2 45.2 against 44.7 and 51.5. It is below
  V4-Flash-Base on AGIEval, BBH, DROP and MGSM (80.2 against 85.7)
- **Chat model** (Table 3, max effort): DeepSWE v1.1 74.2 against
  V4-Flash's 54.4, Terminal-Bench 2.1 90.6 against 82.7, Codeforces 3471.
  Terminal-Bench 4.0 31.2 against Opus-5's 51.8
- **Reasoning effort as a trained knob** (§5.1.4, §5.3.2, Appendix C): a
  scalar 1–100 in the system prompt. Advantages are normalized within
  (prompt, effort) subgroups, and a length penalty's coefficient decays
  exponentially with effort. Effort 25 → 100 takes the eight-benchmark
  reasoning average from 67.1 to 76.3 and DeepSWE from 66.0 to 74.2, for
  about 2.5× the output tokens. The API's low, high and max are 50, 75 and
  100
- **Post-training** "introduces no algorithmic innovation" (§5.1): SFT, RL
  and on-policy distillation from over 40 teachers, as in V4. The authors
  attribute "essentially all of the observed gains" to synthesized tasks and
  environments. Asynchronous rollouts with sample-level dispatch, chosen
  after batch-level dispatch oscillated and prompt-level dispatch stalled
  on long-tail samples (§5.2.1)
- **Multi-agent** (§5.3.5, "preliminary"): a lead agent with spawned
  teammates beats a single agent at every wall-clock deadline. ProgramBench
  Almost@1 30.04% against 20.39% at 8 hours; FrontierSWE v2 Mean@5 32.90%
  against 28.20% at 20 hours

## Standing in the anthology

**Filed as the next step of the V4 line, and as the first report in the
record to share the KV cache across layers in sparse attention.** It extends [LIT-139](LIT-139.md)
in design throughout. It keeps V4's CSA indexer, shared-KV latent and
sliding-window branch. It removes HCA and the overlapping compressor. It
replaces the per-layer cache with sharing, and the paper's §1 calls V4 "an
SWA-based local-processing backbone augmented with compressed global
context". It extends [LIT-tmpco7id](LIT-tmpco7id.md) by shipping Engram at 196B, about ten times
the largest table that paper trained (18.5B), with three changes and no ablation. It
extends [LIT-140](LIT-140.md) with Single-Pass mHC: the mixing coefficients are shifted
by one block, which costs "negligible" quality by the paper's account and
halves activation traffic by its count. Read in full: [NOTE-tmpnk0r0](../notes.d/NOTE-tmpnk0r0.md).

**Adoption almost everywhere, measurement almost nowhere** ([DP-005](../../docs/design-principles.md#dp-5)). The
report changes more than a dozen things at once and compares the result
with V4-Flash and V4-Pro. Those models had different data (32–33T against
45T, text only against multimodal), different size and a different
post-training pipeline. No table isolates CED, CSA2's sharing, FP4, bounded
replay, Single-Pass mHC, Engram or any optimizer change. The components are
reported in words: "comparable to the baseline", "negligible", "marginal",
"barely compromises", "outperforms". Three practices are filed from it,
all `Proposed`, each with what would settle it: layer-shared KV with
re-selection ([SOTA-tmpih9oi](../practices.d/SOTA-tmpih9oi.md)), an FP4 KV cache from QAT ([SOTA-tmpzl9pt](../practices.d/SOTA-tmpzl9pt.md))
and trained reasoning-effort control ([SOTA-tmple5w7](../practices.d/SOTA-tmple5w7.md)). The last is the only
one with a measurement behind it, and that measurement is the knob's
response, not a comparison with another method.

**What the abstract omits** ([DP-010](../../docs/design-principles.md#dp-10)). "Substantially better performance than
the baseline" is about a baseline trained on fewer tokens, without images,
at 284B rather than 552B. The KV-compression question is whether long
context survived, and the one long-context base benchmark, LongBench-V2,
moves half a point (44.7 → 45.2) while trailing V4-Pro-Base by 6.3. The
introduction's "world knowledge comparable to V4-Pro-Base" stands against
SimpleQA-Verified 42.3 to 55.2. The introduction's "over 95% of real-world tasks" has no
measurement anywhere in the report. §5.3.3 says accuracy "improves
monotonically" with effort, and Appendix B.2 says it is "not monotone,
with plateaus and dips" across coding scaffolds.

**The hedge that matters is in the conclusion.** "Potential selection errors
in CSA2 and approximate state reconstruction in SWA Bounded Replay may still
cause capability degradation in untested boundary cases" (§6). The two
techniques that make the KV numbers possible are the two the authors name as
uncharacterized.

**What it does not move.** On the Engram contest between [SOTA-326](../practices.d/SOTA-326.md) and
[SOTA-tmpeitjy](../practices.d/SOTA-tmpeitjy.md) it provides no evidence: no table-versus-expert comparison
and no ablation of the table at all. The table is about 26% of all
parameters by the record's arithmetic (196B of 748B), near
[SOTA-tmpeitjy](../practices.d/SOTA-tmpeitjy.md)'s 20–25%, but the paper neither chooses nor justifies that
share. The backbone grew at the same time, from 256 routed experts at
d = 4096 to 384 at d = 5120.
