---
status: Active
title: 'Tokenization Is More Than Compression'
version: 1
tags:
- representation-and-encoding
- analysis-and-evaluation
- signal-structure
date: '2026-12-09'
published: '2024-02-28'
arxiv: '2402.18376'
first_author: 'Schmidt'
keywords:
- 'pathpiece'
- 'corpus-token-count'
- 'compression-hypothesis'
- 'pre-tokenization'
- 'vocabulary-construction'
- 'segmentation'
- 'bpe'
- 'unigram'
- 'wordpiece'
- 'sage'
- 'renyi-efficiency'
- 'vocabulary-size'
implementations:
- github.com/kensho-technologies/pathpiece
compared_against:
- LIT-003
summary: >-
  Schmidt et al. (EMNLP 2024), [ARXIV-2402.18376](https://arxiv.org/abs/2402.18376). 18 tokenizer variants, each
  trained into a 350M MPT model at vocabularies of 32,768, 40,960 and
  49,152 for about 200B Pile tokens, one run per cell, scored on ten 5-shot
  multiple-choice tasks (random 32%). Variants change the vocabulary
  algorithm, its initial vocabulary, pre-tokenization and segmentation, and
  compression moves as a consequence. Corpus token count correlates with
  accuracy at r = 0.241 over the 54 models, so less compression went with
  slightly higher accuracy. The best five, BPE among them, span 48.8 to 49.4 and
  are not separable. At a fixed vocabulary the fewest-token segmentation
  cut tokens about 1% and lost 2.5 points on BPE's vocabulary and 5.4 on
  Unigram's. Vocabulary size over a 1.5× range changed little.
---
<!-- inactive-ok-file: SOTA-tmpbz20n, SOTA-tmpca8a7, SOTA-tmpiplu5, SOTA-tmplsq0e — Proposed; cited as related work, its status noted where it bears -->

# LIT-tmpgowld: Tokenization Is More Than Compression

Craig W. Schmidt, Varshini Reddy, Haoran Zhang, Alec Alameddine, Omri Uzan,
Yuval Pinter and Chris Tanner (2024), Kensho Technologies, Harvard, Ben-Gurion
University and MIT, [ARXIV-2402.18376](https://arxiv.org/abs/2402.18376). First submitted 28 February 2024. Read at
v2 (7 October 2024), the EMNLP 2024 version. PathPiece, the vocabularies and
all model weights are public.

## Key takeaways

- **The hypothesis tested** (§1, §3): that BPE works because it compresses,
  so a tokenizer using fewer tokens for the same text should do better
  downstream. The instrument is PathPiece, which segments a document into
  the fewest tokens its vocabulary allows (a shortest path over bytes), and
  builds a vocabulary top-down by pruning the tokens whose removal adds the
  fewest tokens to the corpus. Tokens are capped at 16 bytes. All 256 single
  bytes are always in the vocabulary
- **What is varied** (§4.2, Table 1): 18 variants across four stages.
  Vocabulary construction: BPE, WordPiece, Unigram, SaGe, PathPiece.
  Initial vocabulary for the top-down methods: the most frequent n-grams, or
  a 262,144-token BPE or Unigram vocabulary. Pre-tokenization: FirstSpace
  (a space may only begin a token), with Digit, Space as its own token, or
  none. Segmentation: each method's own (BPE merges, Unigram likelihood),
  greedy longest-prefix, or PathPiece's shortest path with longest-token or
  random tie-breaking. Each variant at three vocabulary sizes. **Compression
  is never set directly.** It moves as a side effect of these choices
- **The setup** (§4, Appendix B): MPT decoder, 350M parameters (d = 1024,
  24 layers, 16 heads, ALiBi, 2,048 context), 100,000 steps of 1,024
  sequences, "~200B tokens" of the Pile, AdamW at 3e-4 with cosine decay.
  The token count is fixed across tokenizers, so the amount of text seen is
  not. Vocabularies built on MiniPile (6GB). One training run per cell. The
  significance tests are one-sided Wilcoxon signed-rank tests on 30 paired
  scores, three vocabulary sizes times ten tasks, so the replicates are
  vocabulary sizes and tasks, not seeds
- **No best tokenizer** (§5.2, Figure 2, Table 10): PathPieceL on a BPE
  initial vocabulary 49.4, Unigram 49.0, BPE 49.0, BPE with greedy
  segmentation 49.0, WordPiece 48.8. None of the five is significantly
  different from any other. SaGe on a BPE vocabulary, 48.6, trails the first
  at p = 0.047
- **Compression does not predict accuracy** (§5.3, Table 2, Table 11):
  across the 54 models corpus token count (CTC) ranges from 1.25B to 2.33B
  tokens and its Pearson correlation with average accuracy is +0.241. A
  higher count means less compression, so the sign runs against the
  hypothesis. Rényi efficiency at the recommended α = 2.5, an intrinsic
  measure proposed to predict downstream quality, correlates at −0.151. The
  paper reads an "inverted U-shaped curve" in Figure 3 by eye. No curve is
  fitted. These are 54 points that differ in several stages at once, which
  the authors say (§5.3)
- **The cleanest compression test is in the appendix** (§E.1, Figures 8
  and 9, Table 11). Keep a vocabulary fixed and change only its
  segmentation to the shortest path. On BPE's 40,960 vocabulary the count
  falls from 1.49B to 1.47B tokens and overall accuracy from 49.0 to 46.5
  (p = 4.4e-5). On Unigram's it falls from 1.77B to 1.75B and accuracy from
  49.0 to 43.6 (p = 2.9e-6). About 1% fewer tokens cost 2.5 and 5.4 points.
  Greedy segmentation is level with BPE's own merges (p = 0.52) and slightly
  below Unigram's likelihood (48.3, p = 0.041)
- **Pre-tokenization** (§6.1, Figure 4, Table 3): for PathPiece with random
  tie-breaking on an n-gram initial vocabulary, no pre-tokenization gives
  the fewest tokens (about 1.26B) and the lowest accuracy, 43.2. FirstSpace
  with Digit gives 45.5 (about 1.43B). Space-as-a-token with Digit gives the
  most tokens (about 2.30B) and 46.7. The text calls the rise significant
  and gives no p-value. It adds that "this particular result may be specific
  to PathPieceR"
- **Initial vocabulary** (§6.3): PathPieceL from a BPE vocabulary, 49.4,
  beats a Unigram one, 48.0, and n-grams, 44.7, at p ≤ 0.01. SaGe shows the
  same order, with 8 against 10 not significant
- **Vocabulary size** (§5.1, Figure 1): between 32,768, 40,960 and 49,152
  the per-variant accuracies correlate at R² = 0.750, 0.801 and 0.834. BPE
  scores 48.8, 50.0 and 48.1 across the three, with no trend. One model
  size, a 1.5× range, one run per cell. Each step up adds about 8.4M
  parameters per embedding table at d = 1024, and parameters are not
  matched. Whether input and output embeddings are tied is not stated
- **Larger models** (§6.4, Table 14, 40,960 only, single runs, no tests):
  six variants at 1.3B and four at 2.4B. At 1.3B BPE 53.1, Unigram 52.4,
  SaGe-BPE 52.2, PathPieceL-BPE 49.2. At 2.4B SaGe-BPE 55.0, Unigram 54.7,
  BPE 54.2, PathPieceL-BPE 52.7. The authors read this as the top group
  "trading places" within noise
- **Compute**: 138,432 A100-hours, stated in the ethics section

## Standing in the anthology

**Filed as the record's test of compression as an account of why a
tokenizer works, and as a controlled comparison of BPE with its
alternatives.** It compares itself against byte-pair encoding as Sennrich
et al. introduced it ([LIT-003](LIT-003.md)), using HuggingFace's implementation, and
finds BPE in the top group of five at 350M, statistically level with
Unigram, WordPiece and PathPiece's own best variant. The paper's own
tokenizer is not better than BPE. That is the evidence [SOTA-007](../practices.d/SOTA-007.md) has for
BPE as a default: nothing beat it, at small scale and in English. Read in
full: [NOTE-tmpqduhd](../notes.d/NOTE-tmpqduhd.md).

**What the abstract compresses** ([DP-010](../../docs/design-principles.md#dp-10)). "We find this hypothesis not to
be the case" rests on a correlation across 54 models that differ in two or
three stages at once. The authors name the confounds (§5.3). The experiment
that holds everything but token count fixed is in Appendix E.1: the
shortest-path segmentation of a fixed vocabulary. It is the strongest
evidence in the paper and it is given two figures in an appendix. It also
reaches further than the headline: it shows that fewer tokens, at fixed
vocabulary, can be worse. "We illustrate the importance of
pre-tokenization" rests on one tokenizer family, and §6.1 hedges it as
possibly specific to that family. The Limitations section then calls it
"our finding that pre-tokenization is crucial". The abstract's 64 models
are 54 + 6 + 4. The ethics section says "We trained 62 models, including
the 8 RandTrain runs", Appendix F says 6 RandTrain models while Tables 6 and
7 list 8, and Table 12 lists seven 1.3B models where the text says six.

**The underreported result is at the larger sizes.** PathPieceL on a BPE
vocabulary, first at 350M on the three-size average (at 40,960 alone BPE
leads, 50.0 to 49.4), is fifth of six at 1.3B, 3.9 points behind BPE,
and last of four at 2.4B, 2.3 points behind SaGe-BPE. The 3.9 is larger than
the whole top-six spread at 350M. These are single runs at one vocabulary,
and the authors note a 1.3B checkpoint that is unaccountably poor (Appendix
D). It is reported in a table and called noise.

**How it sits beside the compute-optimal compression result.** Limisiewicz
et al. ([LIT-879](LIT-879.md)) vary compression with the tokenizer's construction
held fixed and find a loss minimum near four bytes per token at matched
compute. This paper varies the construction and lets compression follow.
The two are compatible. This one bounds that one: compression is one
property of a tokenizer and does not rank tokenizers that differ in other
ways. Here, tokenizers at nearly equal compression differ by 5.4 points.
Its range is too narrow and too confounded to locate an optimum, and its
350M models see about 570 training tokens per parameter, far from the
compute-optimal allocation that result is fitted at. If CTC was counted on
the 6GB MiniPile, which the paper does not state, its tokenizers span about
2.6 to 4.8 bytes per token and BPE sits near 4. Its most compressed arm
being its worst agrees in direction with over-compression losing. That arm
is also the only one whose tokens span word boundaries, so it does not
isolate compression.

**Practices filed from it on 2026-12-10.** Four instructions now rest on this paper alone: segment with the vocabulary's own method ([SOTA-tmpca8a7](../practices.d/SOTA-tmpca8a7.md), from Appendix E.1), do not rank tokenizers by token count or Rényi efficiency ([SOTA-tmpbz20n](../practices.d/SOTA-tmpbz20n.md), from §5.3 and E.1), keep word-boundary pre-tokenization ([SOTA-tmpiplu5](../practices.d/SOTA-tmpiplu5.md), from §6.1, with its one-family hedge), and seed a top-down vocabulary with BPE ([SOTA-tmplsq0e](../practices.d/SOTA-tmplsq0e.md), from §6.3 and Table 14).
