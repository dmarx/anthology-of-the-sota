---
status: Proposed
title: 'Every document in the graph has a short label'
version: 1
tags:
- record
- mechanism
date: '2026-12-29'
summary: >-
  A `short_label` field, 24 characters at most, names a document where its title is too long. The graph on a document's page shows it in place of the code. It is written by delegated workers under [BRIEF-tmpxlvao](../briefs.d/BRIEF-tmpxlvao.md), piloted on 96 documents, and a close reading takes its paper's. A document without one shows its code. Rejected: cutting titles, deriving labels from keywords, and requiring the field before the rest are labelled.
---

# ADR-tmplxo6a: Every document in the graph has a short label

## Context

A document's page draws it among up to ten documents it is linked to
([ADR-074](ADR-074.md) brought in mantle, whose graph this is). Each node showed its code, so
the drawing said how many documents were linked and of what kind, and nothing
about what they were. A title doesn't fit: practices here are titled with a
whole sentence.

2,106 documents have a relation and so can be nodes. 506 are close readings.

## Decision

- **`short_label` is a field on every scheme**, and `graph.label_by` names it.
  It is at most 24 characters, which is where mantle cuts, and unique within a
  scheme. A practice and its paper may share one: colour tells kinds apart.
- **A close reading's label is its paper's**, derived, as its tags are ([ADR-038](ADR-038.md)).
- **[BRIEF-tmpxlvao](../briefs.d/BRIEF-tmpxlvao.md) says how to write one.** A worker reads a worksheet of
  titles, summaries and links and proposes labels; it changes no document.
  `src/scripts/labels/short_labels.py` prints the worksheet, checks the labels
  and writes them.
- **A label is a name, not the claim.** It must not suggest the opposite of what
  the document says, nor recommend what the record has retired.
- **It is optional for now.** mantle shows the code of a document without one, so
  labels can arrive in batches. Once every document has one, the field becomes
  required, and the filing briefs ask for it.

## Alternatives considered

- **Cut the title at 24 characters.** Most practices begin with their condition
  ("When a small drafter serves a large vocabulary, ..."), so the cut keeps the
  part that says least.
- **Derive it from `keywords` or `first_author`.** Keywords name topics, which
  linked documents share, so neighbours would get the same label. Only papers
  have either field.
- **Require it now.** Every pull request would fail until some 1,600 documents
  were labelled.
- **Let workers edit the documents.** A label is one line in a file that says much
  else. A list of labels can be checked, reviewed and applied whole.

## Consequences

- The pilot labelled 96 documents. Two workers given the same ten agreed on every
  paper and on two of six practices and theories, so a batch needs a review of
  those two kinds.
- A node no longer says its code. Pointing at it shows the title, and the lists
  beside the graph give every code.
- The graph shows up to 14 linked documents, where it showed ten. In a window about
  1,000 pixels wide its panel is 280, and the labels of a busy graph overlap there.
- A document retired later may need a new label, since the graph does not show
  status.
