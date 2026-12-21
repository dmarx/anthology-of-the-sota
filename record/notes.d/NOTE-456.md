---
number: 456
status: Read
formerly:
- NOTE-tmp11u8c
paper: LIT-914
title: 'DiffuSpec: Unlocking Diffusion Language Models for Speculative Decoding'
version: 1
date: '2026-12-09'
summary: >-
  A pretrained diffusion LM (Dream-7B) drafts 20–30 tokens in one pass for
  Qwen2.5-32B, after a beam search with a 3-gram model turns its
  per-position candidates into a left-to-right path. 3.08× mean speedup
  against 1.67× for a 7B autoregressive drafter, almost all of it from
  cheaper drafting. One A100, batch 1, temperature 0 only, a single
  evaluation. The unbiasedness claim does not cover the method under
  sampling, which is never run. Read in full at arXiv v1, appendix
  included.
---
<!-- pattern-ok-file: retired-citations SOTA-157, SOTA-229 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-456: DiffuSpec: Unlocking Diffusion Language Models for Speculative Decoding

Read in full from the arXiv v1 PDF (28 September 2025) as extracted text:
six sections, references and Appendices A–D. v1 is the only version read.
The plots in Figures 5 and 7 were not inspected, so the sensitivity curves
are recorded only at the values the text states. The bar labels of Figure 6
survived extraction and are recorded below. The token lattices of Figures 2
and 3 were read as extracted text and are illustrative only.

## Contribution

An existing diffusion language model, used without any training, as the
drafter in speculative decoding of an autoregressive target. The paper
names two problems a bidirectional drafter brings and answers each. Its
per-position best guesses need not form a left-to-right sequence, so it
searches the candidates for one (CPS). It must be told how many tokens to
draft, so a controller sets that from the last few rounds (ADL). The
earlier diffusion drafter it cites, Christopher et al. (2024), trained a
dedicated model.

## Key insight

**A drafter's cost is per pass, not per token, so a drafter that fills a
whole block in one pass can be as large as an autoregressive one and still
cheaper.** Dream-7B and the Qwen2.5-7B autoregressive drafter are the same
size. They reach similar acceptance (6.99 against 6.18 tokens per round),
and the difference in speedup, 3.08× against 1.67×, comes almost entirely
from drafting time per round: 1.6 s against 4.1 s (Figure 6). The paper's
framing is acceptance and drafting throughput together. Its own timing
shows the second doing most of the work.

## Assumptions

- Drafter and target share a tokenizer. Dream-7B is "tokenizer aligned
  with Qwen2.5" (§5). The paper does not say how Dream was built; the
  Dream report, not read here, initializes it from Qwen2.5-7B, which would
  make the drafter a relative of the target family
- Greedy verification at temperature 0, batch size 1, KV cache on the
  target, one A100 80GB, PyTorch 2.6.0 (§5, Appendix A). No other regime
  is measured
- A single denoising pass (S = 1) per draft. The DLM attends
  bidirectionally, and the paper describes no KV reuse for it; §6 lists
  "KV-cache-style reuse" for DLM drafting as future work, so each draft
  presumably reprocesses the full prefix
- A 3-gram KenLM fitted on "the training split of each dataset" is the
  causal proxy (§5, Appendix A). That is in-domain data per task. How a
  training split was found for MT-Bench is not said
- Fixed hyperparameters across tasks: k ∈ [20, 30], δ = 10, ρ = 0.5,
  B = 3, τ = 0.8, M_max = 15, λ = 0.5. They were picked from sweeps on
  the evaluation benchmark itself (§5.3)
- Every number is one evaluation over Spec-Bench. No seeds, variance or
  significance tests are reported

## Key results

- **Training-free comparison** (Table 1, Qwen2.5-32B, mean over six
  tasks, MAT / speedup): Lookahead 1.82 / 1.30×, PLD 2.11 / 1.93×, Token
  Recycling 3.13 / 2.07×, SAMD 2.18 / 2.35×, SPS 6.18 / 1.67×, DiffuSpec
  6.99 / 3.08×. DiffuSpec per task: MT 3.09×, translation 3.38×,
  summarization 2.41×, QA 3.03×, GSM8K 4.02×, RAG 2.38×. SAMD beats it on
  summarization (3.38×) and RAG (3.27×), and PLD on summarization (2.76×)
