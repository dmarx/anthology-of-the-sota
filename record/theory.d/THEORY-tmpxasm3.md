---
status: Proposed
promote_when: >-
  A measurement of next-layer routing predictability on held-out text, in a
  decoder-only MoE with several active experts per layer, against two
  controls: the next layer's marginal expert frequencies, and a predictor
  given only the current token's id. The account holds if the earlier
  layers' routing predicts the next layer's experts clearly better than
  both. It fails if token identity predicts as well, because then the paths
  are concentrated only because tokens are. More path-frequency histograms
  on the data the profile was built from do not count.
title: "Expert routing can be predicted a layer ahead because the paths tokens take through an MoE are concentrated, even when every expert's load is balanced"
version: 1
tags:
- model-architecture
- inference-optimization
date: '2026-12-09'
source:
- LIT-tmpo985u
explains:
- SOTA-tmpnevio
summary: >-
  Yi, Guo et al. (2023), [LIT-tmpo985u](../literature.d/LIT-tmpo985u.md), §II-B and §III-C1. Load balancing
  makes each expert about equally likely on its own, but the sequence of
  experts a token visits across layers is highly skewed: on two Switch
  Transformers models the 20% most frequent paths cover over 99% of tokens.
  So the experts chosen at earlier layers predict the next layer's, which
  is what makes prefetching possible. Measured on training data, top-1
  routing over 8 and 16 experts, with no hit rate reported and no control
  for token identity.
---

<!-- inactive-ok-file: SOTA-tmpnevio — Proposed, the practice this account would explain, filed from the same paper -->

# THEORY-tmpxasm3: Expert routing can be predicted a layer ahead because the paths tokens take through an MoE are concentrated, even when every expert's load is balanced

## Source

Yi, Guo, Wei, Zhou et al. (2023), [LIT-tmpo985u](../literature.d/LIT-tmpo985u.md) — §II-B observations (4)
and (5), Figure 4, §III-C1, Figure 8.

## The account

**Balance is a property of the marginals, not of the paths.** An MoE is
trained so that every expert in a layer gets about the same share of
tokens. [LIT-tmpo985u](../literature.d/LIT-tmpo985u.md) found exactly that in Switch Transformers: at a given
layer the experts "have a similar chance to be activated", so caching the
most popular experts buys little. Balance says nothing about the joint
distribution across layers, though. The paper's claim is that the joint is
far from uniform: which expert a token used at layers 1 and 2 says a lot
about which it will use at layer 3.

**That is why a routing-history predictor can work.** If the paths are
concentrated, a table of next-layer frequencies keyed on the previous
layers' choices puts most of its mass on the right expert, and a prefetch
from it is usually a hit. That is the mechanism [SOTA-tmpnevio](../practices.d/SOTA-tmpnevio.md) relies on.
If the paths were as spread as the marginals, the same table would be no
better than guessing by popularity.

## What was actually shown

- **Path skew** (§II-B, Figure 4): on ST-base-8 and ST-base-16, on the
  SAMsum and GLUE training data, path frequency sorted by rank looks like a
  power law. "The 20% most frequently activated paths contribute to more
  than 99% of the activation cases of all tokens"
- **One conditional** (§III-C1, Figure 8 left): on ST-base-8 and SAMsum,
  given expert 3 at the first decoder layer and expert 1 at the second,
  expert 5 is chosen at the third 87.1% of the time. Unconditioned, the
  eight experts at that layer are close to evenly used
- **More history, more concentration** (Figure 8 right): the cumulative
  frequency of the top-k experts at layer 4 rises as more earlier choices
  in the same token are known, for top-1 and top-2, encoder and decoder.
  The values are shown in the figure only
- **Indirect** (§IV-D): in the one ablation, adding prediction cut
  per-token latency from 0.392 s to 0.305 s on ST-base-8. That is what the
  prefetch bought, not how often it was right

Each could have come out the other way. The paths could have been as
uniform as the marginals, and knowing the earlier layers could have left
the next layer's distribution flat.

## What this does not say

**It does not separate routing correlation from token identity.** Switch
routers are learned functions of the hidden state, and at early layers the
hidden state is mostly the token. Token frequencies are themselves heavy
tailed. A power-law path distribution is what you would see if each layer
routed mostly by token id and the tokens were Zipfian. Then the earlier
layers' choices would predict the next layer only because they encode the
token, and a predictor keyed on the token would do as well. No experiment
in the paper tells the two apart.

**"20% of paths" is 20% of the paths observed.** Figure 4's x-axis runs to
about 2,500 paths for ST-base-8 and 5,000 for ST-base-16, a small fraction
of what the routers could produce. The skew is among the paths that
occurred in the profiling data.

**It is measured on the profile's own data.** Figure 4 is on training
data. The paper's Table IV changes the profiling dataset and reports
accuracy, not prediction rates. No hit rate is reported anywhere, and the
worst case is described as one "we have never observed".

**It is measured on top-1 routing over 8 and 16 experts.** With many small
experts and several active per token, as [SOTA-149](../practices.d/SOTA-149.md) recommends, the number
of possible paths grows combinatorially. Whether the concentration
survives is the open question that decides whether the practice transfers.

## What it would explain

The 16% of the ablation's gain that came from prediction in
[SOTA-tmpnevio](../practices.d/SOTA-tmpnevio.md), and why a cache that keeps the most popular experts does
little on a load-balanced MoE while a predictor conditioned on the path
does more. If the token-identity control matched the routing-history
predictor, the account would be replaced by a simpler one: prefetch by
token, as the paper already does for hash-routed layers.
