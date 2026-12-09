---
status: Read
paper: LIT-tmpqo6u9
title: 'Byte Latent Transformer: Patches Scale Better Than Tokens'
version: 1
date: '2026-12-09'
summary: >-
  Entropy-cut byte patches feed a large latent Transformer, with light local
  models and hashed byte n-gram embeddings around it. FLOP-matched against
  the authors' own Llama 3 BPE baselines, single runs: level in bits per
  byte at compute-optimal 1B-8B, and 61.1 against 60.0 average at 8B and
  4.5T bytes at equal patch size. The fixed-inference crossover is measured,
  at 2.5-3x BPE's compute-optimal data, in bits per byte only. Read in full
  at arXiv v1, appendix included.
---

<!-- inactive-ok-file: SOTA-293, SOTA-326, SOTA-418, SOTA-tmp2dktx, SOTA-tmp7yl0w, SOTA-tmpcglct, SOTA-tmpduqvi — Proposed; cited as related work, its status noted where it bears -->
# NOTE-tmp03pd7: Byte Latent Transformer: Patches Scale Better Than Tokens

Read in full from the arXiv v1 PDF (13 December 2024) as extracted text:
ten sections, references and Appendices A–E. Figures 1 and 6 were looked
at as page images, and the values read from them are approximate. The
other figures were not inspected: the architecture diagrams, Figure 4's
entropy plot, Figure 8's entropy-model curves and the MMLU patching
example of Figure 9. Later arXiv versions and the ACL 2025 version were
not compared.

## Contribution

A byte-level language model trained at 8B parameters and 4.5T bytes that
matches a BPE model trained on the same bytes with the same FLOPs. The
paper also gives a FLOP-controlled scaling comparison of byte and BPE
models from 400M to 8B. Earlier patch-based byte models (MegaByte,
SpaceByte, hourglass Transformers) were compared at 1B or below, or with
weaker tokenizers. The paper also shows a scaling axis BPE lacks: at a
fixed inference cost per byte, a longer average patch pays for a larger
latent model.

## Key insight

**Where the model spends a step should be decided by how predictable the
next byte is, not by a vocabulary fixed before training.** A small byte
LM's next-byte entropy marks the hard positions, usually the start of a
word. A patch starts there and runs on through the predictable bytes
after it. The expensive model then runs once per unit of surprise rather
than once per token. Average patch size becomes a dial, set by a
threshold, that changes compute per byte without changing any embedding
table. A BPE model can lengthen its tokens only by growing its vocabulary
and output layer (§2.4).

## Assumptions

- Llama-style Transformers throughout: SwiGLU, RoPE θ = 500,000,
  RMSNorm, AdamW (0.9, 0.95), learning rate 4e-4 with 2,000 warm-up steps
  and cosine decay to 0, weight decay 0.1, clipping at 1.0 (§4.7–§4.8).
  The learning rate was searched only at 400M and 1B, where the same
  value was best for BPE and BLT
- Sizes (Table 10): latent models of 470M, 1B, 2B, 4.1B and 6.4B. The
  encoder is one layer of 7M–20M parameters, the decoder 6–9 layers of
  50M–120M, and the local attention window is 512 bytes. The hash tables
  are not in these counts
- The compute-optimal data ratio is Llama 3's, fitted for BPE models. The
  authors say it "may lead to suboptimal (data, parameter sizes) ratios"
  for BLT (§9)
- FLOPs are analytical: Chinchilla-style formulas, the backward pass at
  twice the forward, input embeddings and hash lookups at zero (§4.5,
  Appendix B). BPE models are charged 2·h·V per token for the output
  projection, and BLT's decoder 2·h·256 per byte
- Bytes per batch are held constant in expectation across patch sizes,
  16M bytes on BLT-1T. Context is 8k bytes on Llama 2 data and 16k on
  BLT-1T, so larger patches get
  shorter sequences (§4.3)
