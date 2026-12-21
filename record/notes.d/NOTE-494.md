---
number: 494
status: Read
formerly:
- NOTE-tmppxydu
paper: LIT-900
title: 'Linear Transformers Are Secretly Fast Weight Programmers'
version: 1
date: '2026-12-09'
summary: >-
  Linear attention written as a fast-weight memory, a capacity bound of
  d_dot associations, and the delta-rule write that every later DeltaNet
  descends from. Controlled against the additive write on WikiText-103 at
  40M and 90M, single runs: 38.3 → 35.5 and 33.0 → 31.5 test perplexity,
  with softmax at 34.1 and 29.6. The gain holds without overcapacity, so the
  capacity argument motivates the rule but does not explain the result.
  Read in full at arXiv v3, appendix included.
---
<!-- pattern-ok-file: retired-citations SOTA-167, SOTA-177, SOTA-178, THEORY-128, THEORY-129 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-494: Linear Transformers Are Secretly Fast Weight Programmers

Read in full from the arXiv v3 PDF (9 June 2021, the ICML 2021 version) as
extracted text: seven sections, references and Appendices A–F. v1 was
submitted on 22 February 2021 and was not compared with v3. Figures 2–5
were inspected on the rendered pages, by eye. Their exact values are not in
the text, so readings of them below are approximate. Figure 1 is an
illustration of DPFP and carries no data.

## Contribution

Three things. A framing: linearised attention is a Fast Weight Programmer,
so its state is an associative memory with a capacity. An update rule: the
delta rule with a learned, input-dependent step size, which edits the
stored association instead of adding another. A feature map, DPFP, that
raises the dimension of the dot-product space without random features.
The update rule is the part that lasted.

## Key insight

**A linear-attention state is a key-value memory, so ask how it is
written.** The additive write piles each new association on top of the old
ones, and once keys can no longer be orthogonal, retrievals blur. The delta
rule first reads what the memory currently returns for the key, then writes
only the difference, scaled by β ∈ [0, 1]. Re-writing a key then replaces
its value rather than mixing two. The paper frames this as error
correction, after Widrow and Hoff (1960).

## Assumptions

- Causal (autoregressive) self-attention, where the state is a running sum.
  The translation encoder is the one non-causal use, and it tests only φ
- Capacity holds only for exact retrieval. The bound d_dot is the number of
  mutually orthogonal keys, and it says nothing about approximate retrieval.
  Appendix D.3 suggests language modelling may not need exact retrieval
- Appendix B's comparison assumes orthonormal keys and omits φ
- The delta rule as tested needs sum normalisation of φ(k) and φ(q):
  without it the language models diverged (§6.3). Appendix A.2 derives the
  normalisation as what balances the write against the remove term
- Scale: 40M and 90M parameters on WikiText-103 (103M words), 16 layers,
  8 heads, per-head d_dot of 16 and 32. Translation uses the 6+6-layer
  "big" Transformer on WMT14 En–De
- One run per configuration throughout. No seeds, error bars or
  significance tests. Translation picks the best checkpoint by validation
  BLEU

## Key results

- **Capacity** (§6.1.1, Figure 2): d_key = 64, S = 20 to 600 associations,
  sampled without replacement, L = S. The Linear Transformer's loss rises
  from about 60 associations. DPFP-1, -2 and -3 rise as they approach 128,
  256 and 384. FAVOR+ at 64, 128 and 512 features "fails to achieve a loss
  of 0 in any experiment". Softmax stays near zero to about 500. One model
  per point, best validation loss
- **Update rules** (§6.1.2, Figure 3): L = 40, 20 keys with replacement,
  DPFP-1 (d_dot = 128, inside capacity). By eye, the delta rule falls below
  10⁻³ within about 1,000 steps. The authors' earlier rule with DPFP
  plateaus near 4·10⁻² and without it above 1. Appendix D.2 (Figure 5)
  repeats this for 20 to 200 keys. By eye, DPFP-2 with the delta rule stays
  near 10⁻³ throughout, while DPFP-1 with the delta rule rises toward the
  sum rule's level by about 200 keys
