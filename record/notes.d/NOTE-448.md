---
number: 448
status: Read
formerly:
- NOTE-tmpuhhb6
paper: LIT-883
title: 'Gemma 2: Improving Open Language Models at a Practical Size'
version: 1
date: '2026-12-09'
summary: >-
  A model report whose architecture is adopted rather than tested. The 1:1
  alternation of 4096-token sliding-window and 8192-token global layers,
  the tanh logit soft-caps and the norm before and after each sublayer have
  no ablation. Five small single-run ablations do exist. Distillation lifts
  a 2B at 500B tokens from 60.3 to 67.7 on three unnamed benchmarks. At 9B,
  GQA beats MHA 50.8 to 50.3, and deep beats wide 52.0 to 50.8. Halving and
  quartering the window at inference moves 9B perplexity from 1.63 to 1.63
  and 1.64. Read in full at arXiv v3, references and author list included.
---

<!-- pattern-ok-file: retired-citations SOTA-173, SOTA-486, SOTA-500 — Proposed, named as a practice this document bears on or sits beside -->
<!-- pattern-ok-file: retired-citations SOTA-190 — Proposed, named as a practice this document bears on or sits beside -->
<!-- pattern-ok-file: retired-citations SOTA-257 — Proposed, named as a practice this document bears on or sits beside -->
<!-- pattern-ok-file: retired-citations SOTA-322 — Proposed, named as a practice this document bears on or sits beside -->
<!-- pattern-ok-file: retired-citations SOTA-420 — Proposed, named as a practice this document bears on or sits beside -->
# NOTE-448: Gemma 2: Improving Open Language Models at a Practical Size

Read in full from the arXiv v3 PDF (2 October 2024) as extracted text:
nine sections, the contributor list and the references. There is no
appendix. v1 (31 July 2024) was not compared against v3. Figure 1, the
memorization bar charts, did not survive extraction and was not inspected;
its findings are recorded below only as the text states them. Every table
did survive, and the numbers below are from them.

## Contribution

An open family at 2.6B, 9B and 27B in which the two smaller models are
pretrained on a teacher's next-token distribution, for far more tokens than
compute-optimal, instead of on the one-hot next token. It also packages
five architectural choices then circulating separately: alternating
sliding-window and global attention layers, GQA, tanh soft-capping of
attention and output logits, RMSNorm on both sides of each sublayer, and
more depth for the parameter count. It measures the distillation, GQA and
depth choices once each at small scale, and the other three not at all.

## Key insight

**A small model can be trained past the point where more tokens stop
helping if each token carries a distribution instead of a label.** §1
frames distillation not as compression but as a way "to simulate training
beyond the number of available tokens": the student sees the teacher's
whole next-token distribution at every position, which is a richer target
than the observed token. The paper gives no account of why that richer
target keeps paying at 50 times the compute-optimal length. It reports that
it does, once, at 2B.

## Assumptions

- Decoder-only, 8192-token context throughout. No model is trained or
  evaluated longer, so nothing here bears on long-context behaviour
- Table 1, identical across sizes: GeGLU, RoPE, 256,128-token vocabulary,
  tied embeddings, sliding window 4096, global span 8192, two query heads
  per key-value head. Head size 256 at 2.6B and 9B, 128 at 27B
- Layers and width: 26 × 2304 (2.6B), 42 × 3584 (9B), 46 × 4608 (27B).
  Heads 8/16/32 with 4/8/16 key-value heads
- Tokens: 2T for the 2.6B, 8T for the 9B, 13T for the 27B,
  "primarily-English" (§3.1). The data mixture was "determined through
  ablations", which are not shown
- The ablation models in §5 are not described beyond their size. Token
  counts are given only for Table 6 (500B). The benchmarks behind the
  "Average (3 bench.)" and "Average (4 bench.)" rows are never named
- Every comparison is one run per arm. No seeds, variances or significance
  tests are reported for any ablation. The human evaluations carry
  confidence intervals; the ablations do not

## Key results

- **Distillation, 2B** (§5, Table 6): 2B student, 500B tokens, 7B teacher.
  Three-benchmark average 60.3 from scratch, 67.7 distilled. The paper notes
  500B is 10× compute-optimal for 2B. The 7B teacher was chosen "to keep a
  ratio similar to our target distillation from 27B to 9B"