- One run per configuration. No seeds, variance or wall-clock are
  reported, and §9 says the implementation "may yet not be at parity"
  with tokenizer models in wall-clock time
- "Many of these experiments were conducted at scales upto 1B
  parameters" (§9): the architectural choices were made at 1B and carried
  to 8B

## Key results

- **Compute-optimal, Llama 2 data** (§5.1, Figure 6): four sizes from 1B
  to 8B, BPB on a sample of the training distribution. BLT-Entropy at
  patch size 4 tracks the Llama 3 BPE line and ends slightly below it.
  Patch size 8 starts above Llama 2 BPE at 1B and ends just below both BPE
  lines at the largest size, by about 0.005, read from the figure.
  MegaByte++ at strides 4 and 6 stays above. A SpaceByte approximation
  (space patching without n-gram embeddings or cross-attention) "remains
  far from Llama 3"
- **8B, BLT-1T data, FLOP-matched** (Table 1):

  | | Llama 3 BPE | BLT-Space | BLT-Entropy |
  |---|---|---|---|
  | Training data | 1T tokens | 6T bytes | 4.5T bytes |
  | Bytes per step | 4.4 | 6.1 | 4.5 |
  | Arc-E | 77.6 | 75.4 | 79.6 |
  | Arc-C | 53.3 | 49.8 | 52.1 |
  | HellaSwag | 79.1 | 79.6 | 80.6 |
  | PIQA | 80.7 | 81.1 | 80.6 |
  | MMLU | 58.1 | 54.8 | 57.4 |
  | MBPP | 40.2 | 37.6 | 41.8 |
  | HumanEval | 31.1 | 27.4 | 35.4 |
  | Average | 60.0 | 58.0 | 61.1 |

  BLT-Entropy's threshold was lowered from 0.6 to 0.1 for evaluation,
  "at the cost of more inference steps"
- **Fixed inference FLOPs per byte** (§5.3, Table 2, Figure 1):

  | Class (FLOPs/byte) | Llama 2 | Llama 3 | BLT ps=6 | BLT ps=8 | BPE compute-optimal | Crossover |
  |---|---|---|---|---|---|---|
  | 3.1e8 | 470M | 450M | 610M | 760M | 50B bytes | 150B bytes |
  | 2.1e9 | 3.6B | 3.9B | 5.2B | 6.6B | 400B bytes | 1T bytes |

  Parameters are non-embedding. The patch-size-8 models use 3 encoder
  layers. The figure legend gives 550M and 6.4B where the table gives
  610M and 6.6B. Read from the figure: at the largest budget, about
  3.5e20 FLOPs in the small class and a little above 1e22 in the large,
  BLT is about 0.025 and 0.015 BPB below BPE
- **Downstream, compute-optimal 8B on Llama 2 data** (Table 6, four
  tasks): Llama 3 BPE, space-patched BLT and entropy-patched BLT score
  Arc-E 67.4, 67.2, 68.9; Arc-C 40.5, 37.6, 38.3; HellaSwag 71.3, 70.8,
  72.7; PIQA 77.0, 76.5, 77.6. Footnote 7: the space-patching runs had no
  cross-attention
- **Ablations at 1B, 100B bytes** (Tables 7–9, 12): hash n-grams 0.850 →
  0.826 train-distribution BPB with 3- to 8-grams at 400K rows each.
  3-, 4- and 5-grams at 100K rows each (0.837) beat 6-, 7- and 8-grams at
  the same size (0.842). Frequency-based n-gram tables are no better than
  hashed ones at equal rows (Table 12). Cross-attention: none 0.866, both
  0.844. Encoder and decoder layers: 1 + 9 with hashes 0.822, 5 + 5
  0.844
- **Robustness, characters, translation** (Tables 3–4, 8B, 1T tokens):
  noised HellaSwag 64.3 against 56.9 for Llama 3 BPE and 64.3 for Llama
  3.1 at 16T tokens. CUTE 54.1 against 27.5 and 20.0. Phonology G2P 13.0
  against 11.8, below Llama 3.1's 18.9. FLORES-101 SentencePiece BLEU 14.0
  against 12.1 into English and 6.4 against 5.9 out of it
