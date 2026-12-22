---
status: Proposed
title: 'The published site is built by mantle, not by luria site'
version: 1
tags:
- migration
- mechanism
date: '2026-12-22'
summary: >-
  The Pages workflow builds the site with mantle's GitHub Action, pinned by commit, in place of the Quartz vault `luria site` built. mantle publishes a list view per scheme that sorts and filters, a document page per document, the three lines views, a page per tag, and search by meaning and by keyword, all queried in the browser. What each list shows and how status, consensus and tags look is the record's own views.yaml. [ADR-008](ADR-008.md)'s decision to publish the record itself stands; only the builder changes.
---

# ADR-tmp9p1oo: The published site is built by mantle, not by luria site

## Context

[ADR-008](ADR-008.md) retired the registry pipeline and published the record itself,
built by `luria site` as a Quartz vault: one page per generated view and
record file, with Quartz's graph and backlinks. The owner's rule is that
every project runs the same, current tooling, and the owner's records now
publish with mantle (dmarx/mantle), whose GitHub Action builds a luria
record into a static site that queries the record's export in the browser.
nucleation has deployed with it since mantle's [ADR-018](ADR-018.md).

A Quartz page is the generated markdown, so a list is what luria wrote:
fixed columns, no sorting, no filters. This record's schemes run to
several hundred documents each (607 SOTA, 878 LIT), which is where that
shows most.

## Decision

The `Pages` workflow builds the site with `dmarx/mantle`, pinned by commit
until mantle cuts a tag. It keeps its trigger (after Docs on `main`) and
its main-only deploy gate.

`views.yaml`, at the repository root, is the site's configuration:

- **Lists.** Every scheme lists code, title, summary and status, and sorts
  and filters by status. SOTA lists and filters by `consensus`; LIT lists
  `first_author` and `published`, and sorts by date.
- **Document pages.** The header line shows status and date (LIT: status,
  date published, first author). The facts leave out `version`, `history`,
  `formerly`, and the four declared relations, which the page's links panel
  already lists by type.
- **How values look.** Status is a pill coloured by the groups this record
  declares: `retired` grey, `undecided` amber, Active green. `consensus`
  and `tags` take colours from a palette, so a new value needs no change.
- **Terms.** `tags` gets a page per value, across schemes.
- **Search.** Search, by meaning and by keyword, reads each document's
  title, then its `summary`, `keywords` and `first_author`, then its body
  (mantle's decision on search fields), so a LIT note is found by its keywords and author
  even where its body doesn't repeat them.

## Consequences

- Lists sort, filter and page; the site has search by meaning and by
  keyword, and a page per tag.
- The site no longer has Quartz's force graph or backlinks. A document
  page lists its typed links in both directions, and the lines views
  follow chains of links.
- A build ran in about 23 seconds locally, against minutes for the Quartz
  vault, and produced a 103 MB site, most of it the search index.
- views.yaml is checked when the site is built: a colour rule naming a
  group the record doesn't declare stops the build with the group named.
  Renaming a group means changing views.yaml in the same pull request.
- The site's title is the repository's name, as it was under Quartz,
  because luria.yaml declares no `site.title`.
