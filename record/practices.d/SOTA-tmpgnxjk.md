---
status: Proposed
promote_when: >-
  A group other than the IOI authors, on a different model or task, scoring
  one circuit by faithfulness, by completeness under non-adversarial
  knockouts (random sets, whole classes, or the circuit's complement), and
  by completeness under a search for the worst knockout set, and reporting
  that the search finds a gap the other tests miss AND that the knockout set
  it finds removes an identifiable mechanism the circuit left out, rather
  than pushing mean-ablated activations off distribution. Ideally a
  deliberately reduced circuit is scored the same way beside it. What would
  NOT meet it: a circuit paper reporting faithfulness and completeness for
  its own circuit, however good the numbers, which is adoption of the
  criteria (DP-005); or another adversarial gap left uninterpreted, which is
  the result already held.
consensus: unreplicated
consensus_note: >-
  One group has shown the criteria separating anything: LIT-tmpoviwl, which
  defined them, found faithfulness unable to tell its circuit from a naive
  one and random or class knockouts unable to find an incompleteness that a
  greedy search put at 87% of the behaviour. One model, one task, no seeds.
  LIT-tmpbjetx, a second group, adopts faithfulness and a completeness
  measured on the circuit's complement, which is one knockout set rather
  than a search, and runs no minimality test; that is uptake of the
  vocabulary, not a replication of the finding (DP-005). Nobody has
  disputed the criteria in what the record holds. Read as of 2026-12.
title: 'Validate a circuit by faithfulness, by completeness searched adversarially over knockouts, and by minimality — not by showing that ablating it hurts'
version: 1
tags:
- analysis-and-evaluation
- concept-geometry
date: '2026-12-10'
source:
# LIT-tmpoviwl (IOI) defines the three criteria and carries the only
# evidence that they discriminate: a naive circuit as faithful as the full
# one, and random and class knockouts passing a circuit a greedy search
# shows 87% incomplete. LIT-tmpbjetx (Sparse Feature Circuits) carries
# faithfulness and complement-ablation completeness over to circuits of SAE
# features, held-out and normalized, which is what this practice's
# instruction looks like on features, and the case of completeness tested
# at one knockout set.
- LIT-tmpoviwl
- LIT-tmpbjetx
introduced_by:
# The three criteria and the instruction to test completeness by searching
# for the worst knockout are stated in IOI §4 (2022).
- LIT-tmpoviwl
implementations: []
summary: >-
  Wang et al. (2022), [LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md), with Marks et al. (2024), [LIT-tmpbjetx](../literature.d/LIT-tmpbjetx.md). A
  circuit that keeps the behaviour on its own (faithfulness) can still miss
  components the model uses: IOI's 26-head circuit keeps 87% of GPT-2
  small's logit difference, a naive circuit without its backup and negative
  heads is closer still, and random and class knockouts find both complete
  while a greedy search over knockout sets opens a gap of 87% of the
  behaviour. So score completeness against the worst knockout you can find,
  and check each node is needed (minimality). One model, one task, no seeds,
  and the gaps the search found are uninterpreted.
---
<!-- inactive-ok-file: SOTA-tmp2eio0, SOTA-tmpfb42i, SOTA-tmpj7z8l, SOTA-tmpx9tka — Deferred/Proposed; cited as related work, its status noted where it bears -->

# SOTA-tmpgnxjk: Validate a circuit by faithfulness, by completeness searched adversarially over knockouts, and by minimality — not by showing that ablating it hurts

## What to do

You have a candidate circuit: a subgraph of heads, neurons or dictionary
features that you claim carries a behaviour, measured by some metric `F`
with everything outside the circuit knocked out (ablated to a reference
value). Before describing it as the mechanism, score it three ways
([LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md), §4):

1. **Faithfulness.** Run the circuit alone, everything else knocked out,
   and report how much of the full model's `F` it keeps, on inputs not used
   to find it.
2. **Completeness, searched adversarially.** For knockout sets `K` inside
   the circuit, compare the circuit and the full model with `K` removed
   from both: `|F(C \ K) − F(M \ K)|` should stay small for every `K`. There
   are exponentially many, so **search for the worst one**, for instance
   greedily, node by node. Random subsets, whole classes of nodes, and the
   single set `K = C` (ablating the whole circuit and asking whether the
   rest of the model still performs) are worth running and are not enough.
3. **Minimality.** For each node, exhibit a knockout set under which
   removing that node still moves `F` by a stated amount, so that nothing
   in the circuit is there for no reason.

And score a **deliberately reduced circuit** beside yours on all three, so
the reader can see whether the criteria separate the circuit you claim from
a simpler one that would have been easier to state.

What this replaces is the habit of validating a circuit by necessity alone:
ablate it, the behaviour drops, done. That shows the circuit's components
matter. It does not show the circuit is all that matters, and a model with
redundant routes will pass it with half its mechanism missing.

## Why

**Faithfulness does not separate a circuit from a naive one.** IOI's
circuit of 26 heads keeps a mean logit difference within 0.46 of GPT-2
small's 3.56, so 87% of it ([LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md), §4). A naive circuit with the
name movers, S-inhibition, induction, duplicate-token and previous-token
heads, but no backup or negative name movers, scores a faithfulness gap of
0.1, closer to the model than the full circuit (§4.3). By faithfulness
alone the circuit missing two classes of heads looks better. A likely
reason, which the paper does not draw: the negative name movers write
against the answer, and knocking both out of the full circuit raises its
logit difference to 4.07, above the model's 3.56 (Appendix K, Figure 20).
A gap measure can reward leaving out a component that pulls the other
way.

**Non-adversarial completeness tests pass a circuit that is not complete.**
On the same circuit, ten uniformly random knockout sets, each whole class
of heads, and the empty set all gave small incompleteness scores, which
"suggested to us that our circuit was complete" (§4.1, Figure 6a). A
greedy search over knockout sets, ten runs keeping the five best sets
(Appendix M), found sets with an incompleteness score of **3.09, 87% of
the model's logit difference**. Random and class knockouts did expose the
naive circuit; under greedy search the full and naive circuits were about
equally incomplete (§4.3). The authors report the failure of their own
circuit in the body, which is why it is worth carrying.

**Why ablation-hurts misses it: components stand in for each other.**
Knocking out all three main name-mover heads costs only 5% of the logit
difference, because other heads take over the job, and path patching after
the knockout finds eight backup name movers that had small effects before
it (§3.4, Appendix F). The paper's own toy case is the clean version: two
identical sub-circuits joined by an OR. Either one alone is faithful, and
ablating either one leaves the behaviour intact because the other remains;
only a completeness test with `K` set to the found sub-circuit, comparing
what is left of the circuit with what is left of the model, shows the
second one is missing (§4.1).

**Minimality is cheap and catches padding.** In IOI every head moves the
logit difference by at least 1% of the model's under a knockout set chosen
for it (§4.2, Figure 7). The margin is thin at the bottom: the two weakest
backup name movers move it from 0.45 to 0.41 (Appendix K, Figure 20). The
knockout set has to be chosen per node, since for a redundant node the
effect only shows once its stand-ins are gone.

**On dictionary features the same criteria travel, and the search did
not.** [LIT-tmpbjetx](../literature.d/LIT-tmpbjetx.md) scores circuits over SAE features and SAE error terms
for subject-verb agreement in Pythia-70M and Gemma-2-2B by faithfulness,
normalized as `(m(C) − m(∅)) / (m(M) − m(∅))` against the fully
mean-ablated model, on held-out contrastive pairs, and by completeness
measured as the faithfulness of the complement `M \ C` (§3.2, Figure 3).
That completeness is IOI's test at the single set `K = C`: ablate the
whole circuit and see whether the rest of the model still does the task.
Its finding, that "we can eliminate the model's task performance by
ablating only a few nodes from our feature circuits", is a necessity
result, the ablation-hurts check this practice says is not enough. The
paper runs no minimality test and no search over knockout sets, and the
circuits it interprets in detail keep a faithfulness of 0.21 (§3.3). It is
the instruction carried to features, and an instance of stopping at the
first completeness test.

## Conditions

**One model, one task, no seeds.** Everything above about what the
criteria catch is GPT-2 small on indirect object identification from 15
templates, with mean logit difference as the only metric and no variance
reported for any circuit-level number ([LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md)). The feature-circuit
paper is two small models and single runs. Whether the adversarial gap is
as large, or as easy to find, in other circuits is unmeasured.

**The gap the search finds is uninterpreted.** The greedily found sets mix
heads from several classes and "were usually not semantically
interpretable" (§4.1, Appendix M, Figure 22). Whether 3.09 is a mechanism
the circuit misses or an artefact of mean-ablating many heads at once,
pushing the rest off distribution, nobody has shown. A large adversarial
incompleteness is a reason to keep looking, not by itself a located
omission.

**Every number depends on the ablation.** IOI knocks out by the
per-template mean over a three-name distribution chosen to remove the
task's information (§2.1); the feature-circuit paper uses position-specific
means after it for faithfulness and zero ablation elsewhere. No result
here is shown under another ablation, so state which you used, and over
what distribution, beside every score.

**The greedy search, as printed, maximizes something narrower than its
text says.** Algorithm 3 adds at each step the node whose removal most
changes the circuit's own `F`, `|F(C \ (K ∪ {v})) − F(C \ K)|`, and the
text describes it as optimizing the incompleteness score. Either works as a
search; say which you ran.

**Faithfulness is not one quantity across papers.** IOI reports an
absolute gap in logit difference; the feature-circuit paper a ratio against
the fully ablated model, computed on the last two thirds of the circuit
only, because its early layers are token-specific (§3.2). The numbers do
not compare.

**Passing all three does not make the circuit the mechanism.** These
criteria say whether a circuit is adequate. [SOTA-310](SOTA-310.md) says that adequacy
is satisfied by many circuits at once, by exhaustive enumeration in small
MLPs, and asks you to report what you did to rule the others out. The two
stack: run these, then report how many others would also have passed.

**The backup heads are also an instruction of their own.** [SOTA-tmpfb42i](SOTA-tmpfb42i.md)
takes the same §3.4 and Appendix J results as the rule for reading any one
component's ablation: a head or MLP whose knockout alone costs little may
still carry the behaviour once what stands in for it is knocked out too.

Which ablation to state is [SOTA-tmpj7z8l](SOTA-tmpj7z8l.md) (a mean over a named distribution, not zero); how the circuit is found in the first place is [SOTA-tmpx9tka](SOTA-tmpx9tka.md) (path patching back from the output); and a test on inputs the circuit was not fitted to, a failure it predicts, is [SOTA-tmp2eio0](SOTA-tmp2eio0.md).

## Source

Wang, Variengien, Conmy, Shlegeris and Steinhardt (2022), [LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md),
read as [NOTE-tmp1qclh](../notes.d/NOTE-tmp1qclh.md). Marks, Rager, Michaud, Belinkov, Bau and Mueller
(2024), [LIT-tmpbjetx](../literature.d/LIT-tmpbjetx.md), read as [NOTE-tmptss75](../notes.d/NOTE-tmptss75.md).

## Known implementations

-
