---
status: Deferred
status_note: seeded from the abstract on 2026-11-28; not read. Filed as a gap found while
  surveying the record for ways to steer text generation with a learned critic
title: 'GeDi: Generative Discriminator Guided Sequence Generation'
version: 1
tags:
- generative-modeling
- inference-optimization
date: '2026-11-28'
published: '2020-09-14'
arxiv: '2009.06367'
doi: 10.48550/arXiv.2009.06367
first_author: Krause
keywords:
- controlled-generation
- generative-discriminator
- detoxification
implementations: []
summary: 'Krause et al. (2020), [ARXIV-2009.06367](https://arxiv.org/abs/2009.06367). Uses a small class-conditional LM as a generative
  discriminator: for every candidate next token, Bayes'' rule over a desired-attribute and
  an undesired-attribute conditional gives a classification probability that guides a large
  LM. Reports stronger control than PPLM at over 30× the generation speed, zero-shot control
  of new topics from a keyword, and a much less toxic GPT-2 without lost quality.'
---

# LIT-tmplkvs0: GeDi: Generative Discriminator Guided Sequence Generation
