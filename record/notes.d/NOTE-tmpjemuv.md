---
status: Read
paper: LIT-tmph0tqc
title: 'Zero-Shot Tokenizer Transfer'
version: 1
date: '2026-12-09'
summary: >-
  A 3-layer hypernetwork composes a new token's input and output embeddings
  from the old embeddings of its pieces, trained once per model on randomly
  sampled UnigramLM tokenizers. Zero-shot it keeps XLM-R within 1.4 XNLI
  points and Mistral-7B within 3.9 points on five English tasks, against
  FOCUS's 21.3, but loses 4.9 pass@1 points on code and 8–15 on translated
  MMLU. 800M tokens of continued training close code and most of English,
  not MMLU. Single runs. The hypernetwork itself costs about 3.1B tokens,
  and every speedup is computed from sequence length. Read in full at
  arXiv v2, appendix included.
---
<!-- inactive-ok-file: SOTA-247, SOTA-294, SOTA-tmp2dktx, SOTA-tmp7yl0w, SOTA-tmpcglct, SOTA-tmpduqvi — Proposed; cited as related work, its status noted where it bears -->

# NOTE-tmpjemuv: Zero-Shot Tokenizer Transfer

Read in full from the arXiv v2 PDF (28 October 2025) as extracted text:
seven sections, references and Appendices A–K. The paper appeared at
NeurIPS 2024, and that version was not compared against v2. Figures 3, 4
and 5 were looked at as rendered pages, and their values below are read
off the plots. Figure 6, the token-occurrence histograms, was not
inspected.

## Contribution

A way to give a trained language model a new tokenizer with no training
data for that tokenizer. Earlier methods (FVT, WECHSEL, OFA, FOCUS)
initialize the new embedding matrix by a heuristic and then continue
training. Used with no training they lose a lot on a decoder: FOCUS takes
Mistral-7B from 76.9 to 55.6 on five English tasks. ZeTT trains a
hypernetwork once per base model, over a wide distribution of tokenizers,
and then produces embeddings for any new tokenizer in one forward pass.

## Key insight

**Train a composer over many tokenizers, not an embedding for one.** A
new token's embedding is predicted from the old model's embeddings of the
pieces the old tokenizer splits it into. A small Transformer reads those
pieces and is trained through the frozen model's own loss. Because the
tokenizer it is trained on changes every step, it learns a composition
that works for vocabularies it has never seen, rather than a table for
one vocabulary. The tokenization function is deliberately not an input:
one embedding per token has to serve every way of segmenting text into
that vocabulary.

## Assumptions

- The base model is frozen during hypernetwork training. Only H and the
  embeddings of a few hundred extra byte tokens are trained (§3.2,
  Table 12)
- Tokenizers are sampled as UnigramLM over substrings of a rolling queue
  of texts, top 32,768 by frequency plus Gaussian noise whose scale z is
  log-normal (µ = ln 10⁻⁵, σ = 4). The texts in each batch are drawn from
  the same queue, so the tokenizer and the batch are dependent (§3.1)
- Any tokenizer can be approximated as a byte-level UnigramLM. The paper
  checks this: unigramifying preserves 99.4–99.8% of pretoken
  segmentations, and Mistral-7B's bits per character moves from 0.675 to
  0.678 (Table 12)
- Fixed pretokenization: a GPT-2-style regular expression, a prefix space
  only if the original used one, and whitespace tokens up to 16
  characters (Appendix I). Languages without spaces between words were
  excluded (footnote 6)
- Training data: English MADLAD-400 and StarCoder code at 7:3, or 26
  XGLM languages for the multilingual hypernetwork. Evaluation tasks are
  English, code and XNLI, XCOPA and machine-translated MMLU (§4.1)
- Every comparison is one run. No seeds or error bars are reported,
  except binomial standard errors of 2.1–2.3 on XCOPA

## Key results

- **XLM-R, zero-shot** (Table 1): XNLI averaged over 13 languages, 50k
  language-specific SentencePiece tokenizers, English-trained task
  adapters reused. Original 72.6, ours 71.2, FOCUS 68.6, FVT 68.4, OFA
  64.1, lexical copy 63.3. Worst language −3 points (Turkish), best +1
  (Vietnamese). Sequences 14% shorter
- **Mistral-7B, zero-shot** (Table 2): to GPT-2's tokenizer, average 73.0
  against 76.9 original and 55.6 FOCUS. PiQA 79.7 / 80.7, HellaSwag 77.5 /
  81.0, ARC-easy 73.0 / 79.5, BoolQ 81.9 / 83.6, MMLU 53.0 / 59.6. To
  StarCoder's tokenizer, HumanEvalPack pass@1 average 23.2 against 28.1
  (FOCUS 13.3), Python 18.9 against 29.3
