---
status: Deferred
status_note: seeded from the abstract on 2026-11-28; not read. Filed as a gap found while
  surveying the record for ways to steer text generation with a learned critic
title: 'FUDGE: Controlled Text Generation With Future Discriminators'
version: 1
tags:
- generative-modeling
- inference-optimization
date: '2026-11-28'
published: '2021-04-12'
arxiv: '2104.05218'
doi: 10.48550/arXiv.2104.05218
first_author: Yang
keywords:
- controlled-generation
- future-discriminator
- logit-reweighting
implementations: []
summary: 'Yang and Klein (2021), [ARXIV-2104.05218](https://arxiv.org/abs/2104.05218). Controlled generation that needs only the
  generator''s output logits: a predictor trained on *partial* sequences estimates whether
  the finished text will have the attribute, and its outputs reweight the generator''s next-token
  probabilities, which the authors show matches a Bayesian decomposition of the conditional.
  Predictors compose for several attributes. Gains on couplet completion, topic control and
  formality in translation.'
---

# LIT-tmphtfbw: FUDGE: Controlled Text Generation With Future Discriminators
