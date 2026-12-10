---
number: 428
status: Read
formerly:
- NOTE-tmp2lyfv
paper: LIT-870
title: 'Rethinking Embedding Coupling in Pre-trained Language Models'
version: 2
history:
- version: 2
  date: '2026-12-10'
  note: >-
    Tables 2–6, 12 and 13 and Appendix A.5 re-checked in the extracted text
    while filing practices. Two readings added: the layer arms' output width,
    inferred from their parameter counts, and the within-paper evidence
    against narrowing both embedding sides. Nothing earlier changed.
date: '2026-12-09'
summary: >-
  In an mBERT-shaped encoder (12 layers, d = 768, 120k vocabulary, 26B
  tokens, one pre-training run per arm), untying at equal width moves the
  XTREME average 62.3 → 62.7. Cutting the input embedding to 128 costs 2.1
  points, and spending the saving on 23 layers gains 3.9 at equal
  fine-tuning parameters but about twice the per-token compute. A wider
  output embedding, discarded after pre-training, helps (56.6 → 61.8).
  Encoder-only throughout. Read in full at arXiv v1, appendix included.
---

<!-- inactive-ok-file: SOTA-125, SOTA-293, SOTA-326, SOTA-403, SOTA-tmp7mw2r, SOTA-tmp80srp, SOTA-tmpl3dhv, THEORY-090 — Proposed; cited as related work, its status noted where it bears -->
# NOTE-428: Rethinking Embedding Coupling in Pre-trained Language Models