- **Mistral-7B, n-shot** (Table 2): 819.2M tokens, Flan v2 plus StarCoder.
  English 74.9 (MMLU 54.4), code 27.6. FOCUS@800M 68.7 and 22.6.
  original@800M 76.8 and 26.7. On Go, 25.0 against the original's 20.1
- **Mistral-7B, multilingual** (Tables 3 and 4): XCOPA 57.1 against 54.6
  at 54% shorter sequences. Translated MMLU, 5-shot: German 43.7 / 51.6,
  Spanish 45.9 / 53.6, French 44.8 / 53.6, Italian 42.7 / 52.5, Russian
  35.1 / 49.9. FOCUS 25.8–27.4
- **Unseen languages** (Table 6, XLM-R): Farsi 66.4 / 72.4, Dutch 77.8 /
  76.6, Aymara 42.9 / 40.0, Guarani 42.2 / 42.4. Up to 40% of the tokens
  used were never seen in hypernetwork training. Aymara and Guarani are
  near the three-class chance level of 33.3 for every method
- **Word-level target** (Table 7): Mistral-7B given a word-level vocabulary
  of about 100k words, built from the evaluation corpora themselves.
  Average 71.6 against 73.0 for GPT-2's tokenizer, at 15.3% shorter
  sequences
- **Fine-tuned model** (Table 5): Mistral-7B-Instruct-v0.1 with the base
  model's hypernetwork, MT-Bench 6.56 zero-shot against 7.33, FOCUS 5.03.
  n-shot with task arithmetic: 6.59, 6.75, 6.82 and 6.77 at λ = 0, 0.3,
  0.5, 0.7. The instruct model with the base model's own embeddings
  scores 7.48, above the original
- **Amortization** (Table 13): GPT-2's vocabulary under GPT-2's
  tokenization, original embeddings 0.930 bits per character, predicted
  0.919. Under a frequency-scored UnigramLM tokenization, 1.005 against
  0.964. Removing the noise from tokenizer sampling gives 0.925 and 0.978
- **Auxiliary loss and tying** (Appendix B, Figure 3): GPT-2 with the
  hypernetwork's input and output heads separated diverges at about 22k
  steps without the auxiliary loss. With it, the untied arm ends below
  the tied one by the plot, about 3.70 against 3.78 at 50k steps
- **Inter-token attention** (Appendix C, Table 8): letting H see the
  tokenization function lowers bits per byte on sampled tokenizers, 1.157
  to 1.118, and does not help on GPT-NeoX (0.902 to 0.904) or an English
  UnigramLM (1.054 to 1.103)
- **Overlap** (Appendix F, Figure 5): the XNLI deficit correlates with the
  probability that a target token exists in the source vocabulary, r² =
  0.26 for the hypernetwork against 0.58 for FOCUS
- **Cost** (§5, Table 14): hypernetwork 21M parameters for GPT-2, 170M for
  TinyLlama, 678M for Mistral-7B. In continued training with k = 32,768
  token embeddings predicted per batch, 252T + 30T FLOPs, a 12% overhead.
  Training H took three days on a TPU v4-32 for Mistral-7B and one day on
  a TPU v3-8 for XLM-R (footnote 10)

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | A hypernetwork trained over sampled tokenizers transfers a model zero-shot to a new tokenizer far better than FOCUS, FVT or OFA | strong | Tables 1–4, 6, 7, 10: every comparison, two model families, three model sizes. Single runs, but the margins on decoders are 13–21 points |
| C2 | Zero-shot transfer comes close to the original model | moderate on XLM-R, weak on decoders | −1.4 on XNLI. −3.9 on English, −4.9 on code, −8 to −15 on translated MMLU for Mistral-7B |
| C3 | Fewer than 1B tokens of continued training close the remaining gap | moderate | Table 2: closed on code and on four of five English tasks, not on MMLU. Learning rate chosen per arm "to maximize performance". Not run for the multilingual tokenizers |
| C4 | A hypernetwork trained for a base model works for its fine-tuned variants | moderate | Table 5 and Table 11: two instruct models, MT-Bench with one LLM judge, zero-shot −0.77 on Mistral. Rests on embeddings changing little under fine-tuning (98.6% cosine) |
| C5 | Shorter sequences make inference more than 16% faster | unsupported as measured | Footnote 11 computes it as 1/(1−0.14). No timing anywhere, and the hypernetwork's one-time cost is not in it |
| C6 | Copying an overlapping token's old embedding is not necessarily its best initialization | weak | Table 13: one model, GPT-2, bits per character only. The predicted embeddings were trained on MADLAD-400, the evaluation distribution, and GPT-2's on WebText |
| C7 | The auxiliary loss is needed for untied models | weak | Figure 3: one manually untied GPT-2, one run per arm |
| C8 | The hypernetwork is robust to target vocabulary size | weak | Figure 4: XNLI at three sizes, about 0.6 points of extra loss from 30k to 100k |