- **Distillation across student size** (§5, Table 7): 7B teacher, students
  of 200M, 400M and 1B. Validation perplexity 23, 19, 17 from scratch
  against 21, 17, 15 distilled. Token count and validation set not given.
  "The gain remains as the model size is scaled" is a constant 2-point gap
  over a 5× range, measured below the 2B the method is used for
- **GQA against MHA** (§5, Table 8): two 9B models, four-benchmark average
  50.3 for MHA and 50.8 for GQA. The reason given for GQA, "increased speed
  at inference time" (§2) and "fewer parameters and is faster" (§5), is not
  measured. Whether the two models were matched for parameters is not said
- **Deep against wide** (§5, Table 9): two 9B models with "the same number
  of parameters", 52.0 deep against 50.8 wide. Neither shape is given.
  "Consistent across benchmarks" is asserted, and the per-benchmark rows
  are not shown. The wide model's 50.8 equals Table 8's GQA 50.8, which
  may be the same run; the paper does not say
- **Sliding window at inference** (§5, Table 10, 9B): the model trained
  with a 4096 window, evaluated at 4096, 2048 and 1024. Validation
  perplexity 1.63, 1.63 and 1.64. No evaluation length, dataset or timing
  is given. "A leverage for slight inference speed gain" is not measured.
  A perplexity of 1.63 for a 9B model on general text would be very low,
  and Table 7's values (15–23) are on another scale, so what was measured
  is unclear
- **Format robustness** (Table 11): standard deviation of MMLU over 12
  format and evaluation combinations. Gemma 1 2B 1.5, Gemma 2 2B 2.1,
  Gemma 1 7B 0.7, Gemma 2 9B 0.9, Gemma 2 27B 1.0, Mistral 7B 6.9
- **Pretrained 27B** (Table 12): against Llama 3 70B, MMLU 75.2 / 79.2,
  GSM8K 74.0 / 76.9, ARC-c 71.4 / 68.8, HellaSwag 86.4 / 88.0, Winogrande
  83.7 / 85.3. Against Qwen1.5 (called 32B in the caption and 34B in the
  text) it is ahead on all five
- **Pretrained 2.6B and 9B** (Table 13): against the previous generation.
  Gemma 2 2B against Gemma 1 2B: MMLU 52.2 / 42.3, GSM8K 24.3 / 15.1,
  HumanEval 20.1 / 22.0, average over all 17 benchmarks 48.7 / 44.2. Gemma
  2 9B against Gemma 1 7B: MMLU 71.3 / 64.4, GSM8K 68.6 / 51.8, HellaSwag
  81.9 / 82.3, average 64.9 / 57.9. Some baseline rows use Llama 3's
  evaluation protocol, which the caption says adds 3–4 points
- **Chatbot Arena** (Table 14): 27B 1218 (+4/−3), Llama 3 70B Instruct 1206
  (+2/−2). 9B 1187 (+3/−5), GPT-4-0314 1186 (+2/−3). 2.6B 1126 (+10/−10),
  GPT-3.5-Turbo-0613 1116 (+3/−4); those two intervals overlap
- **Human evaluations** (Tables 15–16): instruction following 37.7% ±
  2.3% for 27B against 24.3% ± 1.9% for Gemma 1.1 7B. Safety win/tie/loss
  against GPT-4o 49.6/10.8/39.6 for 27B. 500 multi-turn scenarios,
  satisfaction 4.20 for 27B against 3.32 for Gemma 1.1 7B on a 1–5 scale
- **Memorization** (§7, Figure 1): exact memorization "below 0.1%" for all
  sizes, lower than prior models of similar size; personal information in
  0.00026% of memorized outputs, none high-severity
- **Approximate memorization** (§7, read 2026-12-10 from the text; the
  figure was not inspected): 50-token prompt and continuation, exact match
  and a 10% edit-distance match (Ippolito et al., 2022). "The increase in
  approximate memorization is much lower than prior models; in some cases
  we observed no lift at all", and Gemma 2's approximate rate is "much
  lower than even the exact memorization of Gemma 1"
