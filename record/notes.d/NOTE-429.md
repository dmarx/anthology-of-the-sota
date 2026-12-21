---
number: 429
status: Read
formerly:
- NOTE-tmp2ycq7
paper: LIT-865
title: 'OpenELM: An Efficient Language Model Family with Open Training and Inference Framework'
version: 1
date: '2026-12-09'
summary: >-
  Four decoder-only models (270M to 3B, about 1.5T public tokens, one run
  each) whose heads and FFN width ramp linearly from input to output. The
  ramp is never compared with a uniform model. The accuracy claim is a
  cross-model comparison with OLMo-1.2B (45.93 against 43.57 on the
  OpenLLM five) that also changes tokens, data, depth and checkpoint
  averaging. OpenELM-1.1B generates 2.2× slower than OLMo. Read in full at
  arXiv v2, appendix included.
---

<!-- pattern-ok-file: retired-citations LIT-006 — Rejected, named for the history it carries -->
<!-- pattern-ok-file: retired-citations SOTA-125 — Proposed, named as a practice this paper bears on -->
<!-- pattern-ok-file: retired-citations SOTA-190 — Proposed, named as a practice this paper bears on -->
<!-- pattern-ok-file: retired-citations SOTA-322 — Proposed, named as a practice this paper bears on -->
<!-- pattern-ok-file: retired-citations SOTA-408 — Proposed, named as a practice this paper bears on -->
<!-- pattern-ok-file: retired-citations SOTA-415 — Proposed, named as a practice this paper bears on -->
<!-- pattern-ok-file: retired-citations SOTA-419 — Proposed, named as a practice this paper bears on -->
# NOTE-429: OpenELM: An Efficient Language Model Family with Open Training and Inference Framework

Read in full from the arXiv v2 PDF (2 May 2024) as extracted text: five
sections, broader impact, author contributions, references and Appendices
A and B (Tables 9 and 10). v1 was not compared. Figure 1, seven plots of
zero-shot accuracy against training steps with markers for the averaged
checkpoint, was not inspected; only its axes survived extraction. Every
other result is in a table, and the tables extracted cleanly.

## Contribution

A family of small open language models trained only on public data, with
the training framework, configurations, logs and intermediate checkpoints
released alongside the weights. The architectural choice that sets it
apart from its peers is layer-wise scaling: each layer gets its own head
count and FFN width, small near the input and large near the output. The
paper adopts that scheme from DeLighT, by the same first author, and does
not test it.

## Key insight

**A transformer need not give every layer the same width.** Two linear
ramps, one for heads and one for FFN multiplier, set every layer's shape
from four numbers. The paper's argument for it is one sentence: isotropic
models "may not allocate parameters efficiently" (§1). The paper offers
that as a reason and does not measure it. The ramp's direction, its
linearity and its endpoints are all choices the paper states and does not
justify.

## Assumptions

- Decoder-only, pre-norm RMSNorm, RoPE, GQA, SwiGLU, FlashAttention, no
  linear biases, LLaMA tokenizer, tied embeddings, context 2,048 (§2.1,
  Table 9). The number of key-value groups in GQA is not given
- Layer i of N has α_i · d_model / d_h heads and FFN width
  β_i · d_model, with α_i and β_i linear in i from (α_min, β_min) at the
  first layer to (α_max, β_max) at the last (Eq. 1). α runs 0.5 to 1.0
  and β 0.5 to 4.0 at every size. How a fractional head count is rounded
  is not stated
- Sizes (Table 9): 270M at 16 layers, d_model 1,280; 450M at 20, 1,536;
  1.1B at 28, 2,048; 3B at 36, 3,072. d_h is 64, except 128 at 3B
- Training (§2.3, Table 9): AdamW (0.9, 0.95), weight decay 0.1,
  clipping 1.0, cosine to 10% of peak after 5k warm-up steps, 350k steps
  at about 4M tokens, so about 1.5T tokens. Peak learning rate falls from
  0.0053 at 270M to 0.0012 at 3B. 128 A100s or H100s for 3 to 13 days
- Data (§2.2, Table 2): RefinedWeb 665B, deduplicated PILE 207B, a
  RedPajama subset (GitHub, Books, ArXiv, Wikipedia, StackExchange, C4),
  and a Dolma v1.6 subset (The Stack, Reddit, PeS2o, Gutenberg,
  Wikipedia), about 1.8T tokens. Sampling weights and the order of
  ingestion are not stated in the paper
- Every reported model is one run. No seeds, variances or significance
  tests anywhere

## Key results

