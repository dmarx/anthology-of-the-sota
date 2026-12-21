---
number: 444
status: Read
formerly:
- NOTE-tmpp1b0w
paper: LIT-142
title: 'DeepSeek-V3.2: Pushing the Frontier of Open Large Language Models'
version: 1
date: '2026-12-09'
summary: >-
  DSA retrofits a top-k lightning indexer (k = 2048) onto a 128K dense MLA
  checkpoint: 2.1B tokens fitting the indexer to dense attention, then
  943.7B sparse. The dense warm-up is a recipe step, never ablated or
  justified. Parity with dense attention rests on one unnumbered benchmark
  sentence, an Elo "closely matched" and two third-party long-context
  evaluations. The paper's one ablation is about synthetic agent tasks.
  Read in full at arXiv v1, appendices included. Plots not inspected.
---

# NOTE-444: DeepSeek-V3.2: Pushing the Frontier of Open Large Language Models

Read in full from the arXiv v1 PDF (2 December 2025), the only version on
arXiv when this was written: five sections, references and Appendices A–E.
The text came from `pdftotext -layout`. The curves in Figures 3, 5 and 6
did not survive extraction beyond their axis ticks, so the per-position
inference costs, the agentic-RL ablation curves and most of the
context-management curves are recorded only as the text states them.
Figure 4 (thinking retention) is a diagram with no text.

## Contribution

A technical report with three parts. **DeepSeek Sparse Attention (DSA)**:
a learned top-k token selector added to an already-trained dense model by
continued pretraining, the architecture of DeepSeek-V3.2-Exp and V3.2.
**A post-training recipe** that spends more than 10% of the pre-training
cost on RL, with four named changes to GRPO for stability at that scale.
**A synthetic agentic-task pipeline**: 1,827 generated environments and
85,267 RL tasks across four agent types, with the report's only ablation.
A high-compute variant, V3.2-Speciale, is reported at gold-medal level on
IMO, IOI, ICPC WF and CMO 2025.

## Key insight

**A sparse attention pattern can be learned after the fact by teaching a
cheap scorer to imitate the dense attention it replaces.** The indexer is
fitted, by KL divergence, to the model's own head-summed attention
distribution, first with dense attention still running and then on the
tokens it selects. The main model learns only from the language-modelling
loss. The quality evidence for doing this is a before-and-after comparison
of two released models, not a controlled experiment.

## Assumptions

- A dense base model already exists and has already been long-context
  extended: the DeepSeek-V3.1-Terminus base checkpoint at 128K (§2.1.1).
  The warm-up's target is that model's dense attention, so the recipe as
  written needs one
- MLA run in its MQA mode, so each latent KV entry is shared across all
  query heads. The paper chose this for kernel efficiency and for
  continuity with V3.1-Terminus, not as a requirement of DSA (§2.1,
  Appendix A)
- Continued-pretraining data "totally aligned" with V3.1-Terminus's 128K
  extension data, for both stages (§2.1.1)
- Every quality comparison is between released checkpoints. No seeds, error
  bars, dense-continued-training control or significance tests appear

## Key results

**DSA, training**

- Dense warm-up (§2.1.1): indexer only, dense attention on, every other
  parameter frozen. Learning rate 10⁻³, 1,000 steps × 16 sequences × 128K,
  2.1B tokens
- Sparse stage: all parameters, learning rate 7.3 × 10⁻⁶, top-k = 2,048 KV
  tokens per query, 15,000 steps × 480 sequences × 128K, 943.7B tokens. The
  warm-up is about 0.2% of the continued-pretraining tokens
- Post-training also runs with sparse attention, as in the sparse stage
  (§3)

**DSA, quality** (§2.2). No table and no number for the first item

- Standard benchmarks: V3.2-Exp evaluated in September 2025 against
  V3.1-Terminus "showing similar performance", "no substantial performance
  degradation" on short- and long-context tasks
- ChatbotArena: the two models share post-training, and their Elo scores on
  10 November 2025 are "closely matched". No scores given
- Long context, from post-release third-party evaluations: AA-LCR four
  points higher than V3.1-Terminus in reasoning mode; Fiction.liveBench
  "consistently outperforms" "across multiple metrics", unquantified

**DSA, efficiency** (§2.3)

- Core attention O(L²) → O(Lk). The indexer stays O(L²), with "much less
  computation" than V3.1-Terminus's MLA, unquantified
- Figure 3 plots cost per million tokens against position, prefill and
  decode, estimated from the production service on H800s at an assumed 2
  USD per GPU-hour. No speedup ratio is stated in the text
- Short-sequence prefill does not run DSA: a masked MHA mode simulates it,
  because it is faster at short context

**Post-training**

- RL budget exceeds 10% of pre-training cost, with "consistent performance
  improvements correlating with extended RL training budget" over recent
  months (§1, §4.1). No curve
