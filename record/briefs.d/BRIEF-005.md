---
number: 5
status: Active
title: Sweep filed papers for instructions with no practice
short_label: "Sweep for unfiled advice"
slug: practice-sweep
summary: >-
  listing every instruction a set of filed papers gives that the record
  holds no practice for, graded for filing
revision: 2
date: '2026-12-28'
preface:
- SEC-004
purpose: >-
  Read a set of filed papers and list every instruction they give that the record holds no practice for, graded so the lead can file each at an honest status.
used:
- date: '2026-12-10'
  pr: https://github.com/dmarx/anthology-of-the-sota/pull/412
  outcome: >-
    v1, six readers over 59 papers: 303 instructions, of which 134
    new, 52 refinements and the rest already held. The lead's {PAPERS}
    rows left the NOTE column blank for 24 papers that have notes (the
    grep missed quoted `paper:` values). Workers invented dispositions the
    brief lacked: carried by an in-flight practice, a contrary controlled
    result, file as Superseded. Grouping across papers is what found the
    two trunk practices (hierarchical byte models, hashed n-gram inputs)
    and the reporting rule nine notes each wrote down separately.
---

# BRIEF-005: Sweep filed papers for instructions with no practice

## Parameters

- `{PAPERS}`: the LIT codes to sweep, and the path of each paper's
  extracted text where the lead has it. Find each paper's NOTE yourself:
  grep `record/notes.d` for the code, quoted or not
  (`paper: 'LIT-871'` is common), or follow the LIT's "Read in full" link.
- `{SKIP}`: instructions the lead already plans to file. Do not repeat
  them.
- `{OUT}`: the file to write your table to.

## The brief

These papers were filed with a brief whose question on candidate practices
asked whether a practice was "already covered" and, in one batch, demanded
a controlled result. That is the bar for believing a claim used as the bar
for filing it, which [DP-006](../../docs/design-principles.md#dp-6) rules out. Your job is to find what that cost.

For each paper:

1. **Read its LIT and NOTE in full**: above all the Recommendations,
   Key results and Bearing on the record sections. Go to the paper text
   when the note is not enough to grade the evidence.
2. **List every instruction the paper gives or its results support**, each
   worded as a practice title: an imperative, saying what to do and when.
   An instruction the results show to be harmful counts too ("do not ...").
   The question is only whether the paper contains the instruction, not
   whether its evidence is strong.
3. **For each, find the nearest existing practice** (grep
   `record/practices.d`, and read the candidates) and say which of these it is:
   - **same**: the same claim as an existing practice. Then it is evidence
     for that one. Say whether that practice already cites this paper.
   - **refinement**: a condition, limit or scope on an existing practice.
     Then it is an edit to that one. Give the sentence.
   - **new**: a different claim. Sharing a topic does not make it the same.
   - **in flight**: carried by a practice another worker is filing now
     (`{SKIP}`). Read its file if it exists; give any refinement of it.
   - **contrary**: a controlled result against an existing practice's
     claim. Give the practice, the result, and whether it reverses the
     claim or bounds it; propose `contested_by` or a Condition.
   A new instruction the evidence shows dominated by a filed practice is
   proposed `Superseded`, naming it. An instruction a note proposes but the
   paper does not make is listed only if the paper's results support it;
   say which.
4. **Read the papers side by side before grouping.** An instruction
   several papers each support weakly can be one practice with real
   evidence; one the record holds only as specific branches may want its
   trunk ([DP-007](../../docs/design-principles.md#dp-7)). Where two papers contradict each other, keep two rows
   and mark both contested.
5. **Grade the evidence** of each new one: ablated or not, controlled or
   not, scale, runs, how many independent groups (other papers in the
   record count). Propose a `status` and `consensus`.

## Your report

Write to `{OUT}` a table with one row per instruction: the paper's code,
the instruction, the disposition (same, refinement or new) with the
existing practice's code where there is one, the evidence grade, the
proposed status and consensus, and the line or table it rests on. Group
the **new** rows that several papers support into one row listing every
paper. Then the refinement sentences in full. End with **For the retro**.
Your reply gives the path and the count of rows by disposition.

## Known failure modes

- v1: the lead's `{PAPERS}` rows carried blank NOTE cells for papers that
  have notes; v2 has the worker find them.
- v1 lacked dispositions for in-flight practices, contrary results and
  Superseded; workers invented them, differently.
- Grades mostly rest on notes' numbers and plot readings; a sweep is a
  triage, and the filer re-checks against the paper.

## Changes

- v2 (2026-12-10): after six v1 runs. Notes found by the worker; the
  in-flight and contrary dispositions; Superseded; read side by side and
  group, keeping contradictions apart.
- v1 (2026-12-10): written for the sweep of the 2026-12-09 batches
  ([ADR-069](../decisions.d/ADR-069.md)).
