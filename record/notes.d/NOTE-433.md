---
number: 433
status: Read
formerly:
- NOTE-tmp5isgj
paper: 'LIT-872'
title: 'Over-Tokenized Transformer: Vocabulary is Generally Worth Scaling'
version: 2
history:
- version: 2
  date: '2026-12-10'
  note: >-
    Figure 2 rendered from the v2 PDF and read, and §3.3's FSDP comparison
    checked against Table 6. Added as readings; nothing earlier changed
    except the Limitations line on uninspected figures.
date: '2026-12-09'
summary: >-
  Hashed 2- and 3-gram embeddings summed into the input of an unchanged
  model, output vocabulary fixed. Tokens and FLOPs matched, parameters not:
  13.1B of table on OLMoE-1.3B takes training loss from 2.554 to 2.472 and
  the five-task average from 0.510 to 0.524, single runs at 500B tokens. The
  log-linear law is a fit on one model. The claim about output vocabularies
  rests on a synthetic grammar. Read in full at arXiv v2, appendix included.
---

<!-- inactive-ok-file: SOTA-293, SOTA-tmphcpwb, SOTA-tmprgiod — Proposed; cited as related work, its status noted where it bears -->
<!-- inactive-ok-file: SOTA-326, SOTA-471, THEORY-136 — Proposed. The n-gram memory practices and the theory this reading is set against; nothing here depends on their being adopted -->

# NOTE-433: Over-Tokenized Transformer: Vocabulary is Generally Worth Scaling

Read in full from the arXiv v2 PDF (23 May 2025, the ICML 2025 camera
ready) as extracted text: five sections, references, and Appendices A
(OE pseudocode), B (benchmarks, CFG set-up, OLMo2 and OLMoE details,
in-house results) and C (Over-Decoding). The plots in Figures 1, 2, 4, 5,
7 and 9–14 were not inspected. Axis labels and in-figure annotations
survived extraction, and the speedup factors are taken from the Figure 4
caption. Every loss and accuracy curve is recorded only as the text
describes it.

## Contribution

A way to scale the input vocabulary without changing the tokenizer or the
output vocabulary. Hashed n-gram embeddings are summed into each token's
input embedding (Over-Encoding, OE). That adds billions of parameters for
under 0.5% more FLOPs. The paper reports this across dense and MoE models
from 151M to 7B, and fits training loss to the log of the table size. It
also states, from a synthetic grammar, that a larger *output* vocabulary
can hurt a small model while a larger input vocabulary does not.

## Key insight

**Input vocabulary and output vocabulary are different knobs, priced
differently.** A row of the input table is read only when its n-gram
occurs, so its cost is memory. The output vocabulary is a dense softmax over
every row at every position, so its cost is compute and a harder
prediction task. Grow the first freely, and treat the second as a question
of model size.

## Assumptions

- The base tokenizer is a BPE vocabulary of about 10⁵ entries (100,278
  for OLMo2, 50,280 for OLMoE). OE sits on top of it and does not replace it
- n-gram ids are hashed by modulo into tables of m rows. m must not be a
  multiple of V (Table 4). Each of the k(n−1) sliced tables uses a slightly
  different modulus (m + 2i), so their collisions differ
- The 1-gram embedding stays the model's original embedding, "to align
  with the tied weight design" (§3.2). Whether the baselines tie input and
  output embeddings is not stated
- Comparisons hold tokens and forward FLOPs per token fixed. They do not
  hold total parameters or memory fixed. On OLMoE-1.3B the table is 13.1B
  parameters against 51M of baseline embedding (Table 1), "10× dense
  parameters"
- The tables train with the rest of the model. Optimizer, learning rate and
  weight decay for the tables are not stated, beyond keeping the OLMo2 and
  OLMoE configurations
- One run per configuration. No seeds, error bars or significance tests.
  Tables 3 and 4 and part of the ablation stop at 50B tokens

## Key results

- **Synthetic grammar** (§3.1, Figure 2, Appendix B.2): cfg3f grammar, 20M
  sentences, 12-layer GPT-2 at width 768 (85M) and 128 (2.4M), 10 epochs.
  A 3-gram *tokenizer* helps the 85M model and hurts the 2.4M one. With
  sequence length held at the 1-gram length, 3-gram *input* helps both, and
  3-gram *output* helps the 85M model and hurts the 2.4M one. Hierarchical
  1-, 2-, 3-gram input beats a single 3-gram table at equal parameters
  (Figure 7a). No numbers are given in the text, only curves
