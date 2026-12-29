---
number: 4
status: Active
title: Register an origin paper as a Deferred note
short_label: "Register an origin paper"
slug: register-origin
summary: >-
  seeding a Deferred note from a cited paper's abstract and wiring it into
  the introduced_by or contested_by it completes
revision: 3
date: '2026-12-28'
preface:
- SEC-005
purpose: >-
  Register a paper the record cites but does not hold as a Deferred note seeded from its abstract, and wire it into the relation it completes: an empty or misplaced `introduced_by`, a dissent behind `contested_by`, or a named origin.
used:
- date: '2026-12-10'
  pr: https://github.com/dmarx/anthology-of-the-sota/pull/412
  outcome: >-
    v1, three workers, 21 papers named by the lead: 20 registered (one by
    DOI, not on arXiv) and one refused as the wrong paper (the lead had
    resolved "Irie et al. (2019b)" by author and year to a different Irie
    paper). Reading each paper before wiring changed most outcomes: of
    the origins the lead named, about half did not state the instruction
    and were cited in the body as older or narrower forms instead. One
    origin (Gemini) turned out to hold a measured comparison the
    practice said did not exist. v2 makes the check mandatory and covers
    the cases v1 missed.
---

# BRIEF-004: Register an origin paper as a Deferred note

## Parameters

- `{PAPERS}`: one entry per paper: its arXiv id, and the documents that
  name it as missing, with the relation it should fill in each (for
  example "`introduced_by` of SOTA-x", "`contested_by` of SOTA-y", or
  "cited in the body of SOTA-z only").
- `{META}`: a JSON file with each paper's title, authors, publication
  date and abstract, fetched from arXiv by the lead.

## The brief

A Deferred note is a registration, not a reading. It says what the paper
claims about itself and why the record holds it. It is not evidence:
**never add a Deferred note to a practice's `source:`**, and never let its
abstract change a practice's status or consensus. The worked example of
the shape is [LIT-694](../literature.d/LIT-694.md): `status: Deferred`, a `status_note` saying it was
seeded from the abstract, `arxiv:`, `published:`, `first_author:`, a
summary, key takeaways from the abstract, an italic line saying what
follows is the work's account of itself, and a "Standing in the record"
section. **Copy its shape, not its links**: everything you read in
`record/` is rendered, and what you write uses bare codes.

For each paper:

0. **Resolve the identifier from the citing paper's bibliography**, not
   from an author and year: two papers by one group in one year are
   common. A paper with no arXiv id is registered by `doi:`.
1. **Check it is not already filed**: grep `record/literature.d` for its
   arXiv id and its title. If it is, use that code and skip to step 3.
2. **`luria new lit --title "..."`**, then fill it in from `{META}`:
   authors, venue if the abstract page names one, tags from the closed
   `topics` vocabulary (the paper's subject, liberally), a two- or
   three-sentence summary in your own words, and key takeaways that are
   the abstract's claims marked as claims. Read the abstract page if
   `{META}` is unclear. Add a `summary:` field by hand: the scaffold has
   none. **Before wiring an `introduced_by`, read the section of the
   paper that would state the instruction**: the lead's attribution is
   a premise, and in v1 about half were wrong.
3. **"Standing in the record"** says why it was registered: which
   practice names it, and as what. One sentence per relation, citing the
   practice's code.
4. **Wire the relation** in each named practice:
   - `introduced_by`: set it to the new code, and delete the frontmatter
     comment that said the origin was missing. Then add, in visible body
     prose, a sentence that cites the code and says what that paper
     first stated ([ADR-063](../decisions.d/ADR-063.md)). If the practice already had another
     `introduced_by` (the earliest statement the record held), replace
     it only if the new paper states the same instruction; otherwise
     leave it and cite the new paper in the body as the older,
     narrower form.
   - `contested_by`: add the code, and cite it in the body where the
     dissent is described, replacing "not in the record".
   - body only: replace the "not in the record" phrase with the code.
   - an empty `introduced_by` whose named paper turns out older and
     narrower: leave it empty with an [ADR-053](../decisions.d/ADR-053.md) comment saying what was
     checked, and cite the paper in the body. A practice with no
     `introduced_by` line gets `introduced_by: []` and the comment.
   - a paper that states the same instruction with a different
     parameter (a different norm, a different matching criterion) is
     the same instruction: wire it, and say in the body what differs.
   - a registered paper that turns out to hold **evidence** for the
     practice (a measured comparison): report it to the lead. Do not
     add it to `source` or move the practice's status.
   Wiring is not a refinement and takes no version bump, committed or
   not.

Do not write `pattern-ok` directives, do not run the lint, `link`
or `repair`; other workers edit the same files, so read a file
immediately before each edit and keep each edit small.

## Your report

- Each code created (or found), with its title and tags.
- Each practice wired: the relation, and the sentence added.
- Any paper that turned out not to state what the practice names it
  for, and what you did instead.
- **For the retro**, as the standing instructions say.

## Known failure modes

- Treating an abstract's claim as evidence. The note says what the paper
  claims; only a reading (`file-paper`) can make it a source.
- Copying rendered links from neighbouring prose. Before reporting,
  `grep -n "]("` your own lines.
- The `luria new lit` scaffold's heading reads "Standing in the
  anthology" and prints a rendered link; follow [LIT-694](../literature.d/LIT-694.md), not the
  scaffold.

## Changes

- v3 (2026-12-21): luria 2.3.0 retired `inactive-ok`; a retired citation is
  acknowledged with `pattern-ok: retired-citations`, so the rule against
  writing one names that directive. No other change.
- v2 (2026-12-10): after three v1 runs. Resolve identifiers from the
  citing bibliography; read before wiring `introduced_by`; cases for an
  empty field, a different parameter, and an origin holding evidence;
  add `summary:` by hand.

- v1 (2026-12-10): written to register the origin papers that the batch
  filing of 2026-12-10 found missing ([ADR-069](../decisions.d/ADR-069.md)).