Read in full from the arXiv v1 PDF (24 October 2020, "Preprint. Under
review") as extracted text: seven sections, references and Appendix A.1–A.9.
The paper appeared at ICLR 2021, and that version was not compared with v1.
Every table survived extraction. Figures 1 (XNLI after dropping layers) and
2 (per-layer translation retrieval) are line plots whose values did not
survive. They are recorded below only as the text describes them.

## Contribution

A controlled study of tying input and output embeddings in an encoder
pre-trained with masked language modelling and then fine-tuned, where the
output embedding is used only in pre-training. Tying fixes both tables at
the hidden width. Untying lets the input table be narrow and the output
table be wide, and the paper measures each move separately and in
combination, at matched fine-tuning parameter counts.

## Key insight

**Once untied, the two tables are different objects, and the one that
matters is the one you throw away.** In an encoder the input table is
roughly half the multilingual model's parameters and can be narrowed with a
2-point cost that reinvestment more than repays. The output table is
discarded after pre-training, yet widening it changes what the Transformer
layers learn, and the change survives fine-tuning. The paper's account is
that a wide output embedding takes MLM-specific work off the top layers.
That account is supported by correlations only.

## Assumptions

- Encoder-only, MLM objective, output embedding discarded after
  pre-training (footnote 2). Encoder-decoder and decoder-only models are
  out of scope. In a decoder-only LM the output embedding is kept for
  inference, so "add capacity that is discarded" does not apply
- Baseline (§3, Appendix A.2): mBERT architecture, 12 layers, d = 768, 12
  heads of 64, coupled embeddings E = 768, SentencePiece unigram vocabulary
  of 120k shared across 104 languages, Wikipedia, no dropout (following
  ALBERT). 177M parameters
- Pre-training (Appendix A.3): 26B tokens of Wikipedia on 64 TPUs for every
  non-RemBERT arm. Optimizer and learning rate for these runs are not given
- When widths differ, a linear projection maps E_in to d and d to E_out
  (footnote 3)
- **One pre-training run per arm.** Fine-tuning is averaged over three runs
  on dev sets, with a learning-rate sweep (Table 10). No variance, seeds or
  significance tests. The text does not say how the sweep's learning rate
  was chosen, and evaluation is on the dev sets
- Efficiency is measured by fine-tuning parameter count, embeddings
  included (§3, Appendix A.1). Pre-training parameters are reported too.
  FLOPs, throughput and pre-training compute are not reported for any arm

## Key results

- **Embeddings are most of a multilingual model** (Table 1): mBERT 120k
  vocabulary, 92M of 178M (52%); XLM-R Base 250k, 71%; XLM-R Large 47%;
  BERT-Base 30k, 21%; BERT-Large 9%
- **Naive decoupling** (Table 2): average 62.3 → 62.7, pre-training
  parameters 177M → 269M. XNLI +0.6, TyDi +2.1 EM, NER −0.3, PAWS-X −0.3,
  MLQA unchanged
- **Input or output** (Table 3): E_in 768 with E_out 128, 60.1 at 177M
  fine-tuning parameters; E_in 128 with E_out 768, 60.2 at 100M. Footnote 4
  says the trend holds with the input embedding frozen, with no numbers
- **Output width** (Table 4, E_in = 128, 100M fine-tuning parameters each):
  E_out 128, 768, 3072 give 56.6, 60.2, 61.8 at 115M, 192M and 469M
  pre-training parameters. Monotone on all six tasks
- **Layers instead of output width** (Table 5): pre-train 23 layers, drop
  the top 11, 193M pre-training parameters: 58.0 against 60.2. Better on
  XNLI (71.2 against 70.4) and PAWS-X, worse on all three QA tasks
- **Reinvestment** (Table 6): from the E_in 128 / E_out 768 model (60.2),
  d = 1024 gives 64.5 at 168M fine-tuning parameters and 23 layers give
  66.2 at 178M, against the 177M coupled baseline's 62.3. Pre-training
  parameters 260M and 270M. d = 1024 was chosen for accelerator
  efficiency (footnote 5), so the two arms are 10M apart
- **RemBERT** (Tables 7, 14, 16): 32 layers, d = 1152, 18 heads, vocabulary
  250k, E_in 256, E_out 1536, 110 languages, Wikipedia and Common Crawl,
  batch 2048 × 512 for 1.76M steps, 1.8T tokens. 575M fine-tuning, 995M
  pre-training parameters. XTREME category average 75.4 against XLM-R's
  71.4, task average 74.4 against 70.1. XLM-R: 559M, 100 languages, 6.3T
  tokens. Higher than XLM-R on every task in Table 16
- **Embedding representations** (Table 8): decoupled output embeddings score
  lower on word similarity than the input embeddings (MEN 27.7 against
  39.2), and the gap grows with E_out (MEN output 36.6, 27.8, 10.8). MLM
  accuracy coupled 61.1, decoupled 61.6; E_out 128, 768, 3072: 59.0, 60.7,
  62.3
- **Dropping top layers** (§6.2, Figure 1, XNLI): removing the last layer
  helps at E_out 128 and 768. At 3072 removing any layer hurts. Values are
  in the figure only
- **Probing** (Table 9, Tenney et al. mix, English tasks on the multilingual
  encoder): averages 86.9, 87.1, 87.4 for E_out 128, 768, 3072
- **Cross-lingual retrieval** (§6.3, Figure 2, English to German, 5,000
  WMT16 pairs): higher accuracy and a flatter decline over layers 7–11 with
  larger E_out. Values in the figure only
- **ALBERT's factorization** (Table 12): coupled E = 128 costs XNLI 2.6
  (70.7 → 68.1) on the multilingual model. The English row, MNLI 84.5 →
  83.7, is copied from ALBERT
- **English BERT-Base** (Table 13, 30k vocabulary, E_in 128): MNLI and
  SQuAD for E_out 128, 768, 3072 are 75.9, 77.5, 79.5 and 75.5/84.2,
  77.5/85.5, 78.4/86.2. The coupled BERT-Base reproduction scores 79.8 and
  78.4/86.2 at 110M. 15 layers dropped to 12 give 80.1 and 78.7/86.3 at
  114M pre-training parameters. 24 dropped to 12 give 79.0 and 77.8/85.5

- **The layer arms sit on the 128-wide output** (added 2026-12-10,
  inferred, not stated): Table 13's 15-layer and 24-layer arms have 114M
  and 178M pre-training parameters, which match the E_out = 128 model
  (93M) plus three and twelve layers. Table 5's 23-layer arm (193M)
  likewise matches the E_out = 128 model (115M) plus eleven. Read that way,
  the 15-layer arm gains 75.9 → 80.1 MNLI over its own base, and the
  multilingual 23-layer arm 56.6 → 58.0 average
- **Narrowing both sides, within the paper** (added 2026-12-10): with both
  embedding widths at 128 the multilingual average is 56.6 (Table 4)
  against 60.2 with only the input at 128 (Table 3); coupled E = 128 takes
  XNLI from 70.7 to 68.1 (Table 12) against 70.4 for the input side alone.
  Only ALBERT's English 0.8 in Table 12 comes from another paper

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Untying at equal width does not greatly change downstream performance | moderate | Table 2: +0.4 average, mixed signs, one pre-training run per arm |
| C2 | The output embedding matters more for transfer than the input embedding | weak | Table 3: 60.2 against 60.1, one run each. The fine-tuning parameter gap (100M against 177M) is the stronger half of the result |
| C3 | The input embedding "can be safely reduced without affecting downstream performance" | contradicted by the paper's own numbers | Table 6: E_in 128 costs 2.1 points on its own (62.3 → 60.2). The claim holds only once the saving is reinvested |
| C4 | Widening the discarded output embedding improves fine-tuned performance | moderate | Table 4: monotone on six tasks over three widths. Table 13 repeats it in English. Single pre-training runs, pre-training parameters not matched |
| C5 | A wider output embedding beats other ways of adding pre-training capacity | weak, and contradicted in English | Table 5 tests one alternative, which wins two of six tasks. Table 13: 15 layers dropped to 12 beats E_out 3072 on both tasks at fewer pre-training parameters |
| C6 | Reinvesting input-embedding parameters in depth gives "dramatically better performance" at the same fine-tuning parameters | moderate as stated, weak as an efficiency claim | Table 6: +3.9 at 178M against 177M. Not compute-matched: 23 layers against 12, and pre-training parameters 270M against 177M |
| C7 | Larger output embeddings stop the top layers over-specializing to MLM | weak | §6.2–6.3: correlations across three models, one run each. Figures 1–2 carry the layer evidence. No intervention isolates the mechanism |
| C8 | ALBERT's coupled factorized embedding is not viable for multilingual models | weak | Table 12: one multilingual run, compared with an English number from a different paper, model and task |
| C9 | RemBERT shows the methods "are also effective at scale" | weak | Tables 7, 16: one model against XLM-R, different data, languages, depth, width, vocabulary handling and token count. No ablation at this scale |

## Concepts

- **Coupling** — the paper's word for tying: one matrix serves as input
  embedding and as output projection, which forces E_in = E_out = d
- **Naive decoupling** — separate input and output matrices at the same
  width as the coupled ones
- **E_in, E_out** — the input and output embedding widths, connected to
  the hidden width d by linear projections when they differ
- **Reinvesting** — spending the parameters saved by a narrow input table
  on width or depth so that the fine-tuning parameter count is restored
- **PT and FT parameters** — the count during pre-training (with the output
  embedding) and during fine-tuning (without it, and without the task head)

## Connections

The baseline is the multilingual BERT of [LIT-670](../literature.d/LIT-670.md). The factorized embedding
it tests and rejects for multilingual models is ALBERT's ([LIT-668](../literature.d/LIT-668.md)), from
which it also takes the decision to train without dropout. Tying itself
comes from Press & Wolf (arXiv 1608.05859, being filed in this batch) and
Inan et al., neither of whose evidence this paper re-examines. It notes
(footnote 7) that Press & Wolf found the untied output embedding of a
2-layer LSTM to resemble a tied one, where here it diverges. XLM-R is not in
the record. The over-specialization account comes from Zhang et al. (2020)
and Tamkin et al. (2020), and the probing suite from Tenney et al. (2019),
none in the record. It justifies parameter count as the efficiency measure
by scaling laws ([LIT-028](../literature.d/LIT-028.md)) and T5 ([LIT-425](../literature.d/LIT-425.md)). [LIT-711](../literature.d/LIT-711.md), a year later, ran an
untying arm in a 223M encoder-decoder and found it helped modestly.
Cramming ([LIT-681](../literature.d/LIT-681.md)) tried untied and factorized embeddings in a BERT trained
for one day and found neither helped. The three are consistent: untying at
equal width is at most a small effect.

## Recommendations

- **R1** — In an encoder pre-trained for transfer, untie the embeddings,
  narrow the input embedding (128–256 projected to d), and spend the saving
  on depth. *Topic:* model-architecture. *Status:* experimental.
  *Strength:* moderate at 177M, single pre-training runs (C3, C6).
  *Applies when:* the output embedding is discarded after pre-training and
  the vocabulary is large. The gain costs per-token compute
- **R2** — In such an encoder, give the output embedding more width than
  the hidden size during pre-training. *Strength:* moderate for the
  effect (C4), weak against alternatives (C5)
- **R3** — Do not use ALBERT's coupled factorized embedding with a large
  multilingual vocabulary. Factorize the input side only. *Strength:* weak
  (C8)
- **R4** — When a comparison moves parameters between embedding tables and
  layers, report compute or non-embedding parameters as well as the all-in
  count. *Strength:* not from this paper. It is what C6 lacks

## Bearing on the record

**On tying in decoder-only models, this paper is not evidence either way.**
Its tying result (C1) is one encoder pair, +0.4 with mixed signs. Its large
gains come from widths that untying permits in a model whose output table
is discarded. [NOTE-447](NOTE-447.md) says the record has no practice on tying and
that "The record's only measurement near it points the other way. [LIT-711](../literature.d/LIT-711.md)
lists untied embeddings among the small changes that helped, in a 223M
encoder-decoder." That sentence is now incomplete. This paper is a second
measurement in the same direction and of the same size, in an encoder. It
still says nothing about Gemma's 2B decoder ([LIT-871](../literature.d/LIT-871.md)), which tied "to
reduce model size", and it is not evidence for filing a tying practice for
decoders. [LIT-711](../literature.d/LIT-711.md)'s "untied embeddings" among small wins is consistent with
C1. [LIT-681](../literature.d/LIT-681.md)'s finding that untied embeddings did not help in a one-day
BERT is consistent with it too. Both are single runs.

**On vocabulary size, no evidence.** The vocabulary is held at 120k (30k
in English, 250k for RemBERT) and never varied. Table 1's embedding shares
are arithmetic, and Table 12's 0.8 against 2.6 compares across papers.

**On counting embedding parameters, a complement to [SOTA-293](../practices.d/SOTA-293.md).** [SOTA-293](../practices.d/SOTA-293.md)
asks tiny-model reports to print the all-in count, because the embedding
table can be most of a small model. This paper reports all-in counts
throughout and separates pre-training from fine-tuning counts, which
[SOTA-293](../practices.d/SOTA-293.md) would want. It also shows the all-in count misleading in the other
direction. Its headline comparison is 178M against 177M all-in, with 77M of
the smaller model's parameters in a lookup table and the larger model
running 23 layers instead of 12. The count matches and the compute does
not. That is adoption of [SOTA-293](../practices.d/SOTA-293.md)'s convention and evidence that the
convention needs a compute figure beside it, which R4 states. It does not
contradict [SOTA-293](../practices.d/SOTA-293.md), whose subject is reporting, not comparison.

**On spending parameters on depth.** Table 6's depth arm beats its width arm
(66.2 against 64.5), at 178M against 168M fine-tuning parameters. [SOTA-125](../practices.d/SOTA-125.md)
recommends depth before width at a fixed tiny budget from [LIT-119](../literature.d/LIT-119.md)'s 90M
ablations. This is a 177M encoder and a non-matched pair, so it is weak
corroboration at a different scale, not a source.

**On ALBERT and on dropout.** It corrects the transfer of [LIT-668](../literature.d/LIT-668.md)'s
factorized embedding to multilingual models (C8), and [SOTA-403](../practices.d/SOTA-403.md), which is
about ALBERT's layer sharing, is untouched. It trains without dropout
because ALBERT did, which is adoption for [SOTA-240](../practices.d/SOTA-240.md)'s negative half and
not evidence.

**On embedding geometry.** [LIT-606](../literature.d/LIT-606.md) and [THEORY-090](../theory.d/THEORY-090.md) treat Gemma-2B as the
tied case where raw cosine between concept directions fails and whitening
works. Table 8 here is independent evidence that tying makes one matrix do
two jobs that come apart when allowed to: untied, the output embedding
loses lexical similarity (MEN 39.2 input against 27.7 output) and loses
more as it widens. That is consistent with [THEORY-090](../theory.d/THEORY-090.md)'s reading that tied
geometry is a special case. It does not test the whitened product.

**On large embedding tables kept outside the compute path.** [SOTA-326](../practices.d/SOTA-326.md) and
[LIT-545](../literature.d/LIT-545.md) put parameters in lookup tables because a table costs memory but no
FLOPs. This paper moves parameters the other way, out of a table and into
layers, and gains at equal parameter count. The two are consistent: a table
parameter is cheap and a layer parameter is not, which is why a
parameter-matched comparison between them flatters the side with more
layers.

Filed on 2026-12-10, each `Proposed` and unreplicated: R1 with R3 folded
in as [SOTA-tmpl3dhv](../practices.d/SOTA-tmpl3dhv.md), R2 as [SOTA-tmp80srp](../practices.d/SOTA-tmp80srp.md), and the 15-to-12 layer arm as
[SOTA-tmp7mw2r](../practices.d/SOTA-tmp7mw2r.md), which the paper tested as R2's rival.

## Limitations

- One pre-training run per arm. Three fine-tuning runs averaged, no
  variance reported, evaluation on dev sets with a learning-rate sweep
- Comparisons are matched on fine-tuning parameters only. Pre-training
  parameters differ in every table, and compute is never reported
- Encoder-only MLM. The output-embedding results have no decoder-only
  reading, and the paper says so
- The vocabulary is never varied
- §6's mechanism is correlational: three models, one run each
- RemBERT changes data, languages, size, depth and token count at once
- The introduction's "safely reduced" and "outperforms other capacity
  expansion strategies" are not what Tables 6 and 13 show
- Of this note: Figures 1 and 2 were not read as plots. The ICLR 2021
  version was not compared with arXiv v1

## Open questions

- In a decoder-only LM at matched compute, does untying at equal width
  help, and does a narrow input table with an untied full-width output
  table cost what it costs here?
- Is the reinvestment gain a parameter-allocation effect or a compute
  effect? A 23-layer arm against a 12-layer arm trained for equal FLOPs
  would decide it
- Does C4 survive seeds? The 768 → 3072 gain is 1.6 points on one run
- Why does dropping three of fifteen layers beat a 3072-wide output
  embedding in English (Table 13), and does that hold multilingually?
