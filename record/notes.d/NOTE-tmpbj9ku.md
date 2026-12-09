---
status: Read
paper: LIT-tmpp6nq0
title: 'Retrofitting Large Language Models with Dynamic Tokenization'
version: 1
date: '2026-12-09'
summary: >-
  Per-batch BPE-style merging up to word boundaries, with merged tokens
  embedded by a pretrained hypernetwork. With a LoRA adapter trained for it,
  XLM-R loses about 2 points for 22–26% shorter inputs; a frozen Mistral-7B
  loses about 6 MMLU points for 17% shorter prompts, about 4 of them from the
  hypernetwork embeddings before any merging. One seed, figure-read decoder
  numbers, FLOP-counted speed. Read in full at arXiv v3, appendix included.
---
<!-- inactive-ok-file: SOTA-247, SOTA-294, SOTA-tmp7yl0w, SOTA-tmpduqvi — Proposed; cited as related work, its status noted where it bears -->

# NOTE-tmpbj9ku: Retrofitting Large Language Models with Dynamic Tokenization

Read in full from the arXiv v3 PDF (11 June 2025) as extracted text:
six sections, limitations, references and Appendices A–F. Figures 2, 3
and 4 were rendered and read by eye. Every decoder number at an
intermediate reduction comes from Figure 4 and is approximate to about
half a point; the paper's text gives none. Figures 1, 6 and 7 are
diagrams or a cache plot and carry no result.

## Contribution

A way to change a trained model's token boundaries per input, with no
stored vocabulary, by reusing the embedding hypernetwork that Zero-Shot
Tokenizer Transfer (arXiv 2405.07883) trained to embed any token. Earlier
vocabulary expansion added fixed entries and initialized them with
heuristics, then trained. Here each batch gets its own merges and its own
embeddings, which the hypernetwork can supply because it embeds each token
independently. The paper also measures what that costs on an encoder with
a small adapter and on a 7B decoder with none.

## Key insight

**A network that can embed any string as a token makes the vocabulary a
per-input choice.** Once embeddings are computed rather than looked up,
nothing requires the same segmentation for every input, so a batch can be
segmented as coarsely as its own word frequencies allow. What limits it is
how good the computed embeddings are, and the paper's own ablations put
most of the cost there: on Mistral-7B, swapping in hypernetwork input
embeddings with no merging at all costs about 4 MMLU points, and swapping
the output embeddings costs more again.

## Assumptions

- A hypernetwork pretrained for the target model must exist. The authors
  chose XLM-R and Mistral-7B partly because ZeTT released ones for them
  (§4). Training one for a 7B model takes about 3 days on a TPUv4-32 pod
  (Appendix F)
- The sequence must be known in advance: encoders, prefill and scoring.
  Merging never crosses a pre-token boundary, so word level is the most it
  can compress (§3.1)
- XLM-R's size is not stated. The encoder is frozen and a LoRA adapter is
  trained: rank 32 for the XNLI task adapter, rank 128 for the joint
  task-and-merging adapter, rank 256 for UNER, 10–15 epochs, max length
  128 (Table 6)
- The XLM-R adapters are trained on English only and evaluated zero-shot
  on the other languages (§4, footnote 4)
- Mistral-7B is evaluated with no training at all: Global-MMLU-lite in
  five languages, 5-shot, and MT-Bench in English, bfloat16, batch size 1
  (Appendix B)
- One seed per setting (Table 5). Results are on validation splits for
  XNLI and two of the UNER sets
- Reduction percentages are relative to the word-level ceiling, not to
  the original length. 50% on MMLU is 17% shorter in absolute terms

## Key results

- **XNLI** (Table 2, 13 languages): baseline 73.9. Hypernetwork
  embeddings with original tokens 74.0. Word level with the task adapter
  71.1 (hypernetwork) and 68.2 (FVT). With the adapter trained at 50%
  reduction 72.0, with sampled merges 71.2. Sequences 22.5% shorter on
  average: Greek 33.2%, Arabic 31.4%, English 14.7%, Vietnamese 5.9%
- **UNER** (Table 3, 5 test sets): baseline 78.8. Word level: 74.6
  hypernetwork, 56.3 FVT, 77.0 with the 75%-reduction adapter, 76.7 with
  sampled merges. 26.4% shorter
- **Adapter mismatch** (Figure 2a, read from the plot): the 50%-reduction
  adapter scores about 74.3 at zero reduction, above the 73.9 baseline,
  so against its own zero-merge point word-level merging costs about 2.3
  points, not 1.9
- **English** (Figure 2b, text §5.1): the sampled-merges adapter keeps
  84.3 at word level against the 84.8 baseline; the fixed adapter 83.2.
  Off English the fixed adapter is better (72.0 against 71.2)
- **MMLU, Mistral-7B, five languages** (Figure 4a, read from the plot):
  baseline 61.2. Hypernetwork input with original output embeddings:
  about 57.3 at 0%, 55.3 at 50%, 47.5–48 from 80% to word level. FVT
  starts at 61 (at 0% it is the original embeddings), falls below the
  hypernetwork by 30%, and reaches about 37 at word level. Average prompt
  905.9 tokens at 0% and 598.1 at word level
