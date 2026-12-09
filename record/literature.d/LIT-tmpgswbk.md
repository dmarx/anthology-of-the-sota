---
status: Active
title: 'Over-Tokenized Transformer: Vocabulary is Generally Worth Scaling'
version: 1
tags:
- representation-and-encoding
- model-architecture
- training-optimization
- systems-optimization
- tiny-models
date: '2026-12-09'
published: '2025-01-28'
arxiv: '2501.16975'
first_author: 'Huang'
keywords:
- 'over-encoding'
- 'over-decoding'
- 'n-gram-embedding'
- 'hashed-embedding'
- 'input-vocabulary'
- 'output-vocabulary'
- 'vocabulary-scaling'
- 'multi-token-prediction'
- 'mixture-of-experts'
- 'embedding-offloading'
implementations: []
compared_against:
- LIT-154
- LIT-163
- LIT-160
- LIT-tmpco7id
summary: >-
  Huang et al. (ByteDance Seed, 2025), [ARXIV-2501.16975](https://arxiv.org/abs/2501.16975), ICML 2025. Keeps
  the tokenizer and the output vocabulary, and adds to the input embedding
  the sum of hashed 2- and 3-gram embeddings from tables of up to 12.8M
  rows. Single runs, tokens and FLOPs matched, total parameters not: on
  OLMoE-1.3B (500B tokens) the table adds 13.1B parameters to a 1.3B model,
  training loss falls 2.554 → 2.472 and the five-task average rises 0.510 →
  0.524. On dense OLMo2 a 400M model with the table is plotted level with a
  1B baseline in loss. Training loss falls about 0.0256 per decade of table
  rows, fitted on one model. The output-vocabulary result, that a larger one
  hurts small models, is from a synthetic grammar only.
---

<!-- inactive-ok-file: SOTA-326, SOTA-tmpeitjy, THEORY-tmpyj4as — Proposed. The n-gram memory practices and theory this paper is read against; it is filed as evidence on one of them and as moving none -->

# LIT-tmpgswbk: Over-Tokenized Transformer: Vocabulary is Generally Worth Scaling

Huang, Zhu, Wu, Zeng, Wang, Min and Zhou, ByteDance Seed (2025) —
[ARXIV-2501.16975](https://arxiv.org/abs/2501.16975), submitted 28 January 2025, v2 23 May 2025, published at
ICML 2025 (PMLR 267). No code release is named.

## Key takeaways

- **Two vocabularies, not one** (§1, §3.1): the input vocabulary is a
  lookup whose cost does not grow with its size, and the output vocabulary
  is a dense softmax whose cost does. The paper argues they should be
  scaled separately. The evidence that they *behave* differently is a
  synthetic context-free grammar (Figure 2) with GPT-2 models of 2.4M and
  85M parameters: 3-gram *input* tokens helped both sizes, 3-gram *output*
  tokens helped the 85M model and hurt the 2.4M one. Accuracy curves only,
  no numbers in the text
- **Over-Encoding (OE)** (§3.2, Eq. 5, Appendix A): keep the base tokenizer
  and its V-row embedding, and add the embeddings of the 2-gram and 3-gram
  ending at each token. Each n-gram id is reduced modulo m into a table of
  m rows, split into k narrower tables of width d/(k(n−1)) projected back
  to model width. The sum is divided by 1 + k(n−1). No gate, no
  convolution, read once at the input. Defaults: n = 3, m = 12.8M (OE-12.8M)
- **Dense, OLMo2 setup** (§4.1, Figure 1): 151M, 400M and 1B dense
  parameters, 400B tokens for the two smaller and 1T for 1B, with a
  100,278-token base vocabulary. OE-12.8M at 400M is drawn level in
  training loss with the 1B baseline, at 400B tokens. The abstract says
  "double-sized", §4.1 says 2.5×. The x-axis counts dense parameters only.
  The table itself is billions of parameters, and the paper does not print
  its size for the dense models
- **The 1B run** (Figure 4): training loss gap 0.12 at 400B tokens and 0.14
  at 1T. The "5.7×" convergence speedup and the 2.6–3.9× downstream
  speedups are read off smoothed curves, one run each
- **MoE, OLMoE setup** (Table 1, 500B tokens, base vocabulary 50,280):
  OLMoE-1.3B (260M active) loss 2.554 → 2.472, five-task average 0.510 →
  0.524, embedding parameters 51M → 13.1B. OLMoE-7B (1.3B active) loss
  2.305 → 2.229, average 0.601 → 0.608, embedding parameters 102M → 26.3B.
  The table is added **on top**: no experts are removed. The loss gain
  holds across scales and the downstream gain halves, which the authors
  "hypothesize" is overlap between expert and embedding sparsity
- **The log-linear fit** (§4.2, Figure 5, Figure 9): n = 2, k = 1, m from
  20K to 12.8M on OLMoE-1.3B at 500B tokens. Training loss
  L = 2.6754 − 0.0256 log₁₀ m, about 0.015 per 4× rows. One model, one run
  per m, training loss. The abstract's "regardless of model size" rests on
  this and on three points per size in Figure 1
- **What makes OE work** (Tables 2–4, equal embedding parameters within
  each comparison): splitting a table into k narrower slices helps (C-2
  2.511, C-4 2.503); adding 3-grams helps (C-6 2.495); the 12.8M default
  reaches 2.472 (C-8). Without the 1-gram embedding a 2-gram table is
  *worse* than the baseline (2.785 against 2.714, 50B tokens). Making m a
  multiple of V, which forces collisions, cuts the gain (2.702 against
  2.678). Tables 3 and 4 are at 50B tokens
- **Cost** (§3.3, §4.4, Tables 6–8): forward FLOPs +0.38% and +0.35%.
  Training throughput −4.6% (1.3B, 32 A100) and −8.3% (7B, 64 A100), with
  the table row-sharded across data-parallel ranks and read by all-to-all.
  Under plain FSDP the paper reports a 25% slowdown and out-of-memory above
  m = 5×10⁶. Inference on one A100 with the table offloaded to CPU: dense
  1B decode at batch 1 falls 136.2 → 126.6 tokens/s (−7%), at batch 64
  1422.1 → 1407.4 (−1%)
- **Over-Decoding and MTP** (§4.3, Table 5, Appendix C): on OLMoE-1.3B,
  MTP (one extra head, weight 0.1) and DeepSeek-V3's sequential MTP each
  leave loss and downstream unchanged. Sequential MTP on top of OE
  (OT-12.8M) gives average 0.537 against OE's 0.524, with loss 0.009 worse.
  Appendix C's product-decomposed 2-gram output overtakes the baseline in
  loss only after about 200B tokens, and moves downstream by under a point
- **In-house** (Appendix B.5, Table 9): a 400M-active, 4B-total MoE, 600B
  in-house tokens, m = 36M. Few-shot TriviaQA 39.7 → 49.0, C-Eval 61.3 →
  68.3, GSM8K 40.6 → 46.2, MMLU 54.8 → 57.9. Not reproducible, one run

## Standing in the anthology

**Filed as the earliest token-level n-gram input-memory paper in the record (BLT, [LIT-tmpqo6u9](LIT-tmpqo6u9.md), put hashed byte n-gram embeddings into a byte encoder six weeks earlier), and the
one that frames it as vocabulary.** Engram ([LIT-tmpco7id](LIT-tmpco7id.md)) names
OverEncoding as the n-gram embedding work before it. Its §3.2 ran
OverEncoding as the baseline for adding memory on top of a fixed 3B MoE,
and found it gained less than Engram from the same number of table
parameters. That comparison is Engram's, not this paper's. The Qwen report
[LIT-152](LIT-152.md) credits the n-gram generalization of lookup memory to this paper
among others. The design differences that matter for [SOTA-326](../practices.d/SOTA-326.md) are that OE
has no gate and is read at the input, before the first layer, where Engram
and Qwen read a gated table at layer 2.

**What it measures on vocabulary, and what it does not.** It scales only
the *input* side, with the base tokenizer and output vocabulary held fixed.
Tokens and per-token FLOPs are matched to the baseline. Total parameters
are not: the table is the largest part of every OE model. Embedding
parameters are counted in Table 1 and left off Figure 1's axis. Nothing
here varies the base tokenizer's vocabulary on natural language, or ties
or unties anything. §3.2 says the 1-gram embedding is kept "consistently
with the original Transformer to align with the tied weight design". It does
not say whether the OLMo2 and OLMoE baselines tie.

**The baselines and the MTP arms.** The dense runs keep OLMo 2's training
configuration ([LIT-154](LIT-154.md)) with the architecture resized to 151M, 400M and
1B, and compare OE against those rebuilt baselines rather than against
released checkpoints. Table 5 ran MTP ([LIT-163](LIT-163.md)) and DeepSeek-V3's
sequential MTP ([LIT-160](LIT-160.md)) on OLMoE-1.3B at 500B tokens: neither moved loss
or the downstream average at that size, which fits [LIT-163](LIT-163.md)'s own
finding that MTP's benefit grows with model size. Sequential MTP stacked on OE
added 1.3 points of average.

**What the abstract omits** ([DP-010](../../docs/design-principles.md#dp-10)). "Comparable to double-sized
baselines with no additional cost" counts cost in FLOPs. The OE model holds
billions more parameters than the baseline it matches, training throughput
falls 4.6–8.3%, and batch-1 decode falls 7%. "Regardless of model size" is
true of loss on five models. On MoE the downstream gain halves from 1.3B to
7B. The output-vocabulary claim in the conclusion, "harmful and difficult
to learn for smaller models", has only the synthetic grammar behind it.
Every comparison is a single run, and no seeds or error bars are reported.

Read in full — [NOTE-tmp5isgj](../notes.d/NOTE-tmp5isgj.md).
