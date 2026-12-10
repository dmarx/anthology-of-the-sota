---
status: Deferred
status_note: seeded from the abstract on 2026-12-10, with §3.4 and Appendix A.1 (LLaVA-1.5-HD, added in v2) checked for the image grid; not read through, and the skim is on record as NOTE-tmp2zl7j
title: 'Improved Baselines with Visual Instruction Tuning'
version: 1
tags:
- multimodal-learning
- vision-and-graphics
- adaptation-and-tuning
- model-architecture
- representation-and-encoding
date: '2026-12-10'
published: '2023-10-05'
arxiv: '2310.03744'
first_author: 'Liu'
keywords:
- 'large multimodal models'
- 'visual instruction tuning'
- 'LLaVA-1.5'
- 'vision-language connector'
- 'high resolution'
implementations:
- 'LLaVA-1.5'
summary: >-
  Liu et al. (2023), [ARXIV-2310.03744](https://arxiv.org/abs/2310.03744). LLaVA-1.5: with a CLIP-ViT-L-336px encoder, an MLP connector and academic VQA data with short-answer formatting prompts, the simple LLaVA design sets state-of-the-art results across 11 benchmarks from 1.2M public examples and about a day on one 8-A100 node. Its v2 adds LLaVA-1.5-HD, which splits a high-resolution image into encoder-sized crops, encodes each separately and adds a downsampled view of the whole image.
---
<!-- inactive-ok-file: NOTE-tmp2zl7j, SOTA-tmpk3sps — Proposed/Skimmed; cited as related work, its status noted where it bears -->

# LIT-tmp8ky9c: Improved Baselines with Visual Instruction Tuning

Haotian Liu, Chunyuan Li, Yuheng Li, Yong Jae Lee (2023), *CVPR 2024* — [ARXIV-2310.03744](https://arxiv.org/abs/2310.03744)

## Key takeaways

- Claimed: LLaVA's fully connected vision-language connector is
  surprisingly powerful and data-efficient.
- Claimed: two simple changes, a CLIP-ViT-L-336px encoder with an MLP
  projection and academic task-oriented VQA data with response-formatting
  prompts, give baselines that reach state of the art across 11
  benchmarks.
- Claimed: the 13B model uses 1.2M publicly available examples and trains
  in about a day on a single 8-A100 node.
- Claimed (v2): splitting an image into a grid of crops at the encoder's
  own resolution and encoding each independently scales the model to
  higher resolutions without interpolating the encoder's positional
  embeddings, and a downsampled whole image concatenated beside the crops
  helps on all three validation benchmarks tried.

*Seeded from the abstract, not a reading. What follows is what the work says about itself.*

The paper is a controlled study of design choices for large multimodal
models in the LLaVA framework. Its v2 (2024-05-15, the CVPR version) adds
§3.4 and Appendix A.1, LLaVA-1.5-HD: the image is padded to one of a set
of grid resolutions (up to six 224 × 224 crops), each crop is encoded by
CLIP separately, the feature maps are merged, padding features are dropped,
and a 224 × 224 view of the whole image is appended for global context.
The model is trained with the grid, not only evaluated with it. The v1 of
2023-10-05 has no HD variant.

## Standing in the record

Registered as the origin of [SOTA-tmpk3sps](../practices.d/SOTA-tmpk3sps.md) (cut a high-resolution image
into equal crops and encode every crop), its `introduced_by`:
LLaVA-1.5-HD states that instruction, with a global view added and the grid
trained in. Gemma 3 ([LIT-868](LIT-868.md)) says it took inspiration for Pan & Scan from
"LLaVA (Liu et al., 2024)", but its bibliography entry for that citation is
the original Visual Instruction Tuning paper (NeurIPS), not this one, and
that paper describes no cropping or grid; this paper is filed because it
states the instruction, not because Gemma 3 cites it. `Deferred` because nobody has read it here, not on merit.

The sections read while registering it are recorded as [NOTE-tmp2zl7j](../notes.d/NOTE-tmp2zl7j.md), `Skimmed`;
that is a skim and not a reading a practice can be sourced from.
