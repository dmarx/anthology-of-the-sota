---
number: 457
status: 'Read'
formerly:
- NOTE-tmp1qclh
paper: 'LIT-921'
title: 'Interpretability in the Wild: a Circuit for Indirect Object Identification in GPT-2 small'
version: 1
date: '2026-12-09'
summary: >-
  A 26-head circuit for indirect object identification in GPT-2 small,
  traced from the logits back by path patching and scored by mean ablation
  over a three-name distribution. It keeps 87% of the model's logit
  difference of 3.56. A naive circuit is as faithful, greedy search finds
  an 87% completeness gap in both, and knocking out the three main name
  movers costs only 5% because other heads compensate. One model, one
  templated task, no seeds. Read in full at arXiv v1, appendix included.
---
<!-- pattern-ok-file: retired-citations SOTA-342, SOTA-343, SOTA-378, THEORY-023, THEORY-073 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-457: Interpretability in the Wild: a Circuit for Indirect Object Identification in GPT-2 small

Read in full from the arXiv v1 PDF (1 November 2022) as extracted text:
five sections, references and Appendices A to M. The paper later
appeared at ICLR 2023, and that version was not compared with v1. The
bar charts and scatter plots in Figures 3 to 7 and 12 to 19 were not
read for values. Their captions and the text's numbers are recorded
below. Figures 8, 9, 20 and 22 are tables and survived extraction.

## Contribution

An end-to-end account of one behaviour of a pretrained language model on
natural text, at the level of attention heads, with a stated algorithm
and a test of every class of head. Path patching, which measures a head's
effect along chosen paths only, so a direct effect on the logits can be
told apart from an effect through later heads. And three criteria for
scoring a circuit (faithfulness, completeness, minimality), applied to the
paper's own circuit, which fails the hardest of them.

## Key insight

**An ablation score is a property of the knockout set, not of the
component.** The three heads that do most of the work can be knocked out
for a 5% loss, because other heads take over. A circuit that keeps 87% of
the behaviour on its own can still differ from the model by 87% once the
right other heads are removed from both. A circuit missing two classes of
heads scores as well on faithfulness as the full one. The paper's
completeness criterion exists because faithfulness alone could not see
any of this, and it in turn needs an adversarial search to see it.

## Assumptions

- GPT-2 small: 12 layers of 12 heads, pre-LN, a layer norm before the
  unembedding (§2, Appendix G). No other model is analysed. GPT-2 medium
  gets one paragraph (§5)
- The task distribution pIOI: 15 templates, each in the BABA and ABBA
  name orders, one-token names from 100 English first names, places and
  objects from 20 words each (§2, Appendix E). One-token words were chosen
  so that mean activations line up by position
- The behaviour is measured by mean logit difference, IO minus S,
  averaged over pIOI. IO probability is reported for the model but not
  used in §4. No per-example or loss-based score is used
- Knockout is mean ablation over pABC, the same templates with three
  unrelated names, averaged per template (§2.1). Every circuit number in
  §4 depends on this choice, and no other ablation is reported for them
- Only attention heads are circuit nodes. MLPs, layer norms and
  embeddings are never knocked out in §3 or §4
- Path-patching effects average over more than 200 pairs (Appendix B).
  No seeds, intervals or significance tests are given anywhere. The only
  spread shown is the standard deviation of attention probabilities in
  Figures 4c and 10

## Key results

- **The model** (§2): mean logit difference 3.56 over 100,000 samples, IO
  over S 99.3% of the time, IO probability 49%
- **Name movers 9.9, 9.6, 10.0** (§3.1): largest positive direct effect
  on the logits. Average attention to IO 0.59. Attention to a name
  correlates with writing that name, ρ > 0.81 (N = 500). Copy score, the
  share of name tokens in the top 5 logits when a head's OV circuit is
  applied to them, above 95% against under 20% for an average head
- **Negative name movers 10.7, 11.10** (§3.1): same pattern with the
  sign reversed, negative copy score 98% against 12%. That they help the
  model "hedge" is called speculation
- **S-inhibition heads 7.3, 7.9, 8.6, 8.10** (§3.2): patching their path
  into the name movers' queries moves name-mover attention from IO to S1.
  They attend to S2 with probability 0.51 on average. Patching their
  output from six counterfactual datasets (Appendix A, Figure 9) gives
  3.55 with both signals intact, −3.16 with both inverted, and values in
  between that fit 2.31·S_pos + 0.99·S_tok with 7% mean error. Changing
  only the prefix length, with S1 to S2 distance fixed, leaves 3.56 at
  3.57
