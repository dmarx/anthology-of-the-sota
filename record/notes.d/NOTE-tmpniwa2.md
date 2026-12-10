---
status: Read
paper: 'LIT-tmp2wjgl'
title: 'ShortGPT: Layers in Large Language Models are More Redundant Than You Expect'
version: 1
date: '2026-12-09'
summary: >-
  Delete the layers whose output is most nearly parallel to their input,
  ranked once on a calibration set, with no repair. About a quarter of the
  layers of Llama2 and Baichuan2 at 7B and 13B go, and multiple-choice scores
  mostly hold while summarization and perplexity collapse. It beats LaCo,
  SliceGPT and LLM-Pruner on copied numbers and, against SliceGPT on its own
  protocol, loses at 7B and at 70B, 20%. One timing: 1.19× throughput for 9
  of 32 layers. Single runs. Read in full at arXiv v3, appendix included.
---
<!-- inactive-ok-file: SOTA-190, SOTA-403, SOTA-411, SOTA-tmpjhp18, THEORY-096 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-tmpniwa2: ShortGPT: Layers in Large Language Models are More Redundant Than You Expect

Read in full from the arXiv v3 PDF (11 October 2024) as extracted text:
seven sections, references and Appendices A to H. Earlier arXiv versions
were not compared; the arXiv listing's abstract, which says "significantly
outperforms", is worded more strongly than v3's PDF abstract, which says
"superior performance". Figures 1, 2, 3, 4 and 5 were inspected rendered,
and values read off them are marked as such. Figure 6 (Baichuan2 pruning
curves) was not read closely. No hyperparameter of the evaluation (shots,
harness, prompt format) is given anywhere; the paper says the models,
baselines and benchmarks are "the same as LaCo".

## Contribution

A one-shot depth-pruning rule for a trained LLM: score every layer by how
little it turns the hidden state, delete the lowest-scoring ones, and
stop. Before it, structured pruning of LLMs mostly cut width (LLM-Pruner,
SliceGPT) or merged layers (LaCo). This paper shows that deleting whole
layers chosen by a forward-pass statistic does at least as well on
multiple-choice benchmarks at about 25% of parameters, without gradients
or training, and it times the result once.

## Key insight

**In a pre-norm network a layer that barely rotates the residual stream
can be removed, and the layers that barely rotate it are deep but not
last.** The score is cosine similarity between a layer's input and output,
which is cheap and needs no labels. Its ranking is decided mostly at the
ends. The first layers and the last one score high and are kept. In the
middle, Figure 3 shows single-layer perplexity nearly flat while BI varies
from about 0.15 to 0.04. So the statistic separates fragile layers from
robust ones well, and the paper does not show that it orders the robust
ones.

## Assumptions

- Decoder-only, pre-norm models trained to completion: Llama2-7B (32
  layers), Llama2-13B (40), Baichuan2-7B (32) and Baichuan2-13B (40,
  ALiBi rather than RoPE). Llama-1 7B and 13B and Llama-2-70B appear only
  in the Appendix C comparisons. Mamba-2.8B and RWKV-v5-7B in §4.4
- Calibration set: PG19, of unstated size, used both to score layers and
  to compute perplexity. Table 1 uses 100 PG19 samples
- Removal is one-shot: one BI ranking from the unpruned model, then the
  lowest *n* removed together. No re-scoring after each removal, and no
  constraint that removed layers be contiguous, although they turn out
  nearly so (Table 9)
- No fine-tuning anywhere except §4.6
- Appendix A's derivation assumes initialization: Xiong et al.'s Lemma 1
  gives E‖x_L‖² between (1 + L/2)d and (1 + 3L/2)d at initialization,
  each component zero-mean so ‖x_L‖ = Θ(√L), and each sublayer's output
  O(1) in L. A trained model need satisfy none of these. Figure 4's norm
  panel, read off the plot, has Llama2-7B's hidden-state norm rising about
  tenfold from layer 15 to layer 31, much faster than √L
- Every configuration is one run. No seeds, error bars or significance
  tests. The pruning is deterministic given the calibration set, so the
  missing variance is the calibration sample's and the evaluation's

## Key results

- **Single-layer removal** (Figure 1, read off the plot). Removing layer
  0 or 1 of Llama2-7B sends perplexity to about 10⁴ and MMLU to about
  25. Removing any one layer from about 3 to 30 leaves perplexity near the
  baseline. MMLU is more sensitive: removing any one of layers 3–16 of
  Llama2-7B costs several points (MMLU about 28–38 against 45.4), and
  removing one of layers 17–31 costs little. Baichuan2-7B follows the same
  shape with higher values
