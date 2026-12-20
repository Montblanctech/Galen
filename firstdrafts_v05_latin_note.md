# First Drafts v0.5 note: check (f), the renderings read against Kühn's Latin

Dated 2026-12-20. Adds to `firstdrafts_v04_doubt_note.md`; nothing in the earlier checks changes.

## Why

Checks (a) to (c) ask whether the two renderings agree with each other and with the lexicon. They pass a passage
where both renderings make the same mistake. Sean Coughlin pointed to one: Simple Drugs 6.1.1, where both render
τρίψις as "rubbing", the context is of leaves pounded and sprinkled on a wound, and the Latin translation printed in
Kühn's edition has *pulvis*, a powder. Check (e) marks that passage in doubt, because both translators listed the word
as unsure, but it says nothing about what the word should be, and it cannot help where both are confidently wrong.

A reader with Kühn open would look across at the Latin. Check (f) does that.

## What it does

For a passage, a model reader is given the Greek, the passages before and after it, both renderings, and the Latin of
the passage's Kühn pages as read by OCR from the public scans. It lists places where a rendering does not fit the
Greek context or the Latin, with the Greek words, the Latin words it relies on (when it has any), the sense it thinks
fits, and one sentence of reasoning. Code and data: `pipeline/firstdrafts/latin.py`,
`outputs/firstdrafts/<work>/latin_check.json`.

## What is on the page

Under a passage where the check raised something, a line headed "Kühn's Latin check" names the Greek words and which
rendering, and sets out below it the Latin as the OCR read it, the sense the check thinks fits, and its reason. The
English of the renderings is not changed: no model rewrites a rendering from the Latin. The line is evidence for the
reader to weigh against the Greek.

## Limits

- It has been run on a sample of 100 passages in thirteen works, not on every passage. A passage with no line has
  either not been checked or had nothing raised; each `latin_check.json` lists the passages of that work that were
  checked (`sample_units`).
- The check raised 27 places in the sample. Three were left off as not worth a reader's time; the other 24, in 19
  passages, are shown.
- Those calls, and the list of known errors the check was scored against, were made by a model, not by a scholar,
  apart from the southernwood item, which is Sean Coughlin's. Against that list the check found 7 of 12 known real
  errors in the sample and missed 5. It is a net with holes.
- Kühn's Latin is a reprint of older translations and is sometimes wrong, loose, or made from a different Greek
  text. Where it disagrees with a rendering, either may be right.
- The Latin is quoted as the OCR read it, misreadings included (the long s often comes out as f: "fumptus" for
  "sumptus"). It has not been corrected by hand.
- The check does not count in a passage's verdict.