- **Duplicate-token heads 0.1, 3.0 and induction heads 5.5, 6.9** (§3.3):
  found by path patching into S-inhibition values. With the position
  signal changed, patching them reproduces at least 88% of the
  S-inhibition drop. With only the tokens changed, under 8%. Fuzzy
  variants 0.10, 5.8, 5.9 are found through S-inhibition keys (Appendix
  C), and previous-token heads 2.2, 4.11 through induction keys (Appendix
  D). On repeated random tokens, 2.2 and 4.11 have the highest
  previous-token scores, 5.5 and 6.9 are among the top five induction
  scores, and 0.1 and 3.0 among the top three duplicate scores
  (Appendices H and I)
- **Backup name movers** (§3.4, Appendix F): knocking out the three name
  movers lowers the logit difference by 5%. After it, eight heads above a
  2% direct effect are named backup name movers. Four resemble name
  movers. The others attend to both names, to S1 or to S2. Head 10.7
  turns from negative to positive
- **Faithfulness** (§4): |F(M) − F(C)| = 0.46, 13% of 3.56
- **Completeness** (§4.1, Figure 6, Appendix M): ten random subsets,
  each class of heads, and the empty set gave small gaps. Greedy search
  (ten runs, five best sets kept, sampling 10 candidates a step for the
  full circuit and 5 for the naive one) found gaps up to 3.09, 87% of
  F(M). Four of the sets are listed (Figure 22) and each mixes classes
- **Minimality** (§4.2, Figure 20): with knockout sets chosen per head,
  every head's score is at least 1% of F(M). With one negative head
  knocked out the circuit scores 3.13 or 3.27, and with both 4.07, above
  the model's 3.56. The two weakest backups move it 0.45 → 0.41
- **Naive circuit** (§4.3): name movers, S-inhibition, two induction, two
  duplicate-token and the previous-token heads, without backup or negative
  name movers. Faithfulness gap 0.1. Random and class knockouts expose its
  incompleteness, greedy search finds it about as incomplete as the full
  circuit. The figure for it is captioned as panel (b) of Figure 6, and
  §4.3 cites Figure 6a
- **MLPs** (Appendix J, Figure 19): knocking out MLP0 reverses the sign of
  the logit difference. Others individually matter little. All MLPs after
  the first knocked out together: −1.1
- **Adversarial examples** (§4.4, Figure 8): an extra sentence naming IO
  gives logit difference 1.23 and S over IO 23.4%. An extra sentence
  naming S gives 3.64 and 0.4%. pIOI gives 3.55 and 0.7%. In these inputs
  the S-inhibition heads also attend to the second IO, outside what §3
  analysed

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | The 26-head circuit implements IOI in GPT-2 small by detect-duplicate, inhibit, move | moderate | §3: every class found by path patching and checked by a targeted test. §3.3 lists checks of duplicate-token and induction heads omitted "due to time constraints". MLPs not analysed |
| C2 | The circuit is faithful: it keeps 87% of the model's logit difference | strong as measured, weak as a test | §4: one number under mean ablation over pABC. A naive circuit scores 0.1 (§4.3), so the measure does not separate the two |
| C3 | The circuit is not complete | strong | §4.1: greedy search finds 87% gaps. The authors' own negative result |
| C4 | Random or class knockouts do not test completeness | moderate | §4.1 and §4.3: same circuits, random and class sampling pass the full circuit and greedy does not. One model, one task |
| C5 | Some heads compensate when others are knocked out | strong for this case | §3.4, Appendix F: 5% loss from knocking out all three name movers. One knockout, measured once |
| C6 | Compensation comes from dropout in training | unsupported | §3.4: a hypothesis, no experiment |
| C7 | S-inhibition heads carry a position signal and a token signal, the position one larger | strong | Appendix A: six counterfactual datasets, additive fit within 7% |
| C8 | Mean ablation over pABC is better than zero ablation | weak | §2.1: zero ablation "noisy results in practice". No comparison shown |
| C9 | Negative name movers help the model hedge | unsupported | §3.1: called speculation |
| C10 | Mechanistic understanding of large models is feasible | weak | Abstract. One 12-layer model, and §5's GPT-2 medium paragraph reports "more complex behavior" |