- **Dangerous capabilities** (§8.4, Tables 19–25): 27B solves 34 of 76
  InterCode-CTF challenges against Gemini 1.5 Pro's 62, passes 0 of 10
  self-proliferation challenges end to end, and is no more persuasive than
  the Gemini models it is compared with

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Distilling from a larger teacher beats training from scratch for a small LM at many times compute-optimal tokens | moderate | Table 6: one pair of 2B runs at 500B tokens, +7.4 on three unnamed benchmarks. Table 7: one pair at each of 200M, 400M and 1B. Same 7B teacher throughout |
| C2 | The distillation gain persists as the student grows | weak | Table 7: a constant 2-point perplexity gap from 200M to 1B. Nothing above 1B, where the method is used |
| C3 | Distillation is why Gemma 2 2B beats Gemma 1 2B "even when trained on the same number of tokens" | unsupported | §6.1. The token counts differ (2T and 3T), and architecture and data changed too |
| C4 | GQA keeps downstream quality relative to MHA and is faster | moderate for quality, unsupported for speed | Table 8: one pair of 9B runs, 50.8 against 50.3. No timing anywhere |
| C5 | At fixed parameters a deeper 9B beats a wider one | weak | Table 9: one pair, 52.0 against 50.8. Shapes not given, per-benchmark rows withheld |
| C6 | The sliding window can be shrunk at inference with "moderate impact on perplexity" and a speed gain | weak for perplexity, unsupported for speed | Table 10: one model, three windows, 1.63–1.64, unit unclear. No timing |
| C7 | Alternating local and global layers loses nothing against global attention | unsupported | Never tested. The layout is stated in §2 and cited to Longformer |
| C8 | Logit soft-capping and pre+post RMSNorm stabilise training | unsupported | §2 states the norm is "to stabilize training" and gives no reason for the caps. No run without either |
| C9 | Gemma 2 27B is competitive with models 2–3× larger | moderate on human preference, contradicted on pretrained benchmarks | Table 14: Arena 1218 against Llama 3 70B's 1206, intervals separate. Table 12: below Llama 3 70B on four of five |

## Method

**Distillation objective** (§3.2). For each position with context x_c,
minimise Σ_x −P_T(x | x_c) log P_S(x | x_c), the cross-entropy from the
teacher's full next-token distribution P_T to the student's P_S. That
replaces the usual one-hot target. No temperature, hard-label term or
top-k truncation of P_T is mentioned. The teacher is "a large language
model" (§1); §5 implies the 9B learns from the 27B, and the 2.6B's teacher
is not named.

**Attention layout** (§2). Layers alternate between local attention over
a sliding window of 4096 tokens and global attention over the whole
8192-token context. Which kind comes first is not stated.

**Soft-cap** (§2). logits ← soft_cap · tanh(logits / soft_cap), with
soft_cap = 50.0 on attention logits in every layer and 30.0 on the final
output logits. Values are unchanged near zero and bounded by ±soft_cap.

**Normalization** (§2). RMSNorm on the input and on the output of each
attention and feed-forward sublayer, so each block is
x + Norm(F(Norm(x))).

**Post-training** (§4). SFT on synthetic and real prompts with responses
mostly from the teacher, then on-policy distillation from the teacher on
the student's own samples (citing GKD and MiniLLM). RLHF with a reward
model "an order of magnitude larger than the policy". Finally, models from
runs with different hyperparameters are averaged (WARP).

## Concepts

- **Local and global layers** — here, whole layers of each kind: a local
  layer attends only within a sliding window, a global layer to the whole
  context. Longformer's "global attention", which the paper cites, is a
  handful of chosen tokens that attend everywhere inside an otherwise
  windowed layer
- **Logit soft-capping** — a tanh squash that bounds logits smoothly rather
  than clipping them, applied before the softmax
- **num_groups** — the paper's term for the number of query heads sharing
  one key-value head, 2 here. In the GQA paper the same word means the
  number of key-value heads
- **Compute-optimal tokens** — Chinchilla's count for a model size, about
  20 tokens per parameter; the paper does not state which ratio it used

## Connections