- **The last layer** (Table 1, Llama2-7B, PG19 perplexity): 7.60 intact,
  13.37 without the last layer, 7.65 without its attention, 12.35 without
  its FFN
- **BI ranking** (Figure 4, read off the plot): about 0.5 at layer 0,
  falling to about 0.04 around layers 25–29, about 0.3 at layer 31, on both
  7B models. Removed sets (Table 9): Llama2-7B 21–29, Llama2-13B 26–35,
  Baichuan2-7B 22–30, Baichuan2-13B 26–35
- **Table 2**, about 25% of parameters (9 of 32 or 10 of 40 layers),
  13 benchmarks, average and ratio of averages:

  | model | dense | LLM-Pruner | SliceGPT | LaCo | ShortGPT |
  |---|---|---|---|---|---|
  | Llama2-7B | 47.78 | 34.78 | 32.84 | 38.41 | 41.24 (86.31%) |
  | Llama2-13B | 55.14 | 38.97 | 34.85 | 47.62 | 50.53 (91.64%) |
  | Baichuan2-7B | 57.67 | 41.76 | 26.23 | 42.93 | 49.08 (85.10%) |
  | Baichuan2-13B | 62.31 | 39.20 | 25.23 | 53.43 | 54.43 (87.35%) |

  Baseline rows are reported from LaCo's paper. Removed parameter shares
  differ slightly by method (Llama2-7B: 27.0% LLM-Pruner, 26.4% SliceGPT,
  27.1% LaCo and ShortGPT). Llama2-7B under ShortGPT: HellaSwag 71.26 →
  53.02, PIQA 77.91 → 66.43, MMLU 45.39 → 43.96, BoolQ 71.62 → 74.71,
  XSum 19.40 → 0.67. Llama2-13B: MMLU 55.00 → 54.69, XSum 23.45 → 17.59
- **Above chance.** HellaSwag (four-way) keeps 60.6% of its above-chance
  accuracy on Llama2-7B and PIQA (two-way) 58.9%, by the record's
  arithmetic, against 93.0% for MMLU. At 13B the same three are 83.6%,
  78.9% and 99.0%
- **Against LLM-Pruner on its protocol** (Table 7, seven zero-shot
  tasks): Llama-7B 58.12 at 21.9% against 56.82 at 20%; Llama-13B 61.98
  against 61.79 at 20%. Baselines 63.25 and 64.97
- **Against SliceGPT on its protocol** (Table 8, five zero-shot tasks,
  averages as printed):

  | | 20% | 25% | 30% |
  |---|---|---|---|
  | 7B SliceGPT / ShortGPT | 63.45 / 60.93 (21.9%) | 56.15 / 59.16 | 56.15 / 58.37 (31.6%) |
  | 13B SliceGPT / ShortGPT | 63.45 / 67.59 | 58.90 / 65.61 | 55.16 / 62.64 |
  | 70B SliceGPT / ShortGPT | 72.34 / 71.68 | 69.75 / 69.79 | 66.11 / 69.40 |

  Dense: 69.00, 71.76, 76.57. Several cells cannot be right: SliceGPT's
  13B 20% row repeats the 7B 20% row except HellaSwag, the 7B 30% SliceGPT
  cells average 53.50 against 56.15 printed, every 70B ShortGPT row has
  PIQA equal to ARC-e, and the 70B 20% cells average 71.11 against 71.68
  printed
- **Metrics** (Figure 5, read off the plot): BI has the lowest perplexity
  at every ratio on Llama2-7B and 13B. On MMLU, Reverse-order (remove from
  the last layer backward) tracks BI on 7B and stays near 47–50 on 13B to
  about 55% removed, where BI is near 30 by 45%. Sequential (from the
  front) and Relative Magnitude drop MMLU to chance within the first few
  layers. Llama2-7B MMLU under BI holds near 44 to about 28% and drops to
  about 37 by about 31%
- **Non-transformers** (Table 3): Mamba-2.8B 41.12 → 37.18 (90.42%) at
  25%, RWKV-7B 50.37 → 36.85 (73.16%) at 25%
- **GPTQ** (Table 4, Llama2-7B-GPTQ): layers 32 → 23, perplexity 8.03 →
  40.78, MMLU 43.17 → 43.35, throughput 4331 → 5147 tokens/s (1.19×).
  MMLU is not monotone along the way (41.62 at 28 layers, 43.17 at 27).
  Table 5: MMLU 45.4 dense, 44.9 4-bit, 44.0 removal, 42.4 quantize then
  remove, 41.2 remove then quantize
