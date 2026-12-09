---
status: Proposed
promote_when: >-
  An intervention rather than a similarity. Either a depth-matched control:
  an MoE given the extra layers the CKA shift implies, compared with the
  Engram model at equal parameters, closes the gap on the benchmarks where
  Engram gained. Or a removal test: the early layers of an n-gram-memory
  model can be skipped or pruned at a smaller cost than in the matched MoE.
  The probe set must include tokens that do not end a named entity or set
  phrase. More LogitLens or CKA plots on entity tokens do not count.
title: "N-gram memory works by taking over the early layers' assembly of multi-token patterns, which frees depth the way adding layers would"
version: 1
tags:
- model-architecture
- analysis-and-evaluation
date: '2026-12-09'
source:
- LIT-tmpco7id
explains:
- SOTA-tmpeitjy
- SOTA-326
summary: >-
  Cheng, Tian et al. (2026), [LIT-tmpco7id](../literature.d/LIT-tmpco7id.md), §6.1. A transformer spends its
  early layers assembling multi-token entities and phrases. A table keyed on
  the last few tokens hands that result over directly, so the layers above
  start later in the computation, as if the network were deeper. Evidence:
  lower LogitLens KL in early layers, and CKA placing Engram-27B's layer 5
  nearest MoE-27B's layer 12. Both are similarities on one model pair, on
  named-entity tokens only. The authors call it their hypothesis.
---

<!-- inactive-ok-file: SOTA-326, SOTA-tmpeitjy — Proposed, the two practices this account would explain -->

# THEORY-tmpyj4as: N-gram memory works by taking over the early layers' assembly of multi-token patterns, which frees depth the way adding layers would

## Source

Cheng, Tian et al. (2026), [LIT-tmpco7id](../literature.d/LIT-tmpco7id.md) — §1, §6.1 (Figure 4, Table 3),
§6.2, §6.3 (Figure 6).

## The account

**Transformers build multi-token patterns by computing them.** Resolving
"Diana, Princess of Wales" at its last token takes several layers of
attention and FFN. The paper borrows the example from Patchscopes (its
Table 3): the last token reads as "Wales, a country" at layers 1–3 and as
the person only by layer 6. [LIT-tmpco7id](../literature.d/LIT-tmpco7id.md)'s argument is that this is
"an expensive runtime reconstruction of a static lookup table", and that
the depth spent on it is unavailable for anything else.

**A table keyed on the preceding n-gram can supply the pattern directly.**
If the table delivers the composed representation at layer 2, the layers
above start from it. The network then behaves as though it had extra layers
at the bottom. The paper calls this "effectively deepening the network".

**That would explain both practices on n-gram memory.** It explains why
early placement wins ([SOTA-326](../practices.d/SOTA-326.md)): a table read late arrives after the
backbone has already done the assembly. And it explains why a table can be
worth more than the experts it replaces ([SOTA-tmpeitjy](../practices.d/SOTA-tmpeitjy.md)): experts add width
within each layer, while this adds effective depth, so they are not the
same capacity.

## What was measured

- **LogitLens** (§6.1.1, Figure 4a): projecting each layer's hidden state
  through the LM head, the KL divergence to the final output is lower for
  both Engram models than for MoE-27B, most of all in the early blocks
- **CKA** (§6.1.2, Figure 4b–c): linear CKA between every pair of layers of
  Engram-27B and MoE-27B, on hidden states at the final token of named
  entities from Few-NERD. Each Engram layer's top-5-weighted best match in
  MoE-27B sits deeper than its own index across a wide range of layers.
  Engram layer 5 aligns best with about MoE layer 12
- **Placement** (§6.2): with one table, layer 2 beats layer 1 and every
  deeper layer, in loss on a 3B model. The authors' reading is a trade
  between taking over assembly early and having a contextualized hidden
  state to gate with
- **Zeroing the table** (§6.3): factual QA falls to 29–44% of its score,
  reading comprehension to 81–93%

Each of these could have come out the other way. KL could have been
unchanged early. CKA could have stayed on the diagonal. Placement could
have favoured deep layers, as it would if the table mainly added
knowledge late in the network.

## What this does not say

**It is not shown to be equivalent to depth.** The Figure 4 caption says
Engram's shallow layers "are functionally equivalent to deeper layers".
CKA measures representational similarity, not function. No model with
added layers was trained to check that the gain is the gain extra depth
would give.

**It is measured where it is most likely to hold.** The CKA probe set is
the last token of named entities, exactly the multi-token patterns a
lookup table stores. On other tokens the shift may be smaller or absent.
The paper does not report any.

**It does not explain the long-context gain.** The paper says the table
"frees up attention capacity for global context". No attention analysis
is reported. That is a second hypothesis, not a consequence of this one.

**It does not by itself explain the reasoning and code gains.** The
abstract's surprise is that BBH, HumanEval and MATH gain as much as MMLU.
"More effective depth" is the paper's account of that. Nothing connects
the specific gains to the depth shift beyond both being present in the
same model.

## What it would explain

The placement ablation in [SOTA-326](../practices.d/SOTA-326.md) and the downstream gains [SOTA-tmpeitjy](../practices.d/SOTA-tmpeitjy.md)
rests on. It would also predict that the table matters least for tasks
whose difficulty is not in assembling local patterns, which §6.3's
reading-comprehension result fits. If a depth-matched MoE closed the gap,
this account would be the explanation of the gain. If it did not, the gain
is coming from somewhere else, most plausibly the stored knowledge itself.