- **Training-based "context"** (Table 1, Vicuna-33B, authors' published
  numbers): Medusa 2.02×, Hydra 2.54×, EAGLE 2.76×, EAGLE-2 2.95×.
  EAGLE-3 is excluded for want of a compatible checkpoint. Different
  target, and the stack and hardware are not stated as matched
- **Where the time goes** (Figure 6, seconds per round): DiffuSpec
  verification 2.13, drafting 1.6, path search 0.03; SPS verification
  2.02, drafting 4.1. §5.1 puts CPS at 1.1% of wall-clock on average
- **Ablation** (Table 2): plain 6.05 / 2.69×, ADL only 6.43 / 2.73×, CPS
  only 6.95 / 2.98×, both 6.99 / 3.08×
- **Per-task ablation** (Table 4) does not reproduce Table 2. Its rows
  average, by the record's arithmetic, to 6.48 / 2.43× (plain), 6.70 /
  2.57× (ADL only), 7.23 / 2.97× (CPS only) and 7.29 / 3.08× (both). The
  full-system speedup agrees; the other three speedups and all four MATs do
  not. On Table 4 the two components together add 0.64×, not 0.39×
- **Fixed draft length** (Table 5, MAT / speedup): k = 10 5.53 / 2.74×,
  20 6.56 / 2.98×, 30 6.49 / 2.98×, 50 6.51 / 2.91×, 100 6.69 / 2.78×;
  ADL 6.99 / 3.08×. Whether CPS was on for the fixed-k runs is not said.
  If it was, k = 30 should match Table 2's CPS-only row, and its speedup
  does (2.98×) while its MAT (6.49 against 6.95) does not
- **Refinement steps** (Figure 7a): S = 1 → 10 takes MAT 6.99 → 7.33 and
  speedup 3.08× → 0.93×
- **Search knobs** (Figure 7b–d, text only): MAT peaks at beam B = 3–4,
  speedup plateaus or falls beyond B = 3; gains stop near M_max = 15 and
  τ = 0.8
- **Quality**: "statistically indistinguishable from AR-greedy" (§5).
  Appendix A lists the task metrics (win rate, BLEU, ROUGE-L, EM/F1,
  accuracy) and no value of any of them is reported

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | An off-the-shelf DLM drafter beats an autoregressive drafter of the same size on wall-clock | moderate | Table 1, Figure 6: one target, one A100, batch 1, greedy, single evaluation. The AR drafter is 7B for a 32B target, its draft length is not reported, and no smaller AR drafter is tried |
| C2 | DiffuSpec is the fastest training-free method on Spec-Bench | moderate | Table 1 mean 3.08× against SAMD's 2.35×. Not on every task: SAMD wins summarization and RAG |
| C3 | DiffuSpec approaches training-based methods | unsupported | Table 1 compares across targets (Qwen2.5-32B against Vicuna-33B) with the baselines' published numbers. §5.1 itself calls them "not directly comparable" |
| C4 | CPS accounts for most of the gain | moderate | Table 2: +0.29× of the combined +0.39×. Table 4 disagrees with Table 2 on the size of every component |
| C5 | ADL beats any fixed draft length | weak | Table 5: 3.08× against 2.98× for the best fixed k, one evaluation, no variance. ADL alone adds 0.04× (Table 2) |
| C6 | Using the proxy q of Eq. 6 in the acceptance ratio keeps the output distribution exactly the target's | unsupported | §4.4 asserts it. The draft tokens come from a deterministic beam search, not from that q, so the Leviathan et al. argument does not carry. Only temperature 0 is run, where greedy verification is exact whatever q is |
| C7 | Output quality matches plain greedy decoding | weak as stated, exact by construction | §5 asserts it with no numbers. At temperature 0 with greedy verification the outputs should equal the target's greedy outputs up to numerics, which is the stronger claim and the one not checked |
| C8 | Training-free | qualified | No neural training. A 3-gram model is fitted per task on in-domain training data, and the hyperparameters were chosen on the evaluation benchmark |

## Method

Each speculative round (Algorithm 1):

1. **Draft.** Append k masked positions to the prefix and run Dream-7B
   once. Keep each position's top-M_max candidates with their
   log-probabilities