- **Repair** (Table 6): ShortGPT 41.22 → 43.16 with MLP replacement and
  50B tokens, dense 47.78. Table 6's unrepaired row differs from Table 2's
  (BoolQ 74.41 against 74.71, average 41.22 against 41.24)
- **Pre-norm similarity in training** (Figure 2, read off the plot):
  pre-norm layers 3, 7, 15 and 31 near 0.95–0.99 throughout 50B tokens;
  pre-norm layer 1 rising from about 0.8 to 0.95; pre-norm layer 0 near
  0.05. Post-norm layers 0.4–0.8 and falling until the run diverged at
  about 26B. Appendix E says 200B training tokens, and the plot stops at 50B

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Removing about 25% of layers by BI keeps most multiple-choice performance on 7B–13B LLMs | moderate | Table 2, four models, 13 benchmarks, single runs. Ratio of averages inflated by two chance-level benchmarks; HellaSwag and PIQA keep about 60% above chance at 7B |
| C2 | ShortGPT beats prior structured pruning methods | weak | Table 2 against copied baseline numbers, LLM-Pruner without its repair. On SliceGPT's own protocol (Table 8) it loses at 7B and 70B at 20% and wins at 13B and at higher ratios, in a table with transcription errors |
| C3 | Depth is more redundant than width | weak | §4.2, inferred from layer methods (ShortGPT, LaCo) beating width methods (LLM-Pruner, SliceGPT) in Table 2. The width methods are not run with their repair, and no matched comparison varies only the axis |
| C4 | BI is a better importance metric than position or Relative Magnitude | moderate for perplexity, weak for MMLU | Figure 5. On 13B MMLU removing from the back beats BI past about 40% |
| C5 | Generative tasks degrade far more than multiple-choice ones | moderate | Table 2 XSum, Table 4 perplexity, §5. One generative benchmark; the C3 reading-comprehension benchmark the paper also calls generative is multiple-choice |
| C6 | Layer removal is orthogonal to quantization | weak as worded | Tables 4 and 5: compatible, but the combined MMLU cost (3.0–4.2) exceeds the sum of the parts (1.9) and depends on order |
| C7 | Layer removal reduces computation by about 25% | computed | Conclusion. The one timing (Table 4) is 1.19× throughput at 28% of layers, on a GPTQ model, setting unreported |
| C8 | Pre-norm makes a deep layer's input and output nearly parallel, so deep layers are redundant | weak | Appendix A at initialization; Figure 2 on one trained model against a diverged post-norm run. The paper's own last-layer result contradicts the depth-monotone prediction |
| C9 | The redundancy is universal across current LLMs, transformer or not | weak | Table 3: two non-transformer models, one per family, Mamba at chance on MMLU and CMMLU before pruning |
| C10 | Post-training restores performance | weak | Table 6: one run, 50B tokens of unnamed data, recovers 1.9 of 6.6 points; no control |

## Method

1. Run the model over calibration text (PG19). For each layer *i* and
   token *t*, record the input hidden state X_{i,t} and the output
   X_{i+1,t}
2. BI_i = 1 − E_{X,t}[ X_{i,t}ᵀ X_{i+1,t} / (‖X_{i,t}‖₂ ‖X_{i+1,t}‖₂) ]
3. Sort layers by BI ascending and delete the first *n*. The rest of the
   network, embeddings and head, is unchanged
4. Optionally (§4.6), replace the deleted layers with a lightweight gated
   MLP of hidden size 2048 and continue training (50B tokens, peak lr
   2e-5, cosine to 1e-5, batch 2048 × 4096 tokens). Whether one MLP
   replaces each removed layer or the whole removed block is not said

## Concepts

- **Block Influence (BI)** — one minus the mean token-wise cosine
  similarity between a layer's input and output. Low means the layer
  barely rotates the hidden state. It does not measure how much the
  layer changes the hidden state's norm
- **Relative Magnitude** — ‖f(x)‖ / ‖x + f(x)‖, from Samragh et al.
  (2023), the competing per-layer score in §4.3
- **Sequential / Reverse-order** — removing layers from the first or from
  the last, in order. Reverse-order is said to match ranking by
  hidden-state norm (§4.3)
- **Ratio** — in Tables 2, 6 and 7, the share of parameters removed; in
  Table 4, both that share and the layer count. Whether SliceGPT's ratios
  in Table 8 are in the same unit is not said

## Connections

