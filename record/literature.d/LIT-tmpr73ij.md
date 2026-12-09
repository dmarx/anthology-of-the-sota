---
status: Active
title: 'Compute Optimal Tokenization'
version: 1
tags:
- representation-and-encoding
- training-optimization
- signal-structure
- analysis-and-evaluation
- inference-optimization
date: '2026-12-09'
published: '2026-05-02'
arxiv: '2605.01188'
first_author: 'Limisiewicz'
keywords:
- 'compression-rate'
- 'compute-optimal-scaling'
- 'bytes-per-parameter'
- 'latent-tokenization'
- 'byte-latent-transformer'
- 'bpe'
- 'superbpe'
- 'vocabulary-masking'
- 'bits-per-byte'
- 'multilingual-parity'
implementations:
- github.com/facebookresearch/compute-optimal-tokenization
extends:
- LIT-068
- LIT-tmpqo6u9
summary: >-
  Limisiewicz et al. (2026, TMLR), [ARXIV-2605.01188](https://arxiv.org/abs/2605.01188). 988 latent-tokenized
  (BLT, without its hash embeddings) and 320 subword models, 25M to 6.4B
  non-embedding parameters, at budgets from 5e18 to 2e21 FLOPs, one run per grid point,
  learning rate and batch fixed across sizes. On English (DCLM, scored in
  bits per byte on C4) the compute-optimal ratio of training bytes to
  non-embedding parameters stays near 60 as compression varies from 1 to
  12 bytes per token (fitted exponent 0.479, CI 0.458–0.500). Loss has a
  minimum in compression, about 4 bytes per token, and loss rises on both
  sides of it. The claim that the optimum falls with compute is fitted,
  not measured. In the latent grid T = 4 is best at every budget, and the
  fit moves the optimum only from 3.69 to 3.33 over 20× compute. In the
  subword grid the lowest BPB at 2e21 differs by 0.0013. Vocabulary size is
  never varied at fixed compression.
---

<!-- inactive-ok-file: SOTA-418, SOTA-421, THEORY-108 — Proposed; cited as related work, its status noted where it bears -->
# LIT-tmpr73ij: Compute Optimal Tokenization

Limisiewicz, Pagnoni, Iyer, Lewis, Mehta, Liu, Li, Ghosh and Zettlemoyer
(2026), FAIR at Meta and the University of Washington,
[ARXIV-2605.01188](https://arxiv.org/abs/2605.01188). First submitted 2 May 2026. Read at v3 (20 November
2026), the version accepted at Transactions on Machine Learning Research.
Code is public.

## Key takeaways

- **The experiment** (§2): compression rate T (bytes per token) is
  varied without changing the parameter count by using the Byte Latent
  Transformer, which groups bytes into patches at an entropy threshold.
  T ∈ {1, 2, 4, 6, 8, 12}. The BLT here is modified: the hash n-gram
  embeddings are removed and the encoder is deepened to match the
  decoder (Appendix A). Subword models span T = 1.01 (characters, 148k
  vocabulary), 3.71 and 4.16 (Llama 3's 128k BPE with 90% or 75% of the
  merges masked), 4.57 (unmasked BPE) and 6.16 (SuperBPE, 200k). Training
  is on DCLM, evaluation is bits per byte (BPB) on C4 at a fixed 8,192
  bytes of context. Learning rate 4e-4, batch 2M bytes, AdamW with WSD,
  all fixed across every size and budget (§2.5, §7.2)
- **Bytes, not tokens, per parameter** (§3.2, Finding 1): the optimal
  data size B* ∝ C^α T^β with α = 0.475 and β = 0.479 (95% CI
  0.458–0.500) for BLT. For subword models α = 0.501 and β = 0.446 (CI
  0.387–0.506). β ≈ 0.5 means the optimal bytes per parameter ρ* stays
  about constant across compression, at ρ* ≈ 60 on English. N here is
  the non-embedding ("global") parameter count. With β = 1 tokens per
  parameter would be the invariant, and the fit rules that out. At BPE's
  4.57, 60 bytes is about 13 tokens per non-embedding parameter (the
  record's arithmetic)
- **An optimal compression rate** (§3.4, Finding 2): at fixed compute,
  loss is U-shaped in T. The latent grid's lowest BPB is at T = 4 at
  every budget from 1e19 to 2e21 (Table 10). At 2e21 T = 2 is 0.0008
  behind. The fitted optimum is T* = T0 / C^δ with δ = 0.035 (CI
  0.022–0.047), T* = 3.69 at 1e20 and 3.33 at 2e21. Moving far from the
  optimum costs up to about 0.1 BPB for latent and 0.2 for subword models
  (Figure 16, predicted from the fit)
- **Over-compression loses** (Table 2): SuperBPE (6.16) has higher BPB
  than BPE (4.57) at every budget, 0.8582 against 0.8479 at 2e21. BPE with
  90% of its merges masked starts behind (1.0819 against 1.0635 at 1e19)
  and finishes marginally ahead (0.8466 against 0.8479 at 2e21). The
  masked tokenizers keep the full embedding and output layers, so this
  varies compression at fixed vocabulary cost, not vocabulary size
- **The subword fit agrees in sign, not in size** (Table 1): δ = 0.129
  (CI 0.108–0.150) for subword against 0.035 for latent. The intervals do
  not overlap. The subword fit puts T* at about 5.6 at 1e19 and about 2.8
  at 2e21 (the record's arithmetic from Table 1). The second value falls
  where no subword tokenizer was trained, between characters and masked
  BPE. Its T0 interval is 569–4369
- **Inference** (§3.5, one budget): at 2e21 a 3.3B model at T = 4 and a
  6.7B model at T = 8 cost about the same per byte, 2.1e9 FLOPs, and the
  first scores higher on HellaSwag, 70.6% against 68.6%. One evaluation.
  On ARC-Easy the T = 8 model is level with or ahead of T = 4, and on
  ARC-Challenge behind it (Appendix F.6). The authors conclude the best
  compression may depend on the task
- **Languages** (§5, Table 3, 1e20 only): separate BLT sweeps on French,
  Vietnamese, Arabic, Russian and Hindi from FineWeb-2, and English with
  a dummy byte between every pair of bytes. ρ* ranges from 57.8 (French)
  to 96.3 (Russian), and T* from 3.71 (English) to 8.09 (Hindi). Both rise
  with parity, the ratio of a language's byte length to English's on
  FLORES-200. Llama 3, Qwen 3 and EuroLLM tokenizers over-compress
  English and Arabic and under-compress Vietnamese and Hindi (Figure 15).
  Trained jointly on all six languages, ρ* converges to about 70 for
  every language while T* still rises with parity (Appendix D)
- **Embedding parameters** are excluded from N in the allocation law and
  included in compute, which is counted exactly rather than as 6ND
  (§2.3, §2.5, Appendix B.2). Tying is not stated. Table 5 counts one
  vocabulary-by-width matrix per model (128,000 × 640 = 82M), while the
  text speaks of compute "in the embedding and de-embedding layers". At
  the smallest scale the non-embedding network is 27% of a BPE model's
  compute per byte, and at the largest 93% (Table 6)

## Standing in the anthology

**Filed as the record's measurement of what a tokenizer's compression
does to compute-optimal training.** It extends [LIT-068](LIT-068.md): Chinchilla's
equal scaling of data and parameters holds here (α = 0.475 latent, 0.501
subword), and the paper's change is to measure the data in bytes. Its
evidence is that tokens per parameter move with compression and bytes
per parameter do not. So Chinchilla's roughly 20 tokens per parameter
([SOTA-096](../practices.d/SOTA-096.md)) is a fact about Chinchilla's tokenizer. This paper puts the
compression-free form at about 60 bytes per non-embedding parameter on
English web text. Read in full: [NOTE-tmprugf1](../notes.d/NOTE-tmprugf1.md).

**What the abstract compresses** ([DP-010](../../docs/design-principles.md#dp-10)). "The optimal compression rate
... decreases with compute" is a fitted trend. No grid point shows it for
the latent models, where T = 4 wins everywhere. For the subword models
the authors write that the claim "rests on the statistically confirmed
positive δ rather than on these pointwise comparisons" (§4.1), and the
pointwise differences are about 0.001 BPB from single runs. "These
findings generalize to both latent and subword tokenization" holds for
the bytes-per-parameter result and for the direction of the drift; the
rate of drift differs about fourfold. "Languages other than English" is
one budget. There the bytes-per-parameter ratio is *not* constant: it
varies with the language by up to 1.55×. Section 6.1 says the paper
shows "the benefits of scaling up vocabulary diminish at larger scales".
No experiment varies vocabulary size at fixed compression. Masking
removes merges and keeps every embedding row, and SuperBPE changes the
vocabulary and the merge rule at once.

**The underreported comparison.** Tables 2 and 10 give the lowest BPB
at each budget for BPE and for the modified BLT, scored alike. BLT
trails by 0.039 at 1e19, 0.014 at 1e20 and 0.002 at 2e21. The gap closes
steadily as compute grows. The paper never sets the two tables side by
side. It is single runs, and it is a BLT without the hash embeddings the
original relied on. It is the record's second hierarchical byte-level
model compared with BPE at matched compute, beside H-Net ([LIT-679](LIT-679.md),
[SOTA-418](../practices.d/SOTA-418.md)).

**Hyperparameters were fixed across sizes**, and the authors say so
(§7.2). [THEORY-108](../theory.d/THEORY-108.md) holds that fixed hyperparameters, a warmup longer than
a small model's run and uncounted head compute move a fitted allocation
exponent by about 0.1 each. This paper counts head compute exactly, so
only the first applies. The comparison across compression rates is made
inside one shared setup, which protects the constancy of ρ* better than
its value. [SOTA-421](../practices.d/SOTA-421.md) recommends against this design.

**Byte Latent Transformer** (Pagnoni et al., v1 December 2024, [LIT-tmpqo6u9](LIT-tmpqo6u9.md)), the
paper's instrument and from the same group, is what this paper extends:
it reuses BLT's entropy-patched latent Transformer, without the hash n-gram
embeddings and with a deeper encoder, as its latent-tokenized family.
