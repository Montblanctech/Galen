# First Drafts v0.6 note: desk notes, a third draft made with the books open

Dated 2026-12-20. Adds to `firstdrafts_v05_latin_note.md`; nothing in the earlier checks changes.

## Why

The two published renderings were made blind: each translator saw the Greek of the passage and nothing else. A
scholar does not read that way. A scholar has the passage before and after, a dictionary open at the entry, Kühn's
Latin across the page, other places where Galen uses the word, and for the drug books Dioscorides on the same plant;
and a scholar can say why a word was taken one way and not another. Sean Coughlin's corrections were of that kind:
each one came with its reason.

## What was done

For the same sample of 100 passages used for check (f), a third draft was made by a model that was given:

- the passage and about 900 characters of the text on either side;
- the Latin translation of the passage's Kühn pages, as read by OCR from the public scans (95 of the 100 passages);
- for up to eight hard words (those either translator had listed as unsure, then words thin or absent in LSJ), the
  LSJ entry and up to four other places in Galen where the word occurs;
- for Simple Drugs 6-11, the matching chapter of Dioscorides (12 passages).

It was told to work out the grammar first, settle each hard word from that evidence, translate the Greek as printed,
and write down each decision: the Greek, the English chosen, what decided it, and a sentence of reasoning. Where the
Latin points to a different reading of the Greek it was told to say so in the note and still translate the printed
text. Code and data: `pipeline/firstdrafts/desk.py`, `outputs/firstdrafts/<work>/desk_notes.json`.

## What is on the page

Under a sampled passage a line headed "Desk notes" opens to show the desk draft and its notes. On Simple Drugs 6.1.1
the draft still has "rubbing" for τρίψις, and its note says that Kühn's Latin (*pulvis hujus sumptus*) takes the word
as the powder. The two published renderings are not changed and the desk draft does not replace either.

## What a test of it showed

Before any of this was shown, the desk draft was compared with a plain fresh draft by the same model (no desk) and
with the two published renderings, on a list of known errors in the sample, by model judges who did not know which
draft was which. The plan and its pass mark were written down before any draft was made.

- The desk draft did not meet the pass mark as a replacement for a blind translator: it was not clearly better than
  the plain fresh draft.
- Both fresh drafts had far fewer of the known errors than the two published renderings. Much of that is the newer
  model, not the desk.
- The notes are where the desk helps. On most of the known errors the desk draft left a note naming the parse or
  the evidence, including places where it kept the printed Greek and recorded that the Latin reads otherwise.

So the desk draft is shown as evidence beside the renderings, not as a corrected text.

## Limits

- A sample of 100 passages in thirteen works, not every passage. Each `desk_notes.json` lists the passages of that
  work that have a desk draft (`sample_units`).
- The draft and the notes are machine-made and have not been checked by a scholar. A note can be wrong, and can
  sound sure when it is wrong.
- The list of known errors used in the test was made by a model, apart from Sean Coughlin's items, and it is short.
  The judges were models of the same family as the translator.
- The parallel passages were chosen by the word alone, and were little used; the Latin was the outside source used
  most. Kühn's Latin is a reprint of older translations and is sometimes wrong or made from a different Greek text.
- The desk draft does not count in a passage's verdict, and the checks (a) to (f) were not run on it.