## Method

**Hypernetwork training** (Algorithm 1). Each step: push the batch's m
texts into a queue of n texts and drop the oldest m; count all substrings
up to length l within pretokens; add Gaussian noise of scale z ∼
Lognormal(µ, σ²) to the normalized frequencies; keep the top k = 32,768 as
the vocabulary and use the noisy scores as UnigramLM log-probabilities;
tokenize the batch with this tokenizer, embed it with H's predictions, and
backpropagate the frozen model's loss into H. Loss = LM loss + 0.5 × mean
squared distance from the original embedding, over tokens the sampled and
original vocabularies share.

**Architecture** (§3.2, Table 9). For each target token: decompose it
with the original tokenizer (up to 7 pieces, 15 multilingual), look up
the original embeddings, run a 3-layer RoBERTa-style Transformer at width
d_model and FFN 2·d_model, and read the input and output embeddings off
two heads. A learnable language embedding is appended in the multilingual
case.

**Continued training** (§4.1). The whole model and H train together. H
predicts only 16,384 tokens per batch: those in the batch plus a uniform
sample of the rest, and the softmax runs over that subset only. The
zero-shot predictions replace the original embeddings as the target of
the auxiliary loss.

**Unigramifying** (Appendix A). Fit UnigramLM scores to reproduce a given
tokenizer's segmentations of the top 1M pretokens by solving a hinge-loss
linear program with CPLEX.

## Concepts

- **Zero-shot tokenizer transfer** — giving a trained model a new tokenizer
  without training on any text tokenized by it. n-shot transfer is the
  same with some continued training
- **Amortizing over the tokenization function** — predicting one
  embedding per vocabulary item, independent of which segmentation
  algorithm uses that vocabulary
- **p(overlap)** — the probability that a token drawn from text tokenized
  by the target tokenizer is in the source vocabulary. Frequency-weighted
  overlap, as opposed to the fraction of vocabulary shared
- **Unigramifying** — converting any tokenizer into an approximately
  equivalent UnigramLM tokenizer

## Connections

The baselines are heuristic initializations: FVT (Gee et al. 2022) averages
the embeddings of a token's pieces, and WECHSEL (Minixhofer et al. 2022,
the first author's own), OFA and FOCUS weight existing embeddings by
similarity in an auxiliary embedding space. None are in the record. The
hypernetwork follows MIMICK and Schick and Schütze's rare-word models,
which predicted embeddings for out-of-vocabulary words. The record's
nearest relative is [LIT-412](../literature.d/LIT-412.md), which adds multi-token words to a frozen
Llama2-7B by reading their representation out of a hidden layer
([SOTA-247](../practices.d/SOTA-247.md)), on the detokenization account in [THEORY-021](../theory.d/THEORY-021.md). ZeTT's composer is
a learned, external version of the same operation. Its finding that three
layers suffice for any base model is consistent with that account, and
does not test it. Fine-tuned variants are handled with task arithmetic,
not in the record. RoBERTa ([LIT-671](../literature.d/LIT-671.md)) is the hypernetwork's architecture.
Retrofitting language models with dynamic tokenization (arXiv
2411.18553), filed alongside this paper, builds on its hypernetwork.

## Recommendations

- **R1** — To move a trained model to a different tokenizer, predict the
  new embeddings with a hypernetwork trained over many sampled tokenizers
  rather than initializing them by FOCUS-style or mean-of-pieces
  heuristics, then continue training briefly if the zero-shot gap matters.
  *Topic:* representation-and-encoding. *Status:* experimental.
  *Strength:* moderate (C1, C3)
- **R2** — If transferring with no training at all, expect a decoder to
  lose several points on knowledge-heavy tasks such as MMLU and on code,
  and an encoder to lose about one. *Strength:* moderate (C2)
- **R3** — Report the speedup of a tokenizer swap as measured latency or
  throughput, and include the one-time cost of producing the embeddings.
  *Strength:* not from this paper. It is what C5 lacks

## Bearing on the record

**[SOTA-247](../practices.d/SOTA-247.md)** is the record's only practice for changing a frozen model's
vocabulary, and this paper is a rival approach, not evidence for it.
[SOTA-247](../practices.d/SOTA-247.md) adds whole words from the model's own hidden representation and
trains two d × d matrices on 20M tokens. ZeTT replaces the whole
vocabulary with a hypernetwork that costs about 3.1B tokens of training
once per base model. Neither paper compares against the other, and
nothing here meets [SOTA-247](../practices.d/SOTA-247.md)'s `promote_when`. One sentence in its consensus
note needs a qualifier. It says mean-embedding initialization "degrades the
model". Table 1 here has FVT, the same mean of the pieces, within 4.2 XNLI
points of the original on XLM-R and level with FOCUS. On Mistral-7B
(Table 2) only FOCUS was run among the heuristics.

