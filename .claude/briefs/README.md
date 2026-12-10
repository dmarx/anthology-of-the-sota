<!-- .claude/briefs/README.md -->
# Briefs

The prompts delegated workers receive (paper filers, checkers, sweepers),
kept so that they are reused and improved rather than written afresh each
batch (ADR-tmpj1gpz, adopted from Nucleation's decisions 163 and 189). A
paraphrase of a brief in an invoking message is a new, unreviewed version.

## How a brief is used

- **Render it from the run's branch**, then point the worker at the file:

      python3 src/scripts/briefs/render_brief.py <name> <path in the scratchpad>

  The page under `docs/briefs/` is regenerated on `main` only, so it can lag
  a template changed on a branch.
- **The invoking message gives only the parameters** the brief names in its
  "Parameters" section, as `{NAME}`. Anything a run needs that the brief
  does not name is either a parameter to add or a sign that the brief is
  wrong.
- **Record each use** in the brief's `used:` list: the date, the pull
  request, one line on how it went.
- **File the report's "For the retro" items** in the batch's curation entry.

## Templates and standing instructions

Each brief is a Jinja template, `<name>.md.j2`, rendered by luria as a view:
the `brief` view renders one page per term of the `briefs` vocabulary in
`luria.yaml`, into `docs/briefs/<name>.md`, and `briefs-index` lists them.

- **Standing instructions** are the rules every worker of a kind gets. They
  live once, in `parts/standing/`: `all.md.j2` for every worker and one file
  per role, `reader` (changes nothing in the record) and `writer` (creates
  entries; the lead commits). A brief calls `{{ standing("<role>") }}` under
  its title. One that does not, or names a role with no file, does not
  render, and the lint fails.
- **A rule that should bind a kind of worker** goes in its file in
  `parts/standing/`, not in each brief. A brief may be stricter, never
  looser.
- **A new brief** is a template here and a term of the `briefs` vocabulary.

## How a brief changes

- **When a run shows a flaw, fix the brief in that run's pull request**:
  bump `version`, say under "Changes" what changed and why, and add the
  failure to "Known failure modes".
- **Retire by status, never by deletion.** A retired brief keeps its text,
  says what replaced it, and leaves the vocabulary.

## The frontmatter

```yaml
name: <the file's stem>
version: <n>
status: current | retired
purpose: <one line>
used:
- date: 'YYYY-MM-DD'
  pr: <link>
  outcome: <one line>
```
