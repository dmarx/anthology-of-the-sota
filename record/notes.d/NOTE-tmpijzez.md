---
status: Read
paper: LIT-tmpkekwi
title: 'Scaling LLM Pre-training with Vocabulary Curriculum'
version: 1
date: '2026-12-09'
summary: >-
  Grows a 10M GPT's vocabulary from 92 characters to 18,276 in five rounds,
  merging runs of tokens the model already predicts with low entropy, and
  scores 1.3764 bits per character on enwik8 against 1.4637 for a model
  trained from scratch for the same number of iterations. One run per
  cell, one model size, no subword-tokenizer baseline. The gain is within a
  vocabulary; the "log-linear scaling" with vocabulary size is across
  tokenizers and confounded with parameters and text seen. Read in full
  at arXiv v1.
---

<!-- inactive-ok-file: SOTA-125, SOTA-239, SOTA-247, SOTA-293, SOTA-326, SOTA-418, SOTA-tmp2dktx, SOTA-tmp7yl0w, SOTA-tmpcglct, SOTA-tmpduqvi, THEORY-090 — Proposed; cited as related work, its status noted where it bears -->
# NOTE-tmpijzez: Scaling LLM Pre-training with Vocabulary Curriculum

Read in full from the arXiv v1 PDF (25 February 2025) as extracted text:
four sections and references, eight pages, no appendix. v1 is the only
arXiv version the text names. Figures 1–6 were not inspected; every number
below is from Tables 1 and 2 or the prose. The code the abstract says is
released has no address in the text.

## Contribution

A vocabulary that grows during one pre-training run, chosen by the model
being trained rather than by corpus counts. The model starts on
characters. Each round, runs of tokens it already predicts confidently
become new tokens, and training continues from the same weights. Earlier
vocabulary curricula for decoder-only models found no gain, by the paper's
account of Feng et al. (§2.2). This one reports a 6% lower bits per
character than a from-scratch run of equal length, at one small scale.

## Key insight

**Merge what the model already finds easy, so its steps go to what it
does not.** A run of characters whose entropy falls below a threshold is
being predicted almost for free once its first character is seen. Making
it one token removes those near-free predictions, so each position the
model predicts carries more of the hard part. The paper frames this as an
"optimal computation allocation" (abstract). It measures only the
consequence in Table 2, where new long tokens score low bits per character
and single characters score high, and it does not test the allocation
reading against an alternative.

## Assumptions

- A small GPT: 6 layers, 6 heads, d = 384, context 512 tokens, dropout
  0.2, no biases, "10M parameters" (§4.1). 12 · 6 · 384² is about 10.6M in
  the blocks alone, so the 10M is either non-embedding or counted at the
  92-character vocabulary. At 18,276 one embedding table is 7.0M more and
  two are 14.0M. Neither convention nor tying is stated. Eq. 1 sets the
  input and output rows of a new token to different values, which an
  untied model allows and a tied one does not
- A cleaned enwik8 with a 92-character alphabet. Training and evaluation
  split, batch size, learning rate and schedule, iterations per round and
  total tokens are not given
- ε = 0.3 and at most 3K new tokens per round (§4.1). Neither is ablated
- Merges may cross spaces (§3.1), as in SuperBPE, so tokens can span
  words. Characters per token at each round is not reported
- One run per cell. No seeds, error bars or significance tests
- The baseline is "trained from scratch with equivalent total iterations"
  (§4.2). Iterations are matched; FLOPs, characters seen and parameters
  are not. The text implies but does not state that the baseline uses the
  curriculum's vocabulary at each size

## Key results

- **Table 1**, bits per character, curriculum against baseline:

  | Vocabulary | Curriculum | Baseline | Gain |
  |---|---|---|---|
  | 92 | 1.7141 | 1.7141 | 0.00% |
  | 4,359 | 1.5131 | 1.5303 | 1.12% |
  | 7,941 | 1.4385 | 1.5103 | 4.75% |
  | 11,382 | 1.4032 | 1.5035 | 6.67% |
  | 14,819 | 1.3853 | 1.4780 | 6.27% |
  | 18,276 | 1.3764 | 1.4637 | 5.96% |

  The 92-character row is the shared starting model. The gain peaks at
  11,382 and falls after it