- **Against OLMo-1.18B** (Table 4, OpenELM-1.08B): zero-shot seven,
  63.44 against 62.16 (58.91 against 58.02 without SciQ); OpenLLM five,
  45.93 against 43.57; LLM360 eight, 51.68 against 49.96. In the OpenLLM
  five, TruthfulQA is 36.98 against 32.94, and MMLU 27.05 against 26.16,
  both at chance. OpenELM is below OLMo on ARC-e (55.43 against 57.28)
  and RACE (36.46 against 36.75)
- **Against MobiLlama-1.26B** (1.3T tokens): 58.91 against 57.53
  zero-shot without SciQ, 45.93 against 43.55 OpenLLM. OpenLM-1B (1.6T
  tokens, figures copied from its repository) is 57.83 zero-shot without
  SciQ against OpenELM-1.08B's 58.91, and higher on BoolQ (65.00 against
  63.58)
- **Size**: 3.04B averages 67.39 / 48.90 / 54.35 across the three suites.
  It is below 1.08B on MMLU (26.76 against 27.05) and TruthfulQA (34.98
  against 36.98)
- **Evaluation conditions** (§3, Table 4 caption): OpenELM, MobiLlama and
  OLMo are run in one LM Evaluation Harness commit. Other rows in Tables
  4a and 4b come from the models' repositories and the OpenLLM
  leaderboard. OpenELM is scored as the average of its last five
  checkpoints, 5k steps apart; the baselines as released
- **Instruction tuning** (Table 5): averages rise in all twelve
  size-by-suite cells, by 0.74 (270M, zero-shot) to 4.01 (1.1B, OpenLLM).
  Single tasks fall: BoolQ at 270M 53.98 → 48.56, ARC-e at 1.1B 55.43 →
  52.23, MMLU at 1.1B 27.05 → 25.65 and at 3B 26.76 → 24.80
- **Instruction-tuning selection** (Appendix B): learning rate over five
  values and epochs over four, chosen per size by "the highest average
  accuracy across various tasks as presented in Tab. 3a and Tab. 3c",
  which are the suites Table 5 reports. Per-size choices differ, including
  hinge against sigmoid loss (Table 10)
- **PEFT** (Table 6, commonsense setup of LLM-Adapters, 170k samples):
  LoRA against DoRA averages 38.51/39.69, 41.60/41.31, 63.60/63.68,
  65.80/65.59 from 270M to 3B. At 270M and 450M, HellaSwag is 24.8 to
  25.9, PIQA 50.1 to 52.4 and WinoGrande 49.9 to 50.9, which is chance
- **CUDA throughput** (Table 7a, RTX 4090, bf16, batch of one prompt of
  35–36 tokens, 1,024 generated): OpenELM-1.08B prefill 3,682 and
  generation 92.15 tokens/s; OLMo-1.18B 7,152 and 203.40. OpenELM-3B
  generates 70.11
- **Normalization swap** (Table 8): OLMo with LayerNorm (33 calls per
  token) 203.40, with naive RMSNorm 171.41. OpenELM-1.08B (113 calls)
  with LayerNorm 130.34, naive RMSNorm 92.15, Apex RMSNorm 113.42
- **MLX on an M2 Max** (Table 7b): 4-bit raises generation at every size
  (1.08B: 78.72 → 117.90) and lowers prefill at 270M, 450M and 3B

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Layer-wise scaling allocates parameters more efficiently and so raises accuracy | unsupported | §1, §2.1, abstract, conclusion. No uniform control at any size. The gains in Table 4 are between models that differ in data, tokens, depth, tokenizer and checkpoint averaging |
| C2 | OpenELM-1.1B beats OLMo-1.2B by 2.36% with half the pretraining tokens | moderate as a fact about the two released models; none as a fact about the method | Table 4b: 45.93 against 43.57, single runs, OpenELM averaged over checkpoints. 2.36 is percentage points, 4.04 of it on TruthfulQA alone, and MMLU is at chance for both |
| C3 | OpenELM outperforms comparable open LLMs pretrained on public data | moderate | Table 4: higher averages than OLMo, MobiLlama, Pythia and OPT at similar size. Some baseline rows are copied from other harnesses, and OpenLM-1B is close on the zero-shot set |
| C4 | The release lets others reproduce training and evaluation | unshown | §1, §5 describe the release. The paper reproduces nothing from it and leaves the mixture weights and the trained 1.5T subset of the 1.8T unstated |
| C5 | Averaging the last five checkpoints is comparable to or slightly better than the final checkpoint | weak | Figure 1 markers, not tabulated; attributed to "noise reduction" without a test |
| C6 | Instruction tuning raises accuracy by 1–2% across sizes and suites | moderate on direction, overstated on precision | Table 5: +0.74 to +4.01. Hyperparameters were selected on the reported suites |
| C7 | OpenELM is slower than OLMo largely because of its naive RMSNorm | weak | Table 8 swaps the norm in both models. Apex RMSNorm leaves OpenELM at 113 against OLMo-with-naive-RMSNorm's 171, so most of the gap remains. Depth (28 against 16 layers) and the non-uniform layers are not isolated |
| C8 | An unfused RMSNorm costs measurable generation throughput | moderate | Table 8: OLMo 203.40 → 171.41 with only the norm changed. One GPU, one prompt, one run |

