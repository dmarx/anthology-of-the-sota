---
status: Active
title: 'Accepted Prefixes Are Not All You Need: A Negative Result on PEFT-Based Block-Diffusion Drafting'
version: 1
tags:
- inference-optimization
- adaptation-and-tuning
- tiny-models
- analysis-and-evaluation
- systems-optimization
- generative-modeling
date: '2026-12-09'
published: '2026-07-14'
arxiv: '2607.12422'
first_author: 'Javat'
keywords:
- 'speculative-decoding'
- 'block-diffusion'
- 'self-speculative-decoding'
- 'same-backbone-drafter'
- 'lora'
- 'draft-cost'
- 'negative-result'
- 'fastmtp'
- 'sglang'
implementations: []
summary: >-
  Javat and Kazakov (2026), [ARXIV-2607.12422](https://arxiv.org/abs/2607.12422). A LoRA adapter (10.1M
  trainable parameters) turns Qwen3-0.6B into a one-step block-diffusion
  drafter of 16 tokens for its own adapter-off self, verified greedily. In
  SGLang at concurrency 1 and temperature 0 it accepts 2.881 tokens a round
  against FastMTP's 1.511, and runs at 34.05 tokens/s against FastMTP's 188.0
  and optimized greedy decoding's 431.4: three repeated runs of one trained
  checkpoint per method, hardware unstated. The paper blames the draft pass,
  which costs as much as the verify pass. Its own numbers say that is a
  factor of two: each pass takes about 42 ms where a greedy step takes
  2.3 ms, in an integration with CUDA graphs, overlap scheduling and the
  radix cache turned off. Free drafting is computed, not measured, at
  67.9 tokens/s.
---

# LIT-tmpp518a: Accepted Prefixes Are Not All You Need: A Negative Result on PEFT-Based Block-Diffusion Drafting

Abdurrahman Javat and Allan Kazakov, Bahçeşehir University (2026),
[ARXIV-2607.12422](https://arxiv.org/abs/2607.12422), submitted 14 July 2026. Eight pages with appendix. No
code release is named.

## Key takeaways

- **The method** (§3, A.2): PEFT-BD. A LoRA adapter (rank 16, alpha 32, on
  every attention and MLP projection) plus diffusion special-token
  embeddings is trained on a frozen Qwen3-0.6B as a BD3LM-style block
  drafter. With the adapter on, the model fills a block of D = 16 masked
  positions in one denoising step. With the adapter off, the same model
  verifies the block and keeps the longest prefix that matches its greedy
  top-1. 605.9M total parameters, 10.1M trainable (1.666%). Trained 10k
  steps at batch 64 on 50k greedy continuations of TULU-3 prompts generated
  by the verifier itself
- **Greedy only.** Verification is "exact greedy top-1 matching" (A.1), at
  temperature 0, so the lossless guarantee is the greedy one, not
  [SOTA-227](../practices.d/SOTA-227.md)'s accept-reject rule under sampling. A local audit found the
  output identical to greedy decoding (Table 2, "exact audit 1.00")
- **The headline comparison** (Table 3, native SGLang, tensor parallel 1,
  concurrency 1, 1,000 held-out prompts, up to 256 new tokens, n = 3
  repeated runs of one trained checkpoint each): PEFT-BD 34.045 ± 0.195
  tokens/s at 2.881 accepted tokens per round; FastMTP 188.011 ± 9.787 at
  1.511; optimized greedy decoding 431.356 ± 4.249. The spread is runtime
  variance on identical deterministic runs, not training or data variance,
  and the accepted-prefix spread is ± 0.000. The GPU is not named anywhere
- **Nothing speculative beat plain decoding.** FastMTP, the baseline, runs
  at 0.44× greedy decoding, and PEFT-BD at 0.079×. Greedy decoding is left
  out of Figure 1 on purpose (A.6), and the abstract does not mention it
- **Profiling** (Table 1, A.5, 20 prompts, stack unstated): 1,769 draft and
  1,769 verify forward calls, 50.285 ms and 50.621 ms mean. That is the
  paper's evidence that drafting costs as much as verifying
- **Draft-cost oracle** (Table 4, computed): scale the draft share
  (0.498) of the measured round time T0 = 0.0846 s down and hold
  acceptance and everything else fixed. Free drafting gives 67.865
  tokens/s. Matching FastMTP would need about 8 accepted tokens a round and
  matching greedy decoding 18.3, more than the block of 16
- **Ablations**, both small and both single runs: two denoising steps
  instead of one drop throughput to 7.29 tokens/s and acceptance to 1.021,
  but the adapter was trained for one step only, which the paper says.
  "Anchored" drafting, never defined in the text, moves acceptance from
  2.826 to 3.046 in the HuggingFace loop with throughput 15.4 to 15.6
- **The paper's scope sentence**: "not a negative result for block
  diffusion or PEFT in general" — not evidence against DFlash-style
  lightweight block-diffusion drafters, EAGLE-style feature drafters or
  adapters broadly (Limitations)

## Standing in the anthology

**Filed as a negative result whose measured failure is larger than its
diagnosis.** The paper's lesson is that a drafter must be cheaper to run
than the verifier, and its cost model, (C_d + C_v)/A against the cost of a
plain step, is [SOTA-227](../practices.d/SOTA-227.md)'s walltime formula in the case where the whole
draft costs one target pass. On that model the result should have been a win. A single-pass
full-backbone draft and a verify pass that each cost one greedy step would
give A/2 = 1.44× at the measured 2.881 tokens. What was measured is 0.079×.
The round takes 84.6 ms. Greedy decoding takes 2.32 ms a token, and
FastMTP's whole round takes 8.04 ms. Even with drafting free, the verify
pass alone would take 42.5 ms, about 18 greedy steps for one 17-token pass
of a 0.6B model. The draft/verify symmetry the title points at accounts
for a factor of two of a 12.7× gap. The rest is per-pass cost in an
integration that disables CUDA graphs, overlap scheduling and the radix
cache and restores scratch KV state every round (A.4), and that serves
against a baseline with CUDA graphs on. The authors assert these
optimizations "would not change the algorithmic bottleneck" (A.4). That is
true of the factor of two and untested for the rest.

**What it can source, and what it cannot.** It is a measured instance of a
condition [SOTA-227](../practices.d/SOTA-227.md) already states, that the only way to lose is drafting
overhead, with the overhead here coming from the serving path as much as
from the draft model. It is one model at 0.6B, batch 1, greedy, one GPU
the paper does not name, and one training recipe. It is a regime where
the paper's own baseline also loses to plain decoding, so it cannot tell a
good drafter from a bad one by speed. It says nothing about block-diffusion
drafters whose draft path is small, and says so. It is evidence for a
`tiny-models` condition, that at this scale an optimized serving stack can
make speculative decoding a slowdown, more than for the title's lesson.
Read in full: [NOTE-tmpm40rm](../notes.d/NOTE-tmpm40rm.md).

Its Table 3, both speculative methods below optimized greedy decoding and the one with the longer accepted prefix the slower, is evidence for [SOTA-tmpcv828](../practices.d/SOTA-tmpcv828.md)'s rule to report in tokens per second against an optimized plain decoder.
