---
status: Deferred
status_note: seeded from the abstract on 2026-12-10, as the work a filed model report follows; not read
title: 'Front-Loading Reasoning: The Synergy between Pretraining and Post-Training Data'
version: 1
tags:
- data-pipeline
- adaptation-and-tuning
date: '2026-12-10'
published: '2025-09-26'
arxiv: '2510.03264'
first_author: 'Akter'
keywords:
- 'reasoning data'
- 'pretraining'
- 'supervised fine-tuning'
- 'data allocation'
- 'chain of thought'
implementations:
- 'ZAYA1-8B'
summary: >-
  Akter et al. (2025), [ARXIV-2510.03264](https://arxiv.org/abs/2510.03264). A study of where in the training pipeline reasoning data should go. The abstract claims that putting it into pretraining gives a 19% average gain that later SFT cannot fully recover even with more data, that pretraining wants diverse reasoning data while SFT wants high-quality data, and that scaling SFT data naively can wash the early gain away.
---
<!-- inactive-ok-file: SOTA-tmpga53t — Deferred; cited as related work, its status noted where it bears -->

# LIT-tmpezmjw: Front-Loading Reasoning: The Synergy between Pretraining and Post-Training Data

Syeda Nahida Akter, Shrimai Prabhumoye, Eric Nyberg, Mostofa Patwary, Mohammad Shoeybi, Yejin Choi, Bryan Catanzaro (2025) — [ARXIV-2510.03264](https://arxiv.org/abs/2510.03264)

## Key takeaways

- Claimed: the first systematic study of reasoning data, varied in scale,
  diversity and quality, introduced at different stages of training.
- Claimed: adding reasoning data in pretraining is critical, a 19% average
  gain, and builds capabilities that later SFT does not fully replicate even
  with more data.
- Claimed: the allocation is asymmetric. Pretraining benefits most from
  diversity of reasoning patterns (11% average gain); SFT is more sensitive
  to quality (15% average gain).
- Claimed: high-quality pretraining data has latent effects that appear
  only after SFT, and scaling SFT data naively can be harmful, washing out
  the benefit of early reasoning data.

*Seeded from the abstract, not a reading. What follows is what the work says about itself.*

Reasoning ability is usually added in post-training, and how much reasoning
data frontier models see in pretraining is rarely disclosed. The paper asks
whether reasoning data does more good earlier or later, and whether early
inclusion overfits or lays foundations that fine-tuning cannot. It answers
with controlled comparisons across stages and argues against treating
language modelling and reasoning as separate phases.

## Standing in the record

Registered because ZAYA1-8B ([LIT-867](LIT-867.md)) cites it as the motivation for
putting long chain-of-thought data in every pretraining and midtraining
phase, and [SOTA-129](../practices.d/SOTA-129.md) names it in its "Reasoning data in every phase"
variation as the work ZAYA1-8B follows. Unlike the model report, it is the
kind of work that could be a source: it claims stage-controlled
comparisons. `Deferred` because nobody has read it here; a reading should
check the scale of those comparisons before anything cites it as evidence.

It is the origin named by [SOTA-tmpga53t](../practices.d/SOTA-tmpga53t.md), which files long chain-of-thought data in every pretraining phase `Deferred` from ZAYA1-8B's adoption; this paper's 19% gain, read for its scale and controls, is what that practice would need to move.
