---
status: Read
paper: LIT-tmpd6yvy
title: 'The Unreasonable Ineffectiveness of the Deeper Layers'
version: 1
date: '2026-12-09'
summary: >-
  Drop the contiguous block of layers whose input and output are closest in
  angular distance, then heal with QLoRA on 164M–328M C4 tokens. On seven
  2.7B–70B base models, MMLU and BoolQ hold until 20–55% of layers are gone,
  depending on family. Healed C4 loss rises from the first layer removed,
  and on Llama-2-70B GSM8K falls from about 52% to about 10% by 20% removed.
  One healing run per point, values read from plots, no speed or memory
  measured. Read in full at arXiv v2, appendix included.
---
<!-- inactive-ok-file: SOTA-190, SOTA-322, SOTA-403, SOTA-411, SOTA-tmpjhp18, THEORY-082 — Proposed/Rejected; cited as related work, its status noted where it bears -->

# NOTE-tmpo8jjs: The Unreasonable Ineffectiveness of the Deeper Layers

Read in full from the arXiv v2 PDF (3 March 2025, the ICLR 2025
camera-ready) as extracted text: five sections, references and Appendices
A to C. v1 (26 March 2024) was not compared, and v2 says it adds "an
extended discussion", so §5 and possibly Appendix C.4 may not be in v1.
Every result in the paper is a plot. The text gives the collapse fractions
and almost no other number. The values below marked "read off the plot"
come from rendering the PDF's Figures 1, 2, 3, 5, 6, 7 and 11 and reading
them by eye. Figures 4, 8, 9 and 10 were not inspected closely.

## Contribution

A recipe for cutting depth out of a pretrained decoder and repairing it on
one GPU, with a measurement of how much depth it can cut before multiple
choice QA fails. The block to cut is chosen by how little it changes the
residual stream. It is a contiguous block, and in all seven models it lands
in the deep half, short of the final layer. Earlier depth pruning in the
paper's review was mostly on BERT-size encoders. This applies it to
decoder-only models from 2.7B to 70B with a repair step, and shows that
the result depends on what is measured. QA holds, then falls off a cliff.
Loss and generation degrade from the first layer removed.

## Key insight

**A layer whose output is close to its input can be removed, and a short
fine-tune can patch the seam.** The residual stream is a running sum
x(ℓ+1) = x(ℓ) + f(x(ℓ)). If, past some depth, each term is small, then
deleting a run of them changes what the next surviving layer sees only a
little. The angular distance between the block's input and output measures
"a little" directly, and the fine-tune only has to fix one mismatch rather
than relearn anything. The paper's own §4.4 frames the healing that way,
from the observation that the simple heuristic catches up once healed.
The insight comes with its own limit, though the paper does not put it
this way. "Changes the representation a little" is what a multiple-choice
argmax tolerates and next-token loss does not.

## Assumptions

- Contiguous removal. One block of n consecutive layers, never scattered
  layers. The paper argues scattered removal creates one seam per gap and
  should be worse (A.1). It does not test it
- Similarity on the final token only, because under a causal mask it is the
  one position that has seen the whole sequence. Averaged over 10k C4
  validation samples (§4.3). Angular distance is "not expected" to matter
  over cosine similarity (footnote 3), and that is not tested either
- Base models, not instruction-tuned: Llama-2 7B/13B/70B, Qwen 7B/14B,
  Mistral-7B v0.1, Phi-2. 32 to 80 layers
- Healing data is C4, which is not any of these models' pretraining
  distribution. The paper says the true pretraining sets are "likely to be
  of significantly higher quality than C4" (C.3)
- Healing is QLoRA: 4-bit base, adapters on the FFN modules only, 5,000
  steps at batch 16, 164M tokens (≤ 7B, 2,048 context) or 328M (≥ 13B,
  4,096). Peak learning rate equals the pretraining peak where known
  (3e-4 for most; 2e-4 Phi-2), 3e-5 for Llama-2-70B and 3e-6 for
  Mistral-7B "from a sweep", the sweep's criterion not given (B.1)
- LoRA rank: 64, except where healing at 64 "significantly harms the
  performance compared to no healing". Then ranks were swept and picked by
  **MMLU accuracy**, the headline evaluation (C.3). That gives Llama-2-7B
  rank 2, Mistral-7B 4 and Llama-2-70B 8. The sweep mostly used the
  simple heuristic rather than the method being reported
