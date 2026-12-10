---
status: Deferred
promote_when: >-
  A study over many heads, in more than one model, that labels each head
  from its attention pattern on natural text, then runs the three checks
  (an off-distribution input only the proposed mechanism can handle, a
  causal test of what sets the pattern, and a test of the head's role in
  the task at hand) and reports how often each check overturns the label.
  What would NOT meet it: another circuit paper that runs these checks on
  its own heads and finds them confirmed, which is use of the procedure,
  not a measurement of what skipping it costs.
consensus: unassessed
consensus_note: >-
  Two groups in the record follow this procedure for induction heads: the
  framework paper that named them (LIT-tmp5kwmu) and the IOI authors
  (LIT-tmpoviwl), who added a causal step and found the heads doing
  something else in their task. Both are uses of the procedure on one model
  each. Nobody has measured how often a pattern-only reading is wrong, so
  where the field stands is not judged here. Read as of 2026-12.
title: "Treat a head's attention pattern as a hypothesis: test it on inputs only the proposed mechanism can handle, find the heads that set it, and establish its role in each task separately"
version: 1
tags:
- analysis-and-evaluation
- attention-techniques
- in-context-learning
date: '2026-12-10'
source:
# LIT-tmp5kwmu (framework) states that a pattern on one text cannot give
# high confidence, tests induction heads on repeated random tokens, and
# checks the K-composition the mechanism needs in the weights.
# LIT-tmpoviwl (IOI) finds the previous-token heads causally, by path
# patching into the induction heads' keys, and shows that heads passing
# the induction tests serve a different function in its task.
- LIT-tmp5kwmu
- LIT-tmpoviwl
introduced_by:
# The procedure (pattern, then off-distribution test, then the mechanism
# in the weights) is the framework paper's two-layer analysis (2021).
- LIT-tmp5kwmu
implementations: []
summary: >-
  Elhage et al. (2021), [LIT-tmp5kwmu](../literature.d/LIT-tmp5kwmu.md), and Wang et al. (2022), [LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md).
  An attention pattern shows where a head looks, not why or to what end.
  Where an induction head attends is set by a previous-token head through
  its keys, and heads that pass the induction tests in GPT-2 small carry a
  position signal in the IOI task rather than copying a token. So test a
  pattern off distribution, find what sets it (in the weights or by
  patching), and test the head's role in your task. Two uses of the
  procedure on one model each; nobody has measured how often skipping a
  step misleads.
---
<!-- inactive-ok-file: SOTA-tmp6ptqm, SOTA-tmpn11ia, SOTA-tmpx9tka — Deferred; cited as related work, its status noted where it bears -->

# SOTA-tmpjh40z: Treat a head's attention pattern as a hypothesis: test it on inputs only the proposed mechanism can handle, find the heads that set it, and establish its role in each task separately

## What to do

When an attention pattern on natural text suggests what a head does, take
it as a hypothesis and run three checks before writing the head's function
down:

1. **Test it where only the proposed mechanism can work.** For a head that
   seems to continue earlier sequences, run it on random tokens repeated, so
   ordinary statistics about which token follows which cannot help, and
   score the behaviour the mechanism predicts (for induction: attending to
   the token after the earlier copy, and raising that token's logit).
2. **Find what sets the pattern.** A pattern can be computed from another
   head's output read through the query or key. Identify that head, either
   from the weights (the composition term the mechanism needs) or causally,
   by patching along paths into this head's keys or queries.
3. **Establish its role in the task you study, separately.** Passing the
   signature tests says what the head can do on those inputs. What it is
   used for in your task is a separate question, answered by intervening on
   its output in that task.

## Why

**A pattern on one text is weak evidence, and the paper that named
induction heads says so.** The framework paper ([LIT-tmp5kwmu](../literature.d/LIT-tmp5kwmu.md)) noticed
induction heads in value-weighted patterns on the first paragraph of
*Harry Potter and the Philosopher's Stone* and wrote that "looking at
attention patterns on a single piece of text — especially a well-known
paragraph like this one — can't give us very high confidence as to how
these heads behave in generality." It then ran the heads on a random token
sequence repeated three times, which it calls "likely the hardest test one
can give them", and checked the mechanism in the weights: every induction
head sits where both its OV circuit and the K-composition term of its QK
circuit have strongly positive eigenvalues.

**Where the head attends is decided elsewhere.** The induction head's key
at each position is built from a previous-token head's output, "shifted one
token back", so the head's query finds the token *after* an earlier copy
of the present one ([LIT-tmp5kwmu](../literature.d/LIT-tmp5kwmu.md), "How Induction Heads Work"). The pattern
points at the right token, and nothing in it says that a different head
made it point there. Read alone, it invites the explanation "this head
looks for the next token", which is not what the head computes.

**The IOI authors found the setting heads causally.** In GPT-2 small,
Wang et al. ([LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md), §3.3 and Appendix D) path-patched into the
induction heads' keys at the position after the first subject and found two
heads, 4.11 and 2.2, with significant effects. Both attend mainly to the
previous token, and on 100 random tokens repeated twice they have the
highest previous-token scores of all 144 heads (Appendix H). That is check 2
done by intervention rather than by reading weights; [SOTA-tmpx9tka](SOTA-tmpx9tka.md) is the
practice for path patching itself.

**Passing the signature tests did not tell them what the heads did in the
task.** The two IOI induction heads, 5.5 and 6.9, are among the five
highest induction scores on repeated random tokens and among the twenty
heads that most raise the next token's logit there (Appendix H). In IOI
their output is used for something else: a position signal that the
S-inhibition heads pass on. Patching their outputs from sentences with the
position of the first subject changed reproduces at least 88% of the drop
that patching the S-inhibition heads causes; patching from sentences with
the names changed and the positions kept, under 8% (§3.3). The authors
write that "in the context we study, Induction Heads perform a different
function compared to what was described in their original discovery."

**The signature also misses heads the task needs, so do not search for a task's heads only among those that pass it.** In the same paper, head 0.10, a duplicate-token head found by path patching into the S-inhibition heads' keys, "doesn't appear on this test" of duplicate-token attention on repeated random tokens, and its behaviour was found only by reading its attention on natural text ([LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md), Appendices C and I); a search that started from the synthetic scores would have left it out.

## Conditions

**Two uses of a procedure, not a test of it.** Each paper reverse-engineers
one model: a two-layer attention-only toy in the framework paper, GPT-2
small on one task in IOI. Neither measures how often a pattern-only reading
would have been wrong. The IOI case shows step 3 changing a conclusion
once.

**The framework paper's weight check is not an ablation.** It never removes
the previous-token head to show the induction behaviour depends on it, and
its eigenvalue statistic is, in its own words, not "a dispositive proof"
(see [SOTA-tmp6ptqm](SOTA-tmp6ptqm.md) on reading that statistic). The figure that located the
K-composition was produced by a bug and later corrected; the composition
with the previous-token head survived the correction ([SOTA-tmpn11ia](SOTA-tmpn11ia.md)).

**IOI skipped its own weight check.** Its §3.3 lists the parameter-level
analysis of the framework paper as a validation "omitted due to time
constraints", so its induction heads are established by patterns and
patching, not by weights.

**The off-distribution input is mechanism-specific.** Repeated random
tokens test induction. For other proposed functions the input has to be
designed for that function, and neither paper says how in general.

**Position encoding matters to step 2.** With learned absolute positions in
the residual stream, induction heads have a second route that does not need
a previous-token head ([LIT-tmp5kwmu](../literature.d/LIT-tmp5kwmu.md), footnote to "How Induction Heads
Work"); its toy models add position only to queries and keys and so exclude
it. Which head sets a pattern can depend on the architecture.

## Source

Elhage, Nanda, Olsson et al. (2021), [LIT-tmp5kwmu](../literature.d/LIT-tmp5kwmu.md), read as [NOTE-tmpv5q8o](../notes.d/NOTE-tmpv5q8o.md).
Wang, Variengien, Conmy, Shlegeris and Steinhardt (2022), [LIT-tmpoviwl](../literature.d/LIT-tmpoviwl.md),
read as [NOTE-tmp1qclh](../notes.d/NOTE-tmp1qclh.md).

## Known implementations

-