2. **CPS.** Prune each position to the smallest top-m set whose mass
   reaches τ = 0.8, always keeping EOS. Expand left to right, stopping at
   the first EOS. Score a path by summing, per position, 0.5 × the DLM
   log-probability and 0.5 × the 3-gram log-probability of the path so
   far (Eq. 8). Beam search with B = 3 returns one path
3. **Verify.** The target scores the path in one pass. The acceptance
   ratio uses q^L2R (Eq. 6): the DLM's probability for the token at
   position i with every later in-block position re-masked. Keep the
   accepted prefix; on rejection, resample from the residual
4. **ADL.** L_gen is the position of the raw draft's first EOS, capped at
   k; L_acc is the accepted length. Both are smoothed with ρ = 0.5. Next
   k = L̃_gen + 10 if L̃_acc ≥ L̃_gen, else L̃_gen, clipped to [20, 30]
   (Eq. 11)

Algorithm 1 initializes k to k_max and the EMAs to 0. Read literally,
Eq. 11 then sets the second round's k from a smoothed L_gen of at most
half the first draft, and the clip to [20, 30] is what keeps it in range.

## Concepts

- **Diffusion token lattice** — the per-position candidate sets from one
  denoising pass over a masked block. A path through it is a draft
- **Causal-consistency path search (CPS)** — choosing that path by a
  beam search scored partly by a causal model, here a 3-gram
- **Left-to-right proxy q^L2R** — the DLM's probability for a draft token
  with all later positions in the block masked, used as q in the
  acceptance ratio
- **MAT** (mean accepted tokens) — accepted prefix length per round,
  averaged over rounds and examples (§5)
- **Quality-locked** — the paper's name for greedy verification at
  temperature 0

## Connections

The accept-reject loop is Leviathan et al.'s ([LIT-376](../literature.d/LIT-376.md)), which the paper
also cites for unbiasedness and which is its SPS baseline; Chen et al.
([LIT-375](../literature.d/LIT-375.md)) is the same algorithm. The drafter is a masked diffusion LM in
the line of LLaDA ([LIT-217](../literature.d/LIT-217.md)), and Dream belongs to the adaptation route of
Gong et al. ([LIT-381](../literature.d/LIT-381.md)), whom the paper cites for it. The target is
Qwen2.5-32B ([LIT-406](../literature.d/LIT-406.md)), though the paper cites the Qwen2.5-Omni report for
it. EAGLE-3 ([LIT-185](../literature.d/LIT-185.md)) is named and left out. EAGLE, EAGLE-2, Medusa, Hydra,
Lookahead, PLD, Token Recycling, SAMD, Spec-Bench and Dream itself are not
in the record. The diffusion-drafter predecessor, Christopher et al.
(arXiv 2408.05636), is being filed alongside this note.

## Recommendations

- **R1** — To cut drafting cost in speculative decoding, consider a
  pretrained diffusion LM that shares the target's tokenizer as the
  drafter, drafting a block per pass. *Topic:* inference-optimization.
  *Status:* experimental. *Strength:* weak to moderate (C1). *Applies
  when:* batch 1, greedy decoding, a target whose tokenizer a DLM shares
- **R2** — Do not verify a DLM's per-position argmax; pick a left-to-right
  path through its candidates with a causal scorer first. *Strength:*
  moderate (C4), one ablation with two inconsistent tables
- **R3** — Keep DLM drafting to one denoising pass. *Strength:* moderate
  (Figure 7a: ten passes are slower than no speculation)
- **R4** — When a draft is chosen by search rather than sampled, use
  greedy verification, or derive an acceptance rule for that drafter;
  plugging a proxy q into the standard ratio does not preserve the target
  distribution. *Strength:* not from this paper's experiments. It is what
  C6 lacks

## Bearing on the record

