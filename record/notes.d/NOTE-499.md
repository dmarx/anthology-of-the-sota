---
number: 499
status: Skimmed
formerly:
- NOTE-tmps4c42
paper: LIT-190
title: 'Massive Activations in Large Language Models'
version: 1
date: '2026-12-10'
summary: >-
  In LLaMA2-7B and 13B a few activations thousands of times the median sit
  on the starting token (and in some models on delimiters) and act as
  constants: setting them to their mean changes nothing, setting them to
  zero destroys the model (13B WikiText perplexity 4.88 to 5729). Skimmed:
  §2's location findings and Tables 2–3.
---

# NOTE-499: Massive Activations in Large Language Models

Skimmed from the arXiv PDF as extracted text, while filing [SOTA-481](../practices.d/SOTA-481.md).
Read: §2's location findings for LLaMA2-7B, LLaMA2-13B and Mixtral-8x7B and
its summary classification of models; Table 2 (variance of the
activations); Table 3 and the intervention text around it. Not read: the
attention-bias analysis, the explicit attention-bias training experiments,
the vision-transformer section, related work and appendices. No figure was
inspected rendered.

## Contribution

Not read as a whole; see the LIT note. From the parts read: a location map
of the massive activations by model, and an intervention showing they are
constants the model cannot lose.

## Key insight

The massive activations behave as bias terms: input-independent, nearly
fixed in value, and indispensable (§2–3, Tables 2–3).

## Assumptions

- Interventions applied once, at the layer where the activations first
  appear: layer 2 in LLaMA2-7B, layer 4 in LLaMA2-13B
- Means computed on 100 RedPajama sequences
- Perplexity on WikiText, C4 and PG-19; mean zero-shot accuracy over the
  paper's task set (not read)

## Key results

- **Location** (§2): LLaMA2-7B, dimensions 1415 and 2533, on the starting
  token and the first period or newline (four activations when either is
  present, two otherwise). LLaMA2-13B, dimensions 2100 and 4743, on the
  starting token only. Mixtral-8x7B, dimensions 2070 and 3398, on the
  starting token, delimiters and some weak-semantics words ("and", "of")
- **Classification** (§2 summary): starting token only (LLaMA2-13B, MPT,
  GPT-2); starting token and first strong delimiter (LLaMA2-7B and -Chat);
  starting token, delimiters and some word tokens (LLaMA2-70B, Mistral-7B,
  Mixtral-8x7B, Falcon-40B, Phi-2)
- **Constants** (Table 2): LLaMA2-7B's top two activations 2556.8 ± 141.0
  and −1507.0 ± 83.0, against a median of 0.2 ± 0.3
- **Intervention** (Table 3): LLaMA2-7B original WikiText/C4/PG-19
  5.47/7.85/8.57, mean zero-shot 68.95%; set to zero inf/inf/inf, 36.75%;
  set to mean 5.47/7.86/8.59, 68.94%. LLaMA2-13B original 4.88/7.22/7.16,
  71.94%; set to zero 5729/5526/4759, 37.50%; set to mean unchanged.
  Zeroing as many median-magnitude activations causes no drop (text)

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | A few massive activations are input-independent constants | moderate | Table 2: two models, 100 sequences |
| C2 | The model cannot lose them; it does not need their variation | strong for LLaMA2-7B/13B | Table 3, with a median-magnitude control |
| C3 | Where they sit is model-specific | moderate | §2, read off the paper's own classification |

## Method

Read only as far as the intervention: zero or mean-set the activations at
the layer where they first appear, once, and evaluate.

## Concepts

- **Massive activation** — a scalar at a fixed feature dimension and a few
  token positions, orders of magnitude above the median

## Connections

Not read.

## Recommendations

- **R1** — In an activation-level intervention on such a model, pin these
  positions' constants at their mean rather than zeroing them, and find
  where they sit in your model rather than assuming the first token.
  *Strength:* strong for the intervention (C2), moderate for the location
  (C3)

## Bearing on the record

**[SOTA-481](../practices.d/SOTA-481.md): activation-level evidence.** Table 3 is that practice's
case that the sink positions carry content the model cannot lose, and the
§2 classification is its warning that the sink is not always only the
first token. **[SOTA-134](../practices.d/SOTA-134.md):** consistent with the LIT note's reading that the
massive activation is how an ungated model implements its sink; nothing
read here tests the gate.

## Limitations

- Two models for the intervention, one layer each
- Of this note: the attention-bias and explicit-bias experiments, the
  paper's mechanism, were not read

## Open questions

- Are these the same object as the bottom-band vector [LIT-907](../literature.d/LIT-907.md) finds
  on LLaMA-2's beginning-of-sequence state? Project the dimensions onto the
  unembedding's singular vectors
- The explicit-bias training result the LIT summary reports is what a full
  reading should check
