---
number: 446
status: Read
formerly:
- NOTE-tmprugf1
paper: LIT-879
title: 'Compute Optimal Tokenization'
version: 1
date: '2026-12-09'
summary: >-
  Compression rate varied at fixed parameter count through a modified BLT,
  with BPE, masked BPE, SuperBPE and characters as a subword check. 988
  latent and 320 subword models, 50M to 6.7B, 5e18 to 2e21 FLOPs, single
  runs, fixed learning rate. The optimum is about 60 training bytes per
  non-embedding parameter, the same at every compression rate (β = 0.479).
  Loss is lowest near 4 bytes per token. That the optimum falls with
  compute comes from the fit, not from any measured grid point. Read in
  full at arXiv v3, appendices included.
---

<!-- pattern-ok-file: retired-citations SOTA-125, SOTA-293, SOTA-294, SOTA-326, SOTA-417, SOTA-418, SOTA-421, THEORY-090, THEORY-108 — Proposed; cited as related work, its status noted where it bears -->
# NOTE-446: Compute Optimal Tokenization

Read in full from the arXiv v3 PDF (20 November 2026, the TMLR version)
as extracted text: eight sections, references and Appendices A–F. v1 was
2 May 2026 and was not compared with v3. Plots were not inspected. The
values recorded here come from the tables (1–10), the text and the axis
labels that survived extraction. Figures 1, 3–5, 7–9, 11–26, the
multilingual curves of Figures 12–15 and the character-against-byte
comparison of Figure 25 are known only as the text describes them.

## Contribution

A compute-optimal scaling law with the tokenizer's compression rate as a
variable. Earlier laws counted data in tokens of one fixed tokenizer, so
their ratios were silently tokenizer-specific. Varying compression from 1
to 12 bytes per token at fixed parameter count shows which unit of data
the optimal allocation is invariant in. It also shows that, at fixed
compute, there is a best compression rate and that BPE is close to it on
English.

## Key insight

**A token is a unit of compute, not of information.** Raise compression
and each token carries more bytes, so the same compute covers more text.
The compute-optimal split of that compute between parameters and data
stays fixed when the data is counted in bytes. Compression trades
sequence length (compute per byte) against how much each position must
predict. That trade has an interior optimum, and pushing compression past
it (SuperBPE, BLT at 8–12) costs loss at equal compute.

## Assumptions

- Dense Llama-3-style decoder Transformers, width and depth scaled 1:1
  (heads = layers, width 128 × heads, 4× MLP). Global module from 25M
  (5 layers) to 6.4B (32 layers) parameters (Tables 4, 5)
- BLT as modified here: no hash n-gram embeddings, encoder as deep as the
  decoder, local modules sized to cost about what embeddings cost an
  isotropic model (Appendix A, Table 6). Entropy patching sets the
  average patch size. A fixed-size patching arm gives similar results at
  1e20 (Appendix C, Table 8)
- Learning rate 4e-4, batch 2M bytes, AdamW, warmup-stable-decay, the
  same for every model and budget. The authors list the missing
  per-budget learning-rate tuning as a limitation (§7.2)
- Training on DCLM English, evaluation on the C4 validation split in bits
  per byte, at 8,192 bytes of context for every compression rate
- N in the allocation law is the non-embedding parameter count. Compute
  C is exact total training FLOPs, embeddings and BLT's local modules
  included. The loss law (Law II) uses total compute (§2.3, §2.5,
  Appendix B.2)
- One run per (C, N, T) point. Uncertainty is reported only on the fitted
  parameters, from a numerical Hessian (Appendix B.5), never across seeds
- Vocabulary: BPE 128,000 (Llama 3), masked BPE keeps those 128,000 rows
  and disables 75% or 90% of the merges, SuperBPE 200,000, characters
  148,000, bytes 256. Tying is not stated. Table 5 counts one V × d
  matrix

## Key results