- **Figure 2, read from the rendered page** (added 2026-12-10, plot
  readings, approximate): left panel, at 2.4M the 3-gram tokenizer ends
  near 0.67 against 0.71 for 1-gram; at 85M both reach about 1.0, 3-gram
  sooner. Right panel, the lower dashed curves (labelled in the legend
  only as 85M; the caption identifies them as the smaller model): 1-gram
  near 0.71, 3-gram input near 0.86, 3-gram output near 0.54; at 85M all
  three reach about 1.0, the 3-gram arms sooner. The "3-gram output" arm
  is a 27-way head predicting the next three characters, only the first
  kept at inference, so it is closer to multi-token prediction than to a
  larger natural-language vocabulary
- **FSDP comparison** (§3.3, checked 2026-12-10): "training an
  over-encoded model with m = 10⁷ on FSDP reduces throughput by less than
  5%" with row sharding; "without this optimization, FSDP experiences a
  25% slowdown and easily runs out of memory" above m = 5×10⁶. The 25%
  has no model, cluster or table behind it. Table 6's −4.6% and −8.3%
  compare the sharded table with no table, not with FSDP. The paper calls
  the scheme tensor parallelism for the embedding layer
- **Dense** (§4.1, Figure 1): OLMo2 set-up at 151M, 400M and 1B dense
  parameters, 400B tokens (1T for 1B, with Figure 1 read at 400B). OE-1.2M
  and OE-12.8M lower loss at every size. OE-12.8M at 400M is level in
  loss with the 1B baseline. Three vocabulary points per size (0.1M base,
  1.2M, 12.8M) are evenly spaced in loss on a log axis
- **1B training** (Figure 4): training-loss gap 0.12 at 400B tokens and
  0.14 at 1T. "5.7×" in loss and 2.6–3.9× on MMLU-Var, HellaSwag,
  ARC-C, ARC-E and PIQA, read as tokens-to-equal-metric on smoothed curves
- **MoE** (Table 1, 500B tokens): OLMoE-1.3B loss 2.554 → 2.472, eval loss
  2.924 → 2.862, average of five tasks 0.510 → 0.524. OLMoE-7B 2.305 →
  2.229, average 0.601 → 0.608. The table is added on top of an unchanged
  expert set
- **Table size** (§4.2, Figure 5, Figure 9): n = 2, k = 1, m from 20K to
  12.8M on OLMoE-1.3B, 500B tokens. L = 2.6754 − 0.0256 log₁₀ m, with
  "vocabulary size" defined as V + m. Larger tables need longer training
  before their gain settles (Figure 9)
- **Configuration** (Table 2, 500B tokens, equal embedding parameters
  within each m): single 3.2M table, 2.511; one 6.4M table at half width,
  2.507; four 3.2M slices, 2.503; 2- and 3-grams with slicing, 2.495; the
  12.8M default, 2.472. Downstream rows move within about ±0.02 with no
  consistent order
- **Hierarchy and collisions** (Tables 3–4, 50B tokens, m = 3.2M):
  baseline 2.714; 2-gram only, 2.785; 1+2-gram, 2.678; 1+3-gram (k = 4),
  2.684; 1+2+3-gram (k = 4), 2.667. With m = 64V ≈ 3.218M, forcing
  collisions, 2.702 against 2.678
- **MTP** (Table 5, OLMoE-1.3B, 500B tokens): MTP (one extra head, loss
  weight 0.1) 2.556 and average 0.508; DeepSeek-V3's sequential MTP 2.555
  and 0.511; baseline 2.554 and 0.510. OE plus sequential MTP (OT-12.8M)
  2.481 and 0.537, against OE alone 2.472 and 0.524. OT is below OE on
  WinoGrande and Social IQA (Appendix B.4)
- **Over-Decoding** (Appendix C, Figure 14, Table 10): product-decomposed
  2-gram output on OLMoE-1.3B and 7B. Behind the baseline early, ahead in
  loss after about 200B tokens. At 1.3B the best loss is 2.549 against
  2.554. Downstream changes are under a point and not consistent in sign
- **Cost** (Tables 6–8): forward GFLOPs per token +0.38% (1.3B) and +0.35%
  (7B). Training throughput 1.211 → 1.155M tokens/s (−4.6%) and 0.494 →
  0.453 (−8.3%). Inference on one A100, table offloaded to CPU, sequence
  2048: dense 1B prefill 20,729 → 19,446 tokens/s and decode 136.2 → 126.6
  at batch 1, decode 1422.1 → 1407.4 at batch 64
