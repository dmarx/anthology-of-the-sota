---
status: 'Read'
paper: 'LIT-tmpxdztf'
title: 'EAGLE: Speculative Sampling Requires Rethinking Feature Uncertainty'
version: 1
date: '2026-12-09'
summary: >-
  A one-layer draft head reads the target's last hidden state and the token
  sampled one step later, predicts the next hidden state, and reuses the
  target's frozen output head. It is verified exactly over a fixed tree.
  Batch 1, single runs: 2.78–3.07× on MT-bench greedy and 2.13–2.68× sampled,
  against Hugging Face decoding, and 1.82× over gpt-fast. The shifted token is
  the one ablated idea (1.9× to 2.8× on Vicuna 7B). The Medusa and Lookahead
  comparisons are copied numbers. Read in full at arXiv v3, appendix
  included.
---
<!-- inactive-ok-file: SOTA-157, SOTA-229, SOTA-tmpo8yhr — Proposed; cited as related work, its status noted where it bears -->

# NOTE-tmpbte08: EAGLE: Speculative Sampling Requires Rethinking Feature Uncertainty

Read in full from the arXiv v3 PDF (4 March 2025) as extracted text: six
sections, references, Appendix A (tree structure, multi-round speculative
sampling) and Appendix B (Table 8). v1 is 26 January 2024, and v1 was not
compared with v3. The plots in Figures 4, 7 and 8 and the tree in Figure 9
did not survive extraction. Their numbers are recorded only where the text
quotes them. The bar labels of Figures 1 and 2 survived, scrambled. The
EAGLE values were checked against Table 7's batch-1 column and §4.1. The
baseline bars were attributed by matching the ratios §4.1 quotes.

## Contribution

A draft model for speculative sampling that is a small head on the target
rather than a separate small language model, and that stays exact under
sampling. Earlier heads on the target's features either drafted in parallel
from one feature, as Medusa did, or accepted lossily. Separate drafters were
missing at the smallest size in a family, and too costly at the next size
up. EAGLE runs one decoder layer autoregressively over the target's hidden
states. It conditions each step on the token actually sampled, and it
verifies a tree of drafts with [LIT-376](../literature.d/LIT-376.md)'s rule applied recursively.

## Key insight

**A hidden state does not determine the next hidden state, because a token
was sampled in between.** From the feature for "I", the next feature depends
on whether "am" or "always" was drawn (Figure 3). A regressor that sees only
features has to predict an average of branches. Give it the sampled token as
well, advanced one step, and the ambiguity is gone. Everything else in the
design is cheap reuse: the target's embedding and LM head, a fixed public
dataset, and one layer. The paper's other observation, that features are
more regular than tokens, is real in its ablation but small.

## Assumptions

- White-box access to the target: its last hidden state at every verified
  position, its embedding table and its LM head. The draft shares the
  target's vocabulary by construction
- Decoder-only targets from two families plus one MoE: Vicuna 7B, 13B and
  33B, LLaMA2-Chat 7B, 13B and 70B, and Mixtral 8x7B Instruct. All are
  chat-tuned, and the draft is trained on chat data (ShareGPT)
- Batch size 1 for every speedup except Table 7. "Like other speculative
  sampling-based methods, EAGLE primarily focuses on latency rather than
  throughput" (§4)
- FP16. The hardware for the main tables is not stated. RTX 3090 and
  4×A100 40G appear for gpt-fast, the batch study and training
- One draft tree, chosen "based on intuition" and "not rigorously
  optimized", for every model and experiment (Appendix A.1)
- One run per cell. No seeds, variance, prompt counts or generation
  lengths are reported

## Key results

- **MT-bench, batch 1, against vanilla decoding** (Figures 1 and 2,
  Table 7): at temperature 0, Vicuna 7B, 13B and 33B reach 2.90×, 3.07×
  and 2.95×, and LLaMA2-Chat 7B, 13B and 70B reach 2.78×, 3.03× and 3.01×.
  At temperature 1 the six reach 2.13×, 2.32×, 2.40×, 2.22×, 2.68× and
  2.67×
