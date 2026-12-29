---
number: 79
status: 'Active'
title: 'Pre-fetch next batch during compute'
short_label: "Prefetch next batch"
version: 1
tags:
- data-pipeline
date: '2026-08-24'
source:
- LIT-053
# CORRECTED. Was `introduced_by: LIT-053`, which passed only because it is
# also the source. Aizman et al. (2020) never vary or report a prefetch depth,
# and their own note says the loader rules here are not their results;
# prefetching was already in the PyTorch DataLoader and tf.data. The TensorFlow
# white paper (2015) states it: queues "allow input data to be prefetched from
# disk files while a previous batch of data is still being processed". It is
# the earliest ML-framework paper found saying so; read-ahead itself is older
# systems practice that the record names no paper for.
introduced_by:
- LIT-739
extends:
- SOTA-077
# `compared_against: SOTA-047` removed -- see the note on SOTA-047.
summary: >-
  Aizman et al. (2020), [LIT-053](../literature.d/LIT-053.md) — [ARXIV-2001.01858](https://arxiv.org/abs/2001.01858).
---

# SOTA-079: Pre-fetch next batch during compute

## Source

Aizman et al. (2020), [LIT-053](../literature.d/LIT-053.md) — [ARXIV-2001.01858](https://arxiv.org/abs/2001.01858).

## The other half of every overlap in this record

Prefetching is [SOTA-047](SOTA-047.md)'s principle applied to the input pipeline: work that
does not depend on the current step should be running during it. The next
batch's read, decode and collation are exactly that, so a loader that starts
them while the GPU is busy turns a serial fetch-then-compute loop into two
overlapping ones.

It is what makes a streaming format work at all ([SOTA-077](SOTA-077.md)): sequential reads
are only fast if somebody is reading ahead.

The recommendation is older than the source. The TensorFlow white paper,
[LIT-739](../literature.d/LIT-739.md), describes queues between graph stages and names this as their
first use: input prefetched from disk while the previous batch is still being
computed. It gives the mechanism and no measurement, so it is the origin and
not evidence; the source below is cited for the pipeline the overlap runs in.

What [LIT-053](../literature.d/LIT-053.md) supplies is the pipeline this overlap runs in, not a measurement
of prefetching itself. Its design splits the input path into independently
scalable stages — I/O, decoding, augmentation, training — and its benchmark
metric is how fast a ResNet-50 loop consumes batches from the PyTorch
DataLoader, run with five workers per GPU. On that metric, sharded data on 120
hard drives matched local-SSD training rates, and AIStore and HDFS scaled
alike, which the authors attribute to the compute-side client being the
bottleneck. It never varies or reports a prefetch depth, so the parameter
below is not its result.

## The parameter, and the cost that is easy to miss

Depth. One batch ahead hides one batch's latency and no more, and a pipeline
with occasional slow items — a large image, a shard boundary, a cold read —
needs enough depth to absorb the worst case rather than the average. Beyond
that, depth is memory: every prefetched batch is resident, and in a pinned
loader ([SOTA-044](SOTA-044.md)) it is pinned memory, which competes with the page cache the
same pipeline depends on ([SOTA-042](SOTA-042.md)).

The failure mode is the one [SOTA-045](SOTA-045.md) exists for. Prefetch depth cannot fix a
pipeline whose steady-state throughput is below the GPU's demand — it only
hides variance. A loader that is genuinely too slow looks, from the outside,
exactly like one that needs more depth, and the difference is visible only in
the measurement.