## Method

Not a method paper beyond Eq. 1, which the Assumptions give. The
benchmarking protocol (§4) is worth recording because Tables 7 and 8 rest
on it: models run in sequence, one 1,024-token dry run before the first
model because it "significantly increases the throughput of generation
for subsequent models", one warm-up forward pass per model, KV caching,
a static cache where supported, and the same prompt every time.
OpenELM runs from CoreNet and the baselines from Hugging Face
Transformers, so the CUDA comparison crosses implementations as well as
architectures.

## Concepts

- **Layer-wise scaling** (also "block-wise scaling" in DeLighT) — per-layer
  head count and FFN multiplier set by linear interpolation between a
  minimum at the first layer and a maximum at the last
- **Isotropic** — the paper's word for a transformer whose layers all have
  the same configuration
- **On-the-fly tokenization** — filtering and tokenizing raw text during
  training rather than pre-tokenizing, so the tokenizer can change without
  rebuilding the dataset
- **Averaged checkpoint** — the uniform average of the last five
  checkpoints, 5k steps apart, used for every evaluation in Tables 4–6

## Connections

The layer-wise scaling is DeLighT's block-wise scaling (Mehta et al.,
2020), not in the record. The building blocks are GQA ([LIT-100](../literature.d/LIT-100.md)), RMSNorm
([LIT-023](../literature.d/LIT-023.md)), SwiGLU ([LIT-030](../literature.d/LIT-030.md)), RoPE ([LIT-045](../literature.d/LIT-045.md)) and FlashAttention ([LIT-074](../literature.d/LIT-074.md)).
Optimization is AdamW ([LIT-012](../literature.d/LIT-012.md)) with a cosine schedule from SGDR
([LIT-006](../literature.d/LIT-006.md)), sharded with FSDP ([LIT-083](../literature.d/LIT-083.md)). The PILE ([LIT-426](../literature.d/LIT-426.md)) is one data
source; RefinedWeb, RedPajama and Dolma are not in the record.
Instruction tuning uses DPO ([LIT-169](../literature.d/LIT-169.md)) or statistical rejection sampling
(not in the record); PEFT uses LoRA ([LIT-046](../literature.d/LIT-046.md)) and DoRA (not in the
record). The main baseline, OLMo 1, is not in the record; its successor
OLMo 2 ([LIT-154](../literature.d/LIT-154.md)) is, and is the record's other fully open recipe.

The closest work in the record on how to shape a model at fixed size is
Kaplan et al. ([LIT-028](../literature.d/LIT-028.md)), who found width, depth and heads to have
"minimal effects within a wide range" on upstream loss, and Cramming
([LIT-681](../literature.d/LIT-681.md)), which tried funnel, deep-narrow, wide and FFN-every-k shapes
and found them all within about 0.1 MLM loss at a one-GPU budget. Neither
tests a per-layer ramp, and OpenELM tests nothing to set against them.

## Recommendations

- **R1** — Do not cite this paper as evidence that varying head count
  and FFN width by layer improves a language model. It shows the scheme
  ships and trains; it does not compare it with uniform allocation.
  *Strength:* this is a reading, not a practice
- **R2** — Fuse RMSNorm, or use an optimized kernel, in a small model with
  many norm calls per token. *Topic:* systems-optimization. *Status:*
  standard. *Strength:* moderate (C8), one GPU and one prompt
- **R3** — When hyperparameters for fine-tuning are selected on a suite,
  report on a different one, or say that the reported numbers are the
  selection numbers. *Strength:* not from this paper; it is what Appendix
  B lacks
- **R4** — When comparing a new model with released baselines, score
  them under the same checkpoint treatment, or report both the final and
  the averaged checkpoint. *Strength:* not from this paper; it is what
  Table 4 lacks

## Bearing on the record

**On per-layer budget allocation, the record has no practice, and this
paper cannot source one.** Nothing in practices.d recommends varying
width, heads or FFN size across depth. It is adoption with no ablation,
by the scheme's own author ([DP-005](../../docs/design-principles.md#dp-5)). A practice on it would need DeLighT
itself, read for whether it ablates block-wise scaling, or a later
controlled comparison. Filing one from OpenELM would be filing a design
choice as a finding.