- **Other tasks** (Table 1): at temperature 0, HumanEval 3.17–3.76×, GSM8K
  2.91–3.25× and Alpaca 2.78–3.03×. At temperature 1, 2.39–2.92×,
  2.34–2.82× and 2.21–2.66×. τ is 3.29–4.52 across these
- **Acceptance** (Table 2, MT-bench, chain drafts): 0-α, with every input
  feature exact, is 0.74–0.79 at temperature 0 and 0.71–0.73 at 1. 1-α to
  4-α, with one to four of the draft's own features in the input, sit at
  0.64–0.74. The drop from 0-α to 1-α is the cost of feature error, and
  the flat tail is the paper's evidence that errors do not compound
- **Mixtral 8x7B** (Table 3): 1.50×, τ 3.25. The paper attributes the
  lower gain to MoE verification, which reads more experts' weights when
  several tokens are scored
- **Input ablation** (§1, §4.3.2, Figures 4 and 8, Vicuna 7B, MT-bench).
  At temperature 0 the text gives token-only 1.5×, feature-only 1.9× and
  feature plus shifted token 2.8×. A fourth arm, feature plus unshifted
  token, is described as having 0-α similar to feature-only and a
  "significantly improved" 1-α. Its numbers are in the plot only.
  Temperature 1 is plotted and not quoted
- **Tree against chain** (Table 5, Figure 7, temperature 0): τ rises from
  2.97–3.23 to 3.62–3.98, by 0.62–0.75. Speedup rises by about 0.3–0.5, and
  chain-only drafting gives 2.3–2.7×
- **Training data** (Table 6, LLaMA2-Chat 7B, MT-bench, temperature 0):
  fixed ShareGPT answers give 2.78× and τ 3.62. Answers regenerated by the
  target give 2.88× and τ 3.75
- **Baselines run by the authors** (§4.1, Figure 1): [LIT-376](../literature.d/LIT-376.md)'s speculative
  sampling with the family's 7B as the drafter, best draft length from 2
  to 10. No gain on 13B, 1.12× on 33B, 1.88× on LLaMA2-Chat 70B.
  DistillSpec, trained on EAGLE's data with forward KL, is about 2.1× on
  70B (figure label)
- **Baselines copied** (Figure 1 caption): Medusa about 1.9–2.0× on Vicuna,
  Lookahead about 1.45–1.64× on LLaMA2-Chat (figure labels), from their own
  reports. The ratios are 1.47–1.60× and 1.70–2.08×
- **Batch and throughput** (Table 7, temperature 0): Vicuna 7B goes 2.90×,
  2.87×, 2.65× and 2.76× at batch 1–4, and LLaMA2-Chat 70B goes 3.01×,
  2.81×, 2.50× and 2.40×. Throughput is 1.97× and 1.99×, comparing each
  method at its own largest batch that fits in memory: 8 against 7 on a
  24G RTX 3090, and 5 against 4 on 4×A100 40G. The tree is dropped at
  batch 7
- **With gpt-fast** (Table 4, LLaMA2-Chat 7B, RTX 3090, temperature 0):
  100.2 tokens/s against gpt-fast's 55.1 in FP16, and 160.4 against 106.9
  in int4. Hugging Face decoding runs at 24.5

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | EAGLE's output distribution is exactly the target's, greedy and sampled | strong for the chain, cited for the tree | §2 uses [LIT-376](../literature.d/LIT-376.md)'s proof. The tree recursion (Algorithm 1) is attributed to SpecInfer and not proved here. No empirical check, by design |
| C2 | Feeding the draft the token sampled one step ahead removes the sampling ambiguity and is what makes the method work | moderate | Figures 4 and 8: 1.9× to 2.8× on Vicuna 7B. One target, single runs, values read from plots |
| C3 | Autoregression over features is "simpler" than over tokens | weak | Figure 4: 1.5× against 1.9×, at one fixed draft size. §4.3.2 narrows it to "slightly better" when draft parameters are limited |
| C4 | EAGLE is 1.5–1.6× faster than Medusa and 1.7–2.1× faster than Lookahead | weak | Baseline numbers copied from other reports, on hardware and software this paper does not match |
| C5 | EAGLE is 2.7–3.5× faster on LLaMA2-Chat 70B and doubles throughput | moderate | Tables 1 and 7 and Figures 1 and 2: batch 1 against Hugging Face decoding, single runs. Throughput at each method's own maximum batch, greedy, MT-bench only |
| C6 | The draft is insensitive to training data, so a fixed dataset suffices | weak | Table 6: one comparison, 2.78× against 2.88×. The source of the answers is varied, never the volume |
| C7 | Feature errors do not accumulate badly | moderate | Tables 2, 3 and 8: 1-α to 4-α are nearly flat on every target and task |
| C8 | Tree drafting adds about 0.6–0.8 to τ and 0.3–0.5 to speedup, at batch 1 | moderate | Table 5: six targets, MT-bench, greedy. The tree is fixed and unoptimized, and at batch 7 a chain is used instead |