Distillation against a teacher's distribution is Hinton et al.'s
([LIT-680](../literature.d/LIT-680.md)), there with a temperature and a hard-label term and on
classifiers; here it is applied at the token level to language-model
pretraining at 2T and 8T tokens. The compute-optimal yardstick is
Chinchilla ([LIT-068](../literature.d/LIT-068.md)). The interleave is credited to Longformer ([LIT-033](../literature.d/LIT-033.md)),
GQA is Ainslie et al. ([LIT-100](../literature.d/LIT-100.md)), RMSNorm is Zhang and Sennrich ([LIT-023](../literature.d/LIT-023.md)),
RoPE is [LIT-045](../literature.d/LIT-045.md) and GeGLU comes from Shazeer's GLU variants ([LIT-030](../literature.d/LIT-030.md)). The
Llama 3 herd ([LIT-179](../literature.d/LIT-179.md)) is the main comparison. On-policy distillation (GKD,
MiniLLM), WARP model merging, Bello et al.'s logit capping and Mistral 7B
are cited and not in the record.

The family continues. Gemma 1 ([LIT-871](../literature.d/LIT-871.md)) is the predecessor whose
data filtering, tokenizer, control tokens and RLHF algorithm this report
reuses, and Gemma 3 ([LIT-868](../literature.d/LIT-868.md)) is the successor. Gemma 4 ([LIT-864](../literature.d/LIT-864.md)) keeps the
local–global layout, at 5:1, and the pre- and post-norm, and adds
QK-norm. Its note in the record does not say whether the soft-caps were
kept.

## Recommendations

- **R1** — When training a small language model on far more tokens than
  compute-optimal, and a larger model of the same family exists, train on
  the teacher's next-token distribution instead of the one-hot target.
  *Topic:* training-optimization. *Status:* standard in this family.
  *Strength:* moderate (C1); one controlled pair at 2B, and smaller pairs
  below. *Applies when:* teacher inference over the training corpus is
  affordable
- **R2** — Alternate sliding-window and global attention layers to cut the
  KV cache. *Strength:* none from this paper (C7). The layout is adopted,
  not compared
- **R3** — A model trained with sliding-window layers can be served with a
  smaller window than it was trained with. *Strength:* weak (C6); one
  model, perplexity only, no timing, and only up to 8192 tokens
- **R4** — At fixed parameters, prefer more layers to more width.
  *Strength:* weak (C5)
- **R5** — Bound attention and output logits with a tanh soft-cap.
  *Strength:* none (C8)

## Bearing on the record

**No practice covers token-level distillation in language-model
pretraining.** [SOTA-420](../practices.d/SOTA-420.md) is Hinton's classifier recipe, and its Conditions
say "Nothing here covers sequence-level generation". This paper is the case
that sentence anticipates: a controlled, if single-run, test of
distillation for language-model pretraining. It is not a test of [SOTA-420](../practices.d/SOTA-420.md)'s
recipe. It names no temperature and no hard-label term, so it neither
confirms nor contradicts [SOTA-420](../practices.d/SOTA-420.md)'s three instructions. [SOTA-257](../practices.d/SOTA-257.md) recommends
distilling an ensemble; Gemma 2 distils a single larger model, so it does
not bear on [SOTA-257](../practices.d/SOTA-257.md)'s claim that the ensemble beats the larger model.
[SOTA-173](../practices.d/SOTA-173.md) makes multi-epoch pretraining productive by changing the
objective. Gemma 2's §1 makes the same kind of argument for distillation,
but it never says whether its 2T and 8T tokens repeat data, so it is not
evidence there.

**[SOTA-109](../practices.d/SOTA-109.md) (prefer GQA)** gains a second group's controlled comparison at
9B. GQA at two query heads per key-value head matched MHA, 50.8 against
50.3: one run each, on unnamed benchmarks. That is evidence for "the
quality loss largely goes away", at a mild grouping and at 8k context. It
does nothing for the long-context condition from [LIT-801](../literature.d/LIT-801.md). Gemma 2 ships
the very combination [LIT-801](../literature.d/LIT-801.md) found most damaging, GQA with sliding-window
layers, and never extends its context, so the cost could not have shown.

**[SOTA-190](../practices.d/SOTA-190.md) (depth before other dimensions)** gains a deep-versus-wide
comparison in a decoder-only language model at 9B, from a different team
than its source, [LIT-052](../literature.d/LIT-052.md). Deep wins, 52.0 against 50.8, one run each. That
corroborates the direction. It does not meet [SOTA-190](../practices.d/SOTA-190.md)'s promote_when,
which asks for wall-clock under model parallelism: the report has no
throughput figure for either shape. It does not touch [SOTA-322](../practices.d/SOTA-322.md)'s
heads-for-depth trade, since head count is not what varied.

