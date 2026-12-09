---
status: 'Read'
paper: 'LIT-tmp0vi0r'
title: 'Multi-Token Prediction Done Right'
version: 1
date: '2026-12-09'
summary: >-
  The MTP cross-entropy gradient is exactly a KL pull toward the model's own
  next-token distribution plus the next-token data gradient routed into the
  head. Soft-MTP keeps only the first, at no measurable cost. Single runs at
  167M–1.2B, DeepSeek-style heads, K = 3, λ = 1.0, 31.5B tokens: it beats
  standard MTP by small margins on every headline metric. The NTP baseline
  keeps the best in-domain perplexity at every scale. Read in full at arXiv
  v2, appendix included.
---

<!-- inactive-ok-file: THEORY-105 — Proposed; cited as related work, its status noted where it bears -->
# NOTE-tmpppds0: Multi-Token Prediction Done Right

Read in full from the arXiv v2 PDF (23 November 2026) as extracted text:
eight sections, references and Appendices A–E. Figures 1, 3, 4, 5, 6 and 7
were rendered from the PDF and inspected. The loss differences quoted from
Figures 4 and 7 and the shares from Figure 3c are the figures' own printed
labels. Figure 2, a schematic, was not inspected. v1 (28 October 2026) was
not compared with v2.

## Contribution

An exact split of the multi-token-prediction gradient, and a way to train
on only the useful half without materializing any extra logits. Earlier
self-distillation for MTP heads computed an explicit KL, or a top-k
approximation of one, over the vocabulary. That costs memory and does not
fit fused cross-entropy kernels, so frontier models kept plain
cross-entropy. The paper shows plain cross-entropy already contains the KL
gradient. It recovers that gradient exactly with a one-line stop-gradient
change, and shows the change helps a little at every scale it tried.

## Key insight

