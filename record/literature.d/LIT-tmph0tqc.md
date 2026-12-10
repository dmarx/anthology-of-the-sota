---
status: Active
title: 'Zero-Shot Tokenizer Transfer'
version: 1
tags:
- representation-and-encoding
- adaptation-and-tuning
- inference-optimization
date: '2026-12-09'
published: '2024-05-13'
arxiv: '2405.07883'
first_author: 'Minixhofer'
keywords:
- 'zero-shot-tokenizer-transfer'
- 'hypernetwork'
- 'embedding-initialization'
- 'tokenizer-transfer'
- 'unigramlm'
- 'focus'
- 'cross-lingual-transfer'
- 'mistral-7b'
- 'xlm-r'
implementations: []
summary: >-
  Minixhofer, Ponti and Vulić (2024), [ARXIV-2405.07883](https://arxiv.org/abs/2405.07883), NeurIPS 2024. A
  3-layer hypernetwork, trained once per base model on randomly sampled
  UnigramLM tokenizers, composes each new token's embedding from the old
  embeddings of its pieces, so the model can be given a new tokenizer with
  no data for it. Zero-shot on Mistral-7B to the GPT-2 tokenizer: five-task
  average 73.0 against the original's 76.9 and FOCUS's 55.6. To the StarCoder
  tokenizer: HumanEvalPack pass@1 23.2 against 28.1. 800M tokens of
  continued training bring these to 74.9 and 27.6. The "<1B tokens" excludes
  the hypernetwork's own training, about 3.1B tokens and three days on a
  TPU v4-32. Single runs, and the inference speedups are computed from
  sequence length, not timed.
compared_against:
- LIT-tmpoinog
---
<!-- inactive-ok-file: SOTA-247, SOTA-469, SOTA-tmpc3lqw — Proposed; cited as related work, its status noted where it bears -->

# LIT-tmph0tqc: Zero-Shot Tokenizer Transfer

Benjamin Minixhofer, Edoardo M. Ponti and Ivan Vulić (2024), Cambridge and
Edinburgh, [ARXIV-2405.07883](https://arxiv.org/abs/2405.07883), submitted 13 May 2024. NeurIPS 2024. The
record read arXiv v2 (28 October 2025). The text gives no code address.
Read in full: [NOTE-tmpjemuv](../notes.d/NOTE-tmpjemuv.md).

## Key takeaways

- **The problem** (§1): give a trained model a different tokenizer
  without any data for it, and keep its performance. The authors call
  the trained-for version n-shot tokenizer transfer and this one
  zero-shot (ZeTT). The hard part is the embedding matrix for the new
  vocabulary
- **The method** (§3): a hypernetwork H that takes each new token,
  splits it with the *old* tokenizer, looks up the old embeddings of the
  pieces, and runs them through 3 bidirectional Transformer layers with
  separate heads for the input and the output embedding. It is trained
  through the frozen model's language-modelling loss, with a fresh
  32,768-token UnigramLM tokenizer sampled every step from substring
  frequencies plus log-normal noise. A MIMICK-style warm-up (10k steps)
  first teaches H to reproduce the original embeddings. An auxiliary loss
  (α = 0.5) then keeps tokens shared with the old vocabulary near their
  old embeddings. 200k steps at batch 128 and length 128. The 190k steps
  after warm-up see about 3.1B token positions, by the record's
  arithmetic. For Mistral-7B, H has 678M
  parameters, 9% of the model (Table 14)
- **Encoder, zero-shot** (Table 1): XLM-R with 50k language-specific
  tokenizers, XNLI adapters reused unchanged, 13 languages. Average 71.2
  against the original 72.6. FOCUS scores 68.6 and FVT, which initializes
  each new token as the mean of its pieces, 68.4. Sequences are 14%
  shorter. The ">16% faster" is computed as 1/(1−0.14), not measured
- **Decoder, zero-shot** (Table 2): Mistral-7B to GPT-2's tokenizer on
  PiQA, HellaSwag, ARC-easy, BoolQ and MMLU, average 73.0 against 76.9
  original and 55.6 FOCUS. MMLU 53.0 against 59.6. To StarCoder's
  tokenizer on HumanEvalPack, pass@1 averages 23.2 against 28.1, and
  Python 18.9 against 29.3. FOCUS gets 0.0 on Python
- **n-shot** (Table 2): 50k steps of continued training at batch 32 and
  length 512, 819.2M tokens. Natural language 74.9 against 76.9, MMLU
  54.4. Code 27.6 against 28.1. FOCUS with the same training reaches
  68.7 and 22.6. The original tokenizer with the same training
  (original@800M) gets 76.8 and 26.7, so the continued-training data
  itself costs something. Each arm's learning rate was picked from five
  values "to maximize performance" (Appendix D)
- **Multilingual decoder, zero-shot** (Tables 3 and 4): Mistral-7B on
  XCOPA, 57.1 against the original's 54.6 with sequences 54% shorter. The
  standard errors are 2.1–2.3 points, and several languages are near
  chance. On translated MMLU the hypernetwork loses 8 to 15 points (German
  43.7 against 51.6, Russian 35.1 against 49.9). FOCUS is at chance
  there, about 26
- **Fine-tuned models** (§4.3, Table 5): the hypernetwork trained for base
  Mistral-7B is applied to Mistral-7B-Instruct-v0.1. MT-Bench with a
  gpt-3.5-turbo judge: 6.56 zero-shot against 7.33, and 6.82 after n-shot
  training merged by task arithmetic at λ = 0.5, the best of four λ. The
  instruct model's embeddings have cosine 98.6% to the base model's
- **Smaller model** (Appendix H, Table 10): TinyLlama-1.1B, zero-shot 52.8
  against 54.0 on natural language and 5.0 against 7.5 on code. n-shot
  56.3 and 9.0, against original@800M's 57.5 and 9.0
- **The hypernetwork's own embeddings beat the original ones on the
  original tokenizer**: GPT-2 at 0.919 bits per character against 0.930
  (Table 13). Under a frequency-scored UnigramLM tokenization of the same
  vocabulary, the original GPT-2 embeddings degrade to 1.005 and the
  predicted ones to 0.964. The paper reads this as evidence against
  copying an overlapping token's old embedding unchanged (§5)
- **Tied against untied** (Appendix B, Figure 3): with the hypernetwork
  given separate input and output heads on GPT-2, it diverges at about
  22k steps without the auxiliary loss. Tied, it trains with or without.
  This is about training the hypernetwork, not about the language model
- **Target vocabulary size** (Appendix E, Figure 4): on XNLI at 30k, 50k
  and 100k target tokens the hypernetwork's deficit grows from about 1.2
  to about 1.8 points, and FOCUS's from about 3.4 to about 4.3. The
  record read these off the plot

## Standing in the anthology

**Filed as the record's reference for replacing a trained model's
tokenizer, and as its only comparison of several embedding-initialization
heuristics on one model.** Before it, the record's only method for changing
a frozen model's vocabulary was Kaplan et al.'s detokenization read-out
([LIT-412](LIT-412.md), [SOTA-247](../practices.d/SOTA-247.md)). That method adds whole words to a vocabulary. This
paper replaces the whole vocabulary. They are rival answers to one
question: how to give a new token an embedding the frozen network can use.
Both build it from the model's own representation of the token's pieces.
[LIT-412](LIT-412.md) reads it from a hidden layer, and this paper trains a separate
composer. No paper in the record compares the two.

**What the abstract compresses** ([DP-010](../../docs/design-principles.md#dp-10)). "Comes close to the original
models' performance in cross-lingual and coding tasks" holds for XLM-R
on XNLI (−1.4 points) and not for Mistral-7B on code (−4.9 pass@1 points,
−10.4 on Python) or on translated MMLU (−8 to −15). The introduction says
code correctness is preserved "to approx. 3%", which no table shows. The
"less than 1B tokens" of continued training is on top of a hypernetwork
trained on about 3.1B, three days on a TPU v4-32. The gap it closes is
closed on code and on four of the five English tasks, not on MMLU (54.4
against 59.6). Every comparison is one run, and no speedup is timed.

**What it does not bear on.** Its footnote 2 says sharing input and output
embeddings "has been shown to be problematic", citing Chung et al.
([LIT-870](LIT-870.md)). What that paper measured was a 0.4-point gain from untying
in a multilingual encoder. ZeTT itself measures tying only as a property of
the hypernetwork's training (Appendix B). It says nothing about whether a
language model should tie ([SOTA-469](../practices.d/SOTA-469.md)). Nor does it say anything about
choosing a vocabulary size to train with. Its one vocabulary-size sweep is
over target tokenizers for a model already trained.

FOCUS ([LIT-tmpoinog](LIT-tmpoinog.md)) is one of its baselines: with no further training it scores 55.6 against the hypernetwork's 73.0 on Mistral-7B's English average, and 68.6 against 71.2 on XLM-R XNLI.

[SOTA-tmpbut5w](../practices.d/SOTA-tmpbut5w.md) takes from it the record's only comparison of FVT with FOCUS (zero-shot, 68.4 against 68.6), and the 7B decoder result that a heuristic start plus 800M tokens stays 8 points behind the original tokenizer.

[SOTA-tmpc3lqw](../practices.d/SOTA-tmpc3lqw.md) is drawn from it: its zero-shot comparisons against FOCUS, FVT and OFA on XLM-R and Mistral-7B are that practice's primary evidence, and its losses on MMLU, code and translated MMLU are the conditions it carries.
