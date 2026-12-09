---
status: Active
title: 'Do Transformers Need Three Projections? Systematic Study of QKV Variants'
version: 1
tags:
- attention-techniques
- inference-optimization
- model-architecture
- vision-and-graphics
date: '2026-12-09'
published: '2026-06-01'
arxiv: '2606.04032'
first_author: 'Kayyam'
keywords:
- 'projection-sharing'
- 'key-value-tying'
- 'shared-query-key'
- 'symmetric-attention'
- 'kv-cache-compression'
- 'grouped-query-attention'
- 'multi-query-attention'
- 'weight-tying'
- '2d-positional-encoding'
implementations:
- github.com/Brainchip-Inc/Do-Transformers-Need-3-Projections
compared_against:
- LIT-100
- LIT-024
summary: >-
  Kayyam, Gopal and Lewis (2026), [ARXIV-2606.04032](https://arxiv.org/abs/2606.04032), ICML 2026. Ties
  attention projections: keys as values (Q≠K=V), queries as keys (Q=K≠V)
  or all three. In GPT-style models with learned absolute positions, 2,048
  context and 10B SlimPajama tokens, one run per arm, keys as values halves
  the KV cache for +3.1% validation perplexity at 300M (5.27 against 5.11)
  and +2.48% at 1.2B (5.128 against 5.004). In the same tables MQA has a
  smaller cache and lower perplexity at both scales (+1.5% and +1.06%), and
  stacking K=V on GQA is beaten by MQA alone. No RoPE, no long context, no
  local–global layout. Downstream scores are near chance.
---

# LIT-tmpzewrk: Do Transformers Need Three Projections? Systematic Study of QKV Variants

Kayyam, Gopal and Lewis (2026), BrainChip, [ARXIV-2606.04032](https://arxiv.org/abs/2606.04032), v1 submitted
1 June 2026, v2 4 June, v3 12 August 2026 (the version read). Accepted at
ICML 2026. The first author published an earlier version of the idea as
Ali Borji, "Key-value transformer" (2023), whose "KV" variant is the
shared query-key one here, not keys as values.

## Key takeaways

- **Three tyings** (§3.1). Q≠K=V drops the value projection and attends
  with A = softmax(αQKᵀ)K, so only K is cached and the KV cache halves.
  Q=K≠V drops the query projection, gives a symmetric score matrix KKᵀ
  and saves no cache. Q=K=V uses one projection. A "(X)+" variant adds a
  fixed 2D sinusoidal encoding to the score map through a 1×1 convolution,
  and is tested only on non-causal tasks
- **Language models** (§4.3, Appendix A.5): GPT-style decoders at 300M (20
  layers, d = 1024, 16 heads) and 1.2B (22 layers, d = 2048, 32 heads),
  GELU, pre-norm LayerNorm, GPT-2 tokenizer, **learned absolute position
  embeddings at a maximum length of 2,048**, about 10B SlimPajama tokens,
  peak learning rate 6 × 10⁻⁵. One number per arm, with no seeds or
  variance reported. Only the attention differs between arms, so the
  variants also have fewer parameters (1,123M against 1,215M at 1.2B)
- **Keys as values at 300M** (Table 4): validation perplexity 5.27 against
  5.11 (+3.1%), for half the cache. Q=K≠V 5.36 (+4.9%) with no cache
  saving, Q=K=V 6.41 (+25.4%). GQA-4 5.15 (+0.7%, 75% smaller cache), MQA
  5.19 (+1.5%, 93.8%), K=V on GQA-4 5.32 (87.5%), K=V on MQA 5.36 (96.9%)
- **At 1.2B** (Table 9): K=V 5.128 against 5.004 (+2.48%). GQA-8 5.030
  (+0.52%), MQA 5.057 (+1.06%), K=V on GQA-8 5.158 (+3.08%), K=V on MQA
  5.212 (+4.16%)
- **Head sharing beats key-value tying in the paper's own tables.** MQA
  has a smaller cache than K=V and lower perplexity at both scales, and
  smaller cache and lower perplexity than K=V stacked on GQA. Adding K=V to
  a GQA or MQA model halves its cache again at a cost of about 3 points of
  perplexity (GQA-4 5.15 → 5.32, MQA 5.19 → 5.36, GQA-8 5.030 → 5.158). The
  paper reads this as the two being "strictly complementary"; the numbers
  say they stack, not that K=V is the better way to spend the loss
- **Downstream at 1.2B** (Table 11, 5-shot): K=V averages 35.99 against
  36.40. Every model is near chance: HellaSwag 25–26%, WinoGrande 48–51%,
  ARC-Easy 25–30%, PIQA 50–57%. The "0.41% loss" and "statistically
  indistinguishable" (no test is run) carry no information about capability
- **Measured inference** (Tables 14, 15, single A100, 1.2B, 128-token
  prompt, 128 generated): K=V cuts peak memory 6.5–6.9% and raises decode
  throughput 4.4–5.3%. The "2× context", "2× throughput" and "$72k/year"
  figures (§3.3, §4.3.3) are computed from cache size, not measured
- **Length** (Table 16): K=V's perplexity gap falls from 5.4% at 512 tokens
  to 2.2% at 2,048, on truncated inputs that the paper says are not
  comparable to Table 9. Nothing is evaluated beyond the trained 2,048
- **Vision and synthetic tasks** (Tables 2, 3): all variants within about a
  point of QKV on MNIST, FashionMNIST and CIFAR, the symmetric variants
  slightly ahead on CIFAR; on TinyImageNet (ViT-B scale, one run each,
  20 epochs) Q=K=V is best at 0.381 and QKV worst at 0.331. On synthetic
  sequence tasks the symmetric variants fall behind on Reverse and Swap
  and the 2D encoding recovers most of it
- **Why it works, offered and not tested** (§5): K and V projection
  matrices in a trained QKV model have cosine similarity 0.73 and effective
  ranks 687 and 702 of 1,024. How the cosine is computed is not said, and
  a raw cosine between W_K and W_V is not invariant to the rotations that
  leave a trained model unchanged

## Standing in the anthology

**Filed as the source Gemma 4 cites for reusing keys as values**
([LIT-tmp6ag2m](LIT-tmp6ag2m.md)), and as the record's only measurement of that tying. What
it measures is not what Gemma ships. Gemma ties keys to values in global
layers only, under p-RoPE with p = 0.25, at long context, in models that
also use grouped heads. This paper ties every layer, uses learned absolute
positions so no rotation touches the keys, trains and evaluates at 2,048,
and never asks how a rotated key could serve as a value. The 37.5% that
Gemma reports appears nowhere in it.

**Its comparison arms are GQA ([LIT-100](LIT-100.md)) and MQA ([LIT-024](LIT-024.md)).** It trains
GQA-4 and GQA-8 and MQA beside the tied variants and stacks K=V on each.
The result at both scales is that removing key-value heads costs less
perplexity per byte of cache than tying keys to values, which is the
opposite of the paper's Table 17 recommendation of K=V as the "default
replacement for QKV". K=V is still a real option where heads are already
as few as the model can afford: on top of MQA it halves the cache for about
3% perplexity. That is the reading a practice should take, with the
evidence strength of one run per arm at 1.2B and 10B tokens.

**What the abstract omits** ([DP-010](../../docs/design-principles.md#dp-10)). "Perform on par or occasionally
better than the QKV transformer" is true of the vision tasks and not of
language modelling, where every variant is worse than QKV. "Enabling
practical on-device inference" is not measured on any device. The
explanation that Q=K "breaks attention directionality" in causal language
modelling sits beside the paper's own statement that the causal mask
already enforces asymmetry (§3.1), which is why it did not test the 2D
encoding there. The absolute perplexities, near 5 for a 300M model on
SlimPajama, are far below the 12–13 that CLA ([LIT-tmprbw04](LIT-tmprbw04.md)) reports at 1B
on the same corpus, while the downstream scores are at chance; the paper
does not reconcile the two.
