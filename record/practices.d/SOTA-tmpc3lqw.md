---
status: Proposed
promote_when: >-
  A group other than Minixhofer, Vulić and colleagues training such a
  hypernetwork for a decoder of its own choosing and reporting, at no further
  training, downstream scores against the original tokenizer and against a
  heuristic initialization (FOCUS or the mean of pieces), with more than one
  run per arm; or a comparison, at equal further training, with the record's
  other frozen-model route (SOTA-247). What would not satisfy it: another
  paper by the same group reusing the released hypernetworks, which is
  adoption of the tool, or a result measured only on an encoder, where the
  heuristics already come within four points.
consensus: unreplicated
consensus_note: >-
  One group. Both papers that run a hypernetwork for tokenizer transfer
  (LIT-tmph0tqc, LIT-tmpp6nq0) share Vulić and Minixhofer as authors, and the
  second reuses the first's released hypernetworks. Every comparison is one
  run. Nobody in the record has disagreed, and nobody else has tried it.
title: 'When a trained model must take a new tokenizer with little or no further training, predict the new embeddings with a hypernetwork trained for that model, not with a mean-of-pieces or similarity heuristic'
version: 1
tags:
- representation-and-encoding
- adaptation-and-tuning
date: '2026-12-10'
source:
# LIT-tmph0tqc (ZeTT) holds the controlled comparisons against FOCUS, FVT and
# OFA at no further training, on an encoder and a 7B decoder, and the
# 800M-token continued-training arms.
# LIT-tmpp6nq0 (dynamic tokenization) reuses ZeTT's hypernetworks and
# compares them with the mean of pieces (FVT) for merged tokens, on an
# encoder and on a frozen Mistral-7B: a second set of tokenizers, the same
# group.
- LIT-tmph0tqc
- LIT-tmpp6nq0
introduced_by:
# ZeTT (May 2024) first states it. Earlier hypernetworks for embeddings
# (MIMICK, Schick and Schütze) predicted rare-word vectors, not a whole
# vocabulary for a trained model, and are not in the record.
- LIT-tmph0tqc
implementations:
- github.com/DariusFeher/dynamic-tokenization
summary: >-
  When the vocabulary has to change and there is little or no budget to
  train afterwards, train once, per base model, a small network that composes
  each new token's embedding from the old embeddings of its pieces, over many
  randomly sampled tokenizers ([LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md)). With no training, Mistral-7B moved
  to GPT-2's tokenizer averaged 73.0 on five English tasks against 55.6 for
  FOCUS and 76.9 for the original; XLM-R kept 71.2 XNLI against 68.6, 68.4 and
  72.6. Expect a decoder still to lose several points on MMLU and on code.
  The hypernetwork costs about 3.1B tokens of training per base model. One
  group, single runs.
extended_by:
- SOTA-tmpxzxqo
---
<!-- inactive-ok-file: SOTA-247, SOTA-tmp9sqkn — Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpc3lqw: When a trained model must take a new tokenizer with little or no further training, predict the new embeddings with a hypernetwork trained for that model, not with a mean-of-pieces or similarity heuristic

## What to do

When a trained model needs a different tokenizer, and you cannot afford to
train it for billions of tokens afterwards:

1. **Train a hypernetwork once for the base model.** It takes a new token,
   splits it with the model's *original* tokenizer, looks up the original
   embeddings of the pieces, and composes them through a few Transformer
   layers into the new token's input embedding and, for an untied model, its
   output embedding. Train it through the frozen model's own language-model
   loss, with a fresh tokenizer sampled at every step, so that it learns a
   composition rather than a table for one vocabulary. [LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md)
   samples 32,768-token UnigramLM vocabularies from substring frequencies
   plus log-normal noise, warms the network up by reconstructing the
   original embeddings, and keeps tokens shared with the old vocabulary near
   their old rows with an auxiliary loss.
2. **For each new tokenizer, run it once** to produce the embedding matrix.
3. **Train briefly if the remaining gap matters**, letting the hypernetwork
   and the model train together.
4. **Expect a decoder to lose ground on knowledge and code** even so, and
   check the tasks you care about against the original tokenizer before
   switching.

## Why

**With no training, it beats every heuristic tested, by a wide margin on
decoders.** [LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md) moved Mistral-7B to GPT-2's tokenizer with no
data for the new tokenizer: the five-task English average (PiQA, HellaSwag,
ARC-easy, BoolQ, MMLU) was 73.0 with the hypernetwork, 55.6 with FOCUS and
76.9 for the original (Table 2). Moved to StarCoder's tokenizer, HumanEvalPack
pass@1 averaged 23.2 against FOCUS's 13.3 and the original's 28.1, and FOCUS
scored 0.0 on Python. On XLM-R with 50k language-specific tokenizers, XNLI
over 13 languages averaged 71.2, against 68.6 for FOCUS, 68.4 for FVT (the
mean of the pieces), 64.1 for OFA and 72.6 for the original (Table 1). On
TinyLlama-1.1B the English average was 52.8 against 54.0 (Appendix H).
Single runs throughout; the decoder margins over FOCUS, 13–21 points, are far
outside any plausible seed noise, and the encoder margin of 2.6 is not.