- Main table (Table 2, thinking mode, temperature 1.0, 128K): AIME 2025
  93.1, HMMT Feb 2025 92.5, HLE text-only 25.1 (23.9 with the official
  template), Codeforces 2386, SWE Verified 73.1, Terminal Bench 2.0 46.4,
  BrowseComp 51.4 / 67.6 with context management, τ²-bench 80.3, MCP-Mark
  38.0. GPT-5-High: 94.6, 88.3, 26.3, 2537, 74.9, 35.2, 54.9, 80.2, 50.9
- Terminal Bench's 46.4 is under the Claude Code harness. With Terminus,
  non-thinking, 39.3. SWE Verified ranges 72–74 across other harnesses
  (§4.1)
- Non-thinking against thinking (Table 9): Terminal Bench 37.1 / 46.4,
  MCP-Mark 26.5 / 38.0, Tool-Decathlon 25.6 / 35.2, SWE Verified 72.1 /
  73.1
- Token cost (Table 3): V3.2 at about the accuracy of GPT-5-High uses more
  output tokens on five of eight rows (AIME 16k against 13k, Codeforces 42k against
  29k). Speciale buys its gains with more again: AIME 96.0 at 23k,
  Codeforces 2701 at 77k
- Speciale competitions (Table 4): IMO 35/42, CMO 102/126, IOI 492/600
  (10th), ICPC WF 10/12 (2nd). IOI: 500 samples per problem, filtered, and
  the 50 with the longest thinking traces submitted. ICPC: 32 samples per
  problem. IMO and CMO: a generate-verify-refine loop from DeepSeekMath-V2
  (Appendix D)

