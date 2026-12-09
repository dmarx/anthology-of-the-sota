---
status: Active
title: 'Compressed Convolutional Attention: Efficient Attention in a Compressed Latent Space'
version: 1
tags:
- attention-techniques
- model-architecture
- inference-optimization
- systems-optimization
date: '2026-12-09'
published: '2025-10-06'
arxiv: '2510.04476'
first_author: 'Figliolia'
keywords:
- 'compressed-convolutional-attention'
- 'cca'
- 'ccgqa'
- 'kv-cache-compression'
- 'latent-attention'
- 'grouped-query-attention'
- 'multi-head-latent-attention'
- 'prefill-flops'
- 'value-shift'
- 'mixture-of-experts'
compared_against:
- LIT-008
- LIT-100
- LIT-174
summary: >-
  Figliolia et al. (2025), [ARXIV-2510.04476](https://arxiv.org/abs/2510.04476), Zyphra. Down-project queries, keys and values
  and run the whole attention in the latent, with two causal convolutions on
  q and k, so parameters, KV cache and attention FLOPs all shrink by the
  compression factor. One run per arm. 1B dense on 300B tokens, KV cache at
  1/4 of MHA: CCGQA loss 2.286 against MHA 2.297, GQA 2.297 and MLA 2.321.
  Plain CCA beats only MLA (2.307) and has the lowest benchmark average. The
  MoE results (1.5B total, 50B tokens) behind the abstract's "8× KV
  compression with no drop" are plots with no numbers. Prefill is about
  1.7× faster than MHA at 16k, timed on the attention kernel alone. Decode
  is not measured.
---

# LIT-tmpqt9fd: Compressed Convolutional Attention: Efficient Attention in a Compressed Latent Space

Figliolia, Alonso, Iyer, Anthony and Millidge (Zyphra, 2025),
[ARXIV-2510.04476](https://arxiv.org/abs/2510.04476), submitted 6 October 2025, read at v2 (16 March 2026).
Zyphra later built ZAYA1-8B on it (arXiv 2605.05365).

## Key takeaways

- **The design** (§II.B, Eqs. 7–11): project x down to a latent of width
  E/C for queries, keys and values, and never project back up before
  attention. Queries and keys go through a causal sequence convolution and
  then a grouped sequence-and-channel convolution. "q-k-mean" adds the mean
  of the pre-convolution q and k back to both. "Value-shift" builds half the
  value heads from the current token and half from the previous one. Then
  L2-normalized q and k, a learnable key temperature, RoPE applied directly
  in the latent, and ordinary FlashAttention. Only the output projection
  returns to width E
- **CCGQA** shares key and value heads inside the latent, GQA-style, and
  lets queries be compressed less than keys and values (C1 ≤ C2). The paper
  calls head-sharing and compression orthogonal and combinable
- **What it saves, by count** (Table II): CCA's attention FLOPs, KV cache
  and attention parameters all scale by 1/C. GQA and MLA cut the cache but
  leave training and prefill FLOPs near MHA's. MLA's are slightly higher,
  because of its up-projections. Every efficiency figure in Table II and
  Figure 2 is a formula, not a measurement
- **Dense, 1B, 24 layers, 300B tokens of Zyda-2, one run per arm** (Table
  III), KV cache at 1/4 of MHA for all but MHA. Validation loss: MHA 2.297,
  GQA 2.297, MLA 2.321, CCA 2.307, CCGQA 2.286. Five-benchmark average: MHA
  58.2, MLA 58.2, GQA 57.2, CCA 57.0, CCGQA 58.6. **Plain CCA beats MLA on
  loss and nothing else**; CCGQA is best on both
- **MoE, 1.5B total and about 300–350M active, 28 layers, 50B tokens**
  (§III.B, Figures 4 and 9): CCA at 4× and CCGQA at 8× KV compression,
  against GQA and MLA at 4× and MHA uncompressed. The text says CCA and
  CCGQA reach lower loss than GQA and MLA. No MoE number for any baseline
  appears in the text
- **Ablations** (Tables IV and V, one run each): the convolutions do most of
  the work. Dense loss goes from 2.330 with no convolution to 2.319 with
  two, and 2.315 with q-k-mean and value-shift added. MoE goes 2.280 → 2.252
  → 2.241. One convolution *lowers* the dense benchmark average (56.1 →
  55.4), and so does value-shift alone (56.6 → 56.1). q-k-mean is never
  tested without value-shift
- **Kernel** (§IV, Figures 5–18, one H100, BF16, E = 2048, attention
  operation only): at 16k, CCA-4× prefill is 1.6–1.7× faster than MHA,
  1.3–1.4× faster than GQA-8 and 1.3–1.5× faster than MLA. Backward is
  1.2–1.3× faster. The theoretical factor is 4. The paper puts the gap down
  to fixed overheads, which shrink as sequences grow
- **Not measured**: decode speed, the KV cache in use, long context,
  end-to-end training throughput, and any model above 1.5B parameters.
  The paper says KV-cache results "will be included in a follow-up work"
  (§IV)

## Standing in the anthology

**Filed as the record's first attention that compresses compute as well
as cache, and as its first third-party comparison of MLA with GQA.** It
compares CCA against multi-head attention ([LIT-008](LIT-008.md)), trained as the
uncompressed baseline in every table. It compares against GQA ([LIT-100](LIT-100.md)) at
matched parameters and matched KV cache. At 1B dense, GQA at 1/4 of MHA's
cache matched MHA's loss exactly (2.297) and averaged a point lower on the
benchmarks. It compares against MLA ([LIT-174](LIT-174.md)), built as DeepSeek describes
it, with a decoupled RoPE key shared across heads. At the same cache and
parameter count MLA trained to the highest loss of the five (2.321), while
matching MHA's benchmark average. That is one run per arm at 1B, from a
group proposing a rival design. It is still the only MLA-against-GQA
comparison at matched conditions the record holds. [LIT-174](LIT-174.md)'s own numbers
are against a dense 67B, and the MoE changes there as well.

**What the abstract compresses** ([DP-010](../../docs/design-principles.md#dp-10)). "CCGQA consistently outperforms
both GQA and MLA at equal KV-cache compression on dense and MoE models"
rests on two comparisons, one dense and one MoE, single runs, and the MoE
one has no numbers. The dense CCGQA also is not described consistently. §III.A
says its cache was matched at 1/4 of MHA. The Figure 9 caption says it had
8×. The Figure 3 caption says its FLOPs were matched to GQA and MHA, so
the dense result that beats everything may not be a compute-reduced
model. "8× KV-cache compression with no drop in performance compared to
standard MHA" is read off an MoE loss curve. The introduction says CCA
"outperforms all other methods" in MoE "with 4× less FLOPs". §III.B says
that with half the cache, CCGQA can "match MLA". Plain CCA, the method the
title names, is behind MHA and GQA on dense loss and last on the
benchmarks. The full CCA configuration appears in both Table III and
Table IV with identical benchmark scores, at loss 2.307 in one and 2.315
in the other. The paper does not say why.

**The comparisons are parameter-matched, not FLOP-matched, by design**
(§II.C). In the MoE that has a consequence the paper states as a feature.
The attention parameters CCA saves go to the experts, so the MoE
comparison measures attention and expert size together.

**The underreported sentence is the authors' own hedge** (§V): CCA's
convolutions add an inductive bias that GQA and MLA lack, which "may mean
that CCA outperforms at small scales while the benefits lessen at larger
scales. Testing how CCA performs ... on larger scales would be important to
verify or falsify this hypothesis." Every quality result here is at or
below 1.5B parameters. ZAYA1-8B (arXiv 2605.05365) is that test only if it
compares CCA against an alternative. A Zyphra model shipping Zyphra's
attention is adoption ([DP-005](../../docs/design-principles.md#dp-5)). Read in full: [NOTE-tmp4ayoe](../notes.d/NOTE-tmp4ayoe.md).