The method's nearest ancestor is LaCo (layer merging), and the baselines
are LLM-Pruner and SliceGPT. None of the three is in the record. The
repair in §4.6 follows Chen et al.'s LLM-Streamline, also not in the
record. The pre-norm argument rests on Xiong et al. ([LIT-114](../literature.d/LIT-114.md)), and its
mechanism is the one [LIT-639](../literature.d/LIT-639.md) gives a rate for and [THEORY-096](../theory.d/THEORY-096.md) holds. The
quantization experiments use GPTQ ([LIT-081](../literature.d/LIT-081.md)), the practice [SOTA-185](../practices.d/SOTA-185.md). The
non-transformer models are Mamba ([LIT-161](../literature.d/LIT-161.md)) and RWKV ([LIT-430](../literature.d/LIT-430.md)), here RWKV-v5
rather than the version that paper describes. MMLU is [LIT-390](../literature.d/LIT-390.md).

The later frozen-model studies in the record find the same fragile ends:
[LIT-417](../literature.d/LIT-417.md) on GPT-2 and Pythia, [LIT-tmp5deos](../literature.d/LIT-tmp5deos.md) on Llama2 up to 70B. Neither
chooses layers by a score, and both delete or rewire a central or single
layer rather than a deep block. [SOTA-318](../practices.d/SOTA-318.md) finds the opposite pattern for
a different cut: under low-rank compression, the first and last blocks
give way and the middle resists. Rank and presence are different
questions, so the two do not conflict.

## Recommendations

- **R1** — If you remove layers from a trained pre-norm LLM, choose them
  by a measured per-layer score on a calibration set, not by position.
  Keep the first two or three layers and the last. *Topic:*
  inference-optimization. *Status:* experimental. *Strength:* moderate
  for perplexity on four 7B–13B models, weak for benchmarks (C4)
- **R2** — Evaluate a depth-pruned model on generation and perplexity,
  not only multiple-choice accuracy. MMLU can stay flat while perplexity
  rises fivefold and summarization goes to zero. *Topic:*
  analysis-and-evaluation. *Strength:* moderate (C5)
- **R3** — Report retention above chance, per benchmark. A ratio of
  averages that includes benchmarks at chance in the dense model
  overstates retention. *Topic:* analysis-and-evaluation. *Strength:*
  arithmetic, not from the paper
- **R4** — Expect the throughput gain from layer removal to be smaller
  than the share of layers removed. *Strength:* weak, one measurement
  (C7)

## Bearing on the record

**[THEORY-020](../theory.d/THEORY-020.md): evidence for its finding, and the first partial answer to
its refusal.** The finding, first and last layers fragile and the middle
tolerant, appears here on Llama2 and Baichuan2 at 7B, by single-layer
removal (Figure 1) and by BI (Figure 4), from a third group. This paper
adds that the fragility of the last layer is in its FFN (Table 1).
[THEORY-020](../theory.d/THEORY-020.md) declines a pruning practice because shipping a smaller model
"needs a quality target, a comparison against a pruning method that
repairs what it removes, and a measurement nobody in this line ran."
ShortGPT runs a version of each. The quality target is about 90% of a
benchmark average, at about 25% of parameters. The comparison is against
three pruning methods, LaCo, SliceGPT and LLM-Pruner. The measurement is
throughput, 1.19× for 9 of 32 layers. It does not run any of them well.
Its baselines are copied, and the one method designed to repair what it
removes, LLM-Pruner, is run without its repair. The timing is one
configuration with no setting reported. Its own repair is uncontrolled.
And generation fails at the ratio the paper recommends. So the refusal to
mark a pruning practice `Active` stands. The sentence "a measurement
nobody in this line ran" no longer does.