- **Language modelling, overcapacity** (Table 2), test perplexity:

  | model | rule | small (40M, L = 256) | medium (90M, L = 384) |
  |---|---|---|---|
  | Transformer | — | 34.1 | 29.6 |
  | Linear Transformer | sum | 38.3 | 33.0 |
  | Linear Transformer | delta | 35.5 | 31.5 |
  | Performer | sum | 39.6 | 33.8 |
  | Performer | delta | 37.2 | 31.8 |

- **Language modelling, not overcapacity** (Appendix D.3, Table 5, small,
  d_dot = 256): Performer 38.8 → 37.0, DPFP 38.8 → 35.0. Neither sum-rule
  model beats the Linear Transformer's 38.3 at d_dot = 16. Doubling d_dot
  "was not beneficial"
- **Normalisation and position** (Table 3, medium, delta rule, test): with
  positional encoding and the attention denominator 32.1, without the
  encoding 31.2, without the denominator 31.5, without both 31.1
- **Unbounded context** (Table 4, medium, state carried across segments,
  backpropagation still within 384): Delta Net 29.4 test at a 0.13M state.
  Linear Transformer over 260, and over 1600 without its denominator.
  Transformer-XL 65.5, 30.1, 27.4 and 25.5 at states of 0.13M, 1.05M, 2.10M
  and 6.29M. Every Transformer-XL row is one model trained with memory and
  target lengths of 384, evaluated at shorter ones (Appendix F)
- **Throughput** (§6.3, small): 63K against 66K words/s and 14 against
  13 GB, delta rule against sum rule, custom CUDA kernels. The PyTorch
  Transformer's 33K words/s and 17 GB come from a different implementation,
  so that comparison is not like for like
- **Translation** (Table 1, test BLEU): standard 27.7. Linear 26.8 at
  d_dot = 64. Performer 24.4, 25.3, 27.7 and DPFP 26.9, 27.1 at d_dot =
  64/256/512 (DPFP has no 64 entry). The Performer at m = 256 equals the
  Transformer

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Linearised self-attention is formally an outer-product Fast Weight Programmer, up to normalisation | strong | §3, Eqs. 8–19. A derivation, and largely Katharopoulos et al.'s RNN form re-read |
| C2 | A linear-attention memory with d_dot-dimensional keys holds at most d_dot associations without retrieval error | moderate | §4.1 argument, plus Figure 2 on a toy task. Holds for exact retrieval with one-hot values |
| C3 | The delta rule beats the additive write | moderate | Tables 2 and 5: 6 of 6 controlled pairs on WikiText-103 at 40M and 90M, and Figures 3 and 5. One run each |
| C4 | The delta rule helps because the model is in overcapacity | weak | §4.2 motivation. Appendix D.3 shows the gain without overcapacity, and more capacity did not help |
| C5 | The learned, dynamic β matters | unsupported | No arm fixes β. The closest comparison, the authors' earlier rule, also differs in φ and normalisation |
| C6 | The delta rule keeps unrelated associations intact, while a gated decay erases them | weak | Appendix B: two orthonormal keys, φ omitted. No experiment against Peng et al.'s rule |
| C7 | Sum normalisation is needed, and the attention denominator is not | moderate for the first, weak for the second | §6.3: without sum normalisation the models "diverged". Table 3: the denominator costs 0.1 to 0.6 test points, one run each. With state carried over it blows up (Table 4) |
| C8 | A Delta Net is memory-efficient against a Transformer-XL at equal state | weak | Table 4. One Transformer-XL, trained at 384, evaluated at shorter memory. It wins at 2.10M |
| C9 | DPFP balances simplicity and effectiveness | weak | Table 1: ahead of the Performer at d_dot = 256, behind it at 512. Table 5: no better than the Performer with the sum rule |
| C10 | The extra cost of the delta rule is marginal | moderate | §6.3: 5% fewer words/s and 1 GB more, one setting, the authors' kernel |

## Method

Per layer and head, with state W ∈ ℝ^{d_value×d_dot} and W⁽⁰⁾ = 0:

1. k, v, q = W_k x, W_v x, W_q x, and φ applied to k and q, each then
   divided by the sum of its components (Eq. 29)
2. Read: v̄ = W⁽ⁱ⁻¹⁾φ(k)
3. Step size: β = σ(W_β x), W_β ∈ ℝ^{1×d}
4. Write: W⁽ⁱ⁾ = W⁽ⁱ⁻¹⁾ + β(v − v̄) ⊗ φ(k), equivalently writing the
   interpolation βv + (1 − β)v̄ and removing v̄ (Eqs. 22–24)
