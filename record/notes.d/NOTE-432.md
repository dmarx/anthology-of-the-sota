---
number: 432
status: Read
formerly:
- NOTE-tmp4ayoe
paper: 'LIT-878'
title: 'Compressed Convolutional Attention: Efficient Attention in a Compressed Latent Space'
version: 1
date: '2026-12-09'
summary: >-
  Attention run entirely in a down-projected latent, rescued by two causal
  convolutions on q and k. At 1B dense, 300B tokens, one run per arm and
  KV cache at 1/4 of MHA: CCGQA 2.286 against MHA and GQA 2.297 and MLA
  2.321. Plain CCA beats only MLA. The MoE and 8× results are curves with
  no numbers, the speedups are attention-kernel timings, and decode is not
  measured. Read in full at arXiv v2, appendix included.
---

<!-- pattern-ok-file: retired-citations SOTA-023 — Superseded, named as the predecessor this paper is measured against -->
<!-- pattern-ok-file: retired-citations SOTA-024 — Superseded, named as the predecessor this paper is measured against -->
<!-- pattern-ok-file: retired-citations SOTA-473 — Proposed, named as a practice this paper bears on -->
# NOTE-432: Compressed Convolutional Attention: Efficient Attention in a Compressed Latent Space

Read in full from the arXiv v2 PDF (16 March 2026) as extracted text:
five sections, references, and Appendices A (PyTorch code), B (MLA
inference), C (loss plots) and D (kernel setup). v1 (6 October 2025) was
not compared. None of Figures 1–18 was inspected. They are plots, and the
loss curves for the MoE comparison exist only as figures, so every MoE
comparison with a baseline is recorded here as the text describes it.

## Contribution

An attention that compresses compute, not only the cache. GQA shares key
and value heads and MLA stores a low-rank latent, but both still attend at
full width, so training and prefill cost what MHA costs. CCA attends inside
the latent, so attention FLOPs, KV cache and attention parameters all fall
by the compression factor C. The paper's finding is that this costs
quality unless the latent queries and keys are convolved first. It also
argues that head-sharing and latent compression are independent and can be
combined (CCGQA).

## Key insight

**A compressed attention can be cheap and still good if a little
computation is spent in the latent.** Down-projecting and attending
directly ("0 convs") gave the worst loss in both ablations. Two short
causal convolutions over q and k recovered most of the gap at almost no
parameter or FLOP cost, because at width E/C those operations are small.
The paper's §V puts it as a direction rather than a result: "carefully
chosen additional operations ... on the compressed latent query, key, and
value vectors" can buy back what compression takes away.

## Assumptions

- Llama-3-style decoder. Dense: 1B parameters, 24 layers. MoE: 1.5B
  total, active given as 300M (§II.C) and 350M (§III.B, Appendix C), 28
  layers. Zyphra's own MoE architecture, not described further
- Zyda-2 subset. Dense 300B tokens, MoE 50B. The training sequence length
  is not given anywhere
- E = 2048 in the FLOP plots and kernel benchmarks. The model widths of
  the trained 1B and MoE models are not stated
- Matched total and active parameters, and matched KV cache except MHA.
  Not matched on FLOPs, deliberately, "to give decode-focused methods such
  as MLA and GQA a fair chance" (§II.C). How parameters were matched in
  the dense model, where CCA's saved attention parameters went, is not
  said. In the MoE they went to larger experts (§III.B)
- Head configurations. Dense: CCA 4 query and 4 KV heads; CCGQA 16 query
  and 4 KV heads. MoE: CCA 4/4 (4×); CCGQA 8 query (2×) and 2 KV heads
  (8×). Head dimensions and the convolution kernel sizes are not given
- One run per configuration. No seeds, error bars or significance tests

## Key results

- **Dense, Table III** (KV at 1/4 of MHA except MHA): validation loss MHA
  2.297, MLA 2.321, GQA 2.297, CCA 2.307, CCGQA 2.286. Average of
  HellaSwag, ARC-E, ARC-C, PIQA and Winogrande: 58.2, 58.2, 57.2, 57.0,
  58.6. CCGQA leads on HellaSwag 59.6 and Winogrande 59.7. MHA leads ARC-E
  63.4 and ARC-C 37.2. The 1.4-point Winogrande difference between MLA and
  GQA is the size of the gaps being read
- **MoE, Figures 4 and 9a–b**: described as CCA and CCGQA below GQA and
  MLA at equal parameters, with CCGQA at half their cache, and no drop
  against MHA at 8× compression. No values in the text. §III.B words the
  CCGQA result as "we can match MLA when halving KV-cache"