**[THEORY-020](../theory.d/THEORY-020.md)'s "counted in layers, not as a share": weak contradiction.**
[THEORY-020](../theory.d/THEORY-020.md) reads [LIT-tmp5deos](../literature.d/LIT-tmp5deos.md)'s Figure 12 as Llama2 7B, 13B and 70B
tolerating the same share of layers skipped. In Table 8, at matched shares
of Llama-2 removed by BI, the larger models keep more. At 25%, above-chance
retention on the five tasks is about 71% at 7B, 84% at 13B and 80% at 70B
(the record's arithmetic). Table 2 shows the same direction for Llama2
and Baichuan2 at 7B against 13B, and §5 says generation degrades less at
13B. The comparison is confounded with the selection rule: Figure 12
skips a central block, and BI removes a deep one. Table 8 also has cells
that cannot be right in its 70B rows. So the honest statement is that
the tolerated share was flat under central skipping and rose from 7B to
13B under BI removal, and nothing in the record compares the two rules at
matched size.

**[LIT-tmp5deos](../literature.d/LIT-tmp5deos.md): qualifies "skipping degrades fast, not gracefully".** There
5 skipped of 32 cost about 40% of a chance-normalized median. Here 9
removed of 32 keep 93% of above-chance MMLU and about 60% of above-chance
HellaSwag and PIQA. The two papers remove different layers (a central
block against BI's 21–29) and score different benchmarks, so the gap is
not a contradiction. It is evidence that which layers are removed matters
as much as how many, which Figure 5 here shows directly: removing the
first layers sends MMLU to chance at once, and removing by BI holds it to
about 28%. Both papers find multi-step and generative tasks failing
first, GSM8K there and XSum here. This paper times what that one computes
and finds 28% of layers removed buys 1.19× throughput, not 1.39×.

**[THEORY-096](../theory.d/THEORY-096.md): relevant to its promote_when, does not meet it.** The
promote_when asks for the per-layer change in a trained Pre-LN network,
at two depths, with a fitted exponent. Figure 4 gives per-layer cosine
similarity in two trained 32-layer models, and Figure 2 in one model
during training. Similarity rises with depth until the last two layers,
the direction [THEORY-096](../theory.d/THEORY-096.md) predicts. But it is one depth, cosine rather than
the normalized-state difference, no exponent, and the last layer breaks
the pattern. Appendix A is a second derivation at initialization from the
same kind of assumption, which promote_when says explicitly would not
count. One measurement here cuts against the account's premise: Figure
4's hidden-state norm grows about tenfold over the second half of
Llama2-7B, far faster than √k, so trained later blocks write larger
updates. That is the compensation [THEORY-096](../theory.d/THEORY-096.md)'s limitations say a model
could learn, and the cosine still stays high.

**[SOTA-185](../practices.d/SOTA-185.md): adoption, nothing more.** GPTQ is used as given. Table 5
shows that layer removal after GPTQ costs more MMLU than either alone,
which is a fact about combining the two, not about GPTQ.

**[SOTA-032](../practices.d/SOTA-032.md), [SOTA-190](../practices.d/SOTA-190.md), [SOTA-403](../practices.d/SOTA-403.md), [SOTA-411](../practices.d/SOTA-411.md): not moved.** Every
result is a cut to a finished model. Figure 2's post-norm run diverged,
so it compares nothing about placement. Whether a trained model's deep
layers can be removed afterwards says nothing about whether training
them was worth it, about sharing weights from initialization, or about
iterating a core.

R1 is filed as [SOTA-tmpjhp18](../practices.d/SOTA-tmpjhp18.md), at `Proposed` and limited to short-answer use, with this paper and [LIT-tmpd6yvy](../literature.d/LIT-tmpd6yvy.md) as sources; the evaluation warning is [SOTA-tmpzi71g](../practices.d/SOTA-tmpzi71g.md).

## Limitations

- Single runs, no variance, no shots or harness stated
- Baselines in the main table are another paper's numbers, and the main
  pruning-ratio comparison of LLM-Pruner disables its repair
- The ratio-of-averages headline includes chance-level benchmarks
- One generative benchmark, XSum, and it collapses
- One timing, of a GPTQ model, with batch, sequence length and hardware
  for the measurement unreported; memory never measured
- The repair has one arm and unnamed data; repaired baselines are absent
- Appendix C's Table 8 has transcription errors, and the introduction's
  13B MMLU example (52.2) contradicts Table 2 (54.69)
- BI's ordering of middle layers is not validated: single-layer
  perplexity is flat across them (Figure 3), and the paper reports no
  correlation coefficient
- Of this note: plot values are approximate, Figure 6 was not read, and
  arXiv v1 and v2 were not compared with v3

## Open questions

- Does BI's choice beat simply removing a contiguous block just before the
  last few layers? Table 9's sets are nearly that block, and Reverse-order
  is the closest tested rule. It removes the last layer first, which
  Table 1 says is the wrong one
- With every method repaired by the same budget, does layer removal still
  beat width pruning? That is the comparison [THEORY-020](../theory.d/THEORY-020.md) asks for
- What is the throughput and memory saving at a stated batch and
  sequence length, unquantized, and how does it compare with a smaller
  model trained from scratch at the same cost?
- Does the tolerated share of layers grow with model size under a fixed
  selection rule, BI against central skipping, at matched benchmarks?
- How much generation does repair recover at 13B and 70B, where XSum
  degrades less?