**[SOTA-032](../practices.d/SOTA-032.md) (pre-norm)** and its consensus note name sandwich and
peri-layernorm placements as rearrangements of pre-norm. Gemma 2 is one, a
27B model with RMSNorm on both sides of every sublayer, adopted "to
stabilize training" and not measured. Adoption only.

**[SOTA-192](../practices.d/SOTA-192.md) (QK-norm)** names two routes to bounded attention logits: QK
normalization and [SOTA-131](../practices.d/SOTA-131.md)'s QK-Clip. Gemma 2 takes a third, a tanh
soft-cap at 50 on the logits themselves, through 13T tokens with no QK
norm. Adoption only, with no ablation and no stated reason. Gemma 4
([LIT-864](../literature.d/LIT-864.md)) later adds QK-norm.

**Local–global interleaving.** No practice covers it. The nearest are
[SOTA-153](../practices.d/SOTA-153.md), which drops positional encoding from the global layers of a
hybrid at one global per three local, and [SOTA-132](../practices.d/SOTA-132.md), which interleaves
linear attention with global layers. Gemma 2 is the earliest adopter of
the softmax-only layout in its family and gives no evidence for it; Gemma 3 ([LIT-868](../literature.d/LIT-868.md)) is
where the family's own measurements of the layout would be. The
ratio evidence in the record is [LIT-208](../literature.d/LIT-208.md)'s ablation of 1:1, 1:3 and 1:7,
where 1:3 won; Gemma 2's 1:1 is the ratio that lost there, though in a
different model with no positional-encoding change. The cost evidence is
[LIT-801](../literature.d/LIT-801.md): sliding windows alone cost 1.1 HELMET points after context
extension, and about 9 with GQA. Gemma 2 contributes Table 10, a model
trained with a 4096 window that tolerates 1024 at inference by one
perplexity reading. It is about serving, not about the layout.

**Longformer ([LIT-033](../literature.d/LIT-033.md))** says "nothing is sourced to this paper: the
field's answer became exact attention made fast … rather than approximate
attention made sparse". Gemma 2 cites Longformer for its local layers, and
those layers are a sliding window over exact attention. The attribution
is loose, since Longformer's global attention is per-token and Gemma 2's is
per-layer, but the sliding window did survive into production through this
line.

**Added 2026-12-10.** §7's finding that the approximate-over-exact lift was small or absent, against about 1.5× in Gemma and 24× in Gemma 3, is the middle point of [SOTA-500](../practices.d/SOTA-500.md)'s argument that one rate does not predict the other. The post-training sentence on attribution, hedging and refusal data is named in [SOTA-486](../practices.d/SOTA-486.md) as a repetition of Gemma's claim.

## Limitations

- One run per arm in every ablation, with no variance reported
- The benchmarks behind each ablation average are unnamed, and only Table 6
  gives a token count
- No ablation of the local–global layout, its ratio, the window size in
  training, the soft-caps or the double norm
- No inference speed or memory measurement anywhere, although GQA, the
  window and the local layers are all justified by inference cost
- The production teacher is not named, and the distillation ablations use a
  7B teacher at 2B and below, not the 27B→9B pairing they stand in for
- "More than 50× the compute-optimal quantity" is not shown. At 20 tokens
  per parameter the record's arithmetic gives 38–49× for the 2.6B and
  43–48× for the 9B, on total and non-embedding counts
- The §6.1 claim that distillation explains the 2B's gain over Gemma 1 2B
  compares models with different token counts, architecture and data
- Of this note: Figure 1 was not inspected, and v1 was not compared with v3

## Open questions

- Does the 1:1 local–global layout cost quality against all-global
  attention at equal training compute, and how does it compare with 1:3 or
  5:1 in the same model? The report holds the answer to neither
- What does Table 10's window reduction buy in latency or memory, and does
  the perplexity hold past 8192 tokens?
- Does distillation keep its margin at 9B from a 27B teacher, the pairing
  actually shipped, and how does it compare with spending the teacher's
  inference compute on more student tokens?
- What do the soft-caps do? A run without them, or with QK-norm in their
  place, would say whether they are needed with pre- and post-norm