**An MTP head trained on the data is also being trained on the next-token
head's mistakes.** The k-th head at position t and the NTP head at t + k
predict the same token through the same output matrix. So the head's
cross-entropy gradient is (pull toward the NTP head's distribution) plus
(the NTP head's own error against the one-hot label). The second part
carries all the sampling noise of the label. Its useful part, the NTP
head's error, shrinks as the model improves. Cancel it with the NTP loss's
own backward pass, and the head and trunk get a lower-variance,
NTP-biased signal, which is the signal a speculative drafter needs.

## Assumptions

- The MTP heads and the NTP head share one linear output head W (§3.1).
  The identity and the trick both need it. Each head here has its own final
  RMSNorm, folded into the hidden state (Appendix D)
- The trick needs the NTP hidden state at t + k and the MTP hidden state at
  t on one device. Sequence sharding (context and sequence parallelism)
  needs an extra exchange of up to K hidden-state gradients per shard
  boundary (§7). That is argued, not measured
- Dense LLaMA-style decoders, 36 layers, widths 512–1536, 167M–1.2B
  next-token-path parameters, GPT-2 vocabulary of 50,304, untied
  embeddings, sequence length 2048 (Appendix D, Table 7). No MoE and no
  model past 1.2B
- Muon with update-RMS rescaling on hidden matrices, AdamW elsewhere, peak
  learning rate 5× the GPT-3 value for the size. One fixed schedule per
  scale, not retuned per objective
- MTP weight λ = 1.0 with K = 3 in all main runs. DeepSeek-V4 uses 0.3, then
  0.1, with K = 1 ([NOTE-361](NOTE-361.md)), so the main runs weight MTP far more heavily
  than the adopters
- 31.5B tokens at every scale, about 27 tokens per parameter at 1.2B and
  190 at 167M
- One run per arm everywhere. No seeds, error bars over seeds, or
  significance tests. The error bars in Figure 3c appear to be over training steps,
  which the caption says the shares are averaged over

## Key results

- **Identity** (Eq. 2, Appendix B.3): g_hard = Wᵀ(p⁽ᵏ⁾ − q⁽ᵏ⁾) +
  Wᵀ(q⁽ᵏ⁾ − x), with q⁽ᵏ⁾_t = p⁽⁰⁾_{t+k}. The first term equals
  ∇_h KL(sg(q) ‖ p) exactly (Eq. 3). By linearity of backpropagation, the
  split carries to every parameter upstream of the head, parallel or
  sequential. *Holds when:* the output head is shared
- **Recovery** (Eqs. 4–7, Appendix B.4–B.5): with
  h̃⁽⁰⁾_t = h⁽⁰⁾_t + Σ_k s_k(sg(h⁽ᵏ⁾_{t−k}) − h⁽ᵏ⁾_{t−k}) and
  s_k = λT/(K(T − k)) for mean-reduced losses, the heads and trunk receive
  (λ/(K N_k)) g_KL. The NTP gradient and the output head's gradient are
  unchanged. Verified to machine precision in float64 (§5.1)
- **Bias–variance** (§5.3, Eq. 8): g_res = Wᵀ(q − π) + Wᵀ(π − x), the NTP
  head's error plus zero-mean one-hot noise. Dropping g_res removes the
  noise and biases the heads toward the NTP head instead of the data. An
  argument with no bound attached
- **SNR** (Figure 3, 256 batches of 4 sequences, debiased): residual SNR
  about 4× below KL, 4.1× at 167M and 4.6× at 1.2B. The residual's share of
  the MTP gradient at the trunk is 77%, 78%, 80% and 80%
- **Losses** (Figure 4b–c, final values): NTP loss −0.002, −0.004, −0.009,
  −0.014 against standard MTP. MTP loss +0.009, +0.006, −0.001, −0.007
- **Drafting** (Table 2): teacher-forced KL to the verifier 0.485 → 0.470
  at 167M and 0.384 → 0.364 at 1.2B. Mean acceptance length over five
  domains +1.8% to +2.2%, speedup +1.4% to +1.5%. Standard MTP's speedup
  falls with scale, 1.90× at 167M to 1.74× at 1.2B on FineWeb-Edu, while
  acceptance length rises
- **Zero-shot** (Table 3, eight tasks): averages, NTP / MTP / Soft-MTP —
  167M 47.42 / 46.84 / 46.91; 332M 50.79 / 50.38 / 50.46; 689M 54.79 /
  54.47 / 55.01; 1.2B 56.75 / 56.80 / 57.31. FineWeb-Edu perplexity at
  1.2B 10.572 / 10.891 / 10.741, and NTP's is lowest at every scale
- **Fine-tuning** (Table 4, 1.2B): NTP / MTP / Soft-MTP — HumanEval pass@64
  39.02 / 40.85 / 43.90, MBPP pass@64 58.80 / 59.80 / 61.00, GSM8K 47.69 /
  48.60 / 49.66, MATH-500 24.80 / 23.20 / 25.00
- **Sweeps** (Figure 5, 332M, 7.3B tokens): Soft-MTP has lower NTP and MTP
  loss at λ ∈ {0.25, 0.5, 0.75, 1.0} and at K = 3–8. Lowering λ lowers NTP
  loss for both objectives
- **KL-MTP** (Tables 5–6, 1.2B): explicit KL on heads, trunk and output
  head. 46,990 tokens/s against 49,783, fused-CE peak memory 128.1 GB
  against 107.0. Soft-MTP is level or better on perplexity, accuracy and
  code, and worse on GSM8K (49.66 against 50.34) and MATH-500 (25.00
  against 26.00)
- **Readout rank** (Figure 6): effective rank of the logit map, NTP 496,
  MTP 131, KL-MTP 321, Soft-MTP 437

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | The MTP cross-entropy gradient equals a KL self-distillation gradient plus the routed NTP gradient, exactly | strong | Appendix B: algebra, with a shared output head |
| C2 | The KL gradient can be recovered from the two cross-entropy gradients by straight-through routing, with no extra logits and no measurable cost | strong | Appendix B.4–B.5; float64 check (§5.1); Table 5: same FLOPs, throughput within 0.07%, same fused-CE memory |
| C3 | Soft-MTP gives lower NTP loss than standard MTP, increasingly with scale | moderate | Figure 4b: four sizes, one run each, gaps 0.002–0.014. The two smaller gaps could be seed noise |
| C4 | Soft-MTP drafts better than standard MTP | moderate | Table 2: better at all 4 scales × 5 domains and on verifier KL and TV. Gains about 2% in acceptance length. One run per arm |
| C5 | Soft-MTP improves zero-shot accuracy over standard MTP at every scale | weak | Table 3: +0.07 and +0.08 at the two smaller scales, +0.54 and +0.51 at the larger. Single runs, eight tasks |
| C6 | Soft-MTP improves math and code after fine-tuning | weak | Table 4: one 1.2B pair, one fine-tune each. Code pass@k takes the best of ten temperatures on the test set |
| C7 | The residual has low SNR, falling with scale, yet carries about 80% of the MTP gradient at the trunk | moderate | Figure 3, offline on checkpoints, debiased estimator. "Falls with scale" is 4.1× to 4.6× over four points |
| C8 | The residual interferes with NTP learning | weak | Figure 4a is a unit step in hidden space through a frozen head, which the author calls a proxy. The training-loss gaps in C3 are the direct evidence |
| C9 | Removing the residual is a favourable bias–variance trade that improves with scale | weak | §5.3: an argument. Consistent with C3 and C7, untested past 1.2B |
| C10 | Keeping cross-entropy at the shared output head is why Soft-MTP matches KL-MTP | weak | Figure 6 effective rank, one measurement, scale not stated. Table 6 mixed: KL-MTP wins math |
| C11 | Soft-MTP works with Meta-style parallel heads | weak | Appendix C: one 332M pair, NTP loss −0.0045, MTP loss −0.0001 |
| C12 | Soft-MTP is compatible with DP, ZeRO, expert and pipeline parallelism, and needs only a boundary exchange under sequence sharding | unsupported | §7: an argument; no distributed run is reported |

## Method

Standard MTP (Algorithm 1, DeepSeek-style): the trunk gives h⁽⁰⁾. Head k
takes the previous head's state and the embedding of the token k ahead and
produces h⁽ᵏ⁾. Each state passes its own RMSNorm and the shared head W, and
the loss is L_NTP + (λ/K) Σ_k L_MTP⁽ᵏ⁾, each term mean-reduced over its own
targets.

Soft-MTP adds one line inside the head loop:
`h0[:, k:] = h0[:, k:] + s_k * (hk.detach() - hk)`, with
`s_k = λT/(K(T − k))`. The forward pass is unchanged. In the backward pass
the NTP loss's gradient at position t + k flows, negated and rescaled, into
h⁽ᵏ⁾_t, where it cancels the label term of the head's own cross-entropy
gradient. The output head W still receives both cross-entropy gradients.
KL-MTP, the comparison, minimizes explicit KL(sg(q) ‖ p) with full logits,
so W too receives the KL gradient (Table 1).

## Concepts

- **Hard MTP gradient** — the gradient of the head's cross-entropy against
  the one-hot data label at the head's hidden state
- **Position-aligned NTP distribution** — q⁽ᵏ⁾_t = p⁽⁰⁾_{t+k}, the NTP
  head's prediction of the same token the k-th head at t predicts
- **Residual (g_res)** — Wᵀ(q − x): the NTP head's cross-entropy gradient
  at t + k, as it arrives at the MTP hidden state
- **KL gradient–recovery trick** — getting ∇KL from the difference of two
  cross-entropy gradients under a shared linear head, by stop-gradient
  routing in the forward pass
- **Soft-MTP** — MTP whose heads and trunk receive only the KL component;
  the output head keeps cross-entropy
- **KL-MTP** — explicit KL self-distillation of the heads toward the
  aligned NTP distribution, all parameters receiving the KL gradient

## Connections

The objective being modified is Gloeckle et al.'s auxiliary MTP
([LIT-163](../literature.d/LIT-163.md)). The head architecture is DeepSeek-V3's sequential module
([LIT-160](../literature.d/LIT-160.md)), which the paper lists DeepSeek-V4 ([LIT-139](../literature.d/LIT-139.md)) and Kimi K3
([LIT-131](../literature.d/LIT-131.md)) among the adopters of. Drafting is evaluated with the speculative sampling of
Leviathan et al. ([LIT-376](../literature.d/LIT-376.md)) and Chen et al. ([LIT-375](../literature.d/LIT-375.md)). The self-distillation
target is argued for by analogy to Hinton et al.'s soft targets ([LIT-680](../literature.d/LIT-680.md)).
The SNR estimator is McCandlish et al.'s gradient noise scale ([LIT-017](../literature.d/LIT-017.md)).
The routing is the straight-through estimator as used in VQ-VAE ([LIT-499](../literature.d/LIT-499.md)).
Training uses Muon ([LIT-159](../literature.d/LIT-159.md)) with Moonshot's update-RMS rescaling ([LIT-122](../literature.d/LIT-122.md))
on FineWeb-Edu ([LIT-184](../literature.d/LIT-184.md)), and code fine-tuning uses SmolLM2's Stack-Edu
([LIT-427](../literature.d/LIT-427.md)). The token budget is set against Chinchilla ([LIT-068](../literature.d/LIT-068.md)). The
explicit-KL predecessors, the paper's own NextLat, Kirchenbauer et al. and
Zhao et al., are not in the record, nor are the fused-CE kernels it
preserves (Liger, Cut Cross-Entropy). §7 cites DeepSeek-V4.1-Flash
([LIT-tmpqqtcd](../literature.d/LIT-tmpqqtcd.md)) dropping MTP, and EAGLE-3 ([LIT-185](../literature.d/LIT-185.md)) as a post-trained
drafter.

## Recommendations

- **R1** — If you train MTP heads with a shared output head, route the NTP
  loss's gradient through a stop-gradient term so the heads and trunk
  receive only the KL self-distillation gradient (Soft-MTP), keeping
  cross-entropy at the output head. *Topic:* training-optimization.
  *Status:* experimental. *Strength:* moderate for drafting and NTP loss
  (C3, C4), weak for downstream accuracy (C5, C6). *Applies when:* the
  heads share the LM head, at least up to 1.2B dense
- **R2** — Prefer the recovery trick to explicit KL distillation of MTP
  heads. It costs nothing, where explicit KL costs 5.6% throughput and
  21 GB at 1.2B. *Strength:* strong on cost (C2), mixed on quality (Table 6)
- **R3** — When reporting an MTP result, include a next-token baseline at
  the same token budget and say whether it is compute-matched. This paper
  does include one, which is why its NTP column can be read. *Strength:* not
  a finding of the paper, but what its Table 3 makes visible

## Bearing on the record

**[SOTA-162](../practices.d/SOTA-162.md) (train with auxiliary MTP heads).** This is evidence, from a
non-adopter, and on balance it does not support the practice at this
scale. Table 3 and Table 4 are a controlled comparison of standard MTP
against single-head next-token training. Same trunk, data, token count,
schedule and optimizer, four dense sizes 167M–1.2B, one run each.
DeepSeek-style sequential heads, K = 3, λ = 1.0. Standard MTP had worse
FineWeb-Edu perplexity at every scale, by 3% at 1.2B (10.891 against
10.572). It had a worse zero-shot average at 167M, 332M and 689M, and was
level at 1.2B. After fine-tuning at 1.2B it was ahead on code and GSM8K and
behind on MATH-500. The arms are not compute-matched: the MTP arm used 26%
more FLOPs per token. The trend across sizes is [LIT-163](../literature.d/LIT-163.md)'s, that the benefit
grows with size. So this is consistent with [SOTA-162](../practices.d/SOTA-162.md)'s "the benefit grows
with model size" and does not test it above 1.2B.

[SOTA-162](../practices.d/SOTA-162.md) is `Active` and has no `promote_when`, so there is no promotion
condition to meet. Its `consensus_note` says "no adopter ablates it" and
calls [LIT-tmpgswbk](../literature.d/LIT-tmpgswbk.md)'s Table 5 "the one other measurement". The first remains
true, since this paper is not an adopter. The second is no longer true:
this paper is a second measurement, at four sizes rather than one, and
mostly null-to-negative for standard MTP below 1.2B.

[SOTA-162](../practices.d/SOTA-162.md)'s summary says "No training-time overhead", and its body says
"Reported at no overhead in training time". That is [LIT-163](../literature.d/LIT-163.md)'s claim for
its parallel heads. For DeepSeek-style heads of one transformer layer each,
K = 3 on a 36-layer model, Table 5 measures 26% more matmul FLOPs, 21%
lower throughput and 12% more peak memory with fused cross-entropy, at 1.2B
on one H200. The practice's claim is about one head design, and the record
does not say so.

[SOTA-162](../practices.d/SOTA-162.md)'s "the double motive, which nobody has separated" is not separated
here either, but the decomposition shows where the two motives sit in the
gradient. The KL component is the part that serves drafting. The residual
is the part that supervises the head against the data. Removing the
residual improved both drafting and next-token loss, which is evidence
that, at this scale, the data-supervised part of MTP was not what helped
the trunk.

**[SOTA-227](../practices.d/SOTA-227.md) (speculative decoding with an accept-reject rule).** Use, not
evidence for the practice. Table 2 runs it with MTP heads as drafters. That
is a measurement of drafter quality, about 2% in acceptance length, and not
of the decoding rule.

**[LIT-163](../literature.d/LIT-163.md) and [LIT-160](../literature.d/LIT-160.md).** Extended and compared against, as declared on the
LIT note. [LIT-163](../literature.d/LIT-163.md)'s takeaway "Improved downstream capability at no overhead
in training time" carries the same unqualified overhead claim as [SOTA-162](../practices.d/SOTA-162.md).
[LIT-160](../literature.d/LIT-160.md)'s standing records no measurement of MTP beyond the [LIT-tmpgswbk](../literature.d/LIT-tmpgswbk.md)
null, and this paper adds a four-scale controlled run of its MTP design.

**[LIT-tmpgswbk](../literature.d/LIT-tmpgswbk.md).** Agreement. Its 260M-active MoE null for both MTP
designs and this paper's 167M–689M dense result for standard sequential MTP
point the same way.

**[LIT-tmpqqtcd](../literature.d/LIT-tmpqqtcd.md).** No bearing on the evidence. The paper restates that
DeepSeek-V4.1-Flash dropped MTP and gives no reason beyond what that
report gave, which was none.

**[THEORY-105](../theory.d/THEORY-105.md) (soft targets carry the teacher's similarity structure).** The
paper cites Hinton for why a soft target suits an MTP head. Its own §5.3
account is a different one: lower variance, at the cost of bias toward the
teacher. Nothing here separates the two accounts.

**Candidate documents.** A `Proposed` practice from R1, extending [SOTA-162](../practices.d/SOTA-162.md).
A `Proposed` theory from C9, that the MTP residual is mostly one-hot
sampling noise whose signal shrinks with scale. What would test it is a
scale or token-count sweep in which the Soft-MTP gain stops growing.

## Limitations

- One run per arm in every table and figure, and one author. Several
  headline gaps (zero-shot +0.07 and +0.08, MTP loss −0.001, NTP loss
  −0.002) are of a size a second seed could reverse
- Largest model 1.2B dense at 31.5B tokens. "Increasingly so with scale"
  rests on four points, and frontier relevance (§7) is argued, not run
- λ = 1.0 and K = 3 are heavier than DeepSeek's practice (λ 0.3 → 0.1,
  K = 1). The sweep that varies them is at 332M with no NTP arm
- Code pass@k is the best over ten sampling temperatures chosen on the
  test benchmark, for every arm
- The NTP baseline is not compute-matched with the MTP arms, and the paper
  does not discuss that its NTP baseline has the best in-domain perplexity
- Figure 6's scale and checkpoint are not stated
- The Meta-style result is one pair at 332M with gaps of 0.0045 and 0.0001
- Of this note: Figure 2 was not inspected, and figure values were read
  from the printed labels, not from data

## Open questions

- Does Soft-MTP's gain over standard MTP keep growing past 1.2B, or past
  27 tokens per parameter, as §5.3 predicts?
- At the adopters' weight (λ 0.3 → 0.1, K = 1), does standard MTP still
  cost next-token perplexity against an NTP baseline, and does Soft-MTP
  close it?
- With the residual removed, is the trunk still being taught to look
  ahead? The KL target is the model's own NTP prediction at t + k, so any
  look-ahead signal now comes from the model, not the data
- Do seeds confirm the sub-0.1 zero-shot gaps at 167M and 332M?
- What do the effective-rank collapse under standard MTP (131 against 496)
  and the falling speedup with scale (1.90× to 1.74×) mean for larger
  adopters' heads?