- **Ablation, dense, Table IV** (loss / average): 0 convs 2.330 / 56.1; 1
  conv 2.327 / 55.4; 2 convs 2.319 / 56.6; + value-shift 2.317 / 56.1; +
  q-k-mean 2.315 / 57.0. The last row has the same benchmark scores as
  Table III's CCA row, at loss 2.315 against 2.307
- **Ablation, MoE, Table V** (loss): 2.280, 2.264, 2.252, 2.248, 2.241, the
  same five settings
- **Kernel** (§I, §IV, Appendix D; one H100, BF16, E = 2048, d_h ∈ {64,
  128, 256}, S 512–16k, attention operation only): at 16k, CCA-4× prefill
  1.6–1.7× faster than MHA, 1.3–1.4× faster than GQA-8, 1.3–1.5× faster
  than MLA. Forward causal 1.6–1.9× faster. Backward (non-causal only)
  1.2–1.3× faster. CCA-2×8× (C1 = 2, C2 = 8) is 1.3–1.4× faster than MHA
  and 1.1–1.3× faster than GQA-8. The MHA kernel the timings compare against is not
  identified. "Prefill" is not said to be causal. The abstract's "about
  1.7×" and "about 1.3×" are the tops of these ranges, and C = 4 was the
  ideal
- **Counted, not measured**: Table II and Figure 2 (parameters, cache,
  prefill and decode FLOPs), and §V's "beat MLA with 16× less decoding
  FLOPs"

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | CCGQA beats GQA and MLA at equal KV cache, dense and MoE | weak–moderate | Dense: one run per arm at 1B/300B, loss gap 0.011 to GQA and 0.035 to MLA. MoE: one run per arm at 1.5B/50B, figure only. Dense cache ratio stated two ways (4× in §III.A, 8× in Figure 9) |
| C2 | CCA alone beats MLA at matched parameters and cache, with fewer FLOPs | weak | Dense loss 2.307 against 2.321, but benchmark average 57.0 against 58.2. MoE: figure only |
| C3 | 8× KV compression with no drop against MHA (MoE) | weak | Figure 4 and 9a–b, single runs, no values in the text, 50B tokens |
| C4 | Convolving latent q and k is what makes compressed attention work | moderate | Tables IV–V, two settings, single runs: 0 → 2 convs is −0.011 dense and −0.028 MoE loss. A single conv lowers the dense benchmark average |
| C5 | q-k-mean and value-shift add a small further gain | weak | −0.004 dense, −0.011 MoE. Value-shift alone lowers the dense average. q-k-mean never tested alone |
| C6 | CCA reduces prefill and training latency | strong for the attention kernel | Figures 5–18, one H100, measured. Not end to end, no throughput of a training run |
| C7 | CCA's smaller cache will speed decoding | unsupported | Stated twice (§IV, Appendix D) as for follow-up work |
| C8 | MLA's shared RoPE key "imposes a steep penalty" (CCMLA) | weak | Appendix B. One CCMLA curve in Figure 9, no number |
| C9 | CCGQA suits tensor parallelism better than MLA | unsupported | Appendix B, roofline and design argument. Nothing is run under TP |
| C10 | The advantage may shrink at scale, because of CCA's inductive bias | the authors' hypothesis | §V. Every result is at or below 1.5B |

## Method

1. q̃ = x W̃_Q, k̃ = x W̃_K, each E → E/C (keys E/C2 in CCGQA).
2. Concatenate q̃ and k̃ and apply a depth-wise causal sequence convolution,
   then a grouped convolution mixing sequence and channels within a head
   (Eq. 8).
3. q-k-mean (Eq. 9): the mean of pre-convolution q̃ and k̃ is added to the
   convolved q̃, and its group mean to k̃. A skip connection that also
   shares information between q and k.
4. Value-shift (Eq. 10): ṽ_t = W̃_V x_t and v̄ = W̃_V̄ x_{t−1}, each feeding
   half the value heads. No convolution on values. CCMLA found sequence
   convolutions on values "empirically poor".
5. L2-normalize q̃ and k̃, scale by √d_h, multiply keys by a learnable
   temperature β, apply RoPE in the latent (Eq. 11).
6. Standard attention in the latent. W̃_O maps E/C → E.
7. CCGQA: key and value heads shared in groups within the latent, with the
   query latent wider than the key latent.