**[SOTA-419](../practices.d/SOTA-419.md)** says that at a fixed budget, reshaping at constant size buys
nothing in loss, and that the changes worth making are the ones that cut
step time. OpenELM neither supports nor contradicts the first half: it
reshapes and does not measure the reshape. It does illustrate the second
half from the wrong side. Its 1.1B model has more layers, a non-uniform
shape and four norms per layer, and it generates at 92 tokens/s against
OLMo's 203 (Table 7a). Neither the per-token learning effect nor the
step-time effect of the reshape is isolated. This is adoption, not
evidence, on either side.

**[SOTA-190](../practices.d/SOTA-190.md), [SOTA-125](../practices.d/SOTA-125.md) and [SOTA-322](../practices.d/SOTA-322.md)**, the record's practices on depth
against width and heads, are not moved. OpenELM-1.1B is deeper and
narrower than OLMo-1.2B (28 layers to 16 by the record's reading of
Table 8's norm counts), but depth is not varied within the paper.

**[SOTA-081](../practices.d/SOTA-081.md)** (operator fusion for small operations) gains a concrete,
controlled measurement. Table 8 swaps only the normalization in the same
model on the same GPU: OLMo loses 16% of generation throughput to an
unfused RMSNorm, and OpenELM gains 23% from Apex's. That is evidence for
the practice, on one GPU and one prompt, and it is a cleaner number than
the paper's headline.

**[SOTA-311](../practices.d/SOTA-311.md)** (evaluate a search on held-out tasks) gets a second
instance. Appendix B selects the instruction-tuning learning rate and
epoch count, 20 configurations per size, on the average of the very
suites Table 5 then reports. The 0.74–4.01 point gains are selection
numbers. That is an instance of the problem, not a measurement of its
size.

**[SOTA-194](../practices.d/SOTA-194.md)** (state the composition before crediting the objective) has
an architecture analogue here. The paper credits the allocation for a
gap measured against models trained on another mixture for twice the
tokens. The paper does state the composition (Table 2), which is the
practice's minimum; it does not separate the composition from the
architecture.

**[SOTA-415](../practices.d/SOTA-415.md) and [SOTA-408](../practices.d/SOTA-408.md)** (checkpoint averaging) gain adoption only: an
average of five checkpoints at a cosine tail, described as "comparable
or slightly better", with no number. The asymmetric use of the average,
for OpenELM and not its baselines, is a comparison defect, not evidence
about averaging.

**[THEORY-020](../theory.d/THEORY-020.md)** (middle layers tolerate deletion; the first and last do
not) is the record's nearest explanation for why layers might deserve
different budgets. It would point at thinning the middle, not at a
linear ramp from thin first layers to wide last ones. OpenELM gives no
mechanism and neither supports nor contradicts it.

**On open release and reproducibility, the record has no practice** and
the topic vocabulary has no word for the subject. The paper's
open-release claims are descriptions of what was published, and nothing
in the paper reproduces a run from them. [LIT-154](../literature.d/LIT-154.md) (OLMo 2) is the
record's other fully open recipe.

## Limitations

- The central architectural claim has no control. α = β = 1 is the
  uniform model, defined in §2.1, and never trained
- Every result is one run per model, with no variance
- The OLMo comparison changes data, token count (1.5T against 3.0T),
  depth, tokenizer and checkpoint treatment at once
- Several suites include tasks at chance for every model in the table
  (MMLU at 1B), which dilute or inflate averages without signal
- Instruction-tuning hyperparameters are selected on the reported suites
- The release is described, not exercised. The paper does not state the
  mixture weights or which 1.5T of the 1.8T were seen
- Throughput is one prompt at batch one on one consumer GPU, across two
  code bases (CoreNet against Hugging Face)
- The source of OpenELM's 113 norm calls (four per layer) is not
  explained by the architecture section
- Of this note: Figure 1 was not inspected, so the checkpoint-averaging
  comparison is recorded only as the text describes it. arXiv v1 was not
  compared with v2

## Open questions

- At matched parameters, data and tokens, does a narrow-to-wide ramp beat
  a uniform transformer, and by more than seed noise? DeLighT is the place
  to look first
- Does the ramp's direction matter? [THEORY-020](../theory.d/THEORY-020.md) would predict that a
  model thinned in the middle loses less than one thinned at the input
- How much of OpenELM's inference slowdown comes from non-uniform layer
  shapes (uneven kernels, no shared configuration) rather than depth and
  norms?
- Would OpenELM's lead over OLMo survive scoring OLMo's own last-five
  checkpoint average?