- **MT-Bench first turn** (Figure 4b): baseline 7.3. Original output
  embeddings: about 7.2 to 50%, 6.85 at 60%, 6.7 at 90%. Hypernetwork
  output embeddings about 6.0–6.6 throughout. Word level is only 14%
  shorter here (804.4 to 692.0)
- **1M vocabulary** (Tables 9, 10): MMLU English 61.8 original, 58.8
  with hypernetwork embeddings, 57.8 with longest-prefix tokenization,
  55.9 at 1M and 13.6% shorter. MT-Bench with repetition penalty: 7.46
  original, 7.10 hypernetwork, 6.92 longest-prefix, 6.64 at 1M with
  ScaNN, 6.53 with exhaustive search
- **FLOPs** (Tables 4, 11): main-model FLOPs fall nearly linearly with
  length, 10.1T to 8.5T in English and 15.0T to 8.4T in German.
  Hypernetwork FLOPs 0.5–3.0% of the total, rising with merging

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | On encoders, dynamic tokenization shortens sequences by over 20% across 14 languages at under 2% loss | moderate | Tables 2, 3: one model, one seed, absolute points. The comparison adapter differs in rank (32 against 128) and scores above the baseline at zero merges |
| C2 | On decoders, prefill and scoring lose minimally at up to 17% shorter sequences | weak for MMLU, moderate for MT-Bench | Figure 4: MMLU about 61.2 → 55.3 at 17%, most of it present at 0%. MT-Bench about 7.3 → 7.2 at 6% |
| C3 | Hypernetwork embeddings are far better than averaging subword embeddings for merged tokens | strong for this comparison | Tables 2, 3 and every curve in Figures 2–4. FVT is the only heuristic tested; FOCUS was set aside for speed (footnote 5) |
| C4 | The decoder's loss comes mainly from the output embeddings, not the input | moderate | Figure 4a: "HN, Original" above "HN, HN" at most points, by 1–3 points |
| C5 | Dynamic tokenization substantially improves inference speed | unsupported as a speed | Table 4 is a FLOP estimate. No latency, throughput or wall-clock measurement, and the per-batch merging cost is described as "minimal" without a number |
| C6 | It promotes fairness across languages | weak | Compression is larger outside English (Table 2), but so is the accuracy loss (Turkish −4.9, Arabic −3.8, English −1.6). Equal compute, not equal quality |
| C7 | Sampling the merge count in training helps in-domain; a fixed count transfers better cross-lingually | weak | One seed, differences of 0.3–1.1 points |
| C8 | Approximate nearest-neighbour retrieval regularizes generation and beats exhaustive search | unsupported mechanism | Table 10: 6.26 against 5.24 without penalty, 6.64 against 6.53 with. One run; the explanation is cited, not tested |

## Method

For a batch tokenized by the model's tokenizer:

1. Count adjacent token pairs within words across the batch; merge the
   most frequent; repeat m times (Algorithm 1). m is fixed per batch to
   reach a target fraction of the word-level reduction, or sampled
   uniformly in training
2. Embed every token of the merged batch with the hypernetwork, which
   takes the token's decomposition under the original tokenizer (Eq. 3).
   An LRU cache holds frequent tokens' embeddings (Appendix D)
3. Encoders: run with a LoRA adapter trained on merged batches. Decoders:
   merge the prompt only, keep the last hidden state, and score the
   answer options with the original or hypernetwork output embeddings
4. Generation: a fixed 1M vocabulary from English BPE, longest-prefix
   tokenization, hypernetwork embeddings for every entry, and a ScaNN
   index returning the top 10 candidates for the next token (Appendix C)

## Concepts

- **Dynamic tokenization** — a segmentation chosen per batch from the
  batch's own pair frequencies, with no stored merge table
- **Reduction percentage** — the fraction of the gap between the original
  length and the word-level length that has been closed; 100% is word
  level, not 100% shorter
- **Pre-token** — the unit a tokenizer splits text into before subword
  segmentation, usually a word; merges never cross one
- **Hypernetwork (HN)** — the ZeTT network that maps a token's string,
  via its original-tokenizer pieces, to input and output embeddings for a
  fixed model

## Connections

The hypernetwork and the n-shot transfer the authors propose as a fix
are from Zero-Shot Tokenizer Transfer (arXiv 2405.07883), on which this
depends entirely. The closest method in the record is the inner-lexicon
vocabulary expansion of Kaplan et al. ([LIT-412](../literature.d/LIT-412.md)), which reads a new word's
embedding out of the frozen model's own hidden states instead of a
trained hypernetwork; neither paper compares with the other. The
vocabulary curriculum of Yu ([LIT-tmpkekwi](../literature.d/LIT-tmpkekwi.md)) also merges tokens during a
model's life, but in pretraining and with retraining. Learned-boundary
byte models, BLT ([LIT-tmpqo6u9](../literature.d/LIT-tmpqo6u9.md)) and H-Net ([LIT-679](../literature.d/LIT-679.md)), make segmentation
input-dependent by training it in from the start; this paper does it to a
model that was not. The embedding share of multilingual models that
motivates avoiding a larger table is Chung et al. (arXiv 2010.12821) and
XLM-V, cited at §2.