## Method

**Drafting** (§3.1). Let f_i be the target's last hidden state at position
i and t_{i+1} the token sampled from it. To predict f_{i+1} the head takes
the sequence of features F_{1:i} and the tokens T_{2:i+1}, one step ahead of
the features. It embeds the tokens with the target's embedding,
concatenates them with the features to width 2d, and maps them back to d
with an FC layer. One decoder layer outputs f̂_{i+1}. The target's LM head
turns f̂_{i+1} into p̂_{i+2}, from which t̂_{i+2} is drawn. f̂ and t̂ are
appended, and the head runs again. Five passes build a tree: the top k
children at temperature 0, k samples at temperature 1, with k = 4 at the
root.

**Training** (§3.2). L = SmoothL1(f_{i+1}, f̂_{i+1}) + 0.1 · CE(p_{i+2},
p̂_{i+2}). The cross-entropy is about ten times larger in value, so the
weight roughly balances the two. The data is ShareGPT, 68K dialogues with
their original answers. Input features get U(−0.1, 0.1) noise. AdamW with
(0.9, 0.95), learning rate 3e-5, gradient clipping 0.5. The target is
frozen.

**Verification** (§3.3, Appendix A.2). The target scores every tree node in
one pass with a tree attention mask. At each node, multi-round speculative
sampling tries the k children in turn under [LIT-376](../literature.d/LIT-376.md)'s ratio test. After
each rejection it replaces the target distribution with the normalized
positive residual, and it samples from the final residual if every child is
rejected. The accepted tokens' target features seed the next draft.

## Concepts

- **Feature** — the target's hidden state immediately before the LM head.
  The paper calls it "second-to-top-layer". [LIT-185](../literature.d/LIT-185.md) and [SOTA-229](../practices.d/SOTA-229.md) call the
  same thing the top-layer feature
- **Shifted token** — the token sampled at the next position, given to the
  head beside the feature it was sampled from
- **n-α** — the acceptance rate of a chain draft when n of the head's
  input features are its own predictions rather than the target's
- **Average acceptance length τ** — tokens accepted per target forward
  pass, including the target's own token
- **Multi-round speculative sampling** — the ratio test applied in turn to
  several candidate children, each time against the residual left by the
  last rejection

## Connections

The algorithm under it is speculative sampling, from [LIT-376](../literature.d/LIT-376.md) and [LIT-375](../literature.d/LIT-375.md),
and the paper cites [LIT-376](../literature.d/LIT-376.md)'s appendix for exactness. Tree verification
comes from SpecInfer and the head-on-features idea from Medusa. Neither is
in the record, and Medusa is filed concurrently (arXiv 2401.10774).
DistillSpec (arXiv 2310.08461, filed concurrently) is a baseline here,
retrained on EAGLE's data. EAGLE-2 (arXiv 2406.16858, filed concurrently)
keeps this head and makes the tree dynamic. EAGLE-3 ([LIT-185](../literature.d/LIT-185.md), read as
[NOTE-163](NOTE-163.md)) keeps the single layer and the frozen embedding and head. It
removes the feature-regression loss, fuses features from several depths,
and trains on about eight times the data. It reports that this paper's
design stopped improving as data grew.