- **Scale and count** (§2.5): budgets 5e18 to 2e21 FLOPs (nine for BLT,
  eight for subword), 4B to 1.1T training bytes. 988 BLT and 320 subword
  models. Multilingual sweeps at 1e20 only
- **Law I, latent** (§3.2, Table 1): B* = B0 C^α T^β, α = 0.475
  [0.467, 0.483], β = 0.479 [0.458, 0.500]. N* ∝ C^(1−α) T^(1−β), and
  ρ* = B*/N* ∝ C^(2α−1) T^(2β−1). ρ* ≈ 60 at 1e20 (Figure 3). Table 8
  gives 62.1 (entropy patching), 60.0 (fixed patches) and 58.8 (subword)
- **Law I, subword** (§4.1, Table 1): α = 0.501 [0.471, 0.532],
  β = 0.446 [0.387, 0.506]
- **Law II** (§3.3–3.4, Eq. 6–7): L* = L0 C^γ + F log²(C^δ T / T0) + E.
  Latent: γ = −0.206, F = 0.032, δ = 0.035 [0.022, 0.047], T0 = 18.2,
  E = 0.70. The optimum T* = T0 / C^δ is 3.69 at 1e20 and 3.33 at 2e21.
  Subword: γ = −0.181, F = 0.058, δ = 0.129 [0.108, 0.150], T0 = 1577
  [569, 4369], E = 0.680
- **The form of Law II was chosen by extrapolation** (Appendix B.3,
  Table 7): fitted on the 48 optimal points up to 1e21 and tested on the
  8 at 2e21. RMSE 0.0260 for a constant offset, 0.0115 for a fixed optimal
  T, 0.0086 for a compute-dependent one. Table 7's own values (T0 = 14.9,
  δ = 0.0302) differ from the final fit's
- **Measured best BPB, latent** (Table 10): T = 4 is lowest at every
  budget. At 2e21: T = 1 0.8741, T = 2 0.8491, T = 4 0.8483, T = 6 0.8543,
  T = 8 0.8650, T = 12 0.8844
- **Measured best BPB, subword** (Table 2). At 1e19: characters 1.2678,
  BPE-90%-masked 1.0819, 75% 1.0709, BPE 1.0635, SuperBPE 1.0682. At 2e21:
  0.9027, 0.8466, 0.8469, 0.8479, 0.8582. The lowest moves from BPE to
  the masked tokenizers at 1e21 (0.8658 against 0.8659) and 2e21
- **Sensitivity** (Appendix B.4, Figure 16, from the fit): near the
  optimum, small. Far from it, up to 0.1 BPB (latent) and 0.2 (subword)
- **Inference-matched** (§3.5, Figure 7): at 2e21, 3.3B at T = 4 against
  6.7B at T = 8, both about 2.1e9 FLOPs per byte. HellaSwag 70.6% against
  68.6%. ARC-Easy favours T = 8 at 4.1B, ARC-Challenge favours T = 4
  (Appendix F.6). Byte-level models score lowest, which the authors put
  down to too little data
- **Languages, monolingual** (Table 3, 1e20): ρ* / T* / BPB are English
  62.1 / 3.71 / 0.960, French 57.8 / 4.16 / 0.795, Vietnamese 61.2 / 5.11
  / 0.602, Arabic 75.8 / 4.58 / 0.564, Russian 96.3 / 5.67 / 0.461,
  English ×2 91.1 / 6.97 / 0.492, Hindi 95.5 / 8.09 / 0.337. Parity
  1.0–2.6
- **Languages, joint** (Appendix D, Table 9): ρ* 68.9–77.6, about 70 for
  every language. T* 3.38 (English) to 6.32 (Hindi), below the
  monolingual values
