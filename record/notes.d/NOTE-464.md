---
number: 464
status: Read
formerly:
- NOTE-tmp50ji0
paper: LIT-907
title: 'Spectral Filters, Dark Signals, and Attention Sinks'
version: 1
date: '2026-12-09'
summary: >-
  Projects LLaMA-2 activations onto bands of the unembedding's singular
  vectors and measures NLL. In 13B the bottom 5% band carries one thing that
  matters: a large vector an early MLP writes onto the BoS token, the
  attention sink. Swapping that band on every other token barely moves NLL;
  removing it from BoS alone does. Keeping it while dropping 25% of the
  middle at layer 12 costs 2.47 → 2.74 NLL. Interventions at inference on
  13,268 tokens, mostly 13B, NLL only. Attention to BoS is never measured
  after an intervention. Read in full at arXiv v1, appendix included.
---
<!-- pattern-ok-file: retired-citations SOTA-343, SOTA-378, THEORY-063, THEORY-090, THEORY-117, THEORY-127 — Proposed; cited as related work, its status noted where it bears -->

# NOTE-464: Spectral Filters, Dark Signals, and Attention Sinks

Read in full from the arXiv v1 PDF (14 February 2024) as extracted text:
eleven sections, references and Appendices A–D (notation, implementation,
extra filtering results, generation tables). The figures did not survive
extraction. Every heatmap and curve (Figures 2–5, 7–11, 13–20) is recorded
here only as the text describes it. Apart from the one NLL pair in §6 and
the HMLV counts in §7, the paper gives no numbers outside its figures.

## Contribution

A way to ask which part of the residual stream's spectrum, measured in
the unembedding's own basis, a model actually uses, and an answer for
LLaMA-2. The bottom 5% of that spectrum, the part the logit lens almost
cannot see, is not idle. It holds the vector that makes the BoS token an
attention sink. Before this, the sink was known as a pattern of attention
weights ([LIT-191](../literature.d/LIT-191.md)). After it, there is a named component that writes it
(an early MLP), a named place it is written (the U-dark band of the BoS
state), and an intervention showing NLL depends on it.

## Key insight

**The directions that barely affect the logits are the safest place to put
something every head should be able to attend to without importing it.**
A sink exists so a head can park attention mass without changing the
current token's prediction (§5). If the vector the head copies from the
sink lies in directions the unembedding barely reads, copying it changes
little. The model therefore writes its sink into the bottom of the
unembedding spectrum. The paper states the first half and observes the
second. It does not prove that the placement is *why* the band is dark.

## Assumptions

- **Pre-norm decoder with RMSNorm, SwiGLU and RoPE**, untied input and
  output embeddings. RMSNorm gains are folded into the downstream matrices
  (§2), so `W_u` here includes the final norm's gain
- **Basis**: right singular vectors of `W_u = U_u Σ_u V_uᵀ`, and of `W_e`,
  in 20 bands of d/20 by descending singular value. "U-dark" is band 20.
  This is the uncentered spectrum. The first singular vector tracks token
  frequency (footnote 1)
- **Filters** (§4, §6): Φ_u,1:k keeps the top k bands; Ψ_k removes only
  the part of a vector that is dark under *both* `W_e` and `W_u`, beyond
  band k; Ω_u,k keeps bands 1..k plus band 20. "Rnd" removes the same
  number of directions of a random orthonormal basis
- **Where applied**: on one MLP's output, or on the residual stream after
  one layer, at all token positions, one site per run. No result applies
  filters at several layers together
- **Models**: LLaMA-2 7B (32 layers, d = 4096), 13B (40, 5120), 70B (80,
  8192, GQA with 8 KV heads), pretrained base checkpoints only (§2,
  Table 1)
- **Data**: ccnet-405, 405 English CCNet prompts, 13,268 tokens. One repeat
  on 117 DeepMind Code Contest prompts, 14,641 tokens, for 13B
- **Metric**: mean token NLL over the prompts. Generations use nucleus
  sampling, top-p 0.9, T 0.6 (App. B)

## Key results

- **Parameter projections** (§3, Figs 3–4): projecting the columns of
  read matrices and the rows of write matrices onto `V_u` shows heads and
  MLPs equipped to read or write the dark band. Figure 4 shows
  13B/L0/W2 with large values at the right end. Descriptive only
- **MLP filtering, 13B** (§4.1, Fig 7, App. C Fig 16): the MLPs at L0 and
  L3 "dwarf all others". For L3, NLL "remains poor until the last 5% of the
  spectrum is included" under Φ_u and Φ_e, and Ψ sits above random
  throughout. L0 writes mostly into an E-dark subspace that is not
  U-dark. Under Φ_e its NLL stays near 9 until about 90% of directions are
  kept
