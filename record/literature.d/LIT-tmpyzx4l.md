---
status: Active
title: 'Block Diffusion: Interpolating Between Autoregressive and Diffusion Language Models'
version: 1
tags:
- generative-modeling
- training-optimization
- model-architecture
- attention-techniques
- inference-optimization
- systems-optimization
date: '2026-12-09'
published: '2025-03-12'
arxiv: '2503.09573'
first_author: 'Arriola'
keywords:
- 'block-diffusion'
- 'semi-autoregressive'
- 'masked-diffusion'
- 'discrete-diffusion'
- 'block-causal-attention'
- 'kv-caching'
- 'variable-length-generation'
- 'noise-schedule'
- 'gradient-variance'
- 'clipped-schedule'
- 'flexattention'
implementations:
- 'kuleshov-group/bd3lms'
extends:
- LIT-702
compared_against:
- LIT-702
- LIT-701
summary: >-
  Arriola et al. (2025), [ARXIV-2503.09573](https://arxiv.org/abs/2503.09573), ICLR 2025. BD3-LM: a language
  model autoregressive over blocks of tokens, with masked diffusion inside
  each block, trained in one pass over a clean and a noised copy of the
  sequence under a block-causal mask. At 110M parameters, single runs, its
  likelihood bound improves as blocks shrink and never reaches a same-size
  autoregressive model: LM1B ≤28.23 at block 4 against MDLM's ≤31.78 and
  AR's 22.83, OpenWebText ≤20.73 against ≤22.98 and 17.54. It generates
  past its training length, up to 9,982 tokens. The abstract's faster
  inference from KV caching and parallel sampling is not measured: sampling
  uses as many network calls as AR, 1,024 for 1,024 tokens, and no sampling
  time is reported.
---
<!-- inactive-ok-file: SOTA-157, SOTA-232, SOTA-254, SOTA-tmplzudb, SOTA-tmps3yz8, SOTA-tmptfl57 — Proposed; named where this paper bears on them, and it is a source of none -->

# LIT-tmpyzx4l: Block Diffusion: Interpolating Between Autoregressive and Diffusion Language Models

Arriola, Gokaslan, Chiu, Yang, Qi, Han, Sahoo and Kuleshov (2025), Cornell
Tech, Stanford and Cohere, [ARXIV-2503.09573](https://arxiv.org/abs/2503.09573), submitted 12 March 2025, v3
17 May 2025, published at ICLR 2025. Code and weights released. The
group is MDLM's. Read in full at v3: [NOTE-tmp58w8i](../notes.d/NOTE-tmp58w8i.md).

## Key takeaways

- **The model** (§3.1): split the sequence into blocks of L′ tokens.
  Factorize autoregressively over blocks, and model each block given the
  earlier ones by masked discrete diffusion. One transformer does both,
  with a block-causal mask, so the keys and values of finished blocks can
  be cached as in an AR model. At L′ = 1 it is an autoregressive model in
  form, and at L′ = L it is MDLM
- **Training in one pass** (§3.2, Suppl. B.6–B.7): the input is the noised
  sequence concatenated with the clean one, 2L tokens. Noised tokens attend
  within their own block and to clean tokens of earlier blocks. Clean
  tokens attend block-causally. This is 20–25% faster than running two
  forward passes (§6.3). A FlexAttention kernel for the mask is up to about
  5× faster than PyTorch's SDPA on the attention operation and about 15%
  faster end to end in a forward pass, on one A5000. The authors put
  training cost at under 2× plain diffusion training (§7)
- **The single-token case** (§4.2, Table 1, LM1B, 16B tokens): at L′ = 1
  the objective equals the AR likelihood in expectation, yet the diffusion
  model reaches ≤25.56 against AR's 22.88. An AR model trained on a random
  number of tokens per batch, to mimic diffusion scoring half the tokens,
  reaches 24.37. That is the experiment behind the paper's claim that
  gradient variance causes part of the diffusion gap. Fully masking every
  token recovers 22.88, but full masking at L′ = 1 *is* the AR objective,
  so that row matches AR by construction
- **Clipped schedules** (§5, Table 2, Table 8): sample the mask rate from
  U[β, ω] rather than U[0, 1], with β and ω chosen by grid search every
  validation epoch to minimize the variance of the loss. Smaller blocks
  prefer heavier masking. In Table 8 (3B-token fine-tune on LM1B), block 4
  reaches 29.21 under U[0.45, 0.95] against 30.18 linear and 31.41 square
  root, and block 16 reaches 31.12 under U[0.3, 0.8] against 31.72
  linear. In Table 2 the spread across four ranges is at most 0.21
  perplexity points per block size, single runs, with likelihood
  estimated from a single Monte Carlo sample per block
- **Likelihood** (Tables 3 and 4; 110M parameters, 12 layers, d = 768; one
  run each): LM1B at 65B tokens, ≤28.23 / 29.83 / 30.60 at blocks 4 / 8 /
  16, against MDLM ≤31.78, SEDD ≤32.68 and AR 22.83. OpenWebText at 524B
  tokens, ≤20.73 / 21.68 / 22.27, against MDLM ≤22.98, SEDD ≤24.10 and AR
  17.54. The diffusion numbers are upper bounds, and Suppl. B.5 shows the
  bound loosens as blocks grow, so part of the improvement with smaller
  blocks is a tighter bound rather than a better model. The abstract says
  "state-of-the-art among diffusion models". §6.1 says "up to 13%" better
  than MDLM, and Table 3 gives 11%
- **Zero-shot** (Table 5): block 4 is the best diffusion model on
  Wikitext, LM1B, AG News and Pubmed, and worse than MDLM on PTB (96.81
  against 90.96), Lambada (50.03 against 48.29) and Arxiv (39.20 against
  37.89). It beats AR only on Pubmed and Arxiv, where MDLM and SEDD also
  beat AR
- **Length and samples** (Tables 6 and 7): 500 samples, stopped at an
  end-of-sequence token or when entropy collapses. Block 16 reaches a
  median of 798 tokens and a maximum of 9,982, against SEDD's fixed 1,024
  and AR's median 4,008. Generative perplexity under GPT2-Large, 300
  samples at 1,024 tokens: 25.7 at block 4 against AR's 14.1 and MDLM's
  46.8. Every model in that comparison, BD3-LM included, uses 1K network
  calls for 1K tokens. The "order of magnitude fewer generation steps" is
  against SSD-LM's 40K, a 400M Gaussian block diffusion model trained on
  other data, which at matched calls scores 281.3
- **What is not measured**: sampling wall-clock, tokens per network call
  above 1, any batch size or hardware for sampling, and any model above
  110M parameters

## Standing in the anthology

**Filed as the origin of the block-causal masked-diffusion design that the
record's diffusion drafters and hybrids build on, not as a recommendation
to generate with it.** It extends MDLM, [LIT-702](LIT-702.md): it takes MDLM's
masked-diffusion objective, its SUBS parameterization, its backbone,
recipe and evaluation protocol, and makes the objective conditional on
earlier blocks. It also contradicts one reading of MDLM. MDLM showed the
continuous-time bound does not depend on the noise schedule. This paper
shows the schedule still changes the trained model, through the variance
of the training estimate. At block 4 that is 29.21 against 30.18
perplexity, and at full sequence length 0.2 points.

**It compares against MDLM ([LIT-702](LIT-702.md)) and SEDD ([LIT-701](LIT-701.md)) on the same 110M
backbone**, and beats both on in-distribution likelihood at every block
size it reports: LM1B ≤28.23 against ≤31.78 and ≤32.68. It also beats them
on generative perplexity, 25.7 against 46.8 and 52.0. Both baselines were
retrained with sequence wrapping (Suppl. C.1), so the LM1B numbers are not
the ones [LIT-702](LIT-702.md) and [LIT-701](LIT-701.md) report. The OpenWebText AR row, 17.54, is
the MDLM paper's own number, where the AR arm ran half the optimizer
steps. The text does not say it was retrained.

**What the abstract compresses** ([DP-010](../../docs/design-principles.md#dp-10)). "Improving inference
efficiency with KV caching and parallel token sampling" has no measurement
behind it. Every sampled model in Table 7 except SSD-LM uses one network
call per token, and no sampling time is reported. The limitations
paragraph concedes that block diffusion "may face the same speed and
controllability constraints as AR especially when blocks are small"
(§7). The single-token table's match with AR is an identity, not a closed
gap. Every comparison is one run at 110M parameters, against an AR model
that is better on every in-distribution number.

**What it bears on.** Against the "rather than autoregressively" half of
[SOTA-157](../practices.d/SOTA-157.md) it is weak evidence, at 110M and from MDLM's group: moving the
model toward autoregression improves likelihood at every step and never
gets there. It changes [SOTA-157](../practices.d/SOTA-157.md)'s adoption-cost list. A diffusion model
that is causal over blocks keeps a KV cache and generates to arbitrary
length, so how much of the registry carries over depends on the block
size. It is not a source of [SOTA-254](../practices.d/SOTA-254.md) or [SOTA-232](../practices.d/SOTA-232.md): nothing here varies
unique data or starts from an AR checkpoint. TiDAR ([LIT-tmps4rqw](LIT-tmps4rqw.md)) builds
its hybrid by modifying this architecture and runs it as a same-recipe
baseline. DFlash ([LIT-tmpeien5](LIT-tmpeien5.md)) names it as the precedent for its
one-step block drafter.

Three practices are filed from it, one per recommendation of its note: [SOTA-tmplzudb](../practices.d/SOTA-tmplzudb.md) takes the block factorization, the likelihood trend at 110M (Tables 3–4) and the length result (Table 6), without a speed claim; [SOTA-tmptfl57](../practices.d/SOTA-tmptfl57.md) takes the clipped, variance-chosen mask rates (Tables 2 and 8); and [SOTA-tmps3yz8](../practices.d/SOTA-tmps3yz8.md) takes the one-pass training layout and its 20–25% (§6.3, Suppl. B.6–B.7).