5. Output: y = W⁽ⁱ⁾φ(q), with no denominator in the best setting

The backward pass recomputes each step's fast weights from the final ones
instead of storing them, which a custom kernel implements (Appendix F).
The recurrence runs sequentially over the sequence.

DPFP-ν (Eq. 37): concatenate r(k) and r(−k), then multiply each component
by the one ν places along, for d_dot = 2·d_key·ν. Six lines of PyTorch
(Appendix C).

## Concepts

- **Fast Weight Programmer (FWP)** — a slow network whose outputs
  reprogram the weights of a fast network at every step. Here the slow
  weights are W_k, W_v, W_q, W_β and the fast weights are the attention state
- **Programming instruction / update rule** — the elementary operation by
  which the slow net changes the fast weights: an additive outer product,
  or the delta rule
- **Overcapacity** — sequence length beyond d_dot, so keys cannot all be
  orthogonal
- **Sum normalisation** — dividing φ(k) and φ(q) by the sum of their
  components, so a read is an attention over the columns of W
- **Attention normalisation** — the Linear Transformer's running
  denominator z · φ(q)
- **Delta Network / Delta Net** — the Linear Transformer with the delta rule.
  The name later becomes DeltaNet

## Connections

The Linear Transformer ([LIT-428](../literature.d/LIT-428.md)) is the starting point and the baseline.
The paper re-reads its RNN form as the 1991 fast-weight construction. The
Performer's FAVOR+ and Peng et al.'s random-feature attention (RFA) are the
other feature maps, and RFA's gated update is the concurrent alternative
Appendix B argues against. Neither is in the record. Schlag, Munkhdalai and
Schmidhuber (2021), the delta-like rule this one simplifies, is not in the
record either. The standard Transformer ([LIT-008](../literature.d/LIT-008.md)) is the translation and
language-modelling reference. Transformer-XL, the unbounded-context
baseline, is not in the record. Later work: [LIT-195](../literature.d/LIT-195.md) parallelises the rule
over sequence length with Householder products, [LIT-137](../literature.d/LIT-137.md) adds a decay gate,
and [LIT-133](../literature.d/LIT-133.md), [LIT-802](../literature.d/LIT-802.md), [LIT-177](../literature.d/LIT-177.md) and [LIT-173](../literature.d/LIT-173.md) vary the gate and the erase.

## Recommendations

- **R1** — In a linear-attention layer, write with a delta rule (read the
  stored value, write a β-scaled correction) rather than an additive outer
  product. *Topic:* attention-techniques. *Status:* superseded in practice
  by the gated delta rule. *Strength:* moderate at 40M–90M (C3)
- **R2** — Normalise the feature-mapped keys and queries when using the
  delta rule. *Strength:* moderate (C7). Later work uses L2 normalisation
  instead, and this paper does not test that
- **R3** — Drop the running attention denominator from a delta-rule layer,
  especially if the state is carried across segments. *Strength:* weak
  (C7, Table 4)
- **R4** — When the state is carried at inference, carry it in training as
  well. *Strength:* weak. One Delta Net run, 31.1 → 29.4, with the training
  and evaluation regime changed together

## Bearing on the record

**[SOTA-135](../practices.d/SOTA-135.md)** (gated delta rule). Evidence for half of it, and the origin of
one of its sentences. It is the earliest paper in the record to compare
the delta update against the additive write with nothing else changed, and
it is six pairs at 40M and 90M. [SOTA-135](../practices.d/SOTA-135.md) says [LIT-799](../literature.d/LIT-799.md) "did not test the
delta update without the gate". This paper tests the delta update
without any gate, but against the additive write, not against Mamba2's
decay. So it supports "a delta update beats an additive one", which is
weaker than [SOTA-135](../practices.d/SOTA-135.md)'s claim. Its Appendix B argues *against* the decay
gate [SOTA-135](../practices.d/SOTA-135.md) adds: a global decay shrinks every association, the delta
rule only the one under the current key. That is an illustration, not a
measurement, and [LIT-137](../literature.d/LIT-137.md)'s 1.3B comparison outweighs it. It is not a
contradiction of the practice. [SOTA-135](../practices.d/SOTA-135.md)'s sentence that the delta rule
"overwrites one key's association without disturbing the others" is
Appendix B's result, and it holds only for keys orthogonal to the current
one. With overlapping keys the correction changes every association in
proportion to its overlap.

