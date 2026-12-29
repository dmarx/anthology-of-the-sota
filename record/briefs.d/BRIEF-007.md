---
number: 7
status: Active
formerly:
- BRIEF-tmpxlvao
title: 'Give documents a short label'
short_label: "Write short labels"
slug: short-labels
summary: >-
  naming each document in 24 characters or fewer, for its node in the graph
revision: 5
date: '2026-12-29'
preface:
- SEC-004
purpose: >-
  Give each document on a worksheet the short name a graph node shows, so a reader can tell it from the documents drawn around it.
used:
- date: '2026-12-29'
  pr: https://github.com/dmarx/anthology-of-the-sota/pull/419
  outcome: >-
    The pilot. v1, two workers over 96 documents, ten shared: papers came out
    well, practices and theories did not agree. v2, a third worker over the 50
    practices and theories: better on subject, status and spelling, but it put
    paper names on general practices, which v3 rules out. The lead chose among
    the runs and rewrote six. v3 was never run.
- date: '2026-12-29'
  pr: https://github.com/dmarx/anthology-of-the-sota/pull/422
  outcome: >-
    The rest of the record. v4, ten workers, 1,625 documents: papers and
    record documents first, then practices and theories, whose sheets showed
    the papers' labels. No clash between sheets. The lead read every label
    against its title and changed 22, most of them to use an abbreviation
    allowed only after the first round.
---

# BRIEF-007: Give documents a short label

## Parameters

- `{SHEET}`: the worksheet. Each document has a heading with its code, then
  its title, summary, and the documents it is linked to. A label already
  given is in square brackets after the code. After each linked document is how
  it is linked: `source` means it is this document's source, `its source` that
  this document is a source of it.
- `{OUT}`: the file to write your labels to.

## The brief

A document's page on the site draws it among up to 14 documents it is
linked to. Each is a dot with a label under it, and the label is all a reader
sees without pointing at it. The dot's colour says the kind (practice, paper,
theory), so a label need not. Give every document on the sheet a label.

**What a label must do**

1. **Tell it from its neighbours.** Read the linked documents on the sheet
   first. Name what this one adds: a practice that refines speculative
   decoding is not "Speculative decoding 2" but "Draft a token tree".
2. **Say its subject on its own.** The same document is also drawn beside
   others that share none of that context. "Report speedup fairly" could be
   about anything; "Decoder speedup baseline" could not.
3. **Use the name a practitioner would**, where there is one: "EAGLE feature
   draft", not "Regress next feature". Do not coin an acronym or a term, and
   take a name only from the sheet, the document or its
   paper's close reading (NOTE). A paper's own name labels
   the paper; it labels a practice only when people call the practice that
   ("Medusa decoding heads"), not because the paper introduced it ("CausVid
   two-way teacher").
4. **Not mislead.** A label is too short to be the claim, but it may not
   suggest the opposite. If a practice says not to do something, the label
   says so: "No label smoothing", not "Label smoothing".
5. **Not recommend or assert what the record has retired.** The graph does
   not show status. A document whose status is Superseded or Rejected gets
   the name of its idea, a noun phrase: "Internal covariate shift", not "BN
   cuts covariate shift". A duplicate of another document is named as one: "BatchNorm order (dup)".

**Form**

- **24 characters at most, counting spaces.** Use fewer when nothing is lost;
  do not drop the subject to get there.
- Sentence case, no full stop, no document code. Keep a name's own spelling
  (`AdamW`, `muP`, `LLaMA 2`).
- Abbreviate only these: LR, RL, LM, LLM, ICL, CoT, GNN,
  ES (evolution strategies), MoE, FFN, KV, CFG, MTP, SAE, BPE, MLA,
  init, AR (autoregressive), and what a document's own title abbreviates. Write
  BatchNorm and LayerNorm, not BN and LN.
- No two documents of one kind share a label. A practice and the paper it
  comes from may.

**By kind**

- **LIT, a paper**: the name it is known by, which is usually its method,
  model or dataset ("SpecInfer", "Chinchilla"). With no such name, its
  subject in two or three words ("Kaplan vs Chinchilla"). Add the first author
  or year only to separate two papers that would otherwise share a label.
- **SOTA, a practice**: the technique's name when the practice is to use it
  ("Speculative decoding"), else what to do, as an instruction ("Tie
  embeddings if small").
- **THEORY, an explanation**: the claim, with its verb if it fits
  ("BatchNorm smooths loss").
- **ADR, DP, SEC, BRIEF**: the decision, principle, passage or task in a few
  words.

**Work down the sheet about 25 documents at a time**: read them, append their
labels to `{OUT}`, then go on, so a run that stops loses little. Write each
label yourself from what you read; do not generate labels with a script.
Where a linked document's label is in brackets, spell the technique as it
does.

**When the sheet does not settle it**, open the document. Say in your report
which ones you opened.

Before you report, run this from the repository root and fix what it names
(it needs `pip install fire pyyaml`):

    python3 src/scripts/labels/short_labels.py check {OUT}

## Your report

`{OUT}` holds one line per document, the code, a tab, and the label, and
nothing else. In your reply:

- How many labels you wrote.
- **The labels you are least sure of**, with the runner-up and why.
- Documents you opened, and any whose title or summary seemed wrong.
- **For the retro**, as the standing instructions say.

## Known failure modes

From two v1 runs over 96 documents, ten of them given to both workers:

- **Practices and theories drift; papers do not.** All three shared papers
  got one label from both workers. Of six shared practices and theories, two
  did.
- **Retired documents were labelled as advice**, or as fact.
- **A method's name was dropped for a description** of it, when the name was
  only in the summary.
- **A label made sense only beside its neighbours** ("Sweep steps and
  leniency").
- **One technique was spelled two ways** in one graph (BN, BatchNorm).

- **A paper's name on a general practice** (v2): told to put names first, the
  worker labelled five practices with the name of the paper behind them.
- **The check refused `EAGLE-2`** as a document code (v2). Fixed in the script.

- **Workers saved two to four times, not every 25 documents** (v4). Nothing
  was lost, but a run that stopped would have lost half a sheet.
- **An old practice's summary is only a citation** (v4), so its sheet entry
  says no more than its title. Open those: one title gave a figure its own
  body disowns.

## Changes

- v5 (2026-12-29): after the full run. More abbreviations, a form for
  duplicates, and names may come from a close reading.
- v4 (2026-12-29): for the full run. Labels are saved as the work goes, and a
  technique is spelled as the labels already given spell it. The sheet lists
  each linked document once.
- v3 (2026-12-29): when a paper's name may label a practice.
- v2 (2026-12-29): after the v1 pilot. Rules 2 and 5, names first in rule 3, a
  closed list of abbreviations. The 18-character target is gone: 66 of 106
  labels missed it, and a graph still reads at 24. An example that
  broke the limit is fixed, and the check says what it needs.
- v1 (2026-12-29): written for the pilot ([ADR-076](../decisions.d/ADR-076.md)).
