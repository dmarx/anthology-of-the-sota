---
status: Deferred
status_note: seeded from the abstract on 2026-12-10, as the origin of a design a filed paper names; not read
title: 'DeLighT: Deep and Light-weight Transformer'
version: 1
tags:
- model-architecture
date: '2026-12-10'
published: '2020-08-03'
arxiv: '2008.00623'
first_author: 'Mehta'
keywords:
- 'DeLighT transformation'
- 'block-wise scaling'
- 'parameter efficiency'
- 'machine translation'
- 'language modeling'
implementations: []
summary: >-
  Mehta et al. (2020), [ARXIV-2008.00623](https://arxiv.org/abs/2008.00623). A transformer that reallocates parameters within each block (a deep, light-weight expand-reduce transformation) and across blocks (block-wise scaling: shallower, narrower blocks near the input, deeper, wider ones near the output). The abstract reports parity with or gains over baseline transformers on translation and language modelling with 2 to 3 times fewer parameters.
---
<!-- inactive-ok-file: SOTA-tmp4cuf6 — Deferred; cited as related work, its status noted where it bears -->

# LIT-tmpzeaii: DeLighT: Deep and Light-weight Transformer

Sachin Mehta, Marjan Ghazvininejad, Srinivasan Iyer, Luke Zettlemoyer, Hannaneh Hajishirzi (2020), *ICLR 2021* — [ARXIV-2008.00623](https://arxiv.org/abs/2008.00623)

## Key takeaways

- Claimed: parameters can be allocated more efficiently in two places at
  once, inside each block (the DeLighT transformation) and across the
  depth of the network (block-wise scaling, narrow and shallow near the
  input, wide and deep near the output).
- Claimed: the resulting networks are 2.5 to 4 times deeper than standard
  transformers and still have fewer parameters and operations.
- Claimed: on machine translation and language modelling benchmarks it
  matches or beats baseline transformers with 2 to 3 times fewer
  parameters on average.

*Seeded from the abstract, not a reading. What follows is what the work says about itself.*

DeLighT is a transformer variant built to spend fewer parameters for the
same quality. Within each block it replaces the usual projections with a
deep, light-weight transformation; across blocks it varies block size
with depth rather than repeating one block. The authors report results on
machine translation and language modelling and release code.

## Standing in the record

Registered because OpenELM ([LIT-865](LIT-865.md)) takes its layer-wise scaling from this
paper, which it cites as "also referred as block-wise scaling"; it is the
origin of that design. `Deferred` because
nobody has read it here, not on merit; the abstract does not say whether
block-wise scaling was ablated apart from the DeLighT transformation, and
a reading should check that before it is cited as evidence for either.

It is the origin named by [SOTA-tmp4cuf6](../practices.d/SOTA-tmp4cuf6.md), which files the linear ramp of heads and FFN width with depth as OpenELM ([LIT-865](LIT-865.md)) ships it, `Deferred` because OpenELM never trains the uniform control; whether this paper ablates block-wise scaling is the first thing that practice's `promote_when` asks of a reading.