- **Byte-ifying** (Table 5, 220B tokens): a BLT whose latent model starts
  from Llama 3.1 8B scores MMLU 63.7 and HumanEval 34.2, against 25.2
  and 7.3 from scratch and 66.3 and 37.2 for Llama 3.1

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | A patch-based byte model matches BPE at matched training FLOPs up to 8B | moderate | Figure 6 (four sizes, BPB) and Table 1 (one 8B pair, +1.1 average). Single runs, the authors' own baselines, Llama 3 tokenizer |
| C2 | At fixed inference FLOPs, BLT with larger patches and a larger latent model overtakes BPE beyond about 2.5–3× compute-optimal data | moderate in BPB, none downstream | Figure 1: two inference classes, several budgets, a measured crossover with one or two budgets beyond it. Margins about 0.015–0.025 BPB. Parameters are not matched |
| C3 | BLT can save up to 50% of inference FLOPs at parity | weak | Patch size 8 against 4.4 bytes per token, from Figure 6 BPB at the largest of four sizes. The downstream model at 6.1 bytes per patch loses 2 points |
| C4 | Larger patches will do better still at larger scale | unsupported | §5.1 "suggests"; §5.3 "seem to persist". Extrapolated from two classes |
| C5 | Entropy patching beats space patching | weak | Figure 6, and Table 6, where the space arm had no cross-attention (footnote 7). The text itself calls space patching "a very close competitor" |
| C6 | Hash n-gram embeddings are "vital" to match BPE | moderate | Table 8: 0.024 BPB at 1B, 100B bytes, single runs, table parameters uncounted |
| C7 | Byte modelling improves noise robustness and character-level tasks | strong for character tasks, moderate for noise | Table 3: large gaps on CUTE spelling and substitution. Llama 3.1's zero rows suggest format failures, which the authors partly concede |
| C8 | The optimal BPE data ratio "also applies to BLT, or at least it is not too far off" | unsupported | §5.1 infers it from BLT matching BPE when trained at BPE's ratio. No BLT ratio is fitted, and §9 says the ratio may be suboptimal |
| C9 | Bits per byte is tokenizer-independent | contradicted | §4.6 asserts it. [LIT-tmps8wjj](../literature.d/LIT-tmps8wjj.md) shows the untrained value depends on the tokenizer |
| C10 | Initializing from Llama 3.1 is "an effective approach in significantly reducing the training flops" | weak | Table 5, one run. It does not count the 15T-token pretraining, and it stays below Llama 3.1 on every task |

## Method

1. **Entropy model.** A 100M-parameter byte Transformer with 14 layers,
   width 512 and a 512-byte window is trained on the same data. Its
   next-byte entropy H(x_i) marks a boundary where H(x_i) > θ_g, or where
   H(x_i) − H(x_{i−1}) > θ_r. θ is chosen to hit a target average patch
   size on the training mix. For the 8B run the entropy context resets
   at newlines and the monotonic rule is used, because repeated text in
   few-shot prompts drifts towards very long patches (§4.4, Appendix E)
2. **Local encoder.** Byte embeddings plus the normalized sum of hashed
   3- to 8-gram embeddings (rolling polynomial hash, Appendix C). Then
   transformer layers with a 512-byte window, each followed by
   cross-attention. Patch queries are initialized by max-pooling their
   bytes, and each attends only to its own bytes
3. **Latent Transformer.** Block-causal over patches. This is where most
   of the parameters and FLOPs are
4. **Local decoder.** Cross-attention with bytes as queries and patch
   outputs as keys and values, then a transformer layer, repeated. It
   predicts the next byte from a 256-way softmax

## Concepts