- **In-house** (Table 9): 400M-active, 4B-total MoE, m = 36M, 600B
  tokens. Few-shot TriviaQA +9.3, C-Eval +7.0, GSM8K +5.6, MMLU +3.1,
  MMLU-Pro +3.0, Ape210K +0.1

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Adding hashed n-gram input embeddings lowers loss at matched tokens and FLOPs, on dense and MoE models | moderate | Figure 1 and Table 1: five model sizes, one run each, consistent in sign. Total parameters not matched |
| C2 | Training loss is log-linear in input table size | weak | One fit on OLMoE-1.3B, n = 2, roughly six values of m, one run each, training loss. Figure 1 adds three points per dense size |
| C3 | A 400M model with OE matches a 1B baseline "with no additional cost" | weak | Figure 1, loss only, at 400B tokens. Cost means FLOPs. The OE model has billions more parameters, and throughput falls 4.6–8.3% in training and up to 7% in decode |
| C4 | Larger input vocabularies help "regardless of model size" | moderate in loss, weak downstream | Loss gains of 0.08 at both MoE sizes. The downstream gain halves from 1.3B to 7B, and the authors attribute that to overlap with expert sparsity, untested |
| C5 | A larger output vocabulary can hurt smaller models | weak | Synthetic grammar only, 2.4M against 85M, curves without numbers. On natural language the output side is tested only as Over-Decoding, which does not enlarge the softmax |
| C6 | The 1-gram embedding is necessary, and adding 2- and 3-grams beside it beats either alone | moderate | Table 3: 2-gram alone worse than baseline, 1+2+3 best. 50B tokens, one run each, gaps of 0.01–0.02 between the hierarchical variants |
| C7 | Hash collisions are what limit the gain, so m should be coprime with V | weak | Table 4: one comparison at 50B tokens, 2.702 against 2.678 |
| C8 | OE and MTP are complementary | weak | Table 5: OT beats OE by 1.3 points of average and is 0.009 worse in loss. One pair of runs |
| C9 | OE's inference cost is negligible | moderate | Table 7, measured. Decode at batch 1 falls 7% for the dense 1B, and 1% at batch 64. The table sits in CPU memory |

## Method

1. Tokenize with the base tokenizer as usual
2. For each position i and each n from 2 to N, form the n-gram id
   f(x_i, …, x_{i−n+1}) = Σ x_j V^(j−1), padding before the start with 0
3. For each n, look the id up, modulo m + 2·index, in k tables of width
   d/(k(N−1)), and project each lookup to model width with its own matrix
4. Add all of these to the ordinary token embedding and divide by
   1 + k(N−1). The result is the input to the first layer

Nothing changes after the input. The output head still predicts one base
token. For training at scale the tables are row-sharded across
data-parallel ranks and read by two all-to-alls in the forward pass and
one in the backward pass (§3.3).

## Concepts

- **Over-Encoding (OE)** — enlarging the input vocabulary with hierarchical
  hashed n-gram embeddings while the output vocabulary stays fixed
- **OE-m** — an OE model with m × d_model table parameters, regardless of
  how they are sliced
- **Over-Decoding (OD)** — enlarging the output vocabulary to n-gram
  targets. In practice the paper treats MTP as an approximation of it, and
  Appendix C's product decomposition makes it equivalent to n next-j-token
  losses
- **Over-Tokenized Transformer (OT)** — OE together with OD, here OE with
  DeepSeek-V3-style sequential MTP
- **Tiled matrix parameterization** — the modulo hash, read as tiling an
  m-row table to cover the V^n n-gram space

## Connections

Built on hashed n-gram embeddings for RNNs (Huang et al., 2021) and
N-Grammer (Roy et al., 2022), neither in the record. Motivated by Tao et
al., arXiv 2407.13623, on scaling vocabulary with model size, which is
being filed beside this note. The dense baselines follow OLMo 2 ([LIT-154](../literature.d/LIT-154.md)).
The MoE baselines follow OLMoE (not in the record). The MTP arms are
Gloeckle et al. ([LIT-163](../literature.d/LIT-163.md)) and DeepSeek-V3 ([LIT-160](../literature.d/LIT-160.md)). BLT ([LIT-tmpqo6u9](../literature.d/LIT-tmpqo6u9.md)) is acknowledged as
concurrent work using n-gram hash embeddings on bytes. Engram ([LIT-869](../literature.d/LIT-869.md))
is the next design in the line: it adds a context-aware gate and a
convolution, reads the table at layer 2 instead of the input, and in its
§3.2 runs OverEncoding as the baseline for memory added on top of a fixed
MoE. The Qwen3.8-Next report ([LIT-152](../literature.d/LIT-152.md)) cites this paper among the sources
of n-gram lookup memory.

## Recommendations