**[LIT-137](../literature.d/LIT-137.md), [LIT-195](../literature.d/LIT-195.md), [LIT-428](../literature.d/LIT-428.md)** (lineage). Not evidence about a practice,
but a correction to how three notes tell the history. [LIT-137](../literature.d/LIT-137.md) says it
takes the delta update "from DeltaNet ([LIT-195](../literature.d/LIT-195.md))". The update is this
paper's, and [LIT-195](../literature.d/LIT-195.md) contributed the chunkwise algorithm. [LIT-428](../literature.d/LIT-428.md) lists
[LIT-195](../literature.d/LIT-195.md) and [LIT-137](../literature.d/LIT-137.md) as the delta-rule papers. [LIT-195](../literature.d/LIT-195.md)'s own takeaways say
the rule "had been demonstrated only on synthetic tasks and small models",
which is accurate: these are the synthetic tasks and the 40M and 90M models.

**[SOTA-177](../practices.d/SOTA-177.md), [LIT-177](../literature.d/LIT-177.md), [LIT-802](../literature.d/LIT-802.md)** (decoupled erase). Background, not evidence.
Equation 23 writes the delta rule as a write term and a remove term that
share the address φ(k). That coupling is what [LIT-177](../literature.d/LIT-177.md) and [LIT-802](../literature.d/LIT-802.md) separate.
This paper treats the shared address as the point, so that unrelated
associations are left intact (Appendix B). Nothing here tests a separate
erase address.

**[THEORY-128](../theory.d/THEORY-128.md)** (delta rule does not accumulate perturbations). Supplies the
mechanism the theory relies on, as a derivation: each write replaces what
the state returns along the current key. Nothing here measures error
propagation. It does not move the theory's `promote_when:`.

**[SOTA-153](../practices.d/SOTA-153.md)** (drop positional encoding in a hybrid's global layers).
Adjacent and weak. In a pure delta-rule model at 90M, removing absolute
positional encoding improved test perplexity by 0.9 with the denominator
and 0.4 without it (Table 3), one run each. That is consistent with a
recurrent layer carrying position. But there is no global-attention layer
here, so it does not test the practice.

**No bearing**: [SOTA-132](../practices.d/SOTA-132.md) (no hybrid is trained), [SOTA-178](../practices.d/SOTA-178.md) and [THEORY-129](../theory.d/THEORY-129.md)
(β ∈ [0, 1], so no negative eigenvalue and no state-tracking test), [SOTA-167](../practices.d/SOTA-167.md)
(no state-space parameterisation). Nothing here is adoption. The paper
ships no model beyond its experiments.

## Limitations

- One run per cell everywhere. The language-model differences behind C3
  are 1.5 to 3.8 points, which are probably real at this size. The Table 3
  differences of 0.1 to 1.0 may not be
- Two model sizes, both under 100M, on one word-level corpus. The recurrence
  is sequential, which is why no larger test was run
- The delta rule closes about half the gap to softmax at 90M and does not
  close it
- No arm with a fixed β, so the "dynamic learning rate" is unablated
- No experiment against Peng et al.'s gated rule. Appendix B argues the case
  for two orthonormal keys only
- The Transformer-XL comparison in Table 4 uses one model trained at 384,
  evaluated at shorter memories. The text gives the state-size formula as
  memory length × target length × 512. The reported numbers match
  (memory + target) × 512 × 16 layers instead
- The abstract says translation experiments "demonstrate the benefits of our
  methods". Translation tests only the feature map, not the update rule
- Of this note: figure values are read by eye from the rendered PDF. The
  GitHub code was not read. v1 and v2 were not compared with v3

## Open questions

- Does the plain delta rule beat a decay-only recurrence at matched state?
  [LIT-137](../literature.d/LIT-137.md) answers this for the gated form. This paper never ran the
  comparison its Appendix B argues
- How much of the gain comes from β being learned and input-dependent
  rather than fixed?
- If language modelling is not capacity-bound at these sizes, what does the
  delta rule fix there? Re-assigned keys within a context are the obvious
  candidate, and only the toy task isolates them
- Does sum normalisation, or the L2 normalisation later work uses, matter
  for the result, or only for stability?
