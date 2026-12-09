---
status: Active
title: 'Gemma 2: Improving Open Language Models at a Practical Size'
version: 1
tags:
- model-architecture
- training-optimization
- attention-techniques
- inference-optimization
- model-stability
- adaptation-and-tuning
- analysis-and-evaluation
date: '2026-12-09'
published: '2024-07-31'
arxiv: '2408.00118'
first_author: 'Gemma Team'
keywords:
- 'knowledge-distillation'
- 'local-global-attention'
- 'sliding-window-attention'
- 'grouped-query-attention'
- 'logit-soft-capping'
- 'pre-and-post-norm'
- 'deep-versus-wide'
- 'open-models'
- 'model-merging'
implementations:
- huggingface.co/google/gemma-2-27b
extends:
- LIT-tmpdxc9g
summary: >-
  Gemma Team, Google DeepMind (2024), [ARXIV-2408.00118](https://arxiv.org/abs/2408.00118). Three
  decoder-only models, 2.6B, 9B and 27B, trained on 2T, 8T and 13T tokens.
  The 2B and 9B learn from a teacher's next-token distribution instead of
  the one-hot target; the 27B is trained from scratch. Local 4096-token
  sliding-window and global 8192-token attention alternate 1:1, with GQA,
  tanh soft-capping of attention and output logits, and RMSNorm before and
  after every sublayer. The 1:1 layout, the soft-cap and the double norm are
  not ablated. Five small ablations are, each with one run per arm, and the
  benchmarks unnamed. Distillation takes a 2B at 500B tokens from 60.3 to 67.7 on a
  three-benchmark average. At 9B, GQA scores 50.8 against MHA's 50.3 and
  deep scores 52.0 against wide's 50.8. Shrinking the window from 4096 to
  1024 at inference moves validation perplexity from 1.63 to 1.64, and no
  speed is measured.
extended_by:
- LIT-tmp8r12e
---

# LIT-tmpycr7b: Gemma 2: Improving Open Language Models at a Practical Size

Gemma Team, Google DeepMind (2024), [ARXIV-2408.00118](https://arxiv.org/abs/2408.00118), submitted 31 July
2024; read at v3 (2 October 2024). Core contributors listed first are
Riviere, Pathak, Sessa and Hardin. Weights released. The second generation
of the Gemma family. It extends Gemma 1 ([LIT-tmpdxc9g](LIT-tmpdxc9g.md)) directly: the
same tokenizer, data filtering, 8192-token context, RoPE, GeGLU, control
tokens and RLHF algorithm, with the attention layout, soft-caps, double
norm, depth and pretraining distillation as the changes (§2–§4). Gemma 3
([LIT-tmp8r12e](LIT-tmp8r12e.md)) is its successor, and Gemma 4 ([LIT-tmp6ag2m](LIT-tmp6ag2m.md)) follows.

## Key takeaways

- **The models** (§2, Tables 1–2): 2.6B (26 layers, d = 2304), 9B (42
  layers, d = 3584) and 27B (46 layers, d = 4608). GeGLU, RoPE, a 256k
  vocabulary inherited from Gemini, tied embeddings, an 8192-token context.
  The "2B" carries 590M embedding and 2.02B non-embedding parameters, which
  is why the evaluation tables call it 2.6B
- **Local and global attention, alternating every other layer** (§2): local
  layers see a 4096-token sliding window, global layers the full 8192. The
  same window, span and 1:1 ratio at all three sizes. The paper attributes
  the interleave to Longformer ([LIT-033](LIT-033.md)), whose global attention is a set of
  task-chosen *tokens* inside each layer, not alternate *layers*. No
  experiment compares the layout with all-global attention or with another
  ratio, and no memory or speed figure is given for it. At the 8192-token
  training length the record's arithmetic puts the KV saving at a quarter of
  an all-global cache, since half the layers hold half the context
- **The window can shrink at inference** (§5, Table 10, 9B only):
  validation perplexity 1.63, 1.63 and 1.64 at windows of 4096, 2048 and
  1024. The text calls this "a leverage for slight inference speed gain".
  The speed is not measured, the evaluation length and data are not given,
  and 1.63 is an odd value for a perplexity, so the unit is in doubt
- **Distillation in pretraining** (§3.2, §5): the student minimises
  cross-entropy against the teacher's full next-token distribution, with no
  temperature and no hard-label term stated. The production teacher is never
  named. §5's "our target distillation from 27B to 9B" is the only hint.
  Table 6: a 2B trained on 500B tokens, distilled from a 7B, averages 67.7
  against 60.3 from scratch on three unnamed benchmarks. Table 7: students of
  200M, 400M and 1B, same 7B teacher, validation perplexity 21, 17 and 15
  against 23, 19 and 17 from scratch, token count not given. One run per arm
- **"More than 50× the compute-optimal" tokens** (§1) is computed, not
  shown. At Chinchilla's 20 tokens per parameter ([LIT-068](LIT-068.md)) the record gets
  38× for the 2B on total parameters, 49× on non-embedding, and 43× and 48×
  for the 9B
- **GQA** (§2, §5, Table 8): two query heads per key-value head at every
  size (8/4, 16/8, 32/16), which the paper calls `num_groups = 2`. At 9B, MHA
  averages 50.3 and GQA 50.8 on four unnamed benchmarks. The inference
  speed-up given as the reason is not measured in the report
- **Deep versus wide** (§5, Table 9): two 9B models of equal parameter count
  average 52.0 deep against 50.8 wide on four benchmarks. "Consistent across
  benchmarks" is asserted without the per-benchmark rows, and neither shape
  is specified
- **Logit soft-capping** (§2): `soft_cap · tanh(logits / soft_cap)`, with
  50.0 in every attention layer and 30.0 on the output logits. Cited to a
  2016 combinatorial-optimisation paper. No reason is given and nothing is
  ablated
- **Pre-norm and post-norm** (§2): RMSNorm on the input and the output of
  every attention and feed-forward sublayer, "to stabilize training". Not
  ablated
- **Evaluation** (§6): 27B pretrained against Llama 3 70B ([LIT-179](LIT-179.md)) is
  below it on four of five HuggingFace benchmarks (MMLU 75.2 against 79.2),
  and above on ARC-c (71.4 against 68.8). On Chatbot Arena the 27B
  instruction-tuned model scores Elo 1218 (+4/−3) against Llama 3 70B
  Instruct's 1206 (+2/−2). The 2.6B's 1126 (±10) overlaps GPT-3.5-Turbo's
  1116 (+3/−4)
- **Post-training** (§4): SFT on teacher-written responses, on-policy
  distillation from the teacher, RLHF with a reward model "an order of
  magnitude larger than the policy", and weight averaging of runs with
  different hyperparameters (WARP). None of it is ablated
- **Format robustness** (Table 11): standard deviation of MMLU across 12
  prompt and evaluation formats is 2.1 for Gemma 2 2B, 0.9 for 9B, 1.0 for
  27B, and 6.9 for Mistral 7B

## Standing in the anthology

**Filed for the architecture it made common, and for one ablation that is
actually there.** Gemma 2 is the first open release in this line to
alternate sliding-window and global attention layers, the layout Gemma 3
and Gemma 4 ([LIT-tmp6ag2m](LIT-tmp6ag2m.md)) then pushed to 5:1. For that layout it is
adoption, not evidence ([DP-005](../../docs/design-principles.md#dp-5)). The 1:1 ratio, the 4096 window and the
choice of interleaving at all are stated, not compared. The one measurement
that touches the layout, Table 10, varies the window only at inference, on
one model, by perplexity.

**The paper says its main finding is distillation**, and that is the best
supported of its claims, which is not saying much. Table 6 is one pair of
2B runs at 500B tokens, and Table 7 one pair at each of three sizes, all
against a 7B teacher. That is a controlled comparison, the only kind this
report contains, and it is the one Hinton et al. ([LIT-680](LIT-680.md)) did not run:
token-level distillation in language-model pretraining, far past the
compute-optimal length. The objective differs from [LIT-680](LIT-680.md)'s recipe. It
uses the teacher's raw distribution, with no temperature and no hard-label
term that the paper states.

**What the abstract and introduction omit** ([DP-010](../../docs/design-principles.md#dp-10)). The architecture
changes are "known technical modifications", and the abstract presents them
as part of why the models are good. None is measured against its
alternative except GQA and depth, and those by a point or less, once each.
§6.1 says the 2B comparison "confirms that distillation significantly
improves the quality of models even when trained on the same number of
tokens". That comparison is Gemma 1 2B at 3T against Gemma 2 2B at 2T,
with a new architecture and new data. The tokens differ, and so does
everything else. Gemma 2 2B scores below Gemma 1 2B on HumanEval, 20.1
against 22.0. "Trained on 2/3rds less data" than Llama 3 70B (Table 12
caption) is 13T against 15T. "Competitive alternatives to models 2-3×
bigger" holds on Chatbot Arena and not on the pretrained benchmarks, where
the 27B trails Llama 3 70B on four of five.

**What it does not move.** No long-context result: every model is trained
and evaluated at 8192 tokens or less. So the combination of GQA and sliding
windows that [LIT-801](LIT-801.md) found costs about 9 HELMET points after extension is
shipped here without any test of extension. Gemma 2 runs a post-sublayer
norm without QK norm for 13T tokens. [LIT-801](LIT-801.md) saw post-sublayer norm without
QK norm diverge in every run, but Gemma 2 also keeps the pre-norm and caps
the attention logits, so it is a different configuration and not a
counterexample.