**[SOTA-227](../practices.d/SOTA-227.md): evidence that extends it, and a sentence it should tighten.**
The practice's step 1 says to draft "by running the small model
autoregressively". DiffuSpec is a measured case where the drafter is not
autoregressive and is not trained for the job, and the measured gain comes
from the term [SOTA-227](../practices.d/SOTA-227.md)'s walltime formula calls `c`, the draft's cost per
round. That is evidence for the practice, one group, one target, batch 1,
greedy, a single evaluation. It is not adoption. The practice also says
"Any model that exposes logits over the same vocabulary is admissible as
the draft. The accept-reject rule — not the draft's quality — is what
carries the guarantee." DiffuSpec shows what that sentence leaves out: the
rule carries the guarantee only if the drafted tokens are samples from the
q in the ratio. DiffuSpec uses one q to choose tokens (a beam search over
DLM and n-gram scores) and another in the ratio (Eq. 6), and claims the
guarantee anyway (§4.4). It escapes only because it never samples. On
"`gamma` fixed per loop leaves something on the table", the paper's
adaptive length gains 0.10× over the best fixed length (Table 5) and 0.04×
on its own (Table 2), a small effect against [LIT-376](../literature.d/LIT-376.md)'s estimate of up to
~60%, in a different drafter and setting. That does not contradict the
estimate. It is the record's first measurement of an adaptive length, and
it is small.

**[SOTA-229](../practices.d/SOTA-229.md): no bearing.** DiffuSpec trains nothing, and its only
training-based comparison is across targets. It neither tests nor competes
with scaling a drafter's training data. EAGLE-3 ([LIT-185](../literature.d/LIT-185.md)) is excluded from
it.

**[SOTA-162](../practices.d/SOTA-162.md): no bearing.** Medusa and Hydra appear only as published
numbers on another target. Nothing here measures MTP heads as drafters.

**[SOTA-157](../practices.d/SOTA-157.md) and [LIT-217](../literature.d/LIT-217.md): the "does not carry over" sort is incomplete.**
[SOTA-157](../practices.d/SOTA-157.md) lists speculative decoding among the practices that "exist
*because* generation is left-to-right and cached", which under a
masked-diffusion decoder are "unnecessary" or "incoherent", and [LIT-217](../literature.d/LIT-217.md)'s
standing section says the same. That holds when the diffusion model is the
one being served. DiffuSpec runs the other direction: the diffusion model
serves speculative decoding of an autoregressive target. This is not
evidence for [SOTA-157](../practices.d/SOTA-157.md)'s recommendation, which is about how to train the
served model, and Dream was not trained from scratch as [SOTA-157](../practices.d/SOTA-157.md) asks.
It is a use for a diffusion LM that the sort does not anticipate.

**What it does not move.** No practice in the record is about batch size
above 1 or sampling under a non-autoregressive drafter, and this paper
measures neither. [SOTA-227](../practices.d/SOTA-227.md)'s batch-size condition is untouched.

## Limitations

- One target (Qwen2.5-32B), one drafter (Dream-7B), one GPU, batch 1,
  temperature 0, a single evaluation with no variance
- The autoregressive drafter is 7B for a 32B target, which the paper
  itself calls close to the target's capacity, with an unreported draft
  length. No 0.5B–3B Qwen2.5 drafter is tried, and that is the comparison
  that would test C1
- The training-based baselines are other papers' numbers on another
  target. Table 1's EAGLE per-task speedups average 2.60×, not the 2.76×
  given, and DiffuSpec's average 3.05×, not 3.08×
- Appendix Table 4 disagrees with Table 2 on every ablation row but the
  full system
- The unbiasedness argument does not cover a search-chosen draft, and
  sampling is never run
- No quality metric is reported, though the outputs should be the
  target's greedy outputs
- The 3-gram proxy is fitted per task on in-domain data, and the
  hyperparameters were chosen on the evaluation benchmark
- Figure 6 is in seconds per round. Multiplying by speedup over MAT puts
  plain decoding at about 1.65 s per token for both DiffuSpec and SPS.
  That is consistent between the two methods and slow for a 32B model on
  an A100, so the absolute unit is doubtful while the ratios are usable
- Of this note: Figures 5 and 7 were not inspected, and the Dream report
  was not read, so the drafter's provenance is from outside this paper

## Open questions

- Against a 0.5B–1.5B autoregressive Qwen2.5 drafter, tuned for draft
  length, how much of the 3.08× against 1.67× survives?
- Does the speedup hold at batch sizes above 1, where a 7B bidirectional
  pass over a 20–30-token block is no longer free compute?
- Under sampling, what acceptance rule makes a search-chosen DLM draft
  lossless, and what does it do to acceptance?
- With KV reuse for the DLM's prefix, how far does the 1.6 s drafting
  time fall?
- Without the in-domain 3-gram, for example with a generic one or a tiny
  causal LM, how much of CPS's 0.29× remains?
