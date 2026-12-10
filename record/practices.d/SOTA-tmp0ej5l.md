---
status: Active
consensus: emerging
consensus_note: >-
  Four groups, three instruments, one direction. Evicting the first tokens'
  cache entries raises perplexity in every family LIT-191 ran (Llama-2,
  MPT, Falcon, Pythia), and LIT-748, a different group, reproduces it on
  Llama-3-8B. LIT-190 zeroes the few massive activations on the starting
  token and the model collapses, and LIT-tmpfwtc6 filters one spectral band
  from the beginning-of-sequence state alone and NLL rises. The size of the
  cost is not agreed and varies by family by three orders of magnitude.
  Streaming engines keeping sink entries is adoption, not evidence
  (DP-005).
title: 'In a model trained with plain softmax attention, keep its attention-sink positions out of anything that evicts, zeroes or projects away cache or activation content, and test those positions separately'
version: 1
tags:
- inference-optimization
- attention-techniques
- analysis-and-evaluation
date: '2026-12-10'
source:
# LIT-191 (StreamingLLM) holds the controlled eviction comparison across
# four families and the sink-token training result. LIT-748 (SepLLM) is the
# independent reproduction of the eviction ablation, on Llama-3-8B, where
# the cost is far smaller. LIT-190 (massive activations) is the
# activation-level case: zeroing four scalars on the starting token and the
# first delimiter destroys LLaMA2-7B. LIT-tmpfwtc6 shows the same dependence
# through a spectral projection, by an intervention that spares or hits the
# beginning-of-sequence state alone.
- LIT-191
- LIT-748
- LIT-190
- LIT-tmpfwtc6
introduced_by:
# Keeping the initial tokens' entries in a rolling cache is StreamingLLM's
# (2023). Extending the exemption to activation-level interventions is this
# record's reading of LIT-190 and LIT-tmpfwtc6 together; LIT-tmpfwtc6's
# note states it as a recommendation, and neither paper does.
- LIT-191
implementations: []
summary: >-
  Xiao et al. (2023), [LIT-191](../literature.d/LIT-191.md): in a rolling cache, dropping the first four
  tokens' entries takes Llama-2-13B from 5.40 to 5158 perplexity; keeping
  them restores it with no retraining. The direction holds in every family
  tested, at costs from 10% (Llama-3-8B, [LIT-748](../literature.d/LIT-748.md)) to three orders of
  magnitude. The same positions carry content the model depends on inside
  the network: zeroing four massive activations on them collapses
  LLaMA2-7B ([LIT-190](../literature.d/LIT-190.md)), and filtering one spectral band from the
  beginning-of-sequence state alone raises NLL ([LIT-tmpfwtc6](../literature.d/LIT-tmpfwtc6.md)). Which
  positions are the sinks is a property of the model.
---

# SOTA-tmp0ej5l: In a model trained with plain softmax attention, keep its attention-sink positions out of anything that evicts, zeroes or projects away cache or activation content, and test those positions separately

## What to do

For a model trained with ordinary softmax attention, with no output gate
([SOTA-134](SOTA-134.md)) and no explicit attention bias:

1. **Find its sink positions.** In most decoders this is the first token
   and often the first few. In some it also includes the first period or
   newline, or other delimiters. Check by the attention mass the positions
   receive, or by the few input-independent activations of very large
   magnitude on them. A model trained with a learnable sink token sinks on
   that token.
2. **Exempt them from eviction.** A rolling or window KV cache, cache
   trimming, token dropping or merging keeps the sink positions' entries
   permanently. [LIT-191](../literature.d/LIT-191.md) keeps four and assigns positions within the cache,
   not from the original text.
3. **Exempt them from activation-level interventions.** A projection,
   low-rank compression, ablation or filter on the residual stream is
   applied to the other positions, or applied to the sink positions only
   after checking what it does there. Pin a constant at its mean rather than
   zeroing it.
4. **Report the sink positions separately** when an intervention's effect
   is averaged over positions, so a change that destroys the sink is not
   diluted by thousands of positions it barely touches.

## Why

**Evicting the sink breaks the model, and keeping four entries fixes it.**
[LIT-191](../literature.d/LIT-191.md) ran window attention on PG19 with and without the first tokens'
cache entries. Llama-2-13B went from 5.40 perplexity with four initial
tokens plus 1,020 recent ones to 5158.07 with a plain 1,024-token window,
and to 5.60 with the four initial tokens replaced by newlines, so it is the
position and not the content that matters (its Table 1). The same
comparison in its Table 2 gives Llama-2-7B 3359.95 against 9.59, MPT-7B
460.29 against 14.99, Pythia-12B 21.62 against 12.09 and Falcon-7B 17.90
against 12.12. Every family is worse without them. The explanation is the
softmax's: a head with nothing to attend to must still put its mass
somewhere, and the model learns to put it on positions every query can see.