- **R1** — When adding an n-gram embedding, keep the ordinary token
  embedding beside it and sum 2- and 3-gram lookups, rather than replacing
  the token embedding with an n-gram table. *Topic:* representation and
  encoding. *Status:* experimental. *Strength:* moderate (C6)
- **R2** — Size the hash table so its row count is not a multiple of the
  base vocabulary. *Strength:* weak (C7). Cheap enough to follow anyway
- **R3** — Scale input vocabulary separately from output vocabulary. Grow
  the input side with hashed n-gram tables, at a memory cost and a few
  percent of throughput. *Strength:* moderate in loss, weak downstream
  (C1, C4)
- **R4** — Do not enlarge the output vocabulary of a small model on the
  strength of input-side results. *Strength:* weak (C5), synthetic only
- **R5** — Shard a very large input table by rows across data-parallel
  ranks and read it by all-to-all, not through FSDP. *Strength:* weak. One
  pair of throughput figures (−5% against −25%), no table

## Bearing on the record

**[SOTA-326](../practices.d/SOTA-326.md) — evidence for the "on top" form, and none on the contest.**
[SOTA-326](../practices.d/SOTA-326.md) says to add n-gram memory as one early table, on top of the
expert budget. OE on OLMoE is that shape: one read, at the input, with the
expert set unchanged. The table lowered loss by about 0.08 at both MoE
sizes. That is evidence for adding the table on top, from a third group,
with a design that has no gate. It does not test the second instruction's
alternative, because no experts were removed. It bears on [SOTA-326](../practices.d/SOTA-326.md)'s
warning that loss overstates the gain: on OLMoE-1.3B loss fell 0.082 and
the downstream average rose 1.4 points, and at 7B loss fell 0.076 and the
average rose 0.7. The authors read that as overlap between expert and
table sparsity, which is the same reading that runs through [SOTA-326](../practices.d/SOTA-326.md)'s
second instruction, and they do not test it. On placement it says nothing
directly: OE is read before layer 1 and no other depth was tried. Engram's
§3.2 found OverEncoding gained less than Engram from the same memory, which
fits [SOTA-326](../practices.d/SOTA-326.md)'s choice of layer 2 over the input but is confounded with
Engram's gate.

It also falsifies a sentence in [SOTA-326](../practices.d/SOTA-326.md). "It does not compare against the
same parameters spent on width, depth or a larger unigram vocabulary" is
true of the Qwen report, and the record now holds a paper that does a
version of the first two. Figure 1 compares OE against larger dense
backbones: a 400M model with a 12.8M-row table is level in loss with a 1B
baseline. That comparison matches tokens, not parameters or FLOPs, and is
loss only.

**[SOTA-471](../practices.d/SOTA-471.md) — no evidence.** No expert-for-table trade is run. The
diminishing downstream gain on MoE is compatible with either side of the
contest. Adding 13.1B on top of a 1.3B MoE is far beyond the 20–25% share
[SOTA-471](../practices.d/SOTA-471.md) recommends, and no paper has run that share against an
equally large table on top.

**[THEORY-136](../theory.d/THEORY-136.md) — a rival account, not a test.** The paper's own
explanation (§3.1) is that a larger input vocabulary "enhances the
representational capacity of the feature mapping". That is capacity at
the input, not depth freed above it. Nothing here measures either. Three
results are relevant. The synthetic grammar is a setting where early
layers must assemble local patterns, and n-gram input helped even at 2.4M
parameters, which the theory would predict. A 2-gram table without the
1-gram embedding is worse than none (Table 3), which a pure assembly
account does not obviously predict. And the in-house gains are largest on
knowledge benchmarks (TriviaQA +9.3, C-Eval +7.0), which fits the
stored-knowledge reading [THEORY-136](../theory.d/THEORY-136.md) names as its alternative at least
as well as it fits depth. So this is a second, untested mechanism, not
evidence for or against the depth account.

**[LIT-152](../literature.d/LIT-152.md) and [LIT-869](../literature.d/LIT-869.md) — the design they inherit.** Both papers'
n-gram memory descends from this line. The difference that matters is the
gate: OE sums ungated lookups at the input, and Engram (taken up by Qwen)
gates them on a contextual hidden state at layer 2. Engram's §3.2 is the
only comparison of the two, and it is Engram's measurement.

**[SOTA-162](../practices.d/SOTA-162.md) — a second measurement of MTP, null at small scale.**
[SOTA-162](../practices.d/SOTA-162.md)'s consensus note says no adopter ablates MTP, "so what the record
has is wide adoption without a second measurement". This paper is not an
adopter, but it is a second measurement: at OLMoE-1.3B (260M active, 500B
tokens) neither MTP nor DeepSeek-V3's sequential MTP moved loss or
downstream. That is consistent with [LIT-163](../literature.d/LIT-163.md)'s finding that the benefit
grows with size. Stacked on OE, sequential MTP added 1.3 points of
average. One run each.

