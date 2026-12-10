---
status: Deferred
status_note: seeded from the abstract on 2026-12-10, with §3 checked for how the embedding tables are parallelized; not read through, and the skim is on record as NOTE-tmpr2i5s
title: 'Deep Learning Recommendation Model for Personalization and Recommendation Systems'
version: 1
tags:
- recommender-systems
- model-architecture
- distributed-optimization
- representation-and-encoding
- systems-optimization
date: '2026-12-10'
published: '2019-05-31'
arxiv: '1906.00091'
first_author: 'Naumov'
keywords:
- 'recommendation systems'
- 'personalization'
- 'embedding tables'
- 'model parallelism'
- 'all-to-all'
implementations:
- 'DLRM (PyTorch and Caffe2)'
summary: >-
  Naumov et al. (2019), [ARXIV-1906.00091](https://arxiv.org/abs/1906.00091). A recommendation model that embeds categorical features through large lookup tables, processes dense features with an MLP, and combines them through explicit pairwise interactions. Its parallel training puts the embedding tables under model parallelism and the MLPs under data parallelism, exchanging looked-up vectors with a personalized all-to-all; the abstract offers it as a benchmark for system co-design.
---
<!-- inactive-ok-file: NOTE-tmpr2i5s, SOTA-tmprgiod — Proposed/Skimmed; cited as related work, its status noted where it bears -->

# LIT-tmpbv7lk: Deep Learning Recommendation Model for Personalization and Recommendation Systems

Maxim Naumov, Dheevatsa Mudigere, Hao-Jun Michael Shi, Jianyu Huang, Narayanan Sundaraman, Jongsoo Park, Xiaodong Wang, Udit Gupta, Carole-Jean Wu, Alisson G. Azzolini, Dmytro Dzhulgakov, Andrey Mallevich, Ilia Cherniavskii, Yinghai Lu, Raghuraman Krishnamoorthi, Ansha Yu, Volodymyr Kondratenko, Stephanie Pereira, Xianjie Chen, Wenlin Chen, Vijay Rao, Bill Jia, Liang Xiong, Misha Smelyanskiy (2019) — [ARXIV-1906.00091](https://arxiv.org/abs/1906.00091)

## Key takeaways

- Claimed: neural recommendation models differ from other deep networks
  because they must handle categorical features, and are not well studied.
- Claimed: DLRM is a state-of-the-art recommendation model, implemented in
  PyTorch and Caffe2.
- Claimed: a parallelization scheme with model parallelism on the embedding
  tables, to get around their memory size, and data parallelism on the
  fully connected layers, to scale out their compute.
- Claimed: compared against existing recommendation models and
  characterized on the Big Basin platform, it is useful as a benchmark for
  algorithmic experimentation and system co-design.

*Seeded from the abstract, not a reading. What follows is what the work says about itself.*

Embedding tables hold most of DLRM's parameters, several of them many
gigabytes each, which makes replicating them for data parallelism
prohibitive. The paper places whole tables on different devices, looks
rows up where each table lives, and redistributes the resulting vectors
along the batch with a personalized all-to-all, implemented as a butterfly
shuffle; the MLPs are replicated and their gradients all-reduced (§3). It
defers a performance study of the scheme to later work.

## Standing in the record

Registered because [SOTA-tmprgiod](../practices.d/SOTA-tmprgiod.md) (shard a very large input embedding table
by rows across data-parallel ranks and read it by all-to-all) says the
technique is older than its source, in recommendation models' embedding
tables, and names this paper. On checking §3 it is the older, narrower form:
tables are distributed whole, one per device, and read by all-to-all, but
no single table is split by rows. So it is cited in that practice's body
and the practice's origin stays empty. `Deferred` because nobody has read
it here, not on merit.

The sections read while registering it are recorded as [NOTE-tmpr2i5s](../notes.d/NOTE-tmpr2i5s.md), `Skimmed`;
that is a skim and not a reading a practice can be sourced from.