**A second group reproduces it, smaller.** [LIT-748](../literature.d/LIT-748.md) ablated the initial
tokens of a 324-entry streaming cache on Llama-3-8B, on WikiText. Without
them StreamingLLM's perplexity rose from 13.2 to 14.6 at 5K tokens and from
8.9 to 10.9 at 20K, and SepLLM's from 13.1 to 14.9 and from 8.8 to 12.5 (its
Table 8). The authors call it "a significant impact"; it is a tenth to
two fifths, not a collapse.

**The same positions are load-bearing inside the network.** [LIT-190](../literature.d/LIT-190.md) found a
handful of activations running thousands of times the median, at fixed
feature dimensions, on the starting token and in some models the first
delimiter. Setting the four in LLaMA2-7B to zero at layer 2 took WikiText
perplexity to infinity and mean zero-shot accuracy from 68.95% to 36.75%;
in LLaMA2-13B, two at layer 4, WikiText went from 4.88 to 5729. Setting the
same activations to their mean changed nothing (5.47 against 5.47), and
zeroing as many median-sized activations changed nothing either (its
Table 3). [LIT-tmpfwtc6](../literature.d/LIT-tmpfwtc6.md) reached the same positions with a different
instrument: in LLaMA-2 13B an early MLP writes a large vector onto the
beginning-of-sequence state in the 5% of directions the unembedding barely
reads, and NLL depends on it. Swapping that band with another prompt's at
every position, which leaves the identical beginning-of-sequence state
intact, removes the rise in NLL; filtering the band from the
beginning-of-sequence state alone brings it back (its §5, Figures 10–11,
numbers only in the figures). An intervention that looks harmless averaged
over positions can be destroying one.

**Training with a sink token moves the sink; it does not remove it.** A
160M model [LIT-191](../literature.d/LIT-191.md) pre-trained with a learnable sink token streamed at
18.01 perplexity keeping only that token, where the vanilla model reached
18.05 only with two initial tokens, and it matched the vanilla model on
seven zero-shot benchmarks. With no initial entry at all it went to 1235,
against 27.87 for the vanilla model (its Tables 3 and 4, one pair of
runs). So the sink token is the position to keep, and a model trained with
one depends on it more sharply, not less.

## Conditions

**The cost depends on the family, by orders of magnitude.** Catastrophic in
Llama-2 and MPT, about 50–80% in Falcon-7B and Pythia-12B, 10–42% in
Llama-3-8B under SepLLM's setup. The instruction holds in all of them
because the cost of following it is a few cache entries. Measure yours
before treating the sink as dispensable.

**Which positions, and how many, is the model's.** [LIT-191](../literature.d/LIT-191.md) found one or two
initial tokens enough for Falcon, MPT and Pythia and four needed for
Llama-2-7B (its Table 2). [LIT-190](../literature.d/LIT-190.md) classifies models whose massive
activations sit on the starting token only (LLaMA2-13B, MPT, GPT-2), on it
and the first strong delimiter (LLaMA2-7B), or on delimiters and some
weak-semantics words too (LLaMA2-70B, Mistral-7B, Mixtral, Falcon-40B,
Phi-2). The first-token rule covers the first group, not the third.

**A gated or biased model may not need this.** An output gate on each head
([SOTA-134](SOTA-134.md)), an explicit attention bias ([LIT-190](../literature.d/LIT-190.md)) or a sink token each gives
the model a way not to attend, and the first two remove the massive
activations. No paper in the record tests eviction on a gated model, so
whether such a model can drop its first entries is open.

**The activation-level evidence is one family.** [LIT-190](../literature.d/LIT-190.md) and [LIT-tmpfwtc6](../literature.d/LIT-tmpfwtc6.md)
both intervene on LLaMA-2 ([LIT-190](../literature.d/LIT-190.md) also Mixtral and Mistral, and vision
transformers), at one layer at a time, on perplexity or NLL. [LIT-tmpfwtc6](../literature.d/LIT-tmpfwtc6.md)
never measures attention to the sink after its filter, so its link from the
band to the sink is inferred from where the vector sits. Whether its
spectral vector and [LIT-190](../literature.d/LIT-190.md)'s massive activations are the same object
neither paper checks.

**Keeping the sink does not make a window attend to the past.** [LIT-191](../literature.d/LIT-191.md)'s
cache recovers stable perplexity, not the information in evicted tokens,
and [LIT-748](../literature.d/LIT-748.md) gains over it by also keeping separators' entries. This
practice is the floor any eviction scheme needs, not an eviction scheme.

## Source

Xiao et al. (2023), [LIT-191](../literature.d/LIT-191.md). Chen et al. (2024), [LIT-748](../literature.d/LIT-748.md). Sun et al. (2024),
[LIT-190](../literature.d/LIT-190.md). Cancedda (2024), [LIT-tmpfwtc6](../literature.d/LIT-tmpfwtc6.md), read as [NOTE-tmp50ji0](../notes.d/NOTE-tmp50ji0.md).

## Known implementations

-