- **Slopes** (§1): −0.147 for the curriculum against −0.109 for the
  baseline, bits per character per decade of vocabulary. The record's
  least-squares fit of Table 1 over all six points gives −0.148 and −0.106;
  without the shared 92-character point, −0.223 and −0.104. The
  contribution list in §1 states the slopes the other way round
- **Table 2**, per-token-group bits per character: groups added in rounds
  1–5 enter at 1.11, 0.78, 0.77, 0.76, 0.76, and every group rises in
  later rounds. Single characters go from 2.26 at round 0 to 4.20 at round
  1 and 4.82 at round 5. At round 0 the group mean, 2.26, is above the
  global 1.7141, so the group figure is not occurrence-weighted in any way
  the text explains
- **Decremental curriculum** (§4.3): "comparable to direct training but
  without additional improvements". No numbers, sizes or schedule
- **The 18K cap** (§4.2): "compute-matching experiments showing
  performance deterioration beyond this size". Not shown

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Growing the vocabulary during training beats training from scratch at the final vocabulary, at equal iterations | weak | Table 1: five pairs, one run each, one 10M model, one corpus, in-distribution bits per character. Iterations matched, FLOPs and characters seen not |
| C2 | The curriculum "leverages larger vocabularies more effectively" (a steeper slope) | weak | The slope difference is the gain in C1 restated; the gain stops growing after 11,382 |
| C3 | Bits per character falls log-linearly with vocabulary size | weak | Per arm, across vocabularies: parameters, context in characters and text seen all grow with V, and the untrained-model offset differs with V |
| C4 | Short tokens "specialize in harder-to-predict contexts" and long tokens capture predictable ones | unsupported as a mechanism | Table 2 is also what selection alone gives: once the predictable occurrences of a character are absorbed into longer tokens, the ones left are the hard ones |
| C5 | The benefit is specific to an incremental curriculum | unsupported | §4.3: one sentence on a decremental run, no numbers |
| C6 | Beyond about 18K the 10M model gets worse | unsupported | §4.2: stated, not shown |
| C7 | Learning transfers across vocabularies | moderate for this setup | Implied by C1: a model whose input changes five times still ends lower than one trained on the final vocabulary throughout |

## Method

1. **Start** with V₀, the 92 characters, and train.
2. **Score** each token in the corpus by its entropy H(s_t | s_<t) under
   the current model.
3. **Merge** a run s₁…s_n when, for every t > 1, H(s_t | s_<t) < ε and
   H(s_t | s_<t) < H(s_{t−1} | s_<t−1): entropy below threshold and still
   falling (§3.1). At most 3K new tokens per round.
4. **Initialise** the new row of the input embedding to the final hidden
   state h_t^(L) over the merged run, and the new row of the output head to
   the output row of an existing token v_t (Eq. 1). Which constituent v_t
   is, first or last, is not said.
5. **Encode** by greedy longest match through a trie, merging across
   spaces, in batches with re-tokenization at batch boundaries.
6. **Continue training** from the checkpoint. Repeat 2–6.

Token indices are ordered so that a token never merges tokens with higher
indices. Vocabulary reduction is then slicing the last rows of both
matrices, keeping any token another depends on (§3.1).

## Concepts

- **Vocabulary curriculum** — changing the vocabulary between rounds of
  one pre-training run. Incremental grows it, decremental shrinks it. The
  record's other uses of "curriculum" order data or objectives
- **Mergeable sequence** — a run of tokens whose entropy after the first
  is below ε and strictly falling
- **Compute-matching baseline** — the paper's name for a from-scratch run
  of the same total iterations. It matches steps, not FLOPs
