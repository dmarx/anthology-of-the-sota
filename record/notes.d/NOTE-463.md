---
number: 463
status: Skimmed
formerly:
- NOTE-tmp3dp8l
paper: LIT-748
title: 'SepLLM: Accelerate Large Language Models by Compressing One Segment into One Separator'
version: 1
date: '2026-12-10'
summary: >-
  Its streaming ablation on WikiText reproduces StreamingLLM's finding that
  the initial tokens cannot be evicted, at a far smaller cost: StreamingLLM
  13.2 to 14.6 perplexity at 5K tokens and 8.9 to 10.9 at 20K without them,
  while dropping positional shifting costs over 400. Skimmed: Tables 5–8
  and §4.6's discussion only.
---

# NOTE-463: SepLLM: Accelerate Large Language Models by Compressing One Segment into One Separator

Skimmed from the arXiv PDF as extracted text, while filing [SOTA-481](../practices.d/SOTA-481.md).
Read: Table 8 and its discussion in §4.6 (initial tokens and positional
shifting); Tables 5–7 glanced at; the sentences saying which model each
setting uses (Pythia-160M from scratch, Pythia-1.4B post-training, Llama-3
for training-free and streaming tasks). Not read: the method, the
training-free and training results, the baselines in Appendix E, the
separator ablations. Table 8's caption does not name the model; Llama-3-8B
is inferred from the paper's statement that Llama-3 is used for streaming.

## Contribution

Not read; see the LIT note.

## Key insight

Not read.

## Assumptions

- Table 8: WikiText, total cache c = 324, initial tokens a = 0 or 4 for both
  methods, SepLLM with separator cache s = 32 and window w = 224

## Key results

- **Initial tokens** (Table 8, with positional shifting): StreamingLLM
  13.2 / 11.5 / 8.9 / 8.9 perplexity at 5K / 10K / 15K / 20K with them,
  14.6 / 13.2 / 10.8 / 10.9 without; SepLLM 13.1 / 11.3 / 8.7 / 8.8 with,
  14.9 / 14.3 / 12.4 / 12.5 without
- **Positional shifting** (Table 8): without it StreamingLLM goes to
  425.5–513.1 with initial tokens and 409.4–558.2 without; SepLLM to
  174.4–214.6 and 226.4–264.7
- **Streaming on PG19** (Table 5, glanced): at a 800-entry cache over 64K
  generated tokens, SepLLM 33.4 perplexity in 1049.7 s, StreamingLLM 37.9 in
  1096.0 s, full attention 1090.8

## Claims

| id | claim | strength | support |
|---|---|---|---|
| C1 | Initial tokens matter for streaming, for both methods | moderate | Table 8: one model, one dataset, single evaluations; the effect is 10–42%, not a collapse |
| C2 | Positional shifting within the cache matters more | moderate | Table 8, same setting |

## Method

Not read.

## Concepts

Not read beyond the cache terms above (initial, separator and window
caches).

## Connections

Not read.

## Recommendations

- **R1** — Keep the initial tokens and assign positions within the cache
  when streaming. *Strength:* moderate (C1, C2)

## Bearing on the record

**[SOTA-481](../practices.d/SOTA-481.md): independent reproduction of the eviction result,** and the
smallest cost in that practice, which is why its Conditions say the cost
varies by family by orders of magnitude. **[LIT-191](../literature.d/LIT-191.md):** reproduces its
finding at a much smaller effect size than its Llama-2 tables.

## Limitations

- Of this note: only Table 8 and its discussion were read with care; the
  model for Table 8 is inferred

## Open questions

- Is the small cost of evicting the sink here a property of Llama-3, of
  WikiText, or of the 324-entry cache? A full reading should check Table
  8's model and setting
- The separator hypothesis and the GSM8K-CoT comparison are unread here