**[SOTA-007](../practices.d/SOTA-007.md) — the cost sentence is incomplete.** [SOTA-007](../practices.d/SOTA-007.md) says a larger
vocabulary means "a larger embedding and output layer whose cost is paid on
every token". That is true of the output layer. The input embedding is a
lookup, and its per-token compute does not grow with its size, which is
the premise of this paper (Table 8: +0.38% FLOPs for a 250-fold larger
input vocabulary). Its cost is memory.

**[SOTA-293](../practices.d/SOTA-293.md) — an instance at the other end.** [SOTA-293](../practices.d/SOTA-293.md) asks tiny-model
reports to count embedding parameters. This paper's Figure 1 plots against
"dense parameters" and leaves out tables that are most of the model,
while Table 1 prints them. It is not a tiny-model report and does not meet
[SOTA-293](../practices.d/SOTA-293.md)'s `promote_when`, but it is the same ambiguity at 151M to 1B: a
"400M" OE model holds several billion parameters.

**Tying and vocabulary size ([LIT-711](../literature.d/LIT-711.md), [LIT-871](../literature.d/LIT-871.md), [NOTE-447](NOTE-447.md)).** No
evidence on tying: nothing is tied or untied as an experimental variable.
On vocabulary size it measures only the input side, with the base
tokenizer fixed, and its output-side claim is synthetic. So [NOTE-447](NOTE-447.md)'s
"No practice in the record sets vocabulary size" stands, and this paper
alone could not source one for the output vocabulary.

**[LIT-545](../literature.d/LIT-545.md) — a different shape.** Gemma 3n's per-layer embeddings are
token-keyed tables at every layer. OE is n-gram-keyed and read once at the
input. They share only the off-accelerator storage argument, which this
paper makes in §3.3 and measures with CPU offload in Table 7.

R4 and R5 are filed as practices on 2026-12-10, each `Proposed` and
unreplicated: [SOTA-tmphcpwb](../practices.d/SOTA-tmphcpwb.md) (do not carry input-side gains to the output
vocabulary of a small model) and [SOTA-tmprgiod](../practices.d/SOTA-tmprgiod.md) (row-shard the table and
read it by all-to-all rather than through FSDP).

## Limitations

- Single runs throughout. The differences between ablation variants are
  0.004–0.02 in loss
- Parameters are not matched. Every "matches a larger model" statement
  compares a model with billions of extra table parameters against one
  without
- The log-linear law is fitted on training loss of one OLMoE-1.3B
  configuration with n = 2 and k = 1. It is not shown on eval loss,
  downstream accuracy or a second model
- Downstream gains shrink with scale on MoE (+0.014 to +0.007) and the
  paper's explanation is a hypothesis
- The output-vocabulary claim is from a synthetic three-character
  grammar, with curves and no numbers
- Optimizer settings for the tables are not given. Engram and Qwen both
  train their tables with Adam and no weight decay, unlike the rest of the
  model, so the setting is not obviously neutral
- The only optimizer setting the paper states is for its synthetic-grammar
  experiment (Appendix B.2): AdamW, β = (0.9, 0.98), weight decay 0.1 (the
  text was searched, not read through, on 2026-12-10)
- Figure 1 reads the 1B models at 400B tokens of a 1T run. The 1B OE
  table size is not printed
- Tables 3 and 4 are at 50B tokens, where Figure 9 shows larger tables have
  not yet settled
- The in-house results cannot be reproduced and give no baseline variance
- Of this note: Figure 2 was rendered and read on 2026-12-10 (above, approximate); the other figures were not inspected. Figure 1's exact losses,
  Figure 5's points and Figures 9–14's curves are recorded only as the
  text describes them

## Open questions

- At equal total parameters, does a hashed input table beat the same
  parameters spent on the dense backbone or on experts? Figure 1 matches
  tokens, and Table 1 adds parameters
- Does the log-linear fit hold on downstream accuracy, and past 12.8M rows?
  Qwen ([LIT-152](../literature.d/LIT-152.md), Table 9) saw loss keep falling while GSM8K fell
- Does a larger *output* vocabulary hurt small models on natural language,
  with the base tokenizer changed rather than MTP heads added?
- How much of Engram's advantage over OE is the gate, and how much is
  reading at layer 2 instead of the input?
- Do the gains survive seed variance at the 0.01 level that separates the
  configurations?
