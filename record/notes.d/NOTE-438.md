---
number: 438
status: Read
formerly:
- NOTE-tmpfx5oc
paper: LIT-867
title: 'ZAYA1-8B Technical Report'
version: 1
date: '2026-12-09'
summary: >-
  A 0.76B-active, 8.4B-total MoE with top-1 routing over 16 experts, no
  shared expert and an MLP router, credited with beating linear routers and
  higher top-k in ablations whose numbers are not given. Measured: RL over
  the SFT checkpoint (AIME'26 68.3 → 89.1, one run), a test-time
  aggregation sweep (AIME'25 86.5 → 91.9 as the per-candidate budget goes
  8K → 40K), an expert-overlap diagnostic and one min-p result. Router
  replay and momentum-free Muon are adopted without ablation. Read in full
  at arXiv v1, appendices included.
---

<!-- pattern-ok-file: retired-citations SOTA-146, SOTA-515 — Proposed, named as a practice this paper bears on -->
<!-- pattern-ok-file: retired-citations SOTA-148 — Proposed, named as a practice this paper bears on -->
<!-- pattern-ok-file: retired-citations SOTA-152 — Proposed, named as a practice this paper bears on -->
# NOTE-438: ZAYA1-8B Technical Report

Read in full from the arXiv v1 PDF (6 May 2026) as extracted text: seven
sections, references and Appendices A–E. The extraction interleaves the
two columns, and every table survived it. The plots in Figures 2, 4, 6, 9,
11, 13 and 14 were not inspected; Figures 3, 5, 8 and 12 are diagrams. The
bar labels of Figures 1, 7 and 10 survived and agree with the tables. No
loss value appears anywhere in the text.

## Contribution

A complete small reasoning model, from pretraining to test-time compute,
with the recipe written down: architecture, data mixtures, the RL cascade
and its hyperparameters, the stability machinery, and an inference method.
Three things are new to the record: an MoE that routes each token to one
of 16 experts with a learned MLP router and no shared expert; router
replay as the fix for MoE instability in RL; and Markovian RSA, which
aggregates candidate solutions across rounds while carrying only a
fixed-length tail of each forward.

## Key insight

**Put the routing capacity in the router, not in the number of experts a
token visits.** The paper's argument for top-1 is that a more expressive
router makes more confident and more specialized choices. Once it does,
a second expert per token adds little, because its output is weighted by
a small routing probability. A shared expert becomes unnecessary for the
same reason (§II-A2). That is the opposite answer to DeepSeekMoE's, which
puts the capacity in the combinations. The paper offers it as a
hypothesis ("We hypothesize"). The measurements behind it are described
and not shown.

## Assumptions

- A small MoE: 40 layers, d = 2048, 16 experts per layer, top-1, about
  0.76B active and 8.4B total parameters (Table I). Each expert's FFN is
  4096 wide before the activation and 2048 after. Nothing here is tested
  at a larger scale, and §VII-G says so
- Attention is CCA in its grouped form (CCGQA, arXiv 2510.04476):
  8 query heads, 2 KV heads, 2× query compression, an 8× smaller KV cache
  than full multi-head attention. RoPE on half the channels of each head
- The architecture claims are made against "classical MoE architectures
  ... using MLA or GQA attention and a linear router" (§II-A). The
  comparison models are not specified beyond that
- The RL is on-policy only up to two trainer updates of staleness, with
  rollouts from vLLM and training in a separate engine. Router replay and
  the FP32 operation set exist because those two disagree
- Every RL and evaluation number is from one training run. There are no
  seeds. Benchmarks are averaged over 64 samples for math and 16 for code,
  which controls sampling noise and not run-to-run variance. AIME and
  HMMT have 30 problems each
- Table XI and the TTC section use the checkpoint before behavioral RL,
  not the released model (Figure 1 caption, §V-A)

## Key results

- **Architecture** (§II): no measured result in the report. The 1.8B
  router-entropy plot (Figure 4) has no number in its caption or text.
  Rendered (page 5, added 2026-12-10 while filing [SOTA-515](../practices.d/SOTA-515.md)), it holds
  two curves over the first 1,000 steps, Linear and MLP + EDA, with shaded
  bands the caption does not explain. Read off the plot, approximate: the
  linear router falls to a normalized load entropy of about 0.1 within 50
  steps, recovers to about 0.95 by step 400 and reaches the 0.99 threshold
  near step 1,000; the MLP router dips to about 0.65 and crosses 0.99 by
  about step 300. Both end balanced. It measures balancing speed, not loss
- **Expert overlap** (Appendix D, Table XV): mean within-layer overlap of
  the top-128 singular subspaces of expert weights. Random baseline
  d/D = 0.0625. First projection: ZAYA1-8B 0.0904 ± 0.0244 (1.45×),
  Qwen3-30B-A3B 1.48×, OLMoE-1B-7B 1.65×, LFM2-8B-A1B 2.12×. Output
  projection: ZAYA1-8B 1.58×, against 1.36×, 1.40× and 1.88×. ZAYA1-8B's
  input overlap rises from 0.075 in the first quarter of depth to 0.105
  in the last
- **Post-training** (Table IX): SFT checkpoint → final. AIME'26 68.30 →
  89.10, HMMT'26 39.20 → 71.60, LiveCodeBench-v6 54.80 → 64.84,
  GPQA-D 59.30 → 71.00, MMLU-Pro 70.10 → 74.20, IFEval 66.60 → 85.58,
  IFBench 30.20 → 52.56, BFCL-v4 33.41 → 40.50, τ² 32.88 → 36.30. This
  is 1,480 reasoning-RL steps plus 384 behavioral ones
- **Same-harness comparisons** (Tables VII–VIII): AIME'26, HMMT'26,
  LCB-v6, IFEval, GPQA-D, MMLU-Pro. ZAYA1-8B: 89.1, 71.6, 64.8, 85.6,
  71.0, 74.2. Nemotron-3-Nano-30B-A3B: 90.1, 75.5, 64.6, 92.8, 75.1,
  78.9. Qwen3-Next-80B-A3B: 90.2, 79.3, 67.8, 88.5, 76.7, 82.6.
  OLMo-3.1-32B-Think: 78.9, 50.6, 58.3, 93.2, 59.6, 75.8.
  Qwen3-4B-Thinking-2507 on AIME'26 and LCB-v6: 79.0 and 54.9. Agentic:
  BFCL-v4 40.5 and τ² 36.3, against Qwen3.5-4B's 45.2 and 82.1
- **External comparison** (Table XI, comparators copied, marked †):
  single rollout AIME'25 88.3, HMMT'25 82.7, LCB-v6 65.0. DeepSeek-R1-0528
  87.5, 79.4, 68.7. Qwen3-235B-A22B-Thinking-2507 92.3, 83.9, 74.1
- **Markovian RSA sweep** (Table XII, N = 16, C = 4, T = 2, τ = 4K):
  AIME'25 86.5, 88.8, 91.9 and HMMT'25 80.8, 87.1, 89.6 at β = 8K, 16K,
  40K. At β = 40K, τ = 8K gives 90.8 and 89.2. The C = 1 baseline (no
  aggregation) gives 82.1 and 75.0, but at T = 4 rather than 2. Realized
  generated tokens per problem: about 440K at 16K/4K and 740K at 40K/4K
  (§VI-C). On LCB-v6, 65.0 → 69.2, and 71.1 with a PaCoRe-style hybrid
- **APEX-shortlist** (Table XIII): 32.2 single rollout, 33.3, 46.1 and
  51.8 at three settings. The last is T = 8, N = 32, β = 32K, about 5.5M
  generated tokens per problem
- **Engine–trainer agreement** (Figure 6, §IV-D): KL 1.3 × 10⁻⁴ and
  Pearson r > 0.9996 with the FP32 operation set and router replay. The
  two weaker configurations are plotted, not quantified
- **Update sparsity** (§VII-B, "informal matched-step RL diagnostic"):
  SGD left 99.51% of parameters exactly unchanged, AdamW 92.82%.
  Momentum-free Muon is not in the comparison
- **Min-p** (Appendix E): flagged gibberish responses 19.9% → 0.1% at a
  threshold of 10⁻⁵, on the most degraded checkpoint available

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | The MLP router with EDA improves MoE quality and balancing over a linear router, and is a better use of marginal parameters than experts or attention | weak | §II-A2: "parameter-matched ablations show". No sizes, tokens or losses. Figure 4 plots load entropy for a linear and an MLP+EDA router over the first 1,000 steps at 1.8B; it shows faster balancing, not quality |
| C2 | With this router, top-1 beats higher top-k at matched FLOPs | weak | §II-A2: one sentence, "FLOP-matched experiments also favored top-1". No numbers |
| C3 | With this router, a shared expert is unnecessary | unsupported | §II-A2: "make a residual expert unnecessary". No arm with a shared expert is described |
| C4 | 16 experts at expansion factor 2 "improved performance at fixed parameter count" | weak | §II-A2: stated, with no alternative configuration named |
| C5 | AdamW on the load error balances faster and more stably than DeepSeek's fixed-step bias update | weak | §II-A2: "improved the convergence speed and stability". No comparison shown |
| C6 | Residual scaling matches gated attention's benefit at no parameter cost | weak | §II-A3: "in our experiments". No numbers |
| C7 | CCA trains faster than GQA and MLA and keeps its advantage at long context and on reasoning | weak | §II-A, §VII-G: rests on the earlier CCA paper and on the final model's benchmarks. No attention-variant comparison at this scale. §VII-G says "suggests" |
| C8 | ZAYA1-8B's experts are not unusually redundant | moderate | Appendix D: a measured diagnostic across four public MoEs. The authors scope it to "evidence against obvious expert collapse" |
| C9 | Router replay is the most important MoE-specific fix for RL stability | weak | §IV-C, §VII-C, Figure 6: probability scatter plots, and "high learning rates that were unstable without replay became usable". Only the final configuration is quantified |
| C10 | Momentum-free Muon works for asynchronous RL | weak | §IV-E, §VII-B: the recipe trained. The authors say there is no controlled ablation and call it a recipe choice, not a recommendation |
| C11 | The RL cascade adds 10 to 32 points on reasoning benchmarks | strong for the aggregate, none per stage | Table IX, same harness and sampling. One run. §V-E: "We do not report per-stage ablations" |
| C12 | Pass@k stays stable or rises during RL where the model is not at the ceiling | unsupported | §VII-A: one sentence. No pass@k number appears in the report |
| C13 | Markovian RSA improves accuracy as the per-candidate budget β grows, and a 4K tail is enough | moderate | Table XII: one model, two 30-problem benchmarks, mean over final-round candidates. τ was tested at 4K and 8K only, at β = 40K |
| C14 | Aggregation adds about 4–6 points over bounded continuation alone | weak | §VI-C(f): the C = 1 baseline runs T = 4 rounds and the C = 4 row T = 2, so two things differ. Token costs of the C = 1 run are not given |
| C15 | Training on aggregation prompts is why ZAYA1-8B gains more from TTC than Qwen3-4B | weak | Figure 11 (not inspected). §VI-E: "those comparisons are not fully controlled because the models differ in architecture, training data, and post-training recipe" |
| C16 | Answer-preserving trimming lets long traces be used at short context without harm | weak | §III-A: "we did not observe obvious artifacts". No arm without it |
| C17 | A signed K1 log-ratio in the reward, under pipeline RL, rewards length | moderate as an argument, weak as a finding | §IV-F: a derivation (Eqs. 17–20) and "runaway response-length growth" in stress tests. No curve or number |
| C18 | Min-p at 10⁻⁵ removes nearly all rare-token gibberish | moderate | Appendix E: 19.9% → 0.1% on one checkpoint, measured by a heuristic the appendix calls imprecise. Accuracy is not reported |

## Method

**ZAYA1 router** (Eqs. 1–5). For residual input x_l: r_l = W_down x_l with
R = 256; r_l ← r_l + γ r_{l−1} (EDA, a learned mix with the previous
layer's router state); s_l = softmax(MLP(RMSNorm(r_l))), a three-layer
GeLU MLP; experts = top-k(s_l + b_l) with k = 1. The bias b_l is a
parameter of its own. Its "gradient" is set to p_{l,e} − 1/E, the gap
between the fraction of the global batch routed to expert e and uniform,
and AdamW applies it.

**Residual scaling** (Eq. 6): x_{l+1} = α_res ⊙ x_l + β_res +
α_out ⊙ Layer(RMSNorm(x_l)) + β_out, with α initialized to ones and β to
zeros, 4 × L × D parameters in all.

**Answer-preserving trimming** (§III-A): keep a sample if it fits. If not,
cut the tail of the last reasoning block, then drop earlier turns'
reasoning blocks. Drop the sample only if the answers alone do not fit.
Re-trimmed at each context length (4K, 32K, 131K).

**RL step** (§IV-B): rewards r_i ∈ {0, 1}; advantage
Â_i = (r_i − r̄)/r̄ (MaxRL); a length bonus Δr_i = c · p · m_i · λ̃_i is
added to the numerator only, active when at least two of the 16 rollouts
are correct; tokens whose policy-divergence estimate exceeds δ = 0.1 are
masked from the gradient; losses are summed over tokens within a rollout
and averaged across rollouts. The trainer recomputes logits with the
rollout's recorded expert choices (router replay), using FP32 for the LM
head, cross-entropy, CCA cache state, QK-norm, RMSNorm, router softmax and
residual additions in both engines. Rollouts are zeroed if any
token-ID chunk compresses below 0.05 with zlib.

**Markovian RSA** (§VI-A): round 0 samples N candidates with budget β.
Each later round builds N prompts, each from the problem and C random
tails of length τ from the previous round, and samples a new candidate
from each. After T rounds the answer is read from the final round.
Prefill is bounded by |q| + Cτ. Setting T = 0 gives parallel sampling,
C = 1 gives Delethink-style continuation, and τ = β gives the original
RSA.

## Concepts

- **Residual expert** — the paper's name for a shared expert that every
  token uses
- **EDA (Exponential Depth Averaging)** — adding a learned multiple of
  the previous layer's router representation to the current one, after
  DenseFormer's depth-weighted averaging
- **Router replay** — the trainer uses the expert indices the inference
  engine chose for each token and layer, rather than routing again
- **Answer-preserving (AP) trimming** — shortening a reasoning trace from
  its tail, just before the answer, so the answer is never lost
- **Tail** — the last τ tokens of a candidate's reasoning, the only part
  carried into the next round
- **avg@k** — mean correctness over k samples, an estimate of pass@1.
  Not pass@k

## Connections

The MoE line in the record runs from the sparsely-gated layer ([LIT-188](../literature.d/LIT-188.md))
through GShard's top-2 ([LIT-187](../literature.d/LIT-187.md)) and Switch's top-1 ([LIT-189](../literature.d/LIT-189.md)) to
DeepSeekMoE's many small experts plus shared ones ([LIT-170](../literature.d/LIT-170.md)). ZAYA1-8B
returns to top-1 with no shared expert and moves the added capacity into
the router. Its balancing bias follows DeepSeek-V3 ([LIT-160](../literature.d/LIT-160.md)), whose method
is [LIT-171](../literature.d/LIT-171.md). Kimi K3 ([LIT-131](../literature.d/LIT-131.md)) also kept the bias and replaced its update
rule, for a different reason: K3 was fixing step size at 896 experts,
ZAYA1 was fixing convergence at 16.

The RL spine takes its loss aggregation from Dr. GRPO ([LIT-167](../literature.d/LIT-167.md)) and its
dynamic sampling from DAPO ([LIT-168](../literature.d/LIT-168.md)). GSPO ([LIT-180](../literature.d/LIT-180.md)) is the record's other
answer to MoE instability in RL: change the importance ratio to the
sequence level. ZAYA1 keeps a token-level objective and removes the
routing mismatch instead. Muon with AdamW RMS matching is [LIT-122](../literature.d/LIT-122.md)'s, the
packing is [LIT-203](../literature.d/LIT-203.md)'s, and the residual-scaling comparison is to gated
attention ([LIT-138](../literature.d/LIT-138.md)). Self-consistency, the obvious test-time baseline, is
not compared. The comparison models include Nemotron 3 Nano ([LIT-183](../literature.d/LIT-183.md)),
OLMo 3.1 ([LIT-130](../literature.d/LIT-130.md)) and DeepSeek-V3.2 ([LIT-142](../literature.d/LIT-142.md)). The Qwen3 comparators are
2507 and later releases, not the checkpoints of [LIT-182](../literature.d/LIT-182.md).

Not in the record: CCA (arXiv 2510.04476), the ZAYA1 base report (arXiv
2511.17127), router replay (Ma et al., arXiv 2510.11370), the Binary-TV
trust region (arXiv 2602.04879), MaxRL (arXiv 2602.02710), PipelineRL
(arXiv 2509.19128), RSA (arXiv 2509.26626), the Markovian Thinker (arXiv
2510.06557), PaCoRe (arXiv 2601.05593), min-p (arXiv 2407.01082), and the
reasoning-in-pretraining study it follows (arXiv 2510.03264).

## Recommendations

- **R1** — In RL on an MoE whose rollouts come from a separate inference
  engine, record the engine's expert choices and replay them in the
  trainer. *Topic:* adaptation-and-tuning. *Status:* experimental.
  *Strength:* weak (C9). The method is Ma et al.'s, not this paper's
- **R2** — Match the precision of the logit path in the rollout engine
  and the trainer, promoting the same small set of operations to FP32 in
  both, and check agreement with an engine-against-trainer probability
  plot. *Strength:* weak. Only the final configuration is quantified
- **R3** — Sample RL rollouts with a min-p floor and pass the kept-token
  mask to the trainer. *Strength:* moderate for the gibberish rate (C18),
  untested for accuracy and for the replay half
- **R4** — Truncate over-length reasoning traces from the tail of the
  reasoning, keeping the answer, rather than dropping them or cutting the
  answer off. *Strength:* weak (C16)
- **R5** — Do not put a signed sampled log-ratio in the reward of a
  pipelined RL run, or localize it per chunk. *Strength:* an argument with
  an unquantified observation (C17)
- **R6** — For top-1 routing without a shared expert, use an MLP router.
  *Strength:* weak (C1–C3). Every number is missing

## Bearing on the record

**[SOTA-149](../practices.d/SOTA-149.md)** (many small experts plus a shared one) — **contradiction by
adoption, with an unquantified ablation behind it.** ZAYA1-8B drops both
halves of the practice's mechanism. Top-1 from 16 gives a token 16
possible paths, so there is no combination space. There is no shared
expert. The paper says the router makes both unnecessary and that
FLOP-matched experiments favored top-1 (C2, C3). It also calls its
16-expert setting "relatively fine-grained" and cites [LIT-170](../literature.d/LIT-170.md) in support,
while removing what [LIT-170](../literature.d/LIT-170.md) says granularity is for. This is not evidence
against [SOTA-149](../practices.d/SOTA-149.md): no number is reported, and the router changed in the
same step. It is a lab choosing the other design in 2026 and saying it
measured the choice. The Appendix D diagnostic does not settle the
shared-expert half either. ZAYA1-8B's expert overlap is about the same as
Qwen3-30B-A3B's, but the paper does not say which compared models have a
shared expert, so the diagnostic does not test one.

**[SOTA-148](../practices.d/SOTA-148.md)** (balance with a bias, not an auxiliary loss) — **adoption with
a modified update.** ZAYA1-8B balances with a routing-score bias and no
auxiliary loss is mentioned. That is a third lab after DeepSeek and
Moonshot. Like Kimi K3 ([LIT-131](../literature.d/LIT-131.md)) it replaces the fixed-step update: AdamW
applies the load error. It claims faster and more stable convergence than
the fixed step (C5) without a number. It runs no auxiliary-loss control,
so the promotion condition stays unmet.

**[SOTA-150](../practices.d/SOTA-150.md)** (sparse experts once compute-bound) — **does not bear.** A
0.76B-active MoE is trained with no dense comparison. §VII-E argues that
small active size suits test-time compute, which is an argument about
inference cost, not a measurement against dense. The practice's own
remark that "Nothing here argues for sparsity at small scale" stands.

**[SOTA-146](../practices.d/SOTA-146.md)** (correct the GRPO objective) — **adoption that names its
corrections.** The consensus note says "no recipe in this record names the
one it runs". ZAYA1-8B names Dr. GRPO's aggregation ([LIT-167](../literature.d/LIT-167.md)) and DAPO's
dynamic sampling ([LIT-168](../literature.d/LIT-168.md)). It replaces PPO clipping with a Binary-TV mask
and the standard-deviation normalization with MaxRL's mean
normalization. It does not compare any of them. Its answer to the MoE
instability that [LIT-180](../literature.d/LIT-180.md) targets is router replay, not a sequence-level
ratio. The two have not been compared.

**[SOTA-210](../practices.d/SOTA-210.md)** (report pass@k: RL raises pass@1 and lowers pass@k) — **an
unquantified contrary claim.** §VII-A says pass@k stayed "stable or even
increasing during RL training where it did not hit the performance
ceiling". The report gives no pass@k number. Every benchmark is avg@k,
which estimates pass@1. So the report is an example of the practice
[SOTA-210](../practices.d/SOTA-210.md) corrects, and its contrary sentence is not evidence.

**[SOTA-152](../practices.d/SOTA-152.md)** (best-fit packing) — **adoption with a reason, and SFT rather
than pretraining.** ZAYA1-8B uses best-fit decreasing packing at 131K in
SFT. It says fixed-boundary truncation caused "hallucination artifacts we
observed". That is the effect [LIT-203](../literature.d/LIT-203.md) measured, reported here without a
number. The promotion condition asks for a pretraining report that names
its packing and why. This names it and why, for SFT, with no comparison.

**[SOTA-129](../practices.d/SOTA-129.md)** (pretrain on general data, SFT on reasoning, then RLVR) —
**a variation, not evidence.** ZAYA1-8B puts long-CoT data in every
pretraining phase and makes it 86.1% of midtraining, following arXiv
2510.03264. The report has no arm without it.

**[SOTA-121](../practices.d/SOTA-121.md)** (Muon in place of AdamW) — **adoption in pretraining**, with
AdamW RMS matching ([LIT-122](../literature.d/LIT-122.md)). The momentum-free Muon of the RL stage is a
different claim. The authors decline to recommend it (C10), so it does not
bear on [SOTA-121](../practices.d/SOTA-121.md).

**[SOTA-134](../practices.d/SOTA-134.md)** (sigmoid gate on attention outputs) — **does not bear.** C6
says residual scaling gives "similar benefits" with no numbers and no
comparison table.

**[SOTA-280](../practices.d/SOTA-280.md)** (sample several paths, take the majority) — **the missing
baseline.** Markovian RSA is not compared with majority voting over
parallel samples at matched tokens. Table X lists parallel sampling as
the T = 0 case, but no T = 0 result is reported. Without it, Table XII
cannot say whether aggregation beats voting at 440K tokens.

**No existing practice covers** router replay, engine–trainer precision
matching, min-p for RL rollouts, answer-preserving trimming, or tail-only
aggregation. R1–R4 are candidates. Each would need its own source in the
record: Ma et al. for R1, the min-p paper for R3.

## Limitations

- None of the architectural ablations is reported: no model sizes, token
  counts, losses or tables for the router, top-1, expert count, residual
  scaling or CCA
- One run of everything. No seeds, no variance across runs, two 30-problem
  benchmarks for the TTC claims
- The headline TTC and DeepSeek-R1-0528 numbers use the pre-behavioral
  checkpoint. The R1-0528, Gemini, Qwen3-235B, V3.2 and GPT-5 numbers are
  copied from other documents under other protocols
- At the 16K/4K setting recommended for deployment, AIME'25 is 88.8
  against 88.3 single-rollout. The single-rollout token budget for Table
  XI is not stated; Figure 11's caption gives 40K for its non-TTC runs
- The C = 1 baseline differs from the C = 4 row in T as well as C. No
  matched comparison against full-chain RSA (§VI-C(g) leaves it to future
  work) and none against majority voting
- The RL recipe changes many things at once relative to standard GRPO,
  and Table IX measures them together
- Of this note: the figures were not inspected (except Figure 4, rendered
  later and recorded under Key results), so Figure 6's scatter plots, Figure 9's token curves, Figure 11's
  Qwen comparison and Figure 13's per-quartile overlaps are recorded only
  as the text describes them

## Open questions

- At matched FLOPs and parameters, how does a top-1 MLP-routed MoE
  compare with fine-grained top-k plus a shared expert? Does the MLP
  router help a top-8 MoE as much? That would separate the router from
  the routing width, and decide whether ZAYA1-8B bears on [SOTA-149](../practices.d/SOTA-149.md)
- Does AdamW on the load error balance better than the fixed-step or
  quantile updates ([SOTA-148](../practices.d/SOTA-148.md), [LIT-131](../literature.d/LIT-131.md)), with quality held?
- How much does router replay matter at top-1 against top-k, where one
  flipped choice moves less of a token's output?
- Does Markovian RSA beat majority voting over parallel samples at
  matched generated tokens?
- Was min-p used in production RL, and what did it do to accuracy?