- Whether evaluations ran with the 4-bit base, or with the adapters merged
  into a full-precision model, is not stated. Nor is whether the unhealed
  arms were quantized

## Key results

- **QA collapse fractions** (§4.1, Figure 2, MMLU; Figure 7, BoolQ 0-shot).
  Stated in the text: around 45–55% for the Llama-2 family, 35% Mistral-7B,
  25% Phi-2, 20% Qwen. Read off the plot: healed Llama-2-70B about 0.68
  against 0.69 unpruned out to about 0.40, at chance by about 0.55;
  Llama-2-13B about 0.52 against 0.55 out to about 0.45; Llama-2-7B starts
  at 0.42 and is noisy throughout (0.30 to 0.41)
- **MMLU shot count is reported inconsistently.** §4.1 and the captions of
  Figures 2 and 10 say 5-shot. B.2 says "we use 0 few-shot examples". The
  Llama-2-7B baseline of about 0.42 does not settle which
- **Healing on MMLU is "modest"** (§4.1). Read off Figure 2, healed is
  *below* unhealed for Llama-2-7B over most of 0–0.3, and roughly level for
  Phi-2. In the Mistral panel the legend gives the dotted line to the
  healed model, the reverse of every other panel. Taken at its word,
  healing collapses Mistral-7B earlier (about 0.30) than not healing (about
  0.35). Figure 7's Mistral legend follows the usual convention, so
  Figure 2's may be swapped. The text does not say
- **Healing matters on BoolQ** (B.2, Figure 7). Without it, BoolQ collapses
  early and erratically. With it there is a flat region. The floor after
  collapse is about 0.62 healed and 0.38 unhealed (read off the plot):
  BoolQ's answer-always-yes and answer-always-no rates. The figures mark
  0.5 as random
- **C4 loss** (§4.2, Figures 3 and 5). Unhealed, normalized loss reaches 1.0
  (uniform over the vocabulary) near each model's QA collapse fraction.
  Healed, it rises roughly linearly from zero removed. Read off Figure 5 for
  Llama-2-70B: about 1.8 nats unpruned, about 2.1 at 20%, about 2.4 at 40%,
  about 2.75 at 60%. Healed, normalized loss at 40% is about 0.23 against
  0.175 for Llama-2-70B, and Mistral-7B is about 0.39 against 0.22 at 60%
  (Figure 3)
- **Where the prunable block is** (§4.3, Figure 4). The smallest angular
  distances are among the deeper layers, and blocks including the final
  layer are at or near the maximum in every model
- **Similarity against the simple heuristic** (§4.4, Figure 5, Llama-2-70B
  only). Unhealed, the simple heuristic is near 0.40 MMLU by 10% removed
  while similarity holds 0.68 (read off the plot). Healed, the curves nearly
  coincide. Similarity is slightly higher on MMLU before the collapse and
  "marginally" lower on loss at every fraction
- **Against random and shallow layers** (C.4, Figure 11). One model
  (Llama-2-7B), one LoRA rank (64, not the rank 2 used for that model
  elsewhere), MMLU only, one run. Read off the plot: similarity-informed
  stays between about 0.29 and 0.43 to 40%; random-layer pruning reaches
  chance by about 25%; shallow-layer pruning by about 5%
- **Reasoning and generation** (§5, Figure 6, Llama-2-70B, similarity
  pruning; healed or not is not said). GSM8K pass@1 about 52% unpruned,
  about 30 at 10%, about 10 at 20%, near 0 past 30%. HellaSwag about 66
  unpruned, about 57 at 40%, about 32 at 80%. CoT-MMLU about 0.43 unpruned,
  roughly flat to about 0.45, then near 0.05. All read off the plot