- **Patch** — a dynamically grouped run of bytes with no fixed
  vocabulary. A *token* comes from a vocabulary fixed before training
  (§2.4)
- **Patch size** — the average number of bytes per patch on the
  training mix. Inference FLOPs scale inversely with it
- **Incremental patching** — f_p(x_{<i}) = f_p(x)_{<i}: a boundary can
  be decided without seeing future bytes. BPE does not satisfy this
- **Entropy drift** — patches lengthen on repeated content because the
  entropy model's context makes it predictable
- **Fixed-inference scaling** — comparing models of equal inference
  FLOPs per byte, trained at several budgets. For BLT the model size and
  patch size can grow together

## Connections

The baselines are the Llama 3 recipe and tokenizer ([LIT-179](../literature.d/LIT-179.md)), retrained
by the authors, and BPE ([LIT-003](../literature.d/LIT-003.md)). Chinchilla ([LIT-068](../literature.d/LIT-068.md)) supplies the FLOP
formulas, and Llama 3 supplies the data ratio. The encoder's
cross-attention follows Perceiver's input module ([LIT-747](../literature.d/LIT-747.md)), with
per-patch queries. Mamba ([LIT-161](../literature.d/LIT-161.md)) appears only through MambaByte in the
related work. The design descends from MegaByte's fixed stride and
SpaceByte's whitespace boundaries, neither in the record, and from
Nawrot et al.'s dynamic pooling, also absent. Hash n-gram embeddings are
credited to Bai et al. (2010). In the record, the Over-Tokenized
Transformer ([LIT-tmpgswbk](../literature.d/LIT-tmpgswbk.md)) came six weeks later and names BLT as
concurrent work. Engram ([LIT-tmpco7id](../literature.d/LIT-tmpco7id.md)) and the Qwen report ([LIT-152](../literature.d/LIT-152.md))
move the same kind of table deeper into token models. H-Net ([LIT-679](../literature.d/LIT-679.md))
learns the boundaries end to end, which §9 names as future work. Compute
Optimal Tokenization ([LIT-tmpr73ij](../literature.d/LIT-tmpr73ij.md)), from the same group, uses BLT
without the hash embeddings as its instrument.

## Recommendations

- **R1** — If you train a byte-level model, put a large latent model over
  patches and keep the byte-level encoder and decoder small. Cut the
  patches by next-byte entropy or at whitespace, not at a fixed stride.
  *Topic:* representation-and-encoding. *Status:* experimental.
  *Strength:* moderate (C1, C5). *Applies when:* dense Transformers,
  1B–8B, Llama-style data
- **R2** — Add hashed byte n-gram embeddings to the byte encoder's input,
  favouring 3- to 5-grams and larger tables. Then the encoder can be one
  layer, and the decoder gets the layers. *Strength:* moderate at 1B (C6,
  Table 9), single runs
- **R3** — When comparing byte and BPE models, hold bytes per batch and
  FLOPs per byte fixed, and give the byte model a latent Transformer the
  size of the BPE model. *Strength:* a protocol, not a result. The record
  already asks for it under [SOTA-418](../practices.d/SOTA-418.md)
- **R4** — If inference cost per byte is the binding constraint and you
  will train well past compute-optimal, a byte model with longer patches
  and a larger latent model may beat BPE. *Strength:* weak (C2): bits per
  byte only, two classes, single runs, parameters and memory not matched

## Bearing on the record