**Synthetic agent tasks** (§4.3, the report's only ablation)

- Table 5, 50 sampled general synthesized tasks, pass@1: V3.2-Exp 12%,
  Sonnet-4.5 34%, Gemini-3.0 Pro 51%, GPT-5-Thinking 62%. Pass@4: 26%,
  62%, 74%, 82%
- Figure 5: RL on synthetic general-agent tasks alone, from V3.2-SFT in
  non-thinking mode, improves τ²-bench, MCP-Mark and MCP-Universe over
  V3.2-SFT. V3.2-Exp, RL'd on search and code only, does not improve on
  them. Magnitudes only in the figure

**Context management** (§4.4): triggered at 80% of the window; over 20%
of BrowseComp cases exceed 128K. Discard-all reaches 67.6 from 51.4,
"comparable to parallel scaling while using significantly fewer steps".
Summary extends the average to 364 steps, "achieving a performance
improvement of up to 60.2", and is called relatively inefficient

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | DSA preserves the dense model's quality, short and long context | weak | §2.2: one unnumbered sentence, an Elo with no scores, two third-party long-context results. No dense model given the same 943.7B tokens, so DSA is confounded with the extra long-context training |
| C2 | DSA substantially lowers long-context inference cost | moderate | §2.3: Figure 3, production service, H800. Cost in dollars at an assumed price, no ratio in the text, and the indexer stays quadratic |
| C3 | The dense warm-up is needed, or helps | none | §2.1.1 states it as the first stage. No ablation, no alternative, no reason beyond "to initialize the lightning indexer" |
| C4 | Correcting K3 with the importance ratio makes the KL gradient unbiased and training stabler | weak | §3.1: derivation and argument. No experiment. Same paragraph: for math, weak or no KL "can yield improved performance" |
| C5 | Off-policy sequence masking, Keep Routing and Keep Sampling Mask stabilise RL | weak | §3.1: "we empirically observe", "found crucial", "empirically, we find". No data for any of the three |
| C6 | Specialist distillation lands marginally below the specialists, and RL closes the gap | weak | §3: stated, no numbers |
| C7 | RL on synthetic agent tasks transfers to unseen agent benchmarks | moderate | §4.3, Figure 5. The control arm is a different model (V3.2-Exp), not V3.2-SFT RL'd on code and search |
| C8 | The synthetic tasks are hard | moderate | Table 5, 50 tasks. They were filtered to non-zero pass@100 by DeepSeek-V3.2 itself (§3.2.3) |
| C9 | V3.2 is comparable to GPT-5 on reasoning | moderate | Table 2: mixed by benchmark, single evaluations at temperature 1.0 |
| C10 | Speciale reaches gold on IMO, IOI, ICPC WF and CMO 2025 | moderate | Table 4, with the selection protocol of Appendix D. "Without targeted training" for IOI and ICPC |
| C11 | Context management scales test-time compute serially as well as parallel sampling does | weak to moderate | §4.4, BrowseComp only, Figure 6 |

## Method

**Lightning indexer** (Eq. 1): I_{t,s} = Σ_j w_{t,j} · ReLU(q_{t,j} · k_s)
over H^I indexer heads, with q and w from the query token and one shared k
per preceding token. ReLU was chosen "for throughput". The indexer has few
heads and runs in FP8. Head count and dimensions are not given in the
paper, which points to the released inference code.

**Selection** (Eq. 2): attention runs only over the KV entries whose index
scores are in the top-k for that query.

**Indexer objective**. Warm-up (Eq. 3): the main attention scores are
summed over heads and L1-normalised along the sequence into p_t, and the
indexer minimises Σ_t KL(p_t ‖ softmax(I_t)). Sparse stage (Eq. 4): the
same, over the selected set S_t only. The indexer's input is detached, so
it learns only from this loss, and the main model only from the
language-modelling loss.

**GRPO as run** (Eqs. 5–9): token-level ratio, a single symmetric clip ε,
1/|o_i| normalisation per response, advantage R_i − mean(R) with no
division by the standard deviation, and a KL term. Changes: the K3 KL
estimate multiplied by π_θ/π_old (Eq. 7); a mask zeroing whole sequences
with negative advantage whose mean log ratio of sampling to current policy
exceeds δ, with π_old taken from the inference engine (Eq. 9); expert
routes recorded at sampling and enforced in training (Keep Routing, used
since V3-0324); top-p/top-k truncation masks recorded at sampling and
applied to π_θ (Keep Sampling Mask). Rewards: rule-based outcome, length
penalty and language consistency for reasoning and agent tasks; a
generative reward model with per-prompt rubrics for general tasks. One RL
stage mixes reasoning, agent and alignment data.

**Thinking in tool use** (§3.2.1): reasoning is dropped from the context
only when a new user message arrives, not after each tool call, and tool
calls and results are always kept. Frameworks that send tool results as
user messages (Roo Code, Terminus) defeat this, and the paper recommends
non-thinking mode for them.

## Concepts

- **Lightning indexer** — the small scorer above, O(L²) but cheap, whose
  scores choose which KV entries each query attends to
- **Dense warm-up stage** — indexer-only training under dense attention
  with all other parameters frozen, fitting the indexer to head-summed
  attention
- **MHA and MQA modes of MLA** — two equivalent computations of MLA. For
  V3.1-Terminus, MHA mode served training and prefill and MQA mode
  decoding (Appendix A). DSA runs in MQA mode
- **Off-policy sequence masking** — dropping negative-advantage sequences
  whose sampling policy has drifted beyond δ from the current one
- **Keep Routing / Keep Sampling Mask** — replaying, in training, the
  expert routes and the truncated token support used at sampling time
- **Speciale** — V3.2 trained on reasoning data only, with a reduced length
  penalty and DeepSeekMath-V2's proof data and reward

## Connections

DSA is the second step of a line the record holds: NSA ([LIT-143](../literature.d/LIT-143.md)), from the
same lab and cited here for why KV entries must be shared across queries,
trained sparse attention from scratch with three branches. DSA replaces
them with one indexer and adds it to a trained model. DeepSeek-V4
([LIT-139](../literature.d/LIT-139.md)) runs the same indexer over a compressed KV cache, and
V4.1-Flash ([LIT-877](../literature.d/LIT-877.md)) trains it from scratch without the warm-up.
MLA is from DeepSeek-V2 ([LIT-174](../literature.d/LIT-174.md)), and its MQA mode is Shazeer's
multi-query attention ([LIT-024](../literature.d/LIT-024.md)). GRPO is from DeepSeekMath ([LIT-127](../literature.d/LIT-127.md)),
and DeepSeek-R1 ([LIT-164](../literature.d/LIT-164.md)) is the reasoning recipe whose
discard-reasoning-each-turn context this paper replaces for tool use. The
cold start follows V3 ([LIT-160](../literature.d/LIT-160.md)). The GRPO critiques in the record,
Dr. GRPO ([LIT-167](../literature.d/LIT-167.md)), DAPO ([LIT-168](../literature.d/LIT-168.md)) and GSPO ([LIT-180](../literature.d/LIT-180.md)), are not cited, and
the objective here adopts only part of one of them.

## Recommendations

- **R1** — To add sparse attention to a trained dense model, train a small
  scorer to match the model's head-summed attention by KL, first under
  dense attention with everything else frozen, then select top-k and train
  everything, the scorer on its KL loss alone. *Topic:*
  attention-techniques. *Status:* experimental. *Strength:* weak for
  quality (C1), none for the warm-up step in particular (C3)
- **R2** — Record expert routes and sampling truncation masks at rollout
  time and replay them in the training pass of an RL step on an MoE.
  *Strength:* weak (C5). Asserted from production experience, no data
- **R3** — Under off-policy RL, mask negative-advantage sequences whose
  sampling-to-current divergence exceeds a threshold, measuring the
  sampling policy from the inference engine's own probabilities.
  *Strength:* weak (C5)
- **R4** — In agentic RL, keep reasoning across tool calls and drop it only
  at a new user turn. *Strength:* none. Motivated by token efficiency; not
  measured
- **R5** — Synthesize hard-to-solve, easy-to-verify tool environments for
  agent RL, and filter to tasks the policy can solve at least once in 100.
  *Strength:* moderate (C7, C8)
- **R6** — Report the harness and the context-management strategy with any
  agent benchmark. The same model scores 46.4 or 39.3 on Terminal Bench,
  and 51.4 or 67.6 on BrowseComp. *Strength:* strong, from the paper's own
  numbers

## Bearing on the record

[SOTA-138](../practices.d/SOTA-138.md) is sourced to this paper, and three of its sentences go beyond
it. **The warm-up's rationale**: "The warm-up matters because an
uninitialised indexer selects noise" is not in this paper. The warm-up is
introduced only as "a short warm-up stage to initialize the lightning
indexer" and never ablated, varied or explained. A reason one could give,
this record's and not the paper's: the sparse-stage loss (Eq. 4) is
normalised over the selected set, so it carries no signal about tokens the
indexer failed to select, and a warm-up over the whole sequence is the only
stage that does. **The evaluation range**: "Evaluated at 64K–1M contexts"
does not describe this paper, which stops at 128K. Its one statement about
short context, that short prefill uses masked MHA instead of DSA, points
the same way as the practice's "the indexer is overhead" and is a cost
statement, not a quality one. **The quality evidence**: the practice says
nothing about how DSA compares with dense attention, and this paper's
answer (C1) is thin. That the warm-up is a retrofit step and that V4.1-Flash
dropped it are already recorded there and consistent with this reading.

[LIT-142](../literature.d/LIT-142.md)'s own takeaways are accurate on the warm-up numbers. They omit
the sparse stage (943.7B tokens, k = 2,048, detached indexer) and say the
anthology draws on the paper only for the attention, which this reading
widens: §3–4 are on topics the LIT note does not carry.

<!-- pattern-ok-block: retired-citations SOTA-146 — Proposed, and named because this paper does not settle it -->
[SOTA-145](../practices.d/SOTA-145.md) gains an adopter, not evidence: V3.2 keeps the group baseline.
[SOTA-146](../practices.d/SOTA-146.md) names a frontier recipe that says which correction it runs as one
way to settle it. This paper names its objective but none of the three
corrections. It drops the standard-deviation division, one half of
Dr. GRPO, keeps the 1/|o_i| term that Dr. GRPO identifies as the length
bias, keeps the token-level ratio and the single clip, and adds four fixes
of its own aimed at off-policyness and train–inference mismatch. It does
not say why, and does not test any of it, so [SOTA-146](../practices.d/SOTA-146.md) is not settled by
this paper. [SOTA-129](../practices.d/SOTA-129.md)'s three stages are what V3.2 runs, with specialist
distillation in place of SFT on reasoning traces: adoption again. R2, R3
and R6 have no home in the record. R2 and R3 should not be filed on this
paper alone.

## Limitations

- No controlled DSA comparison. V3.2-Exp against V3.1-Terminus changes the
  attention and adds 943.7B tokens of long-context training together
- The parity section has no numbers of its own, and its long-context
  evidence is third-party and post-release
- The warm-up's length, learning rate and existence are given once each,
  never varied
- Efficiency is in dollars at an assumed rental price, from a figure, with
  short prefill not running DSA at all
- Every RL stability change is asserted from experience, not measured
- The agentic ablation's comparison arm is a different model, its tasks
  were filtered by the policy family under test, and its results are only
  in a figure
- Single evaluations at temperature 1.0 throughout. Benchmark numbers for
  closed models are the authors' own runs or reports, with MCP-Universe and
  MCP-Mark in internal environments
- Table 5 calls the synthesis model DeepSeek-V3.2-Exp, while §3.2.3
  describes the synthesis and filtering agents as DeepSeek-V3.2
- Of this note: Figures 3, 5 and 6 were not read beyond their axes

## Open questions

- Does the dense warm-up matter for a retrofit? Training the indexer from
  random initialisation directly in the sparse stage, at matched tokens,
  would answer it. V4.1-Flash answers only the from-scratch case, and
  without a comparison
- How much of DSA's long-context parity is the 943.7B extra tokens? A
  dense V3.1-Terminus continued on the same data is the missing arm
- Which of the four GRPO changes carries the stability claim, and does the
  unbiased KL estimate matter once KL is weak or off, as the paper says it
  is for mathematics?
- Does RL on synthetic environments beat matched-compute RL on code and
  search from the same SFT checkpoint?