- **Robustness checks** (Appendix C, all single-model): few-shot order
  (three orders) and shot count (1–5) on Llama-2-13B; three healing seeds
  on Llama-2-13B, "no meaningful effect" (Figure 9); LoRA rank on three
  models. Lower rank gives better MMLU and, on Mistral-7B, worse C4 loss
  (Figure 10)

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Removing the most-similar contiguous block and healing keeps MMLU and BoolQ near the unpruned model until a family-dependent fraction | moderate | §4.1, Figures 2 and 7: seven models, two multiple-choice benchmarks, one healing run per point, a three-seed check on one model. The Llama-2-7B curve is too noisy to call flat |
| C2 | Larger and deeper models tolerate more pruning | weak | §4.1, one sentence. As a fraction the Llama-2 curves collapse at 45–55% without a clear order. At 32 layers the four families range from 20% to about 50%, so depth does not decide it. The paper offers two hypotheses and tests neither |
| C3 | Healing restores next-token loss "to near-unpruned levels" | weak | Figure 3 caption. True relative to the unhealed curve. Healed Llama-2-70B is about 0.6 nats worse at 40% removed (Figure 5) |
| C4 | Similarity-informed pruning beats random-layer and shallow-layer pruning | weak | C.4: one 7B model, one rank, MMLU only, one run |
| C5 | After healing, the simple deepest-block heuristic nearly matches similarity-informed pruning | moderate for Llama-2-70B, untested elsewhere | §4.4, Figure 5: three metrics, one model, one run each |
| C6 | Healing repairs the seam and does not acquire knowledge | unsupported | §4.4 calls C5 "strong evidence" for it. No arm tests whether healing adds knowledge |
| C7 | Deep layers matter for reasoning more than for knowledge | weak | §5, Figure 6: one model, three benchmarks, one run, healing status not stated. HellaSwag's decline is gradual and close to the loss curve, and HellaSwag is not obviously "reasoning" |
| C8 | Needing many generated tokens is not what breaks pruned models | weak | §5: CoT-MMLU stays flat while GSM8K falls, on one model. CoT-MMLU starts at 43%, so the flat region is at a much lower level than MMLU's |
| C9 | Pretraining does not use deep layers properly, or knowledge is stored in shallow layers | unsupported | Abstract and §1. An interpretation of C1 that no experiment in the paper tests |
| C10 | The final layer must not be removed | moderate for the distance, untested as an outcome | Figure 4: maximal distance for blocks including it in all seven models. No arm removes it |
| C11 | Lower LoRA rank heals better on MMLU because high rank overfits C4 | weak | C.3: ranks chosen on the reported benchmark, the loss check on one model |

## Method

1. Pick n, the number of layers to remove
2. Run the unpruned model on C4 (or task data) and, for each ℓ, compute
   d(x(ℓ), x(ℓ+n)) = (1/π) arccos of the cosine between the final token's
   hidden state entering layer ℓ and entering layer ℓ + n (Eq. 7). Average
   over samples
3. Take ℓ* = argmin over ℓ and delete layers ℓ* to ℓ* + n − 1, wiring the
   input of ℓ* straight to the old layer ℓ* + n
4. Optionally heal with QLoRA on C4

The simple variant skips steps 2 and 3. It removes layers L − n to L − 1
(zero-indexed, so it keeps the final layer) and always heals. It never runs
the unpruned model. Footnote 8 suggests, and does not test, healing with an
auxiliary loss matching the pruned model's state at the seam to the
unpruned model's.

## Concepts

- **Healing** — a short parameter-efficient fine-tune after pruning, meant
  to repair the mismatch at the seam rather than to teach anything new
- **Angular distance** — (1/π) arccos of cosine similarity, between hidden
  states n layers apart, on the final token only
- **ℓ*(n)** — the first layer of the block of n whose input and output are
  closest. The block to remove
- **Phase transition** — the paper's name for the sharp fall of QA accuracy
  to chance at a critical pruning fraction, which healing does not remove
  and which the healed loss does not show

## Connections

