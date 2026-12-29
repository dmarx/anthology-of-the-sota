---
number: 494
status: Proposed
formerly:
- SOTA-tmp3my0p
promote_when: >-
  A second group converting a pretrained token model to a byte-level or
  patch-based one by reusing its trunk, compared with the same byte
  architecture from scratch at equal conversion compute and with the donor
  itself, on named downstream tasks, with the donor's pretraining
  compute reported beside the conversion's, and with a learning-rate
  schedule for the reused trunk stated and ablated (frozen, reduced, full).
  What would not count: a converted model compared only with a byte model
  from scratch, which is the comparison already in hand and cannot show
  how much of the donor survives.
consensus: unreplicated
consensus_note: >-
  One group (BLT), one 8B donor (Llama 3.1), one conversion run of 220B
  tokens' worth of bytes, no seeds. The paper itself disagrees on whether
  the trunk was frozen or trained at a tenth of the learning rate. Nothing
  else in the record converts a token model to bytes.
title: "To get a byte-level model without pretraining one from scratch, initialize its latent Transformer from a pretrained token model's non-embedding weights"
short_label: "Byte LM from token LM"
version: 1
tags:
- adaptation-and-tuning
- representation-and-encoding
- model-architecture
date: '2026-12-10'
source:
# LIT-927 (BLT) §6.2 and Table 5: a BLT whose latent Transformer
# starts from Llama 3.1 8B, against BLT and a Llama 3 BPE model from
# scratch at the same conversion compute, and against Llama 3.1 itself.
- LIT-927
introduced_by:
# Named ("byte-ifying") and first tried in BLT, §6.2 and §9.
- LIT-927
implementations: []
summary: >-
  Pagnoni et al. (2024), [LIT-927](../literature.d/LIT-927.md). Put a pretrained token model's
  non-embedding weights into a byte model's latent Transformer, add fresh
  byte-level encoder and decoder, and train. From Llama 3.1 8B, on 220B
  tokens' worth of bytes, it reached MMLU 63.7 and HumanEval 34.2, against
  25.2 and 7.3 for the same BLT from scratch, but stayed below Llama 3.1
  (66.3 and 37.2) on every task. One run; the donor's 15T tokens are not
  counted.
---

# SOTA-494: To get a byte-level model without pretraining one from scratch, initialize its latent Transformer from a pretrained token model's non-embedding weights

## What to do

If you want a patch-based byte model and have a pretrained token model of
the size you want for its latent Transformer:

1. Copy the token model's non-embedding weights (its transformer blocks)
   into the byte model's latent Transformer. Discard its token embedding
   and output layer.
2. Add a byte-level local encoder and decoder, initialized fresh.
3. Train the whole model on bytes, with the reused trunk at a much lower
   learning rate than the new local models. BLT used one tenth (§6.2).

Expect the result to land below the donor, not above it.

## Why

[LIT-927](../literature.d/LIT-927.md)'s Table 5 trains three 8B models on the Llama 2 data for
Llama 3's compute-optimal number of steps (about 220B tokens' worth), and
sets beside them the released Llama 3.1, pretrained on 15T tokens:

| Task | Llama 3 BPE, scratch | BLT, scratch | BLT from Llama 3.1 | Llama 3.1 |
|---|---|---|---|---|
| Arc-E | 67.4 | 66.8 | 66.6 | 83.4 |
| Arc-C | 40.4 | 38.8 | 45.8 | 55.2 |
| HellaSwag | 71.2 | 72.2 | 76.1 | 80.7 |
| PIQA | 77.0 | 78.2 | 77.4 | 80.7 |
| MMLU | 26.5 | 25.2 | 63.7 | 66.3 |
| MBPP | 11.8 | 10.0 | 38.2 | 47.2 |
| HumanEval | 9.2 | 7.3 | 34.2 | 37.2 |

Against a byte model trained from scratch with the same conversion
compute, the reused trunk is worth a great deal on knowledge and code
(MMLU 63.7 against 25.2, HumanEval 34.2 against 7.3, MBPP 38.2 against
10.0). Against the donor, it loses everywhere: by 2.6 on MMLU and 3.0 on
HumanEval, and by 9.0 on MBPP and 16.8 on Arc-E. So the conversion keeps
much of what the donor knows and loses some of it, and it is cheap only
if the donor already exists.

## Conditions

- **The donor's pretraining is not counted.** The paper says the
  converted model was "trained with the same number of flops" as the
  scratch baselines. That holds for the conversion only; the donor's 15T
  tokens of pretraining are not in it. The claim here is about reusing a
  model you already have, not about the total cost of a byte model.
- **Not better than scratch on everything.** On Arc-E (66.6 against
  66.8) and PIQA (77.4 against 78.2) the converted model is level with or
  below BLT from scratch, and on Arc-E it is 16.8 points below the donor.
  The authors say further work is needed on data mixtures and
  hyperparameters.
- **One run, one donor, one size.** No seeds, no second donor, no
  second conversion budget, and no ablation of the learning-rate ratio.
- **The source is inconsistent about the trunk.** §6.2 says the global
  weights were updated at one tenth of the local models' learning rate.
  §9 says the global Transformer was initialized "and frozen". Table 5's
  caption names Llama 3 and its column Llama 3.1. Which was run is not
  settled by the paper.
- **The conversion data is not the donor's.** It is the Llama 2 data,
  which is one candidate reason for the drop against the donor that the
  paper does not test.
- **Distinct from changing a token model's vocabulary.** [SOTA-531](SOTA-531.md)
  keeps a model's trunk and token interface and initializes new
  vocabulary rows from old ones. Here the token interface is discarded
  entirely and replaced by learned byte-level encoder and decoder, so
  there are no old rows to initialize from, and that practice's evidence
  does not apply.

## Source

Pagnoni et al. (2024), [LIT-927](../literature.d/LIT-927.md) — §6.2, §9, Table 5. Read as
[NOTE-449](../notes.d/NOTE-449.md).

## Known implementations

-