- **Characters against bytes** (Appendix F.5, Figure 25): at about the
  same compression, a 148k character vocabulary against 256 bytes. The
  gap is "large for a small compute budget due to the relatively high
  cost of the embedding layer" and narrows with compute. No numbers in
  the text

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | The compute-optimal ratio of training bytes to non-embedding parameters is about constant across compression rates | moderate–strong | β = 0.479 [0.458, 0.500] latent over 6 rates and 9 budgets, 0.446 [0.387, 0.506] subword over 5. Single runs per point, fixed hyperparameters, one corpus |
| C2 | On English web text that ratio is about 60 | moderate | Figure 3, Tables 3 and 8 (58.8–62.1) at 1e20. One corpus and evaluation set. Fixed learning rate, a design [THEORY-108](../theory.d/THEORY-108.md) says can move allocation exponents |
| C3 | At fixed compute there is an optimal compression rate, and too high and too low both cost loss | strong for latent, moderate for subword | Table 10: T = 4 lowest at every budget, T = 1 and T = 12 clearly worse. Table 2: SuperBPE worse than BPE at every budget, characters far worse |
| C4 | The optimal compression rate falls as compute grows | weak | Fitted δ > 0 in both families, CIs exclude zero. No latent grid point shows it. Subword pointwise differences about 0.001 BPB, single runs. Latent and subword δ disagree fourfold |
| C5 | The trends found with BLT hold for subword tokenizers | moderate for C1, weak for C4 | Same sign of β and δ, different δ. Table 8's subword T* of 5.36 is put down to a poor fit at the character end |
| C6 | The optimal ratio and compression rate depend on the language and rise with parity | weak–moderate | Table 3, one budget, six languages, single runs. The English row matches the DCLM/C4 English run (BPB 0.960, as Tables 8 and 10), not a FineWeb-2 English run |
| C7 | Popular multilingual tokenizers over-compress high-resource and under-compress low-resource languages | weak | Figure 15, against T* from C6 at one budget |
| C8 | The benefits of scaling up vocabulary diminish at larger scales (§6.1) | unsupported | No arm varies vocabulary size at fixed compression. Masking keeps all 128k embedding rows, and SuperBPE also changes the merge rule |
| C9 | Lower compression wins at scale because it gives the model more inference compute per sample | unsupported | §7, "our hypothesis" |
| C10 | Matching evaluation context in tokens, not bytes, favours high-compression tokenizers, which explains Tao et al.'s opposite conclusion | weak | Appendix E: an argument ("could explain"). Not tested by re-scoring at token-matched context |

## Concepts

- **Compression rate T** — average bytes per token on the reference
  corpus, T = B/D
- **Bytes per parameter ρ** — training bytes over non-embedding (global)
  parameters, ρ = B/N
- **Latent tokenization** — byte input and output, with segments formed
  inside the model, here BLT's entropy patches. The paper calls subword
  models, where every module sees the same granularity, "isotropic"
- **Vocabulary masking** — disabling a fraction of the learned BPE merges
  so the tokenizer emits shorter tokens. The vocabulary's embedding rows
  remain
- **Parity** — byte length of a sentence in a language over that of its
  English translation, on FLORES-200

## Connections

