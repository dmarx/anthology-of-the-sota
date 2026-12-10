---
status: Deferred
status_note: seeded from the abstract on 2026-12-10; §3.3 and Appendix C skimmed and on record as NOTE-tmphrv4c; not read in full
title: 'Preventing Verbatim Memorization in Language Models Gives a False Sense of Privacy'
version: 1
tags:
- analysis-and-evaluation
- deployment-and-society
date: '2026-12-10'
published: '2022-10-31'
arxiv: '2210.17546'
first_author: 'Ippolito'
keywords:
- 'memorization'
- 'privacy'
- 'verbatim memorization'
- 'approximate memorization'
- 'training data extraction'
- 'MemFree decoding'
implementations: []
summary: >-
  Ippolito et al. (2022), [ARXIV-2210.17546](https://arxiv.org/abs/2210.17546). Defining memorization as an exact match with training text is too narrow: the authors build a decoding-time filter that blocks all verbatim memorization and show training data still leaks, through lightly modified "style-transfer" prompts and sometimes through the original prompts. They measure approximate memorization alongside exact (BLEU above 0.75 against the true continuation, with edit similarity as a second measure) and report many more approximate than exact matches.
---
<!-- inactive-ok-file: NOTE-tmphrv4c, SOTA-tmp4obbl — Proposed/Skimmed; cited as related work, its status noted where it bears -->

# LIT-tmprrmtu: Preventing Verbatim Memorization in Language Models Gives a False Sense of Privacy

Daphne Ippolito, Florian Tramèr, Milad Nasr, Chiyuan Zhang, Matthew Jagielski, Katherine Lee, Christopher A. Choquette-Choo, Nicholas Carlini (2022) — [ARXIV-2210.17546](https://arxiv.org/abs/2210.17546)

## Key takeaways

- Claimed: many prior works and some deployed defenses rely on "verbatim
  memorization", an exact match with a training substring, and that
  definition is too restrictive to capture subtler memorization.
- Claimed: an efficient defense that perfectly prevents verbatim
  memorization (MemFree decoding, a Bloom filter over training n-grams)
  does not prevent leakage of training data.
- Claimed: the filter is easily circumvented by plausible, minimally
  modified "style-transfer" prompts, and in some cases by the original
  prompts, as shown on GitHub Copilot and on GPT-style models.
- Measured (§3.3, Figure 3, as stated there): with BLEU > 0.75 as the
  binary criterion, significantly more examples are approximately memorized
  than are exactly memorized, across GPT-Neo and GPT-3 sizes; the authors
  caution that the threshold may both over- and under-count.
- Claimed: defining memorization is a difficult and open question.

*Seeded from the abstract, with the definition of approximate memorization and its appendix read. What follows is what the work says about itself.*

The paper is an argument by construction: build the strongest possible
defense against exact regurgitation, then show it leaves the privacy and
copyright risk in place. It closes by discussing what a better definition
of memorization would have to capture.

## Standing in the record

Registered as the origin of [SOTA-tmp4obbl](../practices.d/SOTA-tmp4obbl.md), which recommends auditing
memorization with approximate as well as exact matches and reporting both,
and holds this paper as its `introduced_by`: it measured both rates on the
same generations and argued the exact rate understates memorization. The
Gemma reports that are that practice's evidence cite it for the
approximate criterion, but use 10% edit distance where this paper used a
BLEU threshold. `Deferred` because nobody has read it in full here, not on
merit. The skim of its memorization criterion is [NOTE-tmphrv4c](../notes.d/NOTE-tmphrv4c.md)
(`Skimmed`).