- **The same MLPs in other sizes** (App. C, Figs 17–18): 7B/L1 behaves
  like 13B/L3. In 70B, L2 and L8 build the sink vector in two steps, and it
  is U-dark but not E-dark
- **Residual-stream filtering** (§4.1, Fig 8, Fig 19): a mild bottleneck
  after L3 raises NLL markedly. Removing only the doubly dark part (Ψ)
  costs more than removing random directions "up until L20-25". For 70B,
  some cells are white because NLL diverged on at least one prompt
- **The BoS state** (§5, Fig 9): after "an initial phase of input
  enrichment", the L3 MLP writes "a vector of large norm and almost
  completely U-dark" onto BoS. It persists until the last few layers, where
  MLPs and heads erase it and write the vector for the first prediction.
  The norms are in the figure only
- **Swap against BoS-only** (§5, Figs 10–11): swapping the filtered bands
  with another prompt's at the same position and layer removes the NLL
  step at band 20. Filtering only BoS shows the step. This is the paper's
  causal evidence that the dark band's function is the sink
- **Ω filters** (§6, Figs 11 right, 13): low NLL even with sizeable parts
  removed. At L12, Ω_u,14 (25% removed) moves NLL from **2.47 to 2.74**.
  "Validated" on code and on 7B and 70B by figure (Figs 19–20), with no
  numbers
- **Generations** (§6.1, Tables 2, 4–7): layers 2–4 most fragile to random
  and Ψ filtering. Ψ often produces repetition, read as over-copying once
  the sink is gone. Ω stays coherent at 10–20% removal at every layer
  shown. Three prompts, one sample each, chosen by the author
- **Attention bars** (§7, Figs 14–15): HMLV token-layer pairs (mean
  received attention above 0.018, variance below 0.01, layers 0–3, BoS
  and the last 4 tokens excluded) number 12,236 of 404,748 in 13B. From
  about L13 their mean U-dark ratio grows well above the population's,
  which stays below 0.75. Their cosine with the BoS state is near zero,
  like everyone else's

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Some LLaMA-2 components are equipped to read and write the bottom 5% of the unembedding spectrum | moderate | §3, Figs 3–4: weight projections. Descriptive; "equipped" is not "used" |
| C2 | Removing the bottom band at an early MLP or after an early layer raises NLL more than removing random directions | moderate | §4.1, Figs 7–8, 16–17, 19: interventions, NLL on 13,268 tokens, 13B in the text and 7B/70B by figure |
| C3 | The bottom band's main function is the attention sink on BoS | moderate | §5, Figs 9–11: the swap and BoS-only interventions, in 13B, on NLL. Attention to BoS is not measured under either intervention, so the sink link is inferred from where the vector sits |
| C4 | NLL stays low when middle bands are removed, as long as the bottom band is kept | weak | §6, Fig 13: one number pair (2.47 → 2.74 at L12, 25%), one layer at a time, NLL only. 7B, 70B and code by figure |
| C5 | Removing the sink makes generation repetitive (over-copying) | weak | §6.1, Tables 2, 4–7: hand-picked samples from three prompts. The mechanism is "consistent with", not tested |
| C6 | Tokens receiving a lot of attention carry more U-dark signal | weak | §7, Fig 15: one correlation on 13B, manually chosen thresholds, no test. The paper calls it inconclusive on whether bars are sinks |
| C7 | The paper "provide[s] an explanation" of attention sinks | weak | Abstract. The *why* is Xiao et al.'s account restated (§5). What is new is the *where*, which C3 supports |
| C8 | A model could be canonicalized to the `V_u` basis and compressed by dropping low bands not used for sinking | unsupported | §9, future work. Nothing is compressed |
| C9 | The residual stream may be used below full capacity in some layers | unsupported | §8, inferred from C4. One layer at a time, and +0.27 NLL is not nothing |

## Method

1. Fold each RMSNorm's gain into the matrix after it. Take the SVD of
   `W_u` and `W_e` and order the right singular vectors by singular value
2. Split each into 20 bands. Build projectors from chosen bands:
   Φ_u,1:k = V_u,1:k V_u,1:kᵀ (top k bands); Ψ_k = I − Φ_e,(k+1):20 Φ_u,(k+1):20
   (Eq. 3); Ω_u,k = [V_u,1:k; V_u,20][V_u,1:k; V_u,20]ᵀ (Eq. 4)
3. At inference, multiply one MLP's output, or the residual stream after one
   layer, by a projector at every position, and measure mean NLL on the
   prompt set. Sweep k and the layer to make a heatmap
4. **Swap variant**: rather than discarding the removed component, replace
   it with the same component from a different prompt at the same position
   and layer. Because the BoS state is the same for every prompt, this
   leaves BoS intact and perturbs everything else
5. **U-dark ratio**: ‖Φ_u,20 h‖ / ‖(I − Φ_u,20) h‖ (Eq. 5), compared
   between HMLV tokens and all tokens by layer

