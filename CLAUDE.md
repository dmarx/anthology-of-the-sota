# CLAUDE.md

**Before anything else, read [the design principles](docs/design-principles.md)
in full.** They are short, they are specific to this project, and the rest of
this file assumes you hold them.


This is an anthology of current ML practice: what to do, and the published
work that says why. Organized by the **kind of claim**, not by the domain a
technique was discovered in ([ADR-026](record/decisions.d/ADR-026.md), superseding [ADR-020](record/decisions.d/ADR-020.md)). **The topics are
an axis, not a scope:** if something the anthology wants cannot be placed on
it, that is a finding about the axis — add the topic, never decline the
document ([ADR-059](record/decisions.d/ADR-059.md)). The bias toward language-model training is
a bias, not a boundary, and since [ADR-026](record/decisions.d/ADR-026.md) the practice registry and the
reading list share one topic vocabulary — the two schemes differ in what a
document *is*, not in what it may be *about*. Its memory is a Luria record — scaffolded,
generated and linted by the `luria` CLI. This file is a map, not a copy: when
it disagrees with `luria --help` or with the record, this file is wrong.

## Where things are

- `record/` is where you **file**. `practices.d/` holds one document per
  recommendation, `theory.d/` one per explanation, `literature.d/` one note
  per paper, plus the decisions,
  principles, changelog fragments and curation journal.
- `docs/` is where a reader **browses**. Every page the list in
  [docs/README.md](docs/README.md) names is generated, by mantle, from what
  `views.yaml` binds. Never edit one; edit the sources, or the `README.stub`
  beside them.
- `record/briefs.d/` holds the briefs delegated workers are given (paper
  filers, checkers), and `record/passages.d/` the standing instructions of
  each kind of worker, which mantle lays out with them ([ADR-069](record/decisions.d/ADR-069.md),
  [ADR-tmpm38ha](record/decisions.d/ADR-tmpm38ha.md)). Render one with
  `python3 src/scripts/briefs/render_brief.py <name> <path> --mantle <checkout>`
  and point the worker at the file with its parameters; never paraphrase a brief into
  the invoking message. Fix a brief in the pull request of the run that
  showed its flaw, and record each run in its `used:` list. See
  `.claude/briefs/README.md`.
- `data/` is the pre-migration YAML, frozen. Nothing reads it at build time;
  it is the import's provenance, and keeps
  `src/scripts/migration/to_record.py` re-runnable. See
  [ADR-008](record/decisions.d/ADR-008.md) and `data/README.md`.

## The three schemes, and why there are three

A **practice** (`SOTA`) is a claim about what you should do. A **theory**
(`THEORY`) is a claim about why it works. A **note** (`LIT`) is a paper's
standing in the anthology. They have separate statuses and are allowed to
disagree: a foundational paper can carry advice that has moved on, a paper in
the attic can be the source of something everybody still does, and a
technique everybody uses can have been published with an explanation that was
later refuted. Collapsing the first and the third is what the old schema did,
and [ADR-002](record/decisions.d/ADR-002.md) is why it stopped; splitting the
second out of the first is [ADR-031](record/decisions.d/ADR-031.md).

The test when filing: **if it tells the reader what to do it is a practice,
and if it says what is true it is a theory.** `Rejected` does not mean the
same thing in the two schemes — on a practice it means do not do this, on a
theory it means the reason is wrong, and the thing it explained may still
work perfectly well.

## Rules that are actually enforced

- **Every practice and every theory names a `source:`.** A recommendation with
  no paper behind it fails the lint, and so does an explanation. If the paper
  is not in the record, `luria new lit` first.
- **Every note names a source.** At least one of `arxiv:`, `doi:`, `url:`,
  in that order of preference — the first two resolve through a remote, a
  URL is a string nothing can check ([ADR-009](record/decisions.d/ADR-009.md)). Two papers reached the old
  corpus with no identifier at all; that is now impossible.
- **The first tag is the primary topic, and a document may carry more than
  one.** The thirty-two live in the `topics` vocabulary in `luria.yaml` — one
  table, named by the practice registry and the reading list alike, glosses
  included. List the topic the document is *most* about first: `primary_topic`
  derives `{tags[0]}`, so tag order is what the indexes read. **Tag the
  document's subject, liberally** — more than one topic is normal and three is
  fine. The test is whether a tag is *justifiably appropriate*: would someone
  browsing that topic be right to expect this document? Not whether it is the
  single best word, and not why the record went and got the thing (`ADR-046`).
- **An unbound relation is a defect, and "somebody looked at it" is not an
  answer.** `chains` declare `invariant: tags`, so a relation the report calls
  unbound has exactly two readings — the invariant is missing, or the relation
  is wrong — and never a third (`ADR-049`, which took 22 unbound relations and
  10 unbound lines to zero and rejected an acknowledgement directive for the
  purpose). So the report is where you find documents that are not saying what
  they are about, and answering one by adding a true topic is the intended
  response. The narrow thing that stays forbidden is inventing a *label* to
  satisfy the check (`ADR-035` §4) — impossible on `SOTA`, `LIT` and `THEORY`
  anyway, where the vocabulary is closed. If the honest tags will not bind,
  say so and fix it: either the relation is wrong, or the vocabulary is short
  a word and the next bullet is what to do about it.