- **BPC** — bits per character on enwik8, the paper's only metric

## Connections

The entropy criterion borrows the Byte Latent Transformer's idea of
cutting where a model's next-byte entropy changes (Pagnoni et al., cited
in §2.3 and in the record only through Limisiewicz et al., [LIT-tmpr73ij](../literature.d/LIT-tmpr73ij.md)).
The difference the paper draws is that BLT's entropy model is separate and
frozen, while here the model being trained decides. H-Net ([LIT-679](../literature.d/LIT-679.md))
learns its chunk boundaries end to end instead, and [SOTA-418](../practices.d/SOTA-418.md) is filed
from it. Initialising a new token's embedding from the model's own hidden
state over its constituents is the move Kaplan et al. ([LIT-412](../literature.d/LIT-412.md)) make for a
frozen model, at an intermediate layer and with a measured comparison
against mean initialisation; here it is the final layer, during training,
and not compared with anything. Tao et al. ([LIT-tmpps3wh](../literature.d/LIT-tmpps3wh.md)) is cited for the
point that the best vocabulary grows with model size, which the paper
offers as the reason its gain should grow at larger scale (§4.4); it
tests one size. Huang et al. ([LIT-tmpgswbk](../literature.d/LIT-tmpgswbk.md)) also report a loss falling
log-linearly in vocabulary size, for a hashed n-gram input table at fixed
output vocabulary, which is a different quantity. Merging across spaces
is what SuperBPE does, and SuperBPE lost to ordinary BPE at every budget
in Limisiewicz et al.

## Recommendations

- **R1** — When the vocabulary is to be large, consider growing it during
  training from a smaller one rather than fixing it at step 0. *Topic:*
  representation-and-encoding. *Status:* experimental. *Strength:* weak
  (C1). *Applies when:* nothing beyond a 10M character-level start on
  enwik8 has been tested
- **R2** — Compare a vocabulary-changing method against a from-scratch run
  at the same FLOPs and the same characters seen, not only the same
  iterations, and report characters per token at each size. *Strength:*
  not from this paper; it is what C1 lacks
- **R3** — Initialise a new token's input embedding from the model's own
  hidden state over the merged run. *Strength:* none here; not ablated.
  [LIT-412](../literature.d/LIT-412.md) is the evidence for the idea

## Bearing on the record

**[SOTA-tmp2dktx](../practices.d/SOTA-tmp2dktx.md) (grow the vocabulary with the compute budget)**: adjacent,
not evidence. That practice varies the vocabulary across runs at different
budgets. This paper varies it within one run at one 10M model, and its
§4.2 cap ("deterioration beyond" 18K) is asserted, not shown, so it adds
no point to the budget-to-vocabulary curve. Its §4.4 cites Tao et al. only
to forecast. If anything it adds a third option the practice does not
name: the vocabulary need not be fixed for the whole run. One weak paper
is not enough to change the practice.

**[SOTA-tmp7yl0w](../practices.d/SOTA-tmp7yl0w.md) (bits per byte across tokenizers)**: an instance, and
the reading divides. The headline gain, 5.96% at 18,276, compares two
models at one vocabulary size, very probably one vocabulary, so the
untrained-model offset that [LIT-tmps8wjj](../literature.d/LIT-tmps8wjj.md) derives cancels. Its weaknesses
are elsewhere: one run, in-distribution, iterations not FLOPs. The
"log-linear scaling" claim compares each arm across vocabularies and is
exposed in full: the offset is log₂ 92 = 6.52 bits at the start and
14.16 / (characters per token) at 18,276, and characters per token is not
reported, so the share of the slope that is offset cannot be computed.
The paper also has no downstream score, which that practice asks for.
Evidence for the practice's warning, not against it.