**The same hypernetworks beat the mean of pieces on a second set of
tokenizers.** [LIT-tmpp6nq0](../literature.d/LIT-tmpp6nq0.md) merged frequent subwords per batch up to word
boundaries and embedded the merged tokens either with ZeTT's hypernetwork or
with FVT's mean. At word level on XLM-R, with the same task adapter, XNLI was
71.1 against 68.2 and UNER 74.6 against 56.3 (Tables 2, 3), and FVT fell
steeply past about 30% of the word-level reduction on every curve. On a frozen
Mistral-7B, FVT fell below the hypernetwork by 30% and reached about 37 MMLU at
word level against about 48 (Figure 4a, read from the plot). It is the same
group and the same networks, so it widens the range of tokenizers, not the
range of groups.

**A short run on top keeps the lead.** In [LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md)'s Table 2, 819M
tokens of continued training brought the hypernetwork's English average to
74.9 and code to 27.6 pass@1, where FOCUS with the same training reached 68.7
and 22.6, and the original tokenizer with the same training 76.8 and 26.7.
Each arm's learning rate was the best of five, on data the paper does not
name.

## Conditions

**It does not come close on knowledge or code with a decoder.** Zero-shot,
Mistral-7B's MMLU fell from 59.6 to 53.0, Python pass@1 from 29.3 to 18.9,
and translated MMLU by 8–15 points in five languages ([LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md), Tables
2, 4). After 800M tokens MMLU was still 54.4. The abstract's "comes close"
holds for XLM-R (−1.4) and not for the decoder. On a frozen Mistral-7B the
hypernetwork's input embeddings alone, with no change of segmentation, cost
about 4 MMLU points ([LIT-tmpp6nq0](../literature.d/LIT-tmpp6nq0.md), Figure 4a, read from the plot).

**The hypernetwork is not free.** About 3.1B token positions of training,
three days on a TPU v4-32 for Mistral-7B, and a network of 678M parameters,
9% of the model. The paper's "<1B tokens" of continued training is on top of
that. It is paid once per base model and reused for every tokenizer after.
If one new tokenizer and billions of tokens of training are in prospect,
[SOTA-tmpbut5w](SOTA-tmpbut5w.md)'s heuristics need no trained component and the record has no
comparison saying the hypernetwork is worth its cost there.

**Fine-tuned variants can reuse the base model's hypernetwork, at a cost.**
The hypernetwork trained for base Mistral-7B, applied to
Mistral-7B-Instruct-v0.1, scored 6.56 on MT-Bench against the instruct
model's 7.33 (FOCUS 5.03), one model pair, one gpt-3.5-turbo judge
([LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md), Table 5). It rests on fine-tuning moving the embeddings
little, 98.6% cosine here.

**No comparison with the read-out route.** [SOTA-247](SOTA-247.md) adds whole words to a
frozen Llama2-7B by reading their embedding out of the model's hidden states.
Both build a new token's embedding from the model's own representation of its
pieces, one from a hidden layer and one through a trained composer, and no
paper runs the two against each other. For adding a few words to a frozen
model, which applies is not settled.

**Speed is not measured.** The ">16% faster" for 14% shorter sequences is
computed as 1/(1−0.14) ([LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md), footnote 11). Whether a tokenizer
swap pays is a separate question; see [SOTA-tmp9sqkn](SOTA-tmp9sqkn.md).

**Scope.** Three model sizes in two families (XLM-R, Mistral-7B, TinyLlama),
languages without spaces between words excluded, and every comparison one
run. Its target vocabulary sweep (30k to 100k on XNLI) found the deficit
growing slightly with size, about 1.2 to 1.8 points, read from a plot.

## Source

Minixhofer, Ponti and Vulić (2024), [LIT-tmph0tqc](../literature.d/LIT-tmph0tqc.md), read as [NOTE-tmpjemuv](../notes.d/NOTE-tmpjemuv.md).
Feher, Vulić and Minixhofer (2024), [LIT-tmpp6nq0](../literature.d/LIT-tmpp6nq0.md), read as [NOTE-tmpbj9ku](../notes.d/NOTE-tmpbj9ku.md).

## Known implementations

- github.com/DariusFeher/dynamic-tokenization (reuses the ZeTT hypernetworks)