The healing step is QLoRA ([LIT-378](../literature.d/LIT-378.md)) on LoRA ([LIT-046](../literature.d/LIT-046.md)). The evaluations are
MMLU ([LIT-390](../literature.d/LIT-390.md)), GSM8K ([LIT-389](../literature.d/LIT-389.md)) and HellaSwag ([LIT-404](../literature.d/LIT-404.md)). The paper
motivates layer dropping from the logit and tuned lenses ([LIT-569](../literature.d/LIT-569.md)), whose
predictions converge with depth, and reads the trained affine probe the
tuned lens needs as related to the final layer being unprunable. It
explains the split between a sharp QA transition and a smooth loss by
citing Schaeffer et al. ([LIT-471](../literature.d/LIT-471.md)): a discontinuous metric can show a jump
that a continuous one does not. The record's later measurements of the same
robustness are frozen and come from other groups: [LIT-417](../literature.d/LIT-417.md) (single-layer
deletion and swapping in GPT-2 and Pythia) and [LIT-tmp5deos](../literature.d/LIT-tmp5deos.md) (block
rewirings of Llama2 up to 70B). Men et al., the sibling filing
[ARXIV-2403.03853](https://arxiv.org/abs/2403.03853), appeared as this paper was being finished. Its
Block Influence score is close to this paper's similarity, and §A.1 cites
its ~28% on Llama-2-7B as independent support. Neither paper measures the
other's method. Layer dropout and early exit during pretraining are named
as ways to make deep layers more used (§5). The record holds neither as a
paper.

## Recommendations

- **R1** — If you remove depth from a pretrained decoder, remove one
  contiguous block from the deep half and keep the final layer. Choose the
  block by the angular distance between its input and output, or, if you
  will heal anyway, take the block just before the final layer. Heal with a
  short low-rank fine-tune. *Topic:* inference-optimization. *Status:*
  experimental. *Strength:* moderate for multiple-choice knowledge QA on
  Llama-2 (C1, C5), weak against other layer choices (C4), and none for any
  saving in speed or memory, which is not measured. *Applies when:* the
  model's use is short-answer recall. Not for generation or arithmetic (C7)
- **R2** — Evaluate a depth-pruned model on held-out loss and on a
  generative multi-step task, not only on multiple-choice QA. MMLU here
  hides damage that GSM8K and C4 loss show from the first layer removed.
  *Topic:* analysis-and-evaluation. *Status:* standard. *Strength:*
  moderate (§5 and §4.2 against §4.1, on one model for the generative
  task)
- **R3** — When healing with LoRA at a pretraining-scale learning rate on
  data that is not the pretraining set, try low ranks (2–8). *Strength:*
  weak (C11). The rank was selected on the reported benchmark

## Bearing on the record

**[THEORY-020](../theory.d/THEORY-020.md) — corroboration, with one place to sharpen.** [THEORY-020](../theory.d/THEORY-020.md)
holds that the first and last layers are fragile and the rest are not, and
declines to recommend pruning. On fragility this paper is independent
evidence at 2.7B–70B. Its shallow-layer arm reaches chance by about 5%
removed where similarity-informed pruning holds to 40% (C4). Blocks that
include the final layer are maximally distant in all seven models (C10).
That is evidence. It is weak on the shallow side (one 7B plot) and
indirect on the final layer (a distance, not a removal). One difference: here the most
tolerant region is the deep half, ending one layer before the output,
rather than the middle. [THEORY-020](../theory.d/THEORY-020.md)'s title says "middle layers", and its
own body says the first and last are fragile. Under healing, with blocks,
on these models, "everything but the first few and the last" is the more
accurate reading. Of [THEORY-020](../theory.d/THEORY-020.md)'s correction, "counted in layers, not as a
share of depth", this paper's Llama-2 curves are consistent with it. Llama-2
at 32, 40 and 80 layers collapses at about the same fraction, so the number
of layers tolerated grows with depth while the share does not. The four
32-layer models then range from 20% to about 50%, so at fixed depth the
family decides. The paper's own "more robust for the larger and deeper
models" is a sentence, not a measurement (C2).

**[THEORY-020](../theory.d/THEORY-020.md)'s refusal to recommend pruning stands, and its reason needs
updating.** It says pruning to ship "needs a quality target, a comparison
against a pruning method that repairs what it removes, and a measurement
nobody in this line ran". This paper supplies the repair and a quality
target. It compares only against other layer choices, not against any
other way to reach the same size: width pruning, distillation, or a smaller
trained model. And it measures no latency or memory. What it adds to the
refusal is a quality reason: GSM8K and C4 loss degrade from the first
layer removed, healed or not (Figure 6 for GSM8K, where healing is not
stated, and Figure 3). That is contradiction of any reading that the
deep layers are free, and evidence for the refusal.

**[LIT-tmp5deos](../literature.d/LIT-tmp5deos.md) — corroboration on two points, nothing on latency.** That
paper finds GSM8K failing first under every frozen rewiring of Llama2-7B.
Here GSM8K fails first in Llama-2-70B after the most favourable block
choice, with healing applied. Its Figure 12 has the Llama2 7B, 13B and 70B
skipping curves nearly coinciding as a fraction of depth. Here the
unhealed MMLU curves for the same three models collapse at similar
fractions. Neither paper times a pruned model, so its untimed latency
claim is untouched. On magnitude they are not comparable: that paper
reports a median over five benchmarks, including GSM8K and ARC, after
skipping a central block. This one reports MMLU after removing the
most-similar block, and MMLU is the benchmark least sensitive to removal
here.

**[LIT-417](../literature.d/LIT-417.md) — corroboration of the shape, at larger scale and with repair.**
The fragile first layers and final layer agree. Lad et al. read
robustness as growing with depth. This paper hypothesizes the same and
does not show it.

**[THEORY-082](../theory.d/THEORY-082.md) — a caution the paper does not take.** The paper reads QA
surviving deep-layer removal as evidence that knowledge is stored shallow
(C9). [THEORY-082](../theory.d/THEORY-082.md) is the record's rejected localization claim: where a
method finds a fact is not where the fact can be edited. A deletion result
is another indirect localization, and no experiment here tests storage.

**[LIT-471](../literature.d/LIT-471.md) — the paper's own framing of the cliff, and a sharper instance
of it.** MMLU and BoolQ are argmax-over-choices metrics, and BoolQ's floor
is a constant answer. The cliff in QA with a straight line in loss is the
shape [LIT-471](../literature.d/LIT-471.md) describes, so the "phase transition" is at least partly a
property of the metric. The paper says so in footnote 6.

**What it does not move.** [SOTA-190](../practices.d/SOTA-190.md) (scale depth first) and [SOTA-322](../practices.d/SOTA-322.md) (trade
depth for heads) are about how to spend parameters before training. A
trained model losing deep layers gracefully on MMLU does not show those
layers were wasted in training. The paper's own §4.1 hypothesizes the
opposite for deeper models, and the loss rises with every layer removed.
[SOTA-411](../practices.d/SOTA-411.md) and [SOTA-403](../practices.d/SOTA-403.md) concern weights used repeatedly by design and are
untouched. [SOTA-230](../practices.d/SOTA-230.md) and [SOTA-231](../practices.d/SOTA-231.md) are the QLoRA practices. The paper adopts
the 4-bit base without comparison, which is adoption, and puts adapters on
FFN modules only, contrary to [SOTA-231](../practices.d/SOTA-231.md), without measuring the choice. Its
finding that lower rank helps (C11) is in a different regime from [LIT-378](../literature.d/LIT-378.md)'s
rank sweep, which [SOTA-231](../practices.d/SOTA-231.md) relies on: pretraining-scale learning rate,
off-distribution data, healing rather than instruction tuning. It does not
contradict it. R1 is filed as [SOTA-tmpjhp18](../practices.d/SOTA-tmpjhp18.md), sourced from this paper and [LIT-tmp2wjgl](../literature.d/LIT-tmp2wjgl.md) together rather than from this one alone, at `Proposed`; its GSM8K and loss results are evidence for [SOTA-tmpzi71g](../practices.d/SOTA-tmpzi71g.md).

## Limitations

- One healing run per point, seed 0. Seeds were varied on one model
- Every result is a plot. The text gives only the collapse fractions
- Two multiple-choice QA benchmarks carry the headline. The generative and
  reasoning check is one model and three benchmarks
- No comparison with any non-layer pruning method, with distillation, or
  with a smaller model trained at the pruned size, although SliceGPT and
  distillation are both reviewed (A.1, A.2)
- No inference latency, throughput or memory is measured. The abstract's
  "single 40GB A100" is the cost of the experiments, not of serving the
  result
- LoRA rank and two learning rates were chosen by sweeps, one of them on the
  reported benchmark
- The MMLU shot count is stated two ways (§4.1 against B.2). The healing
  status of the §5 evaluations is not stated. Mistral-7B's legend in
  Figure 2 appears inverted relative to Figure 7. §4.2's text has Figure
  3's panels the wrong way round
- BoolQ's "random" line is 0.5, and its post-collapse floors are the
  constant-answer rates
- Of this note: values marked "read off the plot" are approximate, and
  Figures 4, 8, 9 and 10 were not read closely. v1 was not compared with v2

## Open questions

- At equal parameters, does a pruned-and-healed Llama-2-70B beat a model
  trained or distilled to that size? That is the comparison that would make
  this a practice
- Does a longer or distillation-based heal (footnote 8's seam loss) recover
  GSM8K, or is generation lost with the layers?
- What is the measured decoding speedup at 25–40% of layers removed, and
  does it survive a 4-bit base?
- Is the 20% collapse in Qwen the shallow "islands" of similarity, as §4.3
  suggests, or the C4 healing data being far from Qwen's pretraining data?
- Does the deep-half location of the prunable block hold for models
  trained far past compute-optimal, which the paper names as a question
  (§5)?