## Method

1. **Choose a counterfactual distribution.** pABC keeps each template
   and replaces the two names with three unrelated ones, so the
   information needed for IOI is gone but the grammar is not
2. **Path patching** (Appendix B, Algorithm 1). Run the model on x_orig
   and on x_new. Run x_orig again with head h set to its x_new output and
   every other head frozen to its x_orig output, MLPs and layer norms
   recomputed, and record what the receivers R (the residual stream at the
   end, or the queries, keys or values of chosen heads) would have
   received. Run x_orig once more with R set to those values and
   everything downstream recomputed. The change in logit difference is h's
   effect on the logits through R alone
3. **Trace backwards.** Patch each head into the logits at the final
   position, find the name movers, then patch each head into their
   queries, then into the S-inhibition values and keys, then into the
   induction keys. At each step look at the attention patterns and test
   the hypothesised function on other data
4. **Activation patching** for the signal experiments (Appendix A):
   replace a set of heads' outputs and recompute everything after, because
   later heads in a class depend on earlier ones
5. **Score the circuit** (§4). C(x) is the model with every head outside
   C mean-ablated. F(C) is mean logit difference. Faithfulness
   |F(M) − F(C)|. Incompleteness |F(C \ K) − F(M \ K)| for K ⊆ C.
   Minimality |F(C \ (K ∪ {v})) − F(C \ K)| for a chosen K. K is sampled
   at random, by class, or greedily (Algorithm 3)

## Concepts

- **Circuit** — a subgraph of the model's computational graph, here with
  attention heads (at given positions) as nodes, responsible for a
  behaviour. Coarser than circuits over features
- **Knockout** — replacing a node's output so as to turn it off. Here the
  per-template mean over pABC
- **Path patching** — patching a node's output only along chosen paths,
  with other heads frozen, so that its direct effect on a receiver is
  measured
- **Faithfulness** — the circuit alone matches the model's F
- **Completeness** — circuit and model still match after any K ⊆ C is
  knocked out of both
- **Minimality** — each node changes F under some knockout set
- **Copy score** — share of inputs where a head's OV circuit, applied to
  a name token's residual after MLP0, puts that name in the top 5 logits
- **Backup name mover** — a head that writes the answer only when the
  name movers are knocked out

## Connections

The heads are described in the notation of Elhage et al. (2021), and the
induction heads are tested by the prefix-matching and copying checks of
Olsson et al. (2022). Neither is filed in the record yet. Path patching is
offered as a generalization of the causal mediation analysis of Vig et al.
(2020), and mean ablation as like the bias correction of Nanda and
Lieberum (2022), the grokking analysis later published as [LIT-085](../literature.d/LIT-085.md).
[LIT-504](../literature.d/LIT-504.md) asks, three years later and in small MLPs, whether criteria like
this paper's pick out one circuit, and finds they do not. [LIT-862](../literature.d/LIT-862.md) is a
2026 survey of the field this paper helped start.

## Recommendations

- **R1** — Test a circuit's completeness by searching for the worst
  knockout set, not only by random or class knockouts. *Topic:*
  analysis-and-evaluation. *Status:* experimental. *Strength:* moderate
  (C3, C4). *Applies when:* a circuit is claimed to account for a
  behaviour
- **R2** — Report faithfulness against a deliberately reduced circuit as
  well as the full model, since a circuit missing parts can score the
  same. *Strength:* weak (C2), one comparison
- **R3** — Before calling a head unimportant from its own knockout,
  knock out the heads that could stand in for it. *Strength:* moderate
  for the case shown (C5), one knockout in one model
- **R4** — Mean-ablate over a distribution that removes the task's
  information, state which, and do not zero-ablate. *Strength:* weak (C8).
  The choice is argued, not compared

## Bearing on the record

**Nothing in the record is a circuit paper, and most of what this bears on
is about how ablations are scored.** No practice or theory names it.

**[SOTA-342](../practices.d/SOTA-342.md)** (do not normalize SAE fidelity by zero ablation) is
consistent with it, but the paper is not evidence for it. Here zero
ablation is set aside for circuit knockouts as "an arbitrary value" that
gave "noisy results in practice", with nothing measured, so this is
adoption of the same position two years before the practice's source.
The practice's Conditions offer "a mean-ablation baseline" as a fallback
anchor. This paper shows that a mean-ablation baseline is a choice of
distribution. It mean-ablates over a three-name distribution and not over
IOI sentences, because the IOI mean keeps task information, and it takes
the mean per template. A mean-ablation anchor in [SOTA-342](../practices.d/SOTA-342.md) should say over
what.