Later papers use it as a baseline. SpecDiff ([LIT-tmpltvjx](../literature.d/LIT-tmpltvjx.md)) puts EAGLE at
2.73× on Vicuna 33B MT-Bench, from Spec-Bench. DiffuSpec ([LIT-tmpjs8q8](../literature.d/LIT-tmpjs8q8.md))
lists it at 2.76× on Vicuna-33B from published numbers. SpecDiff-2
([LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md)) runs it at 2.24–2.86× on 70B-class targets. DFlash
([LIT-tmpeien5](../literature.d/LIT-tmpeien5.md)) and TiDAR ([LIT-tmps4rqw](../literature.d/LIT-tmps4rqw.md)) cite the line and compare only with
EAGLE-3. Gemma 4's drafter ([LIT-tmp6ag2m](../literature.d/LIT-tmp6ag2m.md)) is EAGLE-shaped: it reads the
target's last hidden state with the token embedding. The MTP heads of
[LIT-163](../literature.d/LIT-163.md), as Kimi K3 ([LIT-131](../literature.d/LIT-131.md)) uses them, end up fine-tuned into a head of
this family.

## Recommendations

- **R1** — Give a feature-reading draft head the token that was actually
  sampled at the next position, not only the target's hidden state.
  *Topic:* inference-optimization. *Status:* standard. *Strength:*
  moderate (C2): one target, single runs. EAGLE-3 keeps the token input.
  *Applies when:* the head drafts autoregressively from the target's
  features under sampling
- **R2** — At batch 1, draft a tree and verify it with tree attention.
  Shrink it toward a chain as batch grows. *Strength:* moderate at batch 1
  (C8). The batch half is the paper's own choice at batch 7 and Appendix
  A.1's untested remark
- **R3** — Train the head on an existing chat corpus before paying to
  regenerate answers with the target. *Strength:* weak (C6). The
  regenerated data was 0.10× better in one comparison
- **R4** — Report speedups against a compiled baseline as well as against
  Hugging Face decoding. *Strength:* not a finding of this paper. Its
  Table 4 shows why: 2.78× against Hugging Face is 1.82× against gpt-fast

## Bearing on the record

**[SOTA-227](../practices.d/SOTA-227.md)** (draft plus accept-reject). This is **evidence** for it, from
outside its two source papers. It is an exact method under the same rule,
at 7B–70B, and it measures the trunk itself as a baseline. With the only
same-family drafter available (7B), plain speculative sampling gave nothing
on a 13B target, 1.12× on 33B and 1.88× on 70B. That is [SOTA-227](../practices.d/SOTA-227.md)'s
`gamma*c` term measured: a drafter at half the target's size bought nothing
on 13B, and a tenth of it bought 1.88× on 70B. One sentence in [SOTA-227](../practices.d/SOTA-227.md) credits the wrong
paper. "What builds on this" says [LIT-185](../literature.d/LIT-185.md) drives the draft toward c ≈ 0
"by making it a single decoder layer matched to the target's structure".
The single layer on frozen embeddings and head is this paper's design,
which EAGLE-3 kept. The batch study is also evidence for [SOTA-227](../practices.d/SOTA-227.md)'s
conditions: at batch 4 the speedup falls from 3.01× to 2.40× on 70B, and
the tree is given up at batch 7. Greedy only.

**[SOTA-229](../practices.d/SOTA-229.md)** (scale the drafter's data, once nothing constrains it to
predict features). This paper is the **design that practice argues
against**, and it neither confirms nor contradicts the scaling account. It
never varies data volume. Table 6 varies only where the answers came from,
so the flattening is [LIT-185](../literature.d/LIT-185.md)'s measurement alone. Two points of detail in
[SOTA-229](../practices.d/SOTA-229.md)'s account of EAGLE. First, the loss was not feature prediction
alone. It was Smooth L1 on the feature plus a token cross-entropy at weight
0.1, which the paper says is about equal in size. "Trained its draft to
predict the target's hidden features and read tokens off them" leaves the
token term out. Second, [SOTA-229](../practices.d/SOTA-229.md)'s account that the feature loss "supplies
multi-step training signal" is consistent with this paper's 1-α to 4-α
staying flat. That is the multi-step robustness EAGLE-3 says it lost when
the loss was removed, and EAGLE also had noise injection for the purpose,
which [SOTA-229](../practices.d/SOTA-229.md) does not mention. The "top-layer" feature in [SOTA-229](../practices.d/SOTA-229.md) is what
this paper calls "second-to-top-layer". They are the same hidden state.

