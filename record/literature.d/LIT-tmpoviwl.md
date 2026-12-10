---
status: Active
title: 'Interpretability in the Wild: a Circuit for Indirect Object Identification in GPT-2 small'
version: 1
tags:
- analysis-and-evaluation
- in-context-learning
- model-architecture
date: '2026-12-09'
published: '2022-11-01'
arxiv: '2211.00593'
first_author: 'Wang'
keywords:
- 'mechanistic-interpretability'
- 'circuit-discovery'
- 'indirect-object-identification'
- 'path-patching'
- 'activation-patching'
- 'mean-ablation'
- 'faithfulness-completeness-minimality'
- 'backup-heads'
- 'induction-heads'
- 'gpt-2'
implementations:
- github.com/redwoodresearch/Easy-Transformer
summary: >-
  Wang, Variengien, Conmy, Shlegeris and Steinhardt (2022), [ARXIV-2211.00593](https://arxiv.org/abs/2211.00593).
  A circuit of 26 attention heads in 7 classes for completing "When Mary and
  John went to the store, John gave a drink to" with "Mary" in GPT-2 small,
  found by path patching from the logits backwards. One model, one task from
  15 templates, no seeds. Knocking out everything else by mean ablation keeps
  87% of the model's logit difference (3.56). The paper's own completeness
  test fails: a greedy search finds knockouts that open an 87% gap between
  circuit and model, and a naive circuit is as faithful as the full one.
  Knocking out all three main name-mover heads costs only 5%, because other
  heads take over.
---
<!-- inactive-ok-file: SOTA-342, SOTA-343, SOTA-378, SOTA-tmp2eio0, SOTA-tmpfb42i, SOTA-tmpgnxjk, SOTA-tmpj7z8l, SOTA-tmpjh40z, SOTA-tmpx9tka — Deferred/Proposed; cited as related work, its status noted where it bears -->

# LIT-tmpoviwl: Interpretability in the Wild: a Circuit for Indirect Object Identification in GPT-2 small

Wang, Variengien, Conmy, Shlegeris and Steinhardt (2022), Redwood Research
and UC Berkeley, [ARXIV-2211.00593](https://arxiv.org/abs/2211.00593), submitted 1 November 2022. Code in the
Easy-Transformer repository.

## Key takeaways

- **The task and the baseline** (§2): indirect object identification
  (IOI). Sentences from 15 templates, in both orders of the two names,
  with single-token names from a list of 100 and places and objects from
  20 each. Scored by logit difference between the indirect object (IO) and
  the subject (S). Over 100,000 samples GPT-2 small has a mean logit
  difference of 3.56, puts IO over S 99.3% of the time, and gives IO a
  probability of 49%
- **The circuit** (§3, Figure 2): 26 heads in 7 classes. Duplicate-token
  and induction heads (fed by previous-token heads) mark at S2 that S is
  repeated and where S1 was. S-inhibition heads carry that from S2 to the
  final position and steer the name-mover heads' queries away from S. Name
  movers attend to IO and copy it into the logits. Two negative name movers
  write against the answer, and eight backup name movers do the job when
  the main ones are knocked out. 26 heads is 18% of GPT-2 small's 144. The
  paper's "1.1%" counts (head, token position) pairs
- **Path patching** (§3.1, Appendix B): replace a head's output with its
  value on a sentence with three unrelated names, but only along its direct
  paths into chosen receivers (the logits, or another head's query, key or
  value), with every other head frozen. That separates a head's direct
  effect from its effect through later heads. Each effect is averaged over
  more than 200 sentence pairs
- **How knockouts are scored** (§2.1): by mean ablation, not zero
  ablation. The mean is over a three-name distribution (pABC), not over IOI
  sentences, because the IOI mean keeps task information such as "a name
  is repeated". It is taken per template, to keep grammatical roles fixed.
  Zero ablation is rejected because zero is "an arbitrary value" and gave
  "noisy results in practice". No numbers are shown for that
- **Three criteria** (§4): faithfulness (the circuit alone performs like
  the model), completeness (circuit and model stay alike under every
  knockout of circuit nodes), minimality (every node matters under some
  knockout). Faithfulness: the circuit's logit difference is 0.46 below
  the model's, so 87% of it is kept
- **Completeness fails under search** (§4.1, Figure 6): random knockouts
  and knockouts of whole head classes found no gap. A greedy search found
  sets with an incompleteness of up to 3.09, 87% of the model's logit
  difference. Those sets mix heads from several classes and are not
  interpreted
- **Faithfulness does not tell a good circuit from a naive one** (§4.3).
  A naive circuit without backup or negative name movers has a
  faithfulness gap of 0.1, against the full circuit's 0.46. Random and
  class knockouts show it to be incomplete. Under greedy search both
  circuits are equally incomplete
- **Minimality** (§4.2, Figure 7, Appendix K): every head moves the logit
  difference by at least 1% of the model's under a knockout set chosen
  head by head. The weakest backup heads clear it by 0.04 (0.45 → 0.41)
- **Redundancy hides importance** (§3.4, Appendix F): knocking out all
  three name movers costs 5% of the logit difference. Path patching after
  the knockout finds heads with small effects before it now carrying the
  answer, and one negative name mover turns positive. Backup heads are
  the eight above a 2% effect, a threshold the paper says it chose
  "arbitrarily". The guess that dropout causes this is not tested
- **Signals are separable** (Appendix A, Figure 9): patching S-inhibition
  outputs from six counterfactual datasets gives logit differences fitted
  by 2.31·S_pos + 0.99·S_tok, with a mean error of 7%. The position of S1
  matters more than S's identity. Patching induction and duplicate-token
  outputs with the position signal changed reproduces at least 88% of the
  S-inhibition drop, and with only the tokens changed under 8%
- **MLPs are left out by choice** (§3, Appendix J): no MLP is
  intervened on. One at a time, only MLP0 matters. Knock out all MLPs
  after the first and the logit difference falls to −1.1
- **A prediction from the circuit, tested** (§4.4, Figure 8): add a
  sentence repeating IO, and the model puts S over IO 23.4% of the time
  (logit difference 1.23). Repeating S instead gives 0.4% (3.64). The
  authors say a search without the circuit could have found it

## Standing in the anthology

**Filed as the record's first circuit paper, and as evidence about how
circuits are scored more than about IOI.** The circuit is one model and
one task. What travels is what §4 found when the authors tested their own
circuit. Mean logit difference kept by the circuit, the paper's faithfulness
measure, was met equally by a circuit the paper shows to be
incomplete. A completeness test that samples knockouts at random passed
both circuits, and a greedy one failed both. The main name movers looked
nearly dispensable under knockout because other heads compensated. Each
of these says an ablation score depends on what else is ablated and with
what. The paper reports them as limitations of its own result, in the
body.

**The record's interpretability practices bear on it in three places.**
[SOTA-342](../practices.d/SOTA-342.md) says not to normalize a sparse autoencoder's fidelity by zero
ablation. This paper had already given up zero ablation for circuit
scoring in 2022, and replaced it with a mean over a distribution chosen to
remove task information. Its reason is a sentence and an unmeasured
"noisy", so it is adoption, not evidence ([DP-005](../../docs/design-principles.md#dp-5)). It also shows that
"mean ablation" is not one baseline: the result depends on the reference
distribution. [SOTA-310](../practices.d/SOTA-310.md) asks that a circuit passing its criteria be treated
as one of many. That rests on [LIT-504](LIT-504.md)'s enumeration in small MLPs, and
this paper is a transformer case from the circuit's own authors. It is
not a count of alternatives. It shows a naive circuit passing faithfulness
as well as the full one, and both failing completeness under search.
[SOTA-343](../practices.d/SOTA-343.md) and [SOTA-378](../practices.d/SOTA-378.md) are not moved. The paper reads a head by projecting
its output onto the unembedding vectors of the two names, at the output
rather than at an intermediate layer, and its footnote 1 says this ignores
the final layer norm.

**The most quoted numbers are the least tested** ([DP-010](../../docs/design-principles.md#dp-10)). "26 heads" is
a count over classes whose functions §3.3 says were partly unvalidated
"due to time constraints". The circuit gets 87% of the logit difference
with every MLP left in place, and MLPs after layer 0 are jointly
necessary. GPT-2 medium is given one preliminary paragraph, which finds
the output heads do not all attend to the names.

Read in full: [NOTE-tmp1qclh](../notes.d/NOTE-tmp1qclh.md).

[SOTA-tmpgnxjk](../practices.d/SOTA-tmpgnxjk.md) takes its three criteria from §4, and its case for searching for the worst knockout set from the circuit that passed random and class knockouts and failed a greedy search by 87% of the behaviour.

[SOTA-tmpj7z8l](../practices.d/SOTA-tmpj7z8l.md) takes from §2.1 its case against zero ablation and its choice of a per-template mean over sentences with the task's information removed, an argument with no comparison behind it. [SOTA-tmpx9tka](../practices.d/SOTA-tmpx9tka.md) takes path patching from §3.1 and Appendix B as the way to trace a circuit back from the logits, and from §3.4 and Appendix A the limit that path patching hides heads which only act once others are removed. [SOTA-tmp2eio0](../practices.d/SOTA-tmp2eio0.md) takes §4.4's adversarial inputs, 23.4% S-over-IO against 0.4% for the control, as its one instance of testing a circuit by a failure it predicts.

[SOTA-tmpfb42i](../practices.d/SOTA-tmpfb42i.md) takes from §3.4 and Appendices F, J and K the instruction not to read a small single-knockout effect as unimportance: three name movers cost 5% together because backup heads took over, and MLPs that each mattered little alone turned the logit difference to −1.1 together. [SOTA-tmpjh40z](../practices.d/SOTA-tmpjh40z.md) takes from §3.3 and Appendices D and H the case of induction heads that pass the signature tests on repeated random tokens and carry a position signal in IOI, the reason it asks for a head's role to be established in each task separately.