## Concepts

- **Logit spectroscopy** — decomposing an activation by the unembedding's
  singular directions, as an extension of the logit lens
- **U-dark / E-dark** — lying in the span of the 5% of right singular
  vectors of `W_u` (or `W_e`) with the smallest singular values
- **Dark signal** — an activation component in a dark subspace. Named by
  analogy with dark matter, which interacts with light only indirectly
- **Attention sink** — here, the BoS token specifically. The paper treats
  BoS as "by far" the main sink, where [LIT-191](../literature.d/LIT-191.md)'s operational definition
  keeps the first four tokens
- **Attention bar** — a token that later tokens attend to heavily and
  steadily, visible as a bright column in an attention map
- **HMLV** — high-mean low-variance token-layer pair, the paper's
  operational definition of an attention bar

## Connections

It extends the logit lens ([LIT-570](../literature.d/LIT-570.md)), and parameter-space projection onto
the vocabulary after Dar et al. (not in the record). The tuned lens
([LIT-569](../literature.d/LIT-569.md)) is cited and not compared. The phenomenon is Xiao et al.'s
attention sink ([LIT-191](../literature.d/LIT-191.md)), whose remedy of keeping initial tokens in a
rolling cache this paper explains at the level of a vector. Softmax
off-by-one ([LIT-413](../literature.d/LIT-413.md)) appears in one footnote as a way a model might
not need a sink. LASER ([LIT-518](../literature.d/LIT-518.md)) is cited as the nearest spectral work,
which decomposes weight matrices by their own SVD where this paper uses
the unembedding's. The framing of the residual stream as a channel with
differentiated subspaces is Elhage et al.'s ([LIT-893](../literature.d/LIT-893.md)).

Not cited and contemporaneous: Sun et al.'s massive activations
([LIT-190](../literature.d/LIT-190.md)), thirteen days later, which find large input-independent
activations at the first token of LLaMA-2 acting as an attention bias. The
quantization account of no-op heads ([LIT-414](../literature.d/LIT-414.md)), June 2023, is not cited
either.

## Recommendations

- **R1** — When a method removes, compresses or replaces residual-stream
  content (activation projection, low-rank compression of activations,
  cache eviction), test the BoS position separately from the rest; in
  an ungated LLaMA-2-style model it carries an input-independent vector
  that NLL depends on. *Topic:* analysis-and-evaluation.
  *Status:* experimental. *Strength:* moderate (C2, C3). *Applies when:*
  the model was trained with plain softmax attention and no sink token or
  gate
- **R2** — If directions are discarded by the unembedding spectrum, keep
  the bottom band; do not assume the smallest singular directions are the
  cheapest to lose. *Strength:* weak (C4). One model in the text, one
  layer at a time, NLL only
- **R3** — Read the dark band alongside a logit-lens reading; the logit
  lens is close to blind to the band that carries the sink. *Strength:*
  none as a practice. It is a reason to look, and no result here shows
  that looking changes an interpretation

## Bearing on the record

**[THEORY-019](../theory.d/THEORY-019.md) — evidence, at the level of mechanism.** That account says
a softmax head with nothing to attend to sheds its mass on globally visible
positions. This paper does not test the *why*; it restates it. It does
show *how* LLaMA-2 builds the sink: one MLP at layer 3 (13B), 1 (7B) or 2
and 8 (70B) writes a large vector into the BoS state, in the band the
unembedding barely reads, and NLL depends on that vector and not on the
same band elsewhere (the swap). That is an intervention on the model's
activations, which [THEORY-019](../theory.d/THEORY-019.md)'s evidence lacks: its positional case
is the linebreak substitution and the cache eviction, both on inputs. It
also bears on [THEORY-019](../theory.d/THEORY-019.md)'s admission that it "does not explain why
four". This paper says BoS is "by far" the main sink in LLaMA-2, which
suggests four is a property of streaming with RoPE-rotated caches rather
than four sinks. That is a footnote observation, not a measurement.

**[LIT-190](../literature.d/LIT-190.md) — independent corroboration, not yet joined.** Two groups, two
weeks apart, found large, input-independent activations in LLaMA-2 that
serve attention: Sun et al. at a few token positions, acting as an
attention bias, and this paper at BoS, serving the sink. Sun et al. locate
theirs at specific feature dimensions; this paper locates its vector in a
spectral band. Both can hold at once, and neither paper checks it.

**[SOTA-134](../practices.d/SOTA-134.md) — not moved.** No gated model is studied. The paper's
evidence is that an ungated model depends on its sink, which is the
practice's existing corollary ("a model without this gate needs its sinks
protected"). It is now that corollary with an activation-level
intervention behind it, on three LLaMA-2 sizes.

