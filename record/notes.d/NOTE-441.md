---
number: 441
status: 'Read'
formerly:
- NOTE-tmpld4h3
paper: 'LIT-876'
title: 'MobileLLM: Optimizing Sub-billion Parameter Language Models for On-Device Use Cases'
version: 1
date: '2026-12-09'
summary: >-
  Five changes stacked on a 125M and a 350M decoder, each scored once at 0.25T
  tokens on an eight-task zero-shot average. Tied embeddings cost 0.2 points
  at 125M and 0.6 at 350M, and two extra layers bought with the 125M saving
  recover it. The depth sweep fixes all-in parameters with untied embeddings,
  so depth and non-embedding parameter count rise together. The chosen layer
  sharing was not the most accurate variant, and the appendix misreads its own
  repeat-count table. Read in full at arXiv v2, appendix included.
---

<!-- pattern-ok-file: retired-citations SOTA-125, SOTA-190, SOTA-293, SOTA-294, SOTA-322, SOTA-326, SOTA-403, SOTA-417, SOTA-419, THEORY-090 — Proposed; cited as related work, its status noted where it bears -->
# NOTE-441: MobileLLM: Optimizing Sub-billion Parameter Language Models for On-Device Use Cases

Read in full from the arXiv v2 PDF (27 June 2024, the ICML 2024 version) as
extracted text: five sections and Appendices A to J. Figures 4 and 5 were
looked at as rendered pages and agree with Tables 11 to 13, which give the
same numbers. The extracted text of page 2 contains two draft tables ("Table
9: Your caption", "Table 10: Ablation: depth and layer sharing") that do not
appear on the rendered page. They are an artifact of the PDF and nothing here
uses them. Figures 1, 3, 6 and 7 were not inspected beyond their captions.

## Contribution

A set of architecture choices for decoders under a billion parameters, each
checked by adding it to the previous one at 125M and 350M: SwiGLU, many thin
layers, tied input and output embeddings, grouped-query attention with the
width raised to hold the size, and repeating each block twice. The paper is
the first in the record to tie and untie embeddings on one decoder and then
spend the parameters saved. It also gives an on-phone latency measurement for
weight sharing.

## Key insight

**When the model must fit in a fixed number of bytes, the budget is
parameters, not compute, and the cheapest parameters to give up are the ones
that only look up tokens.** At 125M with a 32k vocabulary, untied embeddings
are a quarter of the model. Tying them, sharing KV heads and running each
block twice all buy depth or width out of a fixed weight budget. The paper
never states the budget this way. It frames the work as depth against width
and against Kaplan et al., which is the part its design does not isolate.

## Assumptions

- **The budget is the all-in parameter count.** Every comparison holds total
  parameters near 125M or 350M, embeddings included. FLOPs per token are not
  held, and layer sharing doubles them at equal parameters
- **A 32k vocabulary.** Not stated as a setting. The paper's example uses
  32k, and the savings in Table 10 (16.4M at d = 512, 28.7M at d = 896) divide
  to 32,031 per dimension. The tokenizer is not named
- **Exploration at 0.25T tokens, 120k iterations; final models at 1T, 480k
  iterations** (§2.1). 32 A100s at 32 sequences each. The training data and
  the sequence length are not given. 0.25T over 120k steps of 1,024 sequences
  is about 2k tokens per sequence, by the record's arithmetic
- **One run per configuration.** No seeds, error bars or significance tests.
  The metric is an average of eight zero-shot tasks (ARC-e, ARC-c, BoolQ,
  PIQA, SIQA, HellaSwag, OBQA, WinoGrande)
- **Not every ablation is on the final shape.** GQA (Table 13) and the
  layer-sharing strategies (Tables 2 and 14) were run on an 8-layer, d = 896
  model and a 15-layer, d = 1280 model (Appendices D and E), not the 30- and
  32-layer models the paper argues for. Table 2's baseline rows equal Table
  13's 16-head, 16-KV-head rows exactly. Knowledge distillation (Table 16)
  ran on the 12-layer models

## Key results

- **Roadmap** (Table 10, Figure 3, 0.25T tokens):

  | step | 125M params | 125M avg | 350M params | 350M avg |
  |---|---|---|---|---|
  | 12-layer baseline (15-layer at 350M) | 134.1M | 42.6 | 376.8M | 47.4 |
  | + SwiGLU | 134.1M | 43.9 | 386.7M | 48.7 |
  | + deep and thin (30 × 512, 32 × 896) | 135.0M | 44.8 | 380.3M | 49.8 |
  | + tied embeddings | 118.6M | 44.6 | 351.6M | 49.2 |
  | + GQA, width 576 / 960 | 124.6M | 45.0 | 345.3M | 49.9 |
  | + layer sharing | 124.6M | 46.1 | 345.3M | 51.0 |
  | MobileLLM at 1T tokens | 124.6M | 46.3 | 345.3M | 51.3 |
  | MobileLLM-LS at 1T tokens | 124.6M | 47.0 | 345.3M | 52.1 |

- **Tied embeddings** (Table 1, 125M, 30 layers, d = 512): untied 135M at
  44.8, tied 119M at 44.6, tied with 32 layers 125M at 45.0. The 32-layer
  row appears only in Table 1. At 350M only the tied and untied rows exist
  (49.8 → 49.2). §2.2.3 says "similar results are also observed in 350M
  models", and Appendix B gives the 350M drop as 0.6
- **Depth against width** (Table 11, about 125M): 4, 6, 8 layers at 43.3,
  42.3, 43.0. 12 and 18 at 43.9. 24 and 30 at 44.8. 42 at 44.5, 62 at 44.7.
  At about 350M: 5 at 47.1, 10 at 48.6, 12 at 49.1, 15 at 48.7, 19 at 48.8,
  24 at 49.4, 28 at 48.9, 32 at 49.8, 46 at 49.6, 66 at 49.5. Table 12's TQA
  F1 at 125M rises from 5.1 (12 layers, 1-shot) to 6.2 (30 layers). At 350M
  it rises from 11.7 to 12.6 (32 layers)
- **The same sweep by non-embedding parameters** (the record's arithmetic,
  with untied 2 × 32k × d embeddings): at 125M, 4 layers hold 81M
  non-embedding parameters, 12 layers 85M, 30 layers 102M and 62 layers
  110M. At 350M, 5 layers hold 257M, 12 layers 290M, 32 layers 323M and 66
  layers 335M. Embeddings fall from 50% of the 4-layer model to 18% of the
  62-layer one
- **Heads and KV heads** (Table 13, Figure 5): 16 query heads beat 8 and 32
  at both sizes. 16/4 against 16/16: 44.7 against 44.6 at 125M (−7%
  parameters), 49.4 against 49.6 at 350M (−9.5%). With width raised to hold
  size on the deep model: +0.4 at 125M (118.6M → 124.6M) and +0.7 at 350M
  (351.6M → 345.3M), Table 10. MobileLLM uses three query heads per KV head
  at 125M, 350M and 600M, four at 1B and five at 1.5B (Table 9)
- **Layer-sharing strategy** (Table 2, shallow models): no sharing 44.6 /
  49.6, immediate block-wise 45.0 / 50.2, repeat-all-over 45.2 / 50.7,
  reverse 44.8 / 50.1
- **Repeat count** (Table 14, same models): ×2 45.0 / 50.2, ×3 45.0 / 49.4,
  ×4 45.3 / 50.4
- **Latency** (Table 7, iPhone 13, FP16, ExecuTorch on Metal, 125M, mean of
  50 iterations): load 39.2 / 43.6 / 68.6 ms, initialization 1361.7 /
  1388.2 / 3347.7 ms, execution 15.6 / 16.0 / 29.0 ms for unshared 30 layers,
  shared 2 × 30, and unshared 60
- **Against public models** (Table 3, 1T tokens): 46.3 and 47.0 at 125M
  against RWKV-169M 43.6, Pythia-160M 42.5 and OPT-125M 42.6. 51.3 and 52.1
  at 350M against RWKV-430M 47.0, Pythia-410M 46.6 and OPT-350M 43.9. Table
  4: TQA 1-shot 13.9 against OPT-125M's 8.7, and 22.0 against Pythia-410M's
  12.4. At 1.5B (Table 8): 59.4 against Qwen1.5-1.8B's 56.5
- **Chat and API calling** (Tables 5 and 6): MobileLLM-LS-350M 48.20%
  AlpacaEval win rate against text-davinci-001, MT-Bench 3.16. API calling
  on a synthetic set: intent 65.3 against LLaMA-2 7B 62.8, structure 48.8
  against 50.9, ROUGE-L 44.6 against 54.3
- **W8A8 PTQ** (Table 15): gaps 0.2, 0.3, 0.0, 0.4. **KD from LLaMA-2 7B**
  (Table 16): 43.8 against 43.9, 48.8 against 49.1, training 93h against
  29h and 109h against 42h

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Tying input and output embeddings costs little at 125M, and the saving spent on depth recovers it | weak | Table 1: −0.2, then +0.4 from two layers at 10M fewer parameters than untied. One run per arm; differences inside the 0.5 spread of neighbouring rows in Table 13 |
| C2 | The same holds at 350M | unsupported as stated | Table 10 shows −0.6 and no depth-reallocated arm at 350M. "Similar results" (§2.2.3) has no table |
| C3 | Depth matters more than width for small models, "contradictory to the scaling law" | moderate for the direction at the shallow end, unsupported against Kaplan | Tables 11 and 12: 19 shapes, single runs. Flat past about 24 layers. All-in parameters are held, so non-embedding parameters rise with depth by up to 35%, and Kaplan's claim is at fixed non-embedding parameters |
| C4 | GQA with 4 KV heads matches 16 at about 10% fewer parameters | moderate | Table 13: 44.7 vs 44.6, 49.4 vs 49.6, on 8- and 15-layer models. Single runs |
| C5 | GQA plus a wider model improves accuracy at fixed size | weak | Table 10: +0.4, +0.7. Width and KV heads change together, one run each |
| C6 | Repeating each block twice improves accuracy at no parameter cost | moderate | +1.1 at 0.25T and +0.7 / +0.8 at 1T on both sizes (Table 10). Compute per token doubles. No comparison with an unshared model of equal compute |
| C7 | Immediate block-wise sharing is the best choice because the shared block stays in SRAM | weak | Table 2 has repeat-all-over more accurate at both sizes. The cache argument (§2.3) is not measured against the other variants |
| C8 | More than two repeats diminishes the gain | contradicted by its own table | Table 14: ×4 is the best row at both sizes (45.3, 50.4). Appendix E says the effect "diminishes" |
| C9 | Sharing adds 2.6% execution latency; an unshared 60-layer model adds 86% | moderate | Table 7, one device, one model size, 50 iterations. What an iteration covers is not stated |
| C10 | MobileLLM beats prior 125M/350M models by 2.7/4.3 points | strong as a comparison of checkpoints, none as a comparison of methods | Table 3. Training data and token counts differ, and MobileLLM's data is not described |
| C11 | Model architecture matters more than the prevailing belief in data and parameter quantity | unsupported | Abstract. Data is never varied. Going from 0.25T to 1T tokens adds 1.3 and 1.4 points |

## Concepts

- **Deep and thin** ("lanky") — more layers at smaller width, at a fixed
  all-in parameter count. In this paper the head dimension stays 64, so heads
  fall with width
- **Embedding sharing** — the input embedding matrix reused as the output
  projection. The paper's name for tied embeddings, following OPT
- **Immediate block-wise sharing** — each block computed twice in a row with
  the same weights, so layers 2k and 2k+1 are one block. Distinct from
  **repeat-all-over**, the whole stack run twice in order, and **reverse
  sharing**, the stack run forward and then backward
- **#Layers** in Table 3 counts layers with distinct weights. MobileLLM-LS
  has 30 such layers and runs 60

## Connections

Embedding sharing is attributed to OPT (Zhang et al., 2022), not in the
record. Press and Wolf's original tying paper is not cited. GQA is Ainslie
et al. ([LIT-100](../literature.d/LIT-100.md)), used here to save parameters rather than KV cache. SwiGLU
is from the GLU variants paper ([LIT-030](../literature.d/LIT-030.md)), cited via Dauphin et al. The depth
claim is set against Kaplan et al. ([LIT-028](../literature.d/LIT-028.md)). The paper does not cite Tay et
al. ([LIT-052](../literature.d/LIT-052.md)), whose DeepNarrow result says the same thing on T5. The
weight-sharing related work cites Subformer and the sliced recursive
transformer and not ALBERT ([LIT-668](../literature.d/LIT-668.md)) or the Universal Transformer.
MobileLLM-R1, a later reasoning model from the same group, is mentioned in
the record's curation journal and not filed.

## Recommendations

- **R1** — In a decoder under about 150M parameters with a 32k vocabulary,
  tie the input and output embeddings and spend the saving on depth.
  *Topic:* tiny-models. *Status:* experimental. *Strength:* weak (C1). Shown
  at 125M only. At 350M tying cost 0.6 with the saving unspent (C2)
- **R2** — In the same regime, prefer about 24 to 32 layers to 12 at fixed
  size. *Strength:* weak to moderate (C3). Not shown separately from the
  non-embedding parameters that come with it
- **R3** — Use GQA with about four query heads per KV head even when the KV
  cache is not the constraint, and spend the parameters on width.
  *Strength:* weak (C4, C5)
- **R4** — Where weights are the memory constraint and compute is not, run
  each block twice. *Strength:* moderate for accuracy at equal parameters
  (C6), weak for the choice of the immediate variant (C7)
- **R5** — When a sweep holds total parameters fixed across widths, report
  the non-embedding count beside it. *Strength:* not from this paper. It is
  what C3 lacks

## Bearing on the record

**Tied embeddings: evidence, and the first controlled measurement the record
holds on a decoder.** The record has no practice on tying, which
[NOTE-447](NOTE-447.md) calls a [DP-007](../../docs/design-principles.md#dp-7) gap. This paper is a source for one, at weak
strength: −0.2 at 125M and −0.6 at 350M at equal shape, recovered at 125M
by two layers. It is not contradiction of [LIT-711](../literature.d/LIT-711.md), whose untied-embeddings
row is a 223M encoder-decoder and, by [NOTE-367](NOTE-367.md)'s reading, unties the encoder
from the decoder rather than input from output. [LIT-711](../literature.d/LIT-711.md)'s summary sentence
lists "untied embeddings" among the changes that helped without saying which
tying, and a reader will take it as this question. Cramming ([LIT-681](../literature.d/LIT-681.md)) found
untied embeddings did not help a BERT-style model at a one-day budget, the
same direction as this paper. Gemma 1 ([LIT-871](../literature.d/LIT-871.md)) ties a 256k vocabulary
at 2B "to reduce model size" and ablates nothing: adoption ([DP-005](../../docs/design-principles.md#dp-5)). This
paper does not reach Gemma's case. Its vocabulary is 32k, and at 2B a
256k-entry tied table is about a fifth of the model. Falcon-H1-Tiny ([LIT-119](../literature.d/LIT-119.md))
ties a 32k vocabulary at 90M, close to this paper's setting, without an
ablation. [LIT-606](../literature.d/LIT-606.md) and [THEORY-090](../theory.d/THEORY-090.md) use Gemma-2B as their tied-embedding case
for a geometry argument. Nothing here bears on that.

**Vocabulary size: no evidence.** The vocabulary is fixed at 32k throughout.
The paper says only that at 125M two untied 32k tables are over 20% of the
model and in LLaMA-7B 3.7%. No tokenizer practice moves ([SOTA-007](../practices.d/SOTA-007.md), [SOTA-294](../practices.d/SOTA-294.md),
[SOTA-417](../practices.d/SOTA-417.md)).

**[SOTA-293](../practices.d/SOTA-293.md)** (count embedding parameters in a tiny model's size): this paper
counts them, all-in, and states it. That is the convention [SOTA-293](../practices.d/SOTA-293.md) asks for.
It is also a demonstration of the condition [SOTA-293](../practices.d/SOTA-293.md) states, that
non-embedding parameters are the comparable figure for analysis. MobileLLM
counts all-in for the depth sweep too, and that is what lets depth and
non-embedding size rise together. It is a second group following the
convention, the case [SOTA-293](../practices.d/SOTA-293.md)'s promote_when names, though it does not argue
for it.

**[SOTA-190](../practices.d/SOTA-190.md)** (increase depth first): corroboration of the direction from a
third group, decoder-only at 125M and 350M, single runs and no throughput.
It does not meet promote_when, which asks for a scale where model parallelism
binds. Two cautions for any revision: the gain flattens past about 24 to 32
layers (49.4 at 24 layers, 48.9 at 28, 49.8 at 32 at 350M), as [LIT-711](../literature.d/LIT-711.md)'s
sweep did past 18; and the sweep fixes all-in parameters, so part of what it
credits to depth may be non-embedding capacity. The paper's own appendix
says the optimum is "near 30 layers", not "deeper is better".

**[SOTA-125](../practices.d/SOTA-125.md)** (depth and SSM width before MLP width at a tiny budget): the
depth half gains an outside group at a second tiny scale. promote_when asks
for the trade "run on a hybrid from another group, or at a second tiny
scale". This is a pure transformer at 125M and 350M, so it answers the
second clause for the depth half only, and the SSM half is untouched. The 50-layer throughput cost [SOTA-125](../practices.d/SOTA-125.md) records has a counterpart
here only for the shared variant, where Table 7 measures 60 effective layers
at 2.6% more execution time than 30.

**[SOTA-322](../practices.d/SOTA-322.md)** (trade heads for depth): this paper goes the other way at fixed
size, more depth and fewer heads, because head dimension is held at 64. Table
13 is the nearest thing to [SOTA-322](../practices.d/SOTA-322.md)'s axis. At fixed depth and width, 16
heads beat 32 and 8 at both sizes. That is a peak, not a monotone gain from
more heads. It is a different design from [SOTA-322](../practices.d/SOTA-322.md)'s (head dimension falls
there), so it is weak counter-evidence on a language model and does not
settle the contradiction [SOTA-322](../practices.d/SOTA-322.md) records with [SOTA-190](../practices.d/SOTA-190.md).

**[SOTA-109](../practices.d/SOTA-109.md)** (prefer GQA): evidence that GQA costs little at small scale too,
measured as parameters rather than cache. 4 KV heads matched 16 at 125M and
lost 0.2 at 350M, on 8- and 15-layer models. The ratio between 1 and 16 KV
heads is not monotone in its table. Nothing here bears on long context, which
is [SOTA-109](../practices.d/SOTA-109.md)'s condition.

**[SOTA-403](../practices.d/SOTA-403.md)** (share attention, not the feed-forward): different question,
and a positive result for sharing where [LIT-711](../literature.d/LIT-711.md) found sharing costs quality.
MobileLLM shares whole blocks, attention and feed-forward together, and does
not split them. Its comparison is at equal parameters with twice the compute,
where [LIT-711](../literature.d/LIT-711.md)'s was at equal shape with fewer parameters, so the two do not
conflict. [SOTA-403](../practices.d/SOTA-403.md)'s consensus note says nothing shipped at current scale shares
layers. MobileLLM-LS is a published model family that does, at 125M and
350M, whole blocks. That is not current scale, and this note did not check
whether the -LS checkpoints were released; the paper releases code. [SOTA-419](../practices.d/SOTA-419.md), which allows an architecture change under fixed compute
only where it cuts step time, is the opposite budget from this one: here
weights are scarce and compute is not.

**[SOTA-326](../practices.d/SOTA-326.md) and [LIT-545](../literature.d/LIT-545.md)** (embedding tables as cheap memory): no bearing.
Both add token-indexed parameters because they are cheap to store off
accelerator. This paper removes them because on a phone the weight bytes are
the constraint.

## Limitations

- One run per arm throughout, on an eight-task average where neighbouring
  configurations differ by up to 0.5 without a trend (Table 13)
- The training data, tokenizer and sequence length are not stated, so no
  result can be reproduced from the text, and the comparisons with public
  models do not control data or tokens
- The depth sweep holds all-in parameters. Non-embedding parameters and
  FLOPs rise with depth, and the paper does not separate them
- GQA and the layer-sharing strategies were ablated on shallow models, not
  on the shapes the paper recommends
- The tied-embedding recovery arm exists at 125M only
- The choice of the immediate sharing variant rests on a cache argument that
  is not measured against repeat-all-over, the more accurate variant
- Appendix E misreads Table 14
- The API-calling set is synthetic, generated by an LLM, 2,500 test samples;
  "close correctness to LLaMA-v2 7B" holds for exact match and not for ROUGE
- Of this note: the vocabulary size and the non-embedding parameter counts
  are the record's arithmetic, not the paper's. Figures 1, 3, 6 and 7 were
  not inspected

## Open questions

- Does tying still cost nothing at 350M once the 28.7M saved is spent on
  depth or width?
- With non-embedding parameters held fixed instead, does the depth advantage
  in Table 11 survive?
- At equal compute rather than equal parameters, does a shared 2 × 30 model
  beat an unshared one of the same FLOPs?
- Is repeat-all-over slower than the immediate repeat on a phone, as §2.3
  argues, and by how much?
- Does the ×4 repeat's lead in Table 14 survive seeds and the deep shape?