## Recommendations

- **R1** — When adding tokens to a trained model, do not initialize them
  by averaging subword embeddings if a learned embedding predictor exists;
  the mean loses 3 to 18 points here where a hypernetwork does not.
  *Topic:* representation-and-encoding. *Status:* experimental.
  *Strength:* moderate (C3). *Applies when:* a predictor trained for the
  model is available
- **R2** — To shorten prompts on a frozen decoder, change the input
  embeddings only and keep the original output embeddings for scoring.
  *Strength:* weak to moderate (C4). *Applies when:* the 4–6 point MMLU
  cost is acceptable, or the task looks like MT-Bench
- **R3** — If compression of a frozen model's inputs is the goal, train
  an adapter on merged inputs: the trained encoder loses about 2 points
  where the frozen decoder loses about 6. *Strength:* weak; the two arms
  differ in model, task and size as well
- **R4** — Report a tokenization speed-up as measured time, not FLOPs.
  *Strength:* not from this paper. It is what C5 lacks

## Bearing on the record

**[SOTA-247](../practices.d/SOTA-247.md)** (add a multi-token word from the model's own detokenized
representation). Adjacent evidence, not support: a different route to
the same end, adding word-level tokens to a frozen model. Both papers
show averaging subword embeddings is a poor initializer: [SOTA-247](../practices.d/SOTA-247.md)'s
mean-embedding baseline degrades the model, and here FVT loses 18 F1 on
UNER at word level. This paper adds what [SOTA-247](../practices.d/SOTA-247.md)'s `promote_when` asks
for in part: a second model family (Mistral) and accuracy on existing
tokens under the expanded vocabulary, which falls (MMLU English 61.8 to
55.9 at 1M). It does not measure whether new tokens are used, and it
measures FLOPs, not latency, so it does not satisfy the serving half
either.

**[SOTA-007](../practices.d/SOTA-007.md)** (BPE). Its body says the tokenizer "cannot be revised
without retraining". This paper is the counter-case in mechanism and
the confirming case in cost: a frozen 7B model can be re-segmented, and
loses 4–13 MMLU points doing it, depending on how far. Contradiction of
the sentence's letter, evidence for its point. Its merging is itself
BPE, applied per batch.

**[SOTA-tmpduqvi](../practices.d/SOTA-tmpduqvi.md)** (stop near four bytes per token). Not moved.
That practice is about training compute at matched FLOPs; this paper
changes compression only at inference, on frozen weights, and reports no
bytes per token. Its English headroom is 15% to word level, small next
to the gaps that practice is about.

**[SOTA-tmp7yl0w](../practices.d/SOTA-tmp7yl0w.md)** (bits per byte across tokenizers). Not touched: every
comparison here is a downstream score, MMLU options scored under the
original tokenizer, which is the evaluation that practice recommends.

**[SOTA-294](../practices.d/SOTA-294.md)** (fit the tokenizer to a narrow corpus). Not moved. It is
about choosing a tokenizer before training a small model.

**[THEORY-021](../theory.d/THEORY-021.md)** (a model builds a latent vocabulary not the tokenizer's).
Consistent but not evidence: a frozen model reading merged tokens with
some loss fits the account, and the paper tests nothing about internal
representations.

**[LIT-tmpkekwi](../literature.d/LIT-tmpkekwi.md)** carries the keyword "dynamic-tokenization" for a
vocabulary grown during pretraining. The two uses of the phrase differ:
there the vocabulary changes over training and is fixed per input; here
it changes per input and the model is fixed.

## Limitations

- One seed for every setting, and no variance reported
- XLM-R size not stated; the encoder comparison varies adapter rank with
  the treatment
- The decoder results at intermediate reductions exist only as plots
- No timing: speed is a FLOP estimate, and the per-batch merge cost is
  described rather than measured
- Merges depend on the batch, so the same input can be segmented
  differently next to different neighbours; the decoders ran at batch
  size 1, where this does not arise, and the effect is not studied
- Generation is handled only by a fixed 1M English vocabulary, which is
  not dynamic, and it loses 0.8 on MT-Bench against the original with
  the same sampling settings
- §5.2 says the gap "could potentially be minimized" by n-shot transfer;
  not tried
- Figure 2b's hypernetwork curve starts near 82.5 on English at 0%,
  while Table 2 reports 84.1 for the same setting. The paper does not
  explain the difference
- Of this note: plotted values were read by eye

## Open questions

- How much of the 4-point MMLU loss at zero merges survives a few
  thousand steps of n-shot transfer, and does the compression cost then
  look like the encoder's 2 points?
- What is the end-to-end prefill latency, with per-batch merging and the
  hypernetwork in the loop, at realistic batch sizes?
- Does the cross-lingual accuracy gap widen or narrow with a
  multilingual adapter, rather than one trained on English only?
- At what model scale does a hypernetwork-embedded token cost nothing? No
  size other than 7B was run for decoders