The fused H100 kernel runs the convolutions, normalization, q-k-mean and
value-shift as prologues and epilogues around an online-softmax attention.

## Concepts

- **Compression factor C** — E divided by the latent width. In CCA it
  applies to queries, keys and values alike. In CCGQA, C1 is for queries
  and C2 ≥ C1 for keys and values
- **Parameter compression versus parameter sharing** — the paper's split:
  MLA and CCA compress the K and V projections, GQA and MQA share them.
  "Orthogonal" here means the two can be stacked
- **q-k-mean** — the average of the pre-convolution query and key latents,
  added back to both after the convolution
- **Value-shift** — half the value heads read the previous token. RWKV's
  token-shift in the paper's own analogy
- **MQA mode of MLA** — at decode, MLA's up-projections fold into the query
  and output projections, so every head attends to one shared latent. That
  gives arithmetic intensity about 2·n_heads (Appendix B)

## Connections

The two compared designs are GQA ([LIT-100](../literature.d/LIT-100.md)), with MQA ([LIT-024](../literature.d/LIT-024.md)) as its
limit, and MLA from DeepSeek-V2 ([LIT-174](../literature.d/LIT-174.md)), in the form the V3 report
([LIT-160](../literature.d/LIT-160.md)) uses. The MHA baseline is the original transformer's ([LIT-008](../literature.d/LIT-008.md)),
and RoPE ([LIT-045](../literature.d/LIT-045.md)) is applied inside the latent. That is the step MLA
cannot take, so it carries a separate shared RoPE key. The sequence
convolution before attention is credited to the one before Mamba's SSM
([LIT-161](../literature.d/LIT-161.md)) and to Allen-Zhu's canon layers, which are not in the record.
Value-shift is credited to RWKV's token-shift ([LIT-430](../literature.d/LIT-430.md)). The kernel follows
FlashAttention-2 ([LIT-106](../literature.d/LIT-106.md)). The paper names NSA ([LIT-143](../literature.d/LIT-143.md)) and DSA ([LIT-142](../literature.d/LIT-142.md))
as sequence-axis compression it is orthogonal to, and runs no combination.
DeepSeek-V4.1-Flash ([LIT-877](../literature.d/LIT-877.md)) names the three axes of KV compression
as entry, sequence and layer. CCA sits on the first, and is the first
design in the record on that axis that also reduces attention compute.

## Recommendations

- **R1** — For a parameter-matched model where prefill and training compute
  matter, consider attending in a compressed latent with short causal
  convolutions on q and k, plus GQA-style sharing inside the latent.
  *Topic:* attention-techniques. *Status:* experimental. *Strength:* weak
  (C1, C2). *Applies when:* ≤ 1.5B parameters is all the evidence covers
- **R2** — If queries and keys are compressed before attention, convolve
  them along the sequence first. *Status:* experimental. *Strength:*
  moderate within CCA (C4). Nothing tests it outside CCA
- **R3** — Time an attention variant by latency, not achieved TFLOPs,
  when the variants do different amounts of arithmetic (Appendix D).
  *Strength:* an argument, and a sound one. It is not an experiment

## Bearing on the record

