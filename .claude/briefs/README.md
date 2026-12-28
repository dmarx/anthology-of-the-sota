<!-- .claude/briefs/README.md -->
# Briefs

The prompts delegated workers receive (paper filers, checkers, sweepers),
kept so that they are reused and improved rather than written afresh each
batch (ADR-069, adopted from Nucleation's decisions 163 and 189). A
paraphrase of a brief in an invoking message is a new, unreviewed version.

## How a brief is used

- **Render it from the run's branch**, then point the worker at the file:

      python3 src/scripts/briefs/render_brief.py <name> <path in the scratchpad> --mantle <checkout>

  `--mantle` names a checkout of dmarx/mantle, installed; the script says how.
  The page under `docs/briefs/` is published on `main` only, so it can lag
  a brief changed on a branch.
- **The invoking message gives only the parameters** the brief names in its
  "Parameters" section, as `{NAME}`. Anything a run needs that the brief
  does not name is either a parameter to add or a sign that the brief is
  wrong.
- **Record each use** in the brief's `used:` list: the date, the pull
  request, one line on how it went.
- **File the report's "For the retro" items** in the batch's curation entry.

## Brief documents and standing instructions

Each brief is a BRIEF document, `record/briefs.d/BRIEF-NNN.md`, whose `slug` is
its name (ADR-tmpm38ha). mantle publishes one page per brief into
`docs/briefs/<slug>.md`, and their index beside them (`views.yaml` `files:`).

- **Standing instructions** are the rules every worker of a kind gets. They
  live once, as passages in `record/passages.d/`: SEC-001 for every worker,
  SEC-002 for readers (change nothing in the record) and SEC-003 for writers
  (create entries; the lead commits). SEC-004 lays out the readers' and
  SEC-005 the writers'. A brief names one of those two in `preface:`; one that
  does not fails the lint.
- **A rule that should bind a kind of worker** goes in its passage, not in
  each brief. A brief may be stricter, never looser.
- **A new brief** is a new document (`luria new brief`). Its slug joins the
  `briefs` vocabulary by existing.

## How a brief changes

- **When a run shows a flaw, fix the brief in that run's pull request**:
  bump `revision`, say under "Changes" what changed and why, and add the
  failure to "Known failure modes".
- **Retire by status, never by deletion.** A retired brief keeps its text and
  says what replaced it.

## The frontmatter

```yaml
status: Active
title: <what the worker does, the page's heading>
slug: <the brief's name>
summary: <one line: the index's "For" column>
revision: <n>
preface:
- <SEC-004 for a reader, SEC-005 for a writer>
purpose: <one line>
used:
- date: 'YYYY-MM-DD'
  pr: <link>
  outcome: <one line>
```