**[SOTA-317](../practices.d/SOTA-317.md) — evidence from a different object.** That practice says not
to rank singular directions by magnitude when deciding what to discard,
because the small end of a non-square matrix can carry function. Here the
smallest 5% of the unembedding spectrum, used as a basis for activations,
carries the sink, and a filter that keeps it (Ω) beats one that drops it
(Φ). It is not weight pruning: the matrices are unchanged and
activations are projected. Read it as a second instrument reaching the
practice's instruction, check the small end, not as a replication of
[LIT-517](../literature.d/LIT-517.md)'s result.

**[THEORY-063](../theory.d/THEORY-063.md) and [LIT-526](../literature.d/LIT-526.md) — same spectrum, possible confound.** The
right singular vectors of `W_u` are the eigenvectors of the uncentered
second moment of the unembedding rows, which is the matrix [LIT-526](../literature.d/LIT-526.md)
orders its spectrum by. [THEORY-063](../theory.d/THEORY-063.md) reports that contextual concept
directions concentrate in its low-variance tail. This paper finds, in the
same family (LLaMA-2), that the tail holds a large input-independent sink
vector on BoS and a raised U-dark share on heavily attended tokens. A
difference-of-means direction built from states that include such tokens
could pick up tail mass from the sink rather than from the concept.
Whether [LIT-526](../literature.d/LIT-526.md) excluded those positions was not checked here. That is
a question for its note, not a refutation. It also adds a fourth case to
[THEORY-063](../theory.d/THEORY-063.md)'s count of results in which the small end of a spectrum
carries more than its magnitude suggests, and this one is on the same
matrix.

**[SOTA-378](../practices.d/SOTA-378.md) and [THEORY-090](../theory.d/THEORY-090.md) — a caution for intermediate layers, not a
contest.** Whitening by the inverse unembedding covariance amplifies the
low-variance tail most. At the final layer this paper finds the sink
vector already erased (§5), so the practice's stated domain, output space,
is untouched. The extension that [THEORY-090](../theory.d/THEORY-090.md)'s `promote_when` asks for,
intermediate layers, is exactly where the BoS state carries a large dark
vector. An intermediate-layer test of whitened directions should exclude
the first position or show that it does not matter. The practice's
covariance is presumably centered and this paper's spectrum is not, so the
tails are similar and not identical.

**[SOTA-343](../practices.d/SOTA-343.md) — not moved.** It extends the logit lens and does not compare
with the tuned lens.

**[THEORY-117](../theory.d/THEORY-117.md) — no bearing.** Its attention bars are the kind of token
the separator debate is about, but the paper does not say which tokens
they are, and its result is that it cannot tell whether they are sinks.

**[THEORY-127](../theory.d/THEORY-127.md) — consistent, not tested.** That account says removing a
sink is harmful when nothing replaces it. This paper removes the sink
from a model trained with one and NLL rises, which both accounts predict.
No QK-norm model is studied.

**What it is not.** Not adoption, and not a contradiction of anything in
the record. It is evidence about mechanism, by intervention, in one
model family.

## Limitations

- **One family, base checkpoints only**, and nearly every stated number is
  13B. The paper names this limit (§10)
- **NLL is the only measurement.** The sink link is inferred: no figure
  shows attention to BoS before and after a filter
- **13,268 tokens of English web text**, plus one code repeat for 13B.
  The paper says why: the number of conditions limited the sample
- **One layer at a time.** No result removes bands at several layers
  together, so C4 and C9 say nothing about a model compressed throughout
- **Band granularity is 5%.** "The bottom band carries the sink" cannot
  separate a few directions from the whole band
- **The §7 thresholds were chosen by looking at attention maps**, and no
  statistical test accompanies "significant" in the introduction
- **Generations are illustrative**: three prompts, one sample each,
  sampled at T 0.6
- Of this note: no figure was inspected. Curves, heatmaps and the 7B and
  70B results are recorded only as the text describes them

## Open questions

- Does filtering the U-dark band of the BoS state remove the attention to
  BoS, or only raise NLL? The paper's argument needs the first and
  measures the second
- Are the U-dark BoS vector and [LIT-190](../literature.d/LIT-190.md)'s massive activations the same
  object? Project the massive-activation dimensions onto `V_u`
- Does a model trained with an output gate ([SOTA-134](../practices.d/SOTA-134.md)), a sink token or
  softmax off-by-one ([LIT-413](../literature.d/LIT-413.md)) still use its dark band, and for what? This
  is the paper's own motivating hypothesis, global features kept out of
  the next-token prediction, which the sink displaced and nobody tested
- Does Ω filtering at every layer at once keep NLL low, and at what
  fraction removed? That is the test the §9 compression idea needs
- A large dark component inflates the RMS that the final norm divides by,
  which would flatten a logit-lens reading of any state carrying it. That
  is this note's inference, not the paper's, and nothing here measures it