**[SOTA-162](../practices.d/SOTA-162.md)** (auxiliary MTP heads, and "the extra heads are a draft model
you already trained"). This is **contrary evidence of a weak kind** on the
inference half. The paper argues that parallel heads predicting several
tokens from one feature, as Medusa's do and as [LIT-163](../literature.d/LIT-163.md)'s are shaped, cannot
know which token was sampled at the step in between. It quotes Medusa's
draft accuracy at about 0.6 against EAGLE's about 0.8. Its ablation shows
the sampled token is worth 1.9× to 2.8×. The Medusa speedups it sets
against its own are copied, not run, and Medusa's heads are trained after
the fact, not in pretraining. So it does not measure a pretrained MTP head
as a drafter. What it shows is that a head conditioned on the sampled token
drafts better than one that is not, and the record's own adopter, Kimi K3
([LIT-131](../literature.d/LIT-131.md)), fine-tunes its MTP head into an EAGLE-3-style drafter before
using it.

**[SOTA-tmpo8yhr](../practices.d/SOTA-tmpo8yhr.md)** (one-pass diffusion drafter). **No direct evidence**: the
paper has no block drafter. It is the baseline behind three of that
practice's weaker comparisons, [LIT-tmpltvjx](../literature.d/LIT-tmpltvjx.md), [LIT-tmpjs8q8](../literature.d/LIT-tmpjs8q8.md) and [LIT-tmp3f6sn](../literature.d/LIT-tmp3f6sn.md),
and its own numbers say how far they are from matched. Its 70B head is
0.99B trainable, which bears out [SOTA-tmpo8yhr](../practices.d/SOTA-tmpo8yhr.md)'s "about seven times" for
SpecDiff-2's 7B drafter. SpecDiff's "990M" head at 33B counts the target's
frozen embedding and head, and this paper gives 0.56B trainable. Its
training-data result touches the practice's instruction to "train it on the
target's own regenerated responses". For EAGLE that regeneration was worth
2.78× to 2.88×, one comparison. The instruction is DFlash's and is not
contradicted, only shown to be cheap to skip for this kind of head.

**[SOTA-157](../practices.d/SOTA-157.md)** (masked diffusion LM). No bearing.

## Limitations

- Single runs throughout. No seeds, variance or prompt counts
- The hardware, software stack and generation lengths of the main tables
  are not stated. The speedups are against Hugging Face decoding. Against
  gpt-fast the one measured case is 1.82× in FP16
- Medusa and Lookahead are not run. Their numbers are copied from their
  reports
- The central ablation is one target (Vicuna 7B), one benchmark (MT-bench),
  read from plots
- Data volume is never varied. The "low sensitivity to training data" is one
  comparison of answer sources
- Throughput is measured greedy only, at each method's own maximum batch,
  on two targets. Batch above 1 is never measured under sampling
- The tree is hand-picked and the same everywhere. The multi-round rule is
  not proved here, and whether the k children are drawn with replacement is
  not stated
- No quality check of any kind. Exactness is argued, not tested, and FP16
  numerics are not discussed
- Of this note: Figures 4, 7, 8 and 9 were not inspected. The baseline
  values from Figures 1 and 2 were attributed by matching ratios the text
  quotes, and the DistillSpec, Medusa and Lookahead values are approximate.
  v1 was not compared with v3

## Open questions

- Does the shifted-token gain hold at 70B, and under sampling, where
  Figure 8's temperature-1 panel is not quoted?
- Does a pretrained MTP head that conditions on the next token draft as
  well as a head trained for the purpose? That is the comparison [SOTA-162](../practices.d/SOTA-162.md)'s
  "free drafter" needs
- How much of the 3.01× on 70B survives against a compiled baseline at
  that size, and at batch above 1 under sampling?
- Would EAGLE's head have improved with more data had the volume been
  varied, before EAGLE-3 removed the feature loss? [LIT-185](../literature.d/LIT-185.md) says no. This
  paper never asked