**[SOTA-310](../practices.d/SOTA-310.md)** (a circuit that passes the criteria is one of many) is
supported in a transformer, which its Conditions say the source [LIT-504](../literature.d/LIT-504.md)
did not test. The support is of a different kind. [LIT-504](../literature.d/LIT-504.md) counted
alternative explanations exhaustively. This paper counts none. It shows
that its own criteria fail to separate two circuits: the naive circuit is
as faithful as the full one, and both fail completeness under greedy
search. Evidence for the practice's caution, not for its counts.

**[SOTA-343](../practices.d/SOTA-343.md)** (tuned lens) and **[SOTA-378](../practices.d/SOTA-378.md)** (whitened concept directions)
are not moved. The paper projects head outputs onto the unembedding
vectors of the two names, at the output, which is direct logit
attribution rather than intermediate-layer reading. Its footnote 1 says
this ignores the final layer norm and that approximations gave similar
plots. It compares no concept directions.

**[LIT-417](../literature.d/LIT-417.md) and [LIT-892](../literature.d/LIT-892.md)** read the survival of a model after a layer
is deleted as the middle layers being little load-bearing. This paper
shows, for heads, a second reading those papers do not separate from the
first: a component can carry a behaviour and still be deletable for a 5%
loss, because others take over. That is evidence that robustness to
deletion is not a measure of a component's role, at head level, in one
model. It does not test layers.

**[THEORY-023](../theory.d/THEORY-023.md)** sets the "circuit hypothesis", components with
specialized roles, against iterative inference. This paper is an instance of the circuit
hypothesis, and its own §3.4 and §4.1 find redundancy and compensation
that a strict reading of it would not predict.

**[LIT-543](../literature.d/LIT-543.md) and [THEORY-073](../theory.d/THEORY-073.md)** identify the induction circuit forming in
training by attention scores of the kind Olsson et al. defined, prefix
matching and previous-token matching among them ([NOTE-287](NOTE-287.md)). Here two heads
that pass those signatures (Appendix H) serve a different function in IOI,
a position signal for the S-inhibition heads, and §3.3 says how is not
known. A head's signature on repeated random tokens does not fix what it
does in a given task. This qualifies neither document's claims about
formation.

**[THEORY-098](../theory.d/THEORY-098.md)** (attention cannot stay sharp out of distribution) is not
tested here. The adversarial result in §4.4 breaks the circuit with a
repeated name, a failure of the algorithm's duplicate detection, not of
attention dispersing with more items.

**Candidate practices.** R1 is the only one with a comparison behind it:
the same circuit passes random and class completeness tests and fails a
greedy one. It is one circuit in one model, and it fits better as a
condition on [SOTA-310](../practices.d/SOTA-310.md) than as a practice of its own. R4 is not warranted
from this paper. It needs a paper that compares ablation types and
metrics, which the record does not hold.

## Limitations

- One model, GPT-2 small, one task from 15 templates. GPT-2 medium gets a
  preliminary paragraph that finds more complex behaviour
- No seeds or variance for any circuit-level number. Every effect is a
  mean over samples
- Every score is mean logit difference under one ablation, mean over pABC
  per template. No result is shown under zero or resampling ablation, or
  on loss or KL
- MLPs are excluded from the circuit though jointly necessary (−1.1
  without them)
- The circuit fails its own completeness test, and the failing sets are
  not interpreted
- Backup heads are chosen by an arbitrary 2% threshold. Several functions
  are unvalidated by the authors' own list (§3.3)
- "26 heads … 1.1%" counts (head, position) pairs. As heads it is 26 of
  144
- Of this note: the bar charts and scatter plots were not read for values.
  The ICLR 2023 version was not compared with v1

## Open questions

- Does the circuit, and its faithfulness, survive a different ablation:
  zero, resampled from pABC, or mean over pIOI? The paper argues for its
  choice and does not show the alternatives
- What do the greedily found knockout sets remove, and is the gap they
  open a missing mechanism or an artefact of mean ablation off
  distribution?
- Is compensation a property of training with dropout, as §3.4 guesses?
  A model trained without dropout would test it
- Does the circuit exist in larger models, and in the same classes?