**[SOTA-007](../practices.d/SOTA-007.md)** says the tokenizer "cannot be revised without retraining" and
that "no amount of later training recovers" a tokenizer's inefficiency on
an under-represented domain. This paper contradicts the second half. On
Mistral-7B, the StarCoder tokenizer uses about 10% fewer tokens on code,
and 800M tokens of continued training with it reach 27.6 pass@1 against
28.1 for the original tokenizer and 26.7 for the original tokenizer
trained on the same 800M tokens. The first half stands if "retraining"
includes a hypernetwork trained on about 3.1B tokens plus continued
training. That is a revision, not a retraining from scratch, though
Mistral-7B's pretraining token count is not public, so the ratio cannot
be given. It is one model and one run.

**[SOTA-tmpcglct](../practices.d/SOTA-tmpcglct.md)** (tying) is not moved. ZeTT predicts separate input and
output embeddings because Mistral-7B is untied. Its only tied-against-untied
comparison (Appendix B) is about whether the hypernetwork trains stably.
Untying needed the auxiliary loss there, and with the loss the untied arm
ended at slightly lower loss. That is one GPT-2 run per arm and says
nothing about whether a language model should tie. Footnote 2 says tying
"has been shown to be problematic", citing Chung et al. ([LIT-tmpdm53d](../literature.d/LIT-tmpdm53d.md)).
That paper found a 0.4-point gain from untying in a multilingual encoder.
The footnote is a citable sentence that outruns its source ([DP-010](../../docs/design-principles.md#dp-10)), and
"many recent LLMs separate them" is adoption ([DP-005](../../docs/design-principles.md#dp-5)).

**[SOTA-tmp7yl0w](../practices.d/SOTA-tmp7yl0w.md)** (bits per byte across tokenizers) is relevant to
Table 13, which compares bits per character across tokenization functions
over one vocabulary. With V fixed the untrained baseline differs only by
tokens per byte, so the record should read the 0.930 → 1.005 degradation
as partly a shift in that baseline. The comparison between the original
and predicted embeddings at a fixed tokenizer is unaffected.

**[SOTA-294](../practices.d/SOTA-294.md), [SOTA-tmp2dktx](../practices.d/SOTA-tmp2dktx.md), [SOTA-tmpduqvi](../practices.d/SOTA-tmpduqvi.md)** (vocabulary size and
compression for training) are not moved. This paper chooses no vocabulary
size to train with. Its Figure 4 varies only the target tokenizer of an
already trained XLM-R, 30k to 100k, and the deficit grows slightly with
size. The 10% shorter code and 14% shorter multilingual sequences are the
efficiency case [SOTA-007](../practices.d/SOTA-007.md)'s last section describes, now recoverable after
training.

**[THEORY-021](../theory.d/THEORY-021.md)** gains nothing direct. A 3-layer composer over piece
embeddings is enough to produce embeddings the frozen model accepts. That
fits the claim that a model composes words from pieces early, and probes
nothing inside the model.

## Limitations

- Single runs throughout. The XCOPA gain of 2.5 points is about one
  standard error per language
- Continued-training learning rates were picked per arm from five values
  "to maximize performance". The text does not say on what data, so the
  n-shot numbers may be tuned on the evaluation
- The word-level vocabulary in Table 7 was built from the evaluation
  corpora, so every evaluated word is a single token by construction
- MT-Bench is judged once by gpt-3.5-turbo, and λ is the best of four on
  the same evaluation
- No latency, throughput or memory measurement, and the hypernetwork's
  training cost is excluded from the "<1B tokens"
- The authors' own limitation (§7): a hypernetwork has to be trained per
  base model, which they say "may not be feasible for many LLM
  practitioners"
- Of this note: Figure 6 was not inspected, and the Figure 3–5 values are
  read off rendered plots. The NeurIPS version was not compared with v2

## Open questions

- How does ZeTT compare with [SOTA-247](../practices.d/SOTA-247.md)'s hidden-layer read-out when only a
  few words are added to a model's vocabulary?
- What latency and throughput does a 14% shorter sequence buy once the
  larger output softmax and the hypernetwork's one-time cost are counted?
- Does the MMLU gap close with more continued training, or is knowledge
  tied to the original embeddings in a way the composer cannot recover?
- Why does the instruct model score higher with the base model's
  embeddings (7.48 against 7.33), and does that survive more than one
  judge?