- **The tag vocabulary is closed, and that is an invitation.** A tag not in
  `topics` fails the lint on `SOTA`, `LIT` and `THEORY`. That is there so
  every tag is one somebody chose and blurbed — **not** because the list is
  finished. If a document wants a word the vocabulary cannot say, the intended
  move is to add it, with a label and a blurb and a decision saying why,
  exactly as `representation-and-encoding` and `analysis-and-evaluation` were
  added. Reaching for the nearest wrong tag because the right one is absent is
  the failure this is meant to prevent, and the lint's message does not yet
  say so (`LU-#273`).
<!-- pattern-ok-block: retired-citations LIT-041 — an example of the citation syntax -->
- **Never hand-write a link target.** Write the bare code — `LIT-041`,
  `ADR-002`, `ARXIV-1412.6980` — and run `luria link --fix`. Prose renders
  into several directories and only the fixer knows which frame a target
  resolves from.
- **Retire by changing status, never by deleting.** `Rejected` is the attic;
  `Superseded` names its successor. The body stays.
- **Some relations must be explained where they are held**
  ([ADR-063](record/decisions.d/ADR-063.md)). A practice's or theory's `source`, a practice's `introduced_by`,
  a theory's `explains`, every `corrects`, `contested_by`, `rivals`, `extends` and
  `compared_against`: each code is cited in the body, in visible prose that
  says what the relation means (`explain: cited`). No `ref::` statement is
  needed beside the citation; the sentence is the explanation. **The `##
  Source` line does not count**: a reference entry names the paper and says
  nothing about it, so the code has to appear again where the body says what
  the paper showed. A code in backticks is a mention and explains nothing
  either. The lint reports each one as `unexplained-relations`, a warning,
  not a failure, with the line of the entry it found. Clear one by reading:
  the paper's note, its close reading if there is one, the paper itself if
  neither says enough. Then write what it showed. A sentence that names the
  paper and says nothing it showed passes the check and defeats the rule.

## Working

    luria new sota --title "..."   # or: theory, lit, adr, dp, changelog
    luria repair                  # created:, status notes, stale config refs
    luria link --fix              # spell the targets, complete `compared_against`
    luria lint                    # the only command that can fail

Or `make check`, which runs the last three ([ADR-054](record/decisions.d/ADR-054.md)).
**You need both `repair` and `link --fix`, and neither contains the other.**
`repair` populates a journal entry's `created:` from the path `luria new`
chose, moves a note out of `status:`, retires a stale config reference, and
moves a relation written on its derived side to the side that stores it.
`link --fix` **writes `compared_against` and `rivals` onto the other
document**, which `repair` does not.

**State a directed relation on the forward side only** (`extends`,
`corrects`, `explains`). `extended_by`, `corrected_by` and `explained_by` are
computed and stored nowhere ([ADR-tmpm38ha](record/decisions.d/ADR-tmpm38ha.md)): read them on the site, on the
lines pages, or with `grep -l`, not in the older document's frontmatter.

**A pull request writes no page under `docs/`** ([ADR-018](record/decisions.d/ADR-018.md)). luria renders
none; mantle writes the ones `views.yaml` binds under `files:`, on the push to
`main`. A branch carrying them is not more up to date, it is a conflict with
every other branch. The pull request's `docs-check` lays them out and throws
them away, so a binding, passage or query that no longer works fails there.
The exception is `docs/README.md`, which is written by hand. Run `make hooks`
once per clone and the tracked `pre-commit` hook refuses the rest for you.

`luria.yaml` `roles:` says which files luria checks and for what; `luria lint
--explain PATH` prints it for one file.

<!-- unresolved-ok-block: LIT-tmpxxxxx — not a citation: the shape a temporary code takes, written generically so concretization cannot strand it. -->
**Temporary codes land on `main` and are renamed a commit later, so wait for
that commit before you branch.** `luria concretize` runs only where merges
serialize — the push job on `main` — because that is the only place "the next
free number" is a fact rather than a race, and a PR branch carrying
`LIT-tmpxxxxx` is therefore correct, not a mistake. The consequence is that
`main`'s tip is briefly inconsistent: the merge commit still holds the temp
codes and the bot's next commit renames them. Measured on `#367`, that window
was 62 seconds, and CI serialises runs, so a queue makes it minutes. Branch
inside it and cite anything the merged PR filed, and your next rebase conflicts
on the renames. Before `git checkout -B`:

    git ls-tree -r --name-only origin/main record/ | grep -c tmp

Zero means `main` has caught up. **It has to be `git ls-tree origin/main`, not
`ls` on your checkout** — a working tree descended from the merge commit still
has the temp files, so the local check answers the wrong question and answers
it reassuringly; that is how the trap was walked into three times in one
session. `luria concretize --check` cannot help here either: it reads the
working tree, and the question is about a ref. `LU-#325` asks the CLI to own
this, so that the configured temp shape and the set of merge-allocated schemes
are what gets checked rather than the substring `tmp`; delete this paragraph's
grep when it ships.

`luria lint` is warn-first: warnings are real findings, not noise, and the
ones about retired citations are the check this project adopted the record to
get. Since luria 2.3.0 they are the record's own `retired-citations` pattern
(`patterns:` in `luria.yaml`): a citation of a `Superseded` or `Rejected`
document from a file that does not also cite its successor. Citing `Proposed`
or `Deferred` work is not a finding; the pending report tracks those.
Acknowledge a deliberate one with a `pattern-ok: retired-citations CODE`
comment at the citing site — and write it **from the lint's own report, after
running it**, never from memory of a document's status. A directive naming no
code vouches for nothing, and one naming a code in no match is reported as
stale; `luria repair --prune_stale` drops it.

Work goes to a branch and a pull request. File the fragment in the same
contribution as the work — a fact written while the context is loaded costs a
paragraph, and re-derived cold it costs a session.
