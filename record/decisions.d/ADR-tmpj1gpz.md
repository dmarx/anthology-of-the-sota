---
status: Active
title: 'Briefs for delegated work are persisted in .claude/briefs as versioned templates, rendered as luria views with the standing instructions of each kind of worker'
version: 1
tags:
- record
date: '2026-12-09'
summary: >-
  At the owner's word of 2026-12-09, "we need to persist and track prompts
  here. take a look at how nucleation does it", and then "just bump luria":
  the briefs delegated workers receive live in `.claude/briefs/` as Jinja
  templates, each with a version, a status, the runs it was used in and
  their outcomes, its parameters, its known failure modes and its changes.
  They are rendered by luria as views, one page per term of a closed
  `briefs` vocabulary, with the standing instructions of the worker's role
  composed in. The design is Nucleation's decisions 163 and 189, and needs
  luria 2.0, to which this record moves. Prompted by a scratchpad brief
  whose question on candidate practices applied the endorsement bar as the
  filing bar ([DP-006](../../docs/design-principles.md#dp-6)) across fifteen papers. Rejected: the scratchpad (the
  cause), plain briefs with shared rules copied in (drift, per Nucleation's
  experience), and hand-declared views on luria 1.13.
---

# ADR-tmpj1gpz: Briefs for delegated work are persisted in .claude/briefs as versioned templates, rendered as luria views with the standing instructions of each kind of worker

## Context

The anthology's filing batches are done by delegated workers, each sent a
brief. Until now each brief was written for its batch and kept only in
the session's scratchpad, then lost.

On 2026-12-09 one brief, plus a per-group addendum, was used for four
batches of paper filings on one pull request. Its question (e) asked each
worker for candidate practices "and whether an existing SOTA already
covers it", and the third batch's addendum added "be strict: a practice
needs a controlled result". [DP-006](../../docs/design-principles.md#dp-6) names exactly this as the mistake:
the bar for believing a claim used as the bar for filing it. Fifteen
papers produced no practice. On review, at least eight instructions with
real evidence had gone unfiled, among them initializing new-token
embeddings from the old tokenizer's pieces (three independent groups) and
growing a draft tree by drafter confidence (ablated). The owner's worry,
on seeing it: "we often reject useful details". The brief that caused it
could not be reviewed, because it did not exist anywhere a reviewer could
read it, and the next session would have rewritten it from memory.

The owner asked for prompts to be persisted and tracked, "how nucleation
does it". Nucleation keeps briefs in `.claude/briefs/` (its decision 163) and
renders them as luria views with role-specific standing instructions
(its decision 189). That needs per-term views (`each:`), which arrived after
the luria 1.13 this record was pinned to, so this decision comes with
the bump to luria 2.0.0, at the owner's word: "just bump luria".

## Decision

1. **Briefs live in `.claude/briefs/`**, one Jinja template per brief,
   `<name>.md.j2`, with frontmatter giving `name`, `version`, `status`,
   `purpose` and `used` (each run's date, pull request and outcome), and
   sections "Parameters", the brief, "Known failure modes" and "Changes".
2. **They render as luria views.** The `brief` view renders one page per
   term of a closed `briefs` vocabulary into `docs/briefs/<name>.md`, and
   `briefs-index` lists them. Like every view, they are regenerated on
   `main` only ([ADR-018](ADR-018.md)).
3. **Standing instructions compose by role.** A brief calls
   `standing("<role>")` under its title. `parts/standing/all.md.j2` binds
   every worker, and `reader.md.j2` and `writer.md.j2` bind their roles. A
   brief that does not call it, or names a role with no file, does not
   render, and the lint fails.
4. **A worker is pointed at the rendered file**, rendered from the run's
   branch with `src/scripts/briefs/render_brief.py`, and given only the
   brief's parameters. A paraphrase in the invoking message is an
   unreviewed version.
5. **A brief is fixed in the pull request of the run that showed its
   flaw**: bump its version, record the failure mode and the change, and
   add the run to `used`. Retire by status, never by deletion.
6. **Every worker ends its report with "For the retro"**, and the lead
   records the items in the batch's curation entry. The anthology has no
   devlog scheme, and this decision does not add one.
7. **The templates are in `code.globs`**, so temporary codes in them are
   concretized and their retired citations reported.

## Alternatives considered

- **Keep briefs in the scratchpad.** The status quo, and the cause: the
  flawed question was in no reviewable place.
- **Plain Markdown briefs with the shared rules copied into each.**
  Nucleation ran this for five days (its decision 163) before the copies
  drifted and a rule added later reached no brief; its decision 189 is the fix.
  Starting with one brief here makes the drift hypothetical, but the
  machinery costs little once luria is at 2.0.
- **One view per brief, declared by hand, on luria 1.13.** Works without
  the bump, but makes the list of briefs a thing to keep in step by hand.
  The owner preferred the bump.

## Consequences

- luria goes from 1.13.0 to 2.0.0 locally and in every workflow pin. The
  `value-views` upgrade declared the tag, status and consensus pages as
  views, which luria 2.0 no longer writes without one, and `luria repair`
  rejoined codes split across lines in 20 files.
- The first brief is `file-paper` v2. Version 1 was the scratchpad brief
  used for the 2026-12-09 batches. Version 2 rewrites (e) to apply [DP-006](../../docs/design-principles.md#dp-6):
  list every instruction the paper gives, grade the evidence into a
  status and consensus rather than a verdict, and separate "the same
  claim as an existing practice" from "a refinement of it" from "a
  different claim".
- `render_brief.py` comes with tests.
- CLAUDE.md points here.
- The practices the v1 runs left unfiled are a separate pass.