**[SOTA-tmpduqvi](../practices.d/SOTA-tmpduqvi.md) (compression near four bytes per token)**: no evidence.
Characters per token is never reported, so where the curriculum's
vocabularies sit on that curve is unknown. Merging across spaces is
SuperBPE's move, which [LIT-tmpr73ij](../literature.d/LIT-tmpr73ij.md) found worse than BPE at every budget,
but the paper has no BPE arm to compare.

**[SOTA-tmpcglct](../practices.d/SOTA-tmpcglct.md) (tie the embeddings in a small model)**: no measurement.
Eq. 1 initialises the input and output rows of a new token differently,
so the method as written assumes untied matrices, and the paper does not
say which it used. A tied version would have to choose one
initialisation. Nothing here bears on whether tying helps.

**[SOTA-293](../practices.d/SOTA-293.md) (count embedding parameters in a tiny model)**: an instance of
the problem it describes. "10M parameters" is printed once for a model
whose vocabulary grows from 92 to 18,276 rows. At the end one table is
7.0M and two are 14.0M, against about 10.6M in the blocks. Whether the
curriculum's gain over the 92-character start is partly parameters cannot
be read from the paper. Table 1's gap between arms is not exposed to
this, since curriculum and baseline have the same parameters at each size.

**[SOTA-247](../practices.d/SOTA-247.md) and [LIT-412](../literature.d/LIT-412.md) (initialise a new token from the model's own
representation)**: consistent, not evidence. This paper uses the idea
during pre-training and does not compare it with any other
initialisation.

**[SOTA-239](../practices.d/SOTA-239.md) (order data by skill prerequisite)**: its text says the
record's uses of "curriculum" are all staging of objectives. This paper
is a fourth sense, ordering the granularity of the input, and nothing in
it bears on data ordering.

**[SOTA-418](../practices.d/SOTA-418.md) and [LIT-679](../literature.d/LIT-679.md) (H-Net)**: a different route to the same end,
tokens chosen by the model rather than by counts. No comparison.

None of the embedding documents in the tying and vocabulary cluster
([LIT-711](../literature.d/LIT-711.md), [LIT-tmpdxc9g](../literature.d/LIT-tmpdxc9g.md), [LIT-606](../literature.d/LIT-606.md), [THEORY-090](../theory.d/THEORY-090.md), [LIT-119](../literature.d/LIT-119.md), [LIT-681](../literature.d/LIT-681.md), [SOTA-125](../practices.d/SOTA-125.md),
[SOTA-326](../practices.d/SOTA-326.md), [LIT-545](../literature.d/LIT-545.md)) is touched: the paper has no tying arm, no per-layer
or n-gram embedding and no model above 10M.

## Limitations

- One model size, about 10.6M non-embedding parameters, on one corpus.
  The title's "LLM" and the abstract's "scaling" are not tested
- One run per cell, and the largest gain is 0.10 bits per character
  with no estimate of run-to-run spread
- Iterations are matched; FLOPs, characters seen and parameters are not.
  The curriculum's early rounds at small vocabularies cost less per step
  and see less text, so the direction of the FLOP confound favours the
  curriculum's reading, while the parameter count at the final size is
  equal between arms
- No subword tokenizer baseline. Whether a BPE model at 18K would beat
  either arm is unknown
- Only bits per character, on what is presumably held-out enwik8; the
  split is not stated, and there is no downstream task
- The decremental result and the 18K cap are sentences without numbers
- The slope values are swapped in §1
- Of this note: Figures 1–6 were not inspected. The code was not found
  or run

## Open questions

- Does the gain survive at matched FLOPs and matched characters seen, and
  across seeds?
- Is a from-scratch run on a BPE vocabulary of 18K better or worse than
  the curriculum at 18K?
- How much of Table 2's pattern is selection (the hard occurrences of a
  character are the ones left unmerged) and how much is the model
  reallocating capacity? Scoring the final model's characters only in the
  positions where they were characters at round 0 would separate the two
- Does a vocabulary chosen this way, frozen and used from scratch, do as
  well as the curriculum? That would separate the vocabulary from the
  schedule
