---
status: Deferred
status_note: seeded from the abstract on 2026-11-28; not read. Filed as a gap found while
  surveying the record for ways to steer text generation with a learned critic
title: 'Plug and Play Language Models: A Simple Approach to Controlled Text Generation'
version: 1
tags:
- generative-modeling
- inference-optimization
date: '2026-11-28'
published: '2019-12-04'
arxiv: '1912.02164'
doi: 10.48550/arXiv.1912.02164
first_author: Dathathri
keywords:
- controlled-generation
- attribute-classifier
- gradient-guided-decoding
implementations: []
summary: Dathathri et al. (2019), [ARXIV-1912.02164](https://arxiv.org/abs/1912.02164). Steers a frozen LM at decoding time with
  small attribute models (a bag of words, or a single learned layer about 100,000 times smaller
  than the LM). Each sampling step takes a forward and backward pass in which the attribute
  model's gradients push the LM's hidden activations toward the attribute. Reports control
  of topic and sentiment with fluency kept, in automated and human evaluations. The archetype
  of classifier-guided decoding for text.
---

# LIT-tmpqmduo: Plug and Play Language Models: A Simple Approach to Controlled Text Generation