**[SOTA-147](../practices.d/SOTA-147.md) (MLA) — evidence, against it at small scale, weak.** Table
III is the only comparison of MLA against GQA in the record at matched
parameters and matched cache. At 1B dense, MLA trained to loss 2.321
against GQA's 2.297, and matched MHA's benchmark average (58.2 against
GQA's 57.2). So it is worse on loss, better on benchmarks, one run each,
from the group that proposes the rival design. [LIT-174](../literature.d/LIT-174.md), [SOTA-147](../practices.d/SOTA-147.md)'s source,
compares DeepSeek-V2 with a dense 67B. That comparison changes the attention
and the MoE at once, so it does not isolate MLA. This paper's Table II
makes a related point [SOTA-147](../practices.d/SOTA-147.md) does not state. MLA's attention FLOPs in
training and prefill are about MHA's, slightly more. The "42.5% lower
training cost" [SOTA-147](../practices.d/SOTA-147.md)'s Evidence section carries comes from [LIT-174](../literature.d/LIT-174.md)'s
whole-model comparison, and this paper's count gives reason to think
little or none of it is MLA's. Separately, [SOTA-147](../practices.d/SOTA-147.md)'s body says MLA "keeps every
head distinct". The RoPE part of every key is one head shared across all
heads (§II.A.3, Eq. 6). The paper calls that an expressivity cost (C8),
though it does not measure it. On adoption: Zyphra is a third lab that
looked at MLA and shipped something else (ZAYA1-8B, arXiv 2605.05365). That
bears on [SOTA-147](../practices.d/SOTA-147.md)'s consensus note, "no third adopter yet", as a
non-adoption, not as evidence.

**[SOTA-109](../practices.d/SOTA-109.md) (GQA) — consistent evidence, weak.** At 1/4 of MHA's cache,
GQA matched MHA's loss exactly (2.297) and averaged 1.0 lower on the
benchmarks. That fits "the quality loss largely goes away" at the
training length. Nothing here tests long context, so [SOTA-109](../practices.d/SOTA-109.md)'s
[LIT-801](../literature.d/LIT-801.md) condition is untouched. Neither is the uptraining claim. All runs
are from scratch.

**[SOTA-023](../practices.d/SOTA-023.md) and [SOTA-024](../practices.d/SOTA-024.md) (MQA, Superseded)** are not touched: MQA is
described, never trained.

**No existing practice covers CCA, and none is contradicted by it.** A
practice "compress queries as well as keys and values, and attend in the
latent" would be a third answer beside [SOTA-109](../practices.d/SOTA-109.md) and [SOTA-147](../practices.d/SOTA-147.md), filed
`Proposed`, unreplicated. Its condition for promotion would be a
comparison above 1.5B against GQA or MLA, measured on loss and on long
context. ZAYA1-8B (arXiv 2605.05365) would count only if it runs that
comparison. CCGQA's wins are largest exactly where [SOTA-109](../practices.d/SOTA-109.md) and [SOTA-147](../practices.d/SOTA-147.md)
are rivals. Filing it would use `compared_against` with both.

**What it does not move.**
- [SOTA-192](../practices.d/SOTA-192.md) (QK norm) and [SOTA-050](../practices.d/SOTA-050.md) (1/√d scaling). CCA L2-normalizes q
  and k with a learnable key temperature, and nothing ablates either.
- [SOTA-132](../practices.d/SOTA-132.md) (linear/global hybrids). It is mentioned only as motivation.
- [SOTA-138](../practices.d/SOTA-138.md) (sparse attention) and [SOTA-473](../practices.d/SOTA-473.md) (layer-shared cache).
  Named as orthogonal, never combined.
- [SOTA-228](../practices.d/SOTA-228.md) (inference partitioning). The tensor-parallel argument in
  Appendix B is a design argument, with nothing run under TP.

## Limitations

- One run per arm, everywhere. The dense gaps (0.011 loss CCGQA to GQA,
  1–2 benchmark points) are the size seed noise often is at 1B
- The MoE comparison with baselines exists only as figures. It is also
  confounded. Attention parameters CCA saves go to bigger experts
  (§III.B), so it measures attention and expert size together
- The dense CCGQA configuration is stated three ways: cache matched at 4×
  (§III.A), cache at 8× (Figure 9 caption), and FLOPs matched to GQA and
  MHA (Figure 3 caption). Its query compression factor is not given
- The full CCA configuration's loss is 2.307 in Table III and 2.315 in
  Table IV, with identical benchmark scores. Possibly different validation
  sets, but the paper does not say
- The active parameter count of the MoE is given as 300M and as 350M
- No long-context evaluation, no stated training context length, no decode
  measurement, no KV-cache measurement, no end-to-end training throughput
- Kernel timings are of one attention operation on one GPU, against MHA,
  GQA and MLA implementations the paper does not describe
- The authors' own: the inductive bias "may mean that CCA outperforms at
  small scales while the benefits lessen at larger scales" (§V)
- Of this note: the figures were not inspected. Exact latencies per
  configuration, the MoE loss values and the CCMLA curve are recorded only
  as the text describes them

## Open questions

- Does CCGQA's lead over GQA and MLA survive at 7B+ and over seeds? The
  authors name this as the test (§V). ZAYA1-8B (arXiv 2605.05365) answers
  it only if it reports an ablation against an alternative attention
- Does a latent of width E/C hold up under long-context extension, given
  [LIT-801](../literature.d/LIT-801.md)'s finding that fewer KV heads extend worse?
- How much of the MoE gain is attention, and how much is the larger
  experts the saved parameters bought?
- What does CCA do to decode latency in practice? Its arithmetic intensity
  is GQA's, n_groups, against MLA's 2·n_heads in MQA mode
- Do the q/k convolutions help an uncompressed attention, as canon layers
  suggest, or only a compressed one?