**[SOTA-418](../practices.d/SOTA-418.md): a contradiction of its title, and partial evidence on its
promotion condition.** The practice says that to drop the tokenizer
without losing to BPE you should use a two-stage hierarchy with learned
chunk boundaries and SSM encoder and decoder layers. BLT drops the
tokenizer without losing to BPE with neither. It has one stage,
boundaries from a separate entropy model rather than learned ones, and
Transformer local layers with hash n-gram embeddings. Its protocol is
the one [SOTA-418](../practices.d/SOTA-418.md) asks for: bytes per batch and FLOPs per byte matched,
against a modern 128k BPE tokenizer rather than GPT-2's, at up to 8B.
The result is a tie or better: Figure 6, and Table 1's 61.1 against
60.0. That is not a reproduction of H-Net's recipe, so it does not meet
[SOTA-418](../practices.d/SOTA-418.md)'s promote_when. It shows the recipe is sufficient but not
necessary, at a scale six times larger. It also agrees with [SOTA-418](../practices.d/SOTA-418.md)'s
third instruction: BLT finds space patching "a very close competitor" to
entropy patching (§7), as H-Net found one learned stage level with
whitespace chunking. It reports no wall-clock, so it neither confirms
nor removes the 2× training cost in [SOTA-418](../practices.d/SOTA-418.md)'s Conditions.

**[SOTA-007](../practices.d/SOTA-007.md): evidence that the BPE default has a second controlled
challenger at larger scale.** This is not a contradiction. One 8B pair,
one point of average, the authors' own baselines. The practice's body
names H-Net as the only exception, and BLT is now a second.

**[SOTA-tmpduqvi](../practices.d/SOTA-tmpduqvi.md): no contradiction, and its inference condition gains a
measurement.** At fixed *training* FLOPs, Figure 6 has patch size 4 at
or below patch size 8 at every size. That agrees with the practice. Its
Conditions note that a 3.3B model at compression 4 beat a 6.7B model at
8 on HellaSwag at matched inference cost ([LIT-tmpr73ij](../literature.d/LIT-tmpr73ij.md)). That was at
2e21 training FLOPs and 2.1e9 FLOPs per byte, the same inference class
as BLT's larger one. At that budget BLT's Figure 1 also has BPE ahead.
BLT's crossover in favour of patch size 8 comes only at about 6e21, past
1T training bytes. The two papers agree where they overlap. The
practice's "Training cost, not inference" condition could say that past
about 2.5× compute-optimal data the answer may differ. That rests on one
paper's bits per byte.