It extends Chinchilla ([LIT-068](../literature.d/LIT-068.md)): the equal scaling of parameters and
data reappears (α near 0.5), and the paper states that the 20 tokens per
parameter "holds only under compression rate specific to a BPE
tokenizer". It cites Kaplan et al. ([LIT-028](../literature.d/LIT-028.md)), and Pearce and Song
([LIT-688](../literature.d/LIT-688.md)) and Porian et al. ([LIT-690](../literature.d/LIT-690.md)) for the point that whether
embeddings are counted is one cause of the Kaplan–Chinchilla gap. That
is why its allocation law counts only non-embedding parameters while
counting all compute. Its comparison partner is Tao et al.'s
vocabulary scaling law ([ARXIV-2407.13623](https://arxiv.org/abs/2407.13623), being filed alongside this
note), which found that larger models want larger vocabularies.
Appendix E puts the disagreement down to vocabulary cost growing with
compression in Tao et al.'s design, to BPE reaching only T of about 3 to
4.5, and to evaluation context matched in tokens. H-Net ([LIT-679](../literature.d/LIT-679.md)) is
cited as one of the hierarchical models that "can surpass" subword
models with enough compute. The paper's instrument, the Byte Latent
Transformer ([LIT-927](../literature.d/LIT-927.md)), from the same group, has since been filed. SuperBPE ([ARXIV-2503.13423](https://arxiv.org/abs/2503.13423)) is not in the record either.

## Recommendations

- **R1** — When carrying a compute-optimal recipe to a different
  tokenizer, hold training bytes per non-embedding parameter fixed, not
  tokens per parameter. About 60 on English web text. *Topic:*
  training-optimization. *Status:* experimental. *Strength:* moderate
  (C1, C2). *Applies when:* dense decoders, 50M–6.4B non-embedding
  parameters, up to 2e21 FLOPs
- **R2** — Do not raise compression past about 4 bytes per English token
  expecting compute savings to pay. Super-word tokenizers and coarse
  patches lose at equal training compute. *Topic:*
  representation-and-encoding. *Strength:* moderate (C3)
- **R3** — Choose compression per language against its parity, not one
  vocabulary's rate for all. *Strength:* weak (C6, C7)
- **R4** — Compare tokenizers in bits per byte at a context matched in
  bytes. *Strength:* weak as evidence (C10). It is the paper's
  evaluation protocol, argued in Appendix E
- **R5** — Lower compression when training compute grows. *Strength:*
  weak (C4). Not recommended from this paper alone

## Bearing on the record

**[SOTA-096](../practices.d/SOTA-096.md) (`num_tokens ~ 20 * num_params`): evidence that the exponent
holds, and a correction of the unit.** The allocation exponent is
reproduced a third time (α = 0.475 latent, 0.501 subword), beside
[LIT-068](../literature.d/LIT-068.md) and [LIT-690](../literature.d/LIT-690.md). The paper also shows the ratio is in tokens of a
particular tokenizer. At compression T it is about 60/T tokens per
non-embedding parameter on this corpus: about 13 at BPE's 4.57. The
practice's body says nothing about the tokenizer. That is incomplete,
not wrong.

**[SOTA-007](../practices.d/SOTA-007.md) (BPE): evidence on the trade its body describes.** The body
says larger vocabularies buy shorter sequences and pay in embedding
size. This paper separates compression from vocabulary cost and finds an
interior optimum in compression. Llama 3's 128k BPE at 4.57 sits just
above it on English. SuperBPE's 6.16 is worse at every budget. Masked BPE
at 3.71 is marginally better at 2e21. It does not contest BPE. Its
subword results are all BPE variants, characters, and SuperBPE.

**[SOTA-418](../practices.d/SOTA-418.md) (two-stage H-Net over BPE): evidence of a second kind.**
Tables 2 and 10 give a modified BLT and BPE scored alike at the same
budgets. BLT trails by 0.039 BPB at 1e19 and by 0.002 at 2e21. The gap
shrinks at every step. This is a single-stage, entropy-patched hierarchy
without hash embeddings, from a different group (Meta, not H-Net's), at
up to 2e21 FLOPs, single runs. It does not test [SOTA-418](../practices.d/SOTA-418.md)'s two-stage
recipe. It does falsify the consensus note's "The record holds no other
byte-level or tokenizer-free model", and it is consistent with
"hierarchical, given enough compute".

**[SOTA-293](../practices.d/SOTA-293.md) and the non-embedding convention: evidence for the reason
given in its last paragraph.** The allocation law is fitted on
non-embedding parameters because that is what transfers across
tokenizers. Table 6 shows why it matters at the small end: the
non-embedding network is 27% of a 25M-global BPE model's compute and 93%
at 6.4B. Appendix F.1 says ρ* is steadiest above 1e20, where the global
module dominates. Neither contradicts [SOTA-293](../practices.d/SOTA-293.md), which is about reporting
size, not fitting laws.

**[THEORY-108](../theory.d/THEORY-108.md) and [SOTA-421](../practices.d/SOTA-421.md): a caveat on this paper, from the record.** The
learning rate and batch are fixed across all sizes, one of the three
causes [THEORY-108](../theory.d/THEORY-108.md) holds responsible for about 0.1 of exponent drift
each. Compute is counted exactly, so the head-FLOPs cause does not apply.
Warmup is not reported. The constancy of ρ* across compression is a
within-setup comparison and is less exposed than the value 60 or α.

**Embeddings and vocabulary (the questions this batch reads for).** The
paper does not test tying, so it has no bearing on [LIT-711](../literature.d/LIT-711.md)'s untied
embeddings, on Gemma's tied 256k table ([LIT-871](../literature.d/LIT-871.md), [NOTE-447](NOTE-447.md)) or
on the tied-embedding case [LIT-606](../literature.d/LIT-606.md) and [THEORY-090](../theory.d/THEORY-090.md) use. It does not vary
vocabulary size at fixed compression. Its one comparison close to that,
characters (148k) against bytes (256) in Appendix F.5, is a figure with
no numbers, and says only that the large table costs more at small
compute. So its sentence on vocabulary size (C8) is not evidence for a
vocabulary-size practice. [LIT-119](../literature.d/LIT-119.md) (32k, tied), [LIT-681](../literature.d/LIT-681.md) (Cramming),
[SOTA-125](../practices.d/SOTA-125.md) and [LIT-545](../literature.d/LIT-545.md) are untouched. BLT's hash n-gram embeddings, the
family [SOTA-326](../practices.d/SOTA-326.md)'s n-gram memory belongs to, were removed here for a
reason of experimental control and never measured, so [SOTA-326](../practices.d/SOTA-326.md) is
untouched too.

**[SOTA-417](../practices.d/SOTA-417.md) (filter by tokenizer compression) and [SOTA-294](../practices.d/SOTA-294.md) (fit the
tokenizer to a narrow corpus):** no bearing. [SOTA-417](../practices.d/SOTA-417.md)'s threshold is
about documents under one tokenizer, and this paper about the tokenizer's
rate on a whole corpus. [SOTA-305](../practices.d/SOTA-305.md)'s rule for image tokenizers, compare
only at equal rate, is the image analogue of this paper's evaluation at
matched bytes.

## Limitations

- Single runs per configuration throughout. Uncertainty is on fitted
  parameters only
- Learning rate and batch fixed across a 250× range of model size. The
  authors name it
- The compute-dependent optimum is a fitted extrapolation. The
  measured grid is coarse (T ∈ {1, 2, 4, 6, 8, 12}), and the claimed
  shift (3.69 → 3.33) lies between grid points
- The subword fit and the latent fit disagree on δ by about 4×, with
  non-overlapping intervals. The subword T0 interval spans almost an
  order of magnitude
- One English corpus and one evaluation set. Multilingual results at one
  budget. The English baseline in Table 3 appears to be the DCLM/C4 run,
  not a FineWeb-2 run like the other languages
- The BLT is not the published BLT (no hash embeddings), so the latent
  results are for a weaker byte encoder
- Dense models only. The authors list MoE as future work
- Of this note: no figure was inspected, so Figures 15 and 25 and the
  multilingual and inference plots are recorded only as the text
  describes them. v1 was not compared with v3

## Open questions

- Does ρ* ≈ 60 survive per-size learning-rate and batch tuning, the
  protocol [SOTA-421](../practices.d/SOTA-421.md) recommends?
- At fixed compression, what does vocabulary size alone do? Masked BPE
  with the unused embedding rows actually removed would answer that
- Does the falling T* appear in measured grid points at 1e22 and beyond,
  or only in the fit?
- Does the BLT–BPE gap close or reverse past 2e21, and with the hash
  embeddings restored?
- Re-scored at token-matched context, does this paper's data reproduce
  Tao et al.'s preference for larger vocabularies, as Appendix E
  predicts?