**[SOTA-tmp7yl0w](../practices.d/SOTA-tmp7yl0w.md): BLT is one of the cross-tokenizer comparisons the
practice warns about, and the direction of its exposure can be stated.**
§4.6 calls bits per byte "tokenizer independent". For an untrained
model it is 8 bits for BLT's 256-way output, about 3.86 for Llama 3's
BPE (log₂ 128,256 / 4.4) and about 4.05 for Llama 2's. So the head start
the practice describes runs *against* the byte model. Separately, BPE
bits per byte from the canonical tokenization overstates BPE's byte loss
and runs *for* it ([LIT-679](../literature.d/LIT-679.md)'s caveat). Neither size after training is
known. BLT's headline margins in bits per byte are 0.005–0.025, so its
fixed-inference crossover should be read as "level, within an unknown
offset whose larger known component favours BPE". Table 1's downstream
comparison is not exposed. The Llama 3 against Llama 2 tokenizer
comparison in Figure 6 is exposed in full: there the untrained head
start favours Llama 3 by about 0.19 bits, against an observed gap well
under that.

**[SOTA-326](../practices.d/SOTA-326.md) and [LIT-tmpgswbk](../literature.d/LIT-tmpgswbk.md): evidence that hashed n-gram input
embeddings help, in a different setting, and filed earlier than either.**
Table 8 is an ablation, not adoption. Adding hashed byte n-gram tables at
the input lowers BPB by 0.024 at 1B, and table size per n-gram matters
most. That supports [SOTA-326](../practices.d/SOTA-326.md)'s first instruction only loosely: the table
is read once, at the input, with no gate. It says nothing about the
trade against experts. Like the Over-Tokenized Transformer, BLT costs the
tables at zero FLOPs and leaves them out of its parameter counts.
[LIT-tmpgswbk](../literature.d/LIT-tmpgswbk.md) is described as "the earliest n-gram input-memory paper in
the record". BLT predates it by about six weeks, on bytes rather than
tokens.

**[SOTA-096](../practices.d/SOTA-096.md): the ratio is assumed, not tested.** BLT trains at Llama 3's
compute-optimal ratio and infers from parity that the ratio "also
applies to BLT". [LIT-tmpr73ij](../literature.d/LIT-tmpr73ij.md) later measured the ratio in bytes for the
hash-free BLT.

**[SOTA-293](../practices.d/SOTA-293.md): the same reporting gap at 8B rather than at tiny scale.**
Every parameter count in the paper is non-embedding. The hash tables, by
the reading above several billion parameters at 8B, appear in no count.
At matched FLOPs, BLT models therefore hold more parameters than the
counts show. [SOTA-293](../practices.d/SOTA-293.md)'s scope is tiny models, so this is not evidence for
it, but it is the same omission.

**Tying and vocabulary size** (for [SOTA-tmp2dktx](../practices.d/SOTA-tmp2dktx.md) and [SOTA-tmpcglct](../practices.d/SOTA-tmpcglct.md)).
Nothing about tying is stated. On vocabulary, the only comparison is
Llama 2's 32k tokenizer against Llama 3's 128k, at compute-optimal 1B–8B
on the same data, single runs, in bits per byte. Llama 3's is better
(§5.1). The two tokenizers differ in their training corpus and pre-tokenization as
well as in V. Non-embedding parameters are matched in Figure 6, and
inference FLOPs per byte in Figure 1, where the two curves nearly
coincide. The input embedding is free in FLOPs and the output projection
is counted. This is the comparison [SOTA-tmp7yl0w](../practices.d/SOTA-tmp7yl0w.md) says not to read as
model quality, and it is too confounded to move [SOTA-tmp2dktx](../practices.d/SOTA-tmp2dktx.md) either
way.

**[LIT-tmpr73ij](../literature.d/LIT-tmpr73ij.md)** uses this paper's model as its instrument, without the
hash embeddings. Its BLT-against-BPE gap (0.039 BPB at 1e19 FLOPs, 0.002
at 2e21) is about what BLT's Table 8 says the tables are worth at 1B,
0.024. That is a consistency between different datasets and evaluations,
not a measurement.

## Limitations

- Single runs everywhere. The 8B downstream comparison is one pair, and
  its 1.1-point margin is within the spread a seed change could make
- Every baseline is the authors' own retraining, not a released model,
  except the Llama 3.1 rows
- The fixed-inference result has no downstream evaluation, and BLT's
  side holds 1.2–1.7× the non-embedding parameters plus uncounted hash
  tables. It matches FLOPs, not memory
- BLT-Entropy's evaluation-time threshold change raises its inference
  FLOPs by an unreported amount. So no reported downstream result is at
  matched inference FLOPs
- FLOPs are analytical. Wall-clock is not reported, and §9 expects it to
  lag
- Ablations are at 1B and 100B bytes and were carried to 8B. The 8B
  check on hash table size is one number after 15k steps
- The text and Table 2 disagree with Figure 1's legend on two model
  sizes. §6.2 and §9 disagree on whether the Llama 3.1 weights were
  frozen. "500,000 hashes" does not say whether it is per n-gram length
- Of this note: only Figures 1 and 6 were looked at, and their values
  here are read by eye. Figure 8's entropy-model curves and Figure 9 were
  not inspected

## Open questions

- Does the fixed-inference crossover show up downstream, and in a
  parameter- or memory-matched comparison?
- How much of BLT's parity depends on billions of uncounted hash-table
  parameters? A BPE model given hashed n-gram tables of the same size
  ([LIT-tmpgswbk](../literature.d/LIT-tmpgswbk.md)) would be the matched comparison
- What is BLT's own compute-optimal ratio? [LIT-tmpr73ij](../literature.d/LIT-tmpr73ij.md) answers this for
  the hash-free variant only
- With the entropy model learned end to end, as H-Net does, is the gain
  over space patching larger than the "very close" margin here?
