# First Drafts: shared doubts as check (e) — proposal, 2026-12-13, not yet applied

## Why
Sean Coughlin (Czech Academy of Sciences) read *Simple Drugs* 6.1.1, on southernwood, and wrote on 2026-12-13 that both
models render τρίψις "rubbing", as LSJ would suggest, where the context wants the product of grinding, a powder (Kühn's
Latin: *pulvis*; C. Manco's dissertation: "friction"), and that neither model resolves the participle εἰληφυῖα. The
unit passes (a), (b) and (c). His point: models tend to agree exactly where there is a real philological problem.

The record shows more. Both translators listed τρίψις and εἰληφυῖα among the words they were unsure of
(`uncertain_greek`). The pages printed each list in small type over its column, but no check read the lists, and τρίψις
was not a target term (targets come from the punch list of rare words), so (b) and (c) never looked at it. Agreement
cannot catch this case by construction: had τρίψις been a target, both renderings say "rubbing" and LSJ lists it, so (b)
and (c) would pass.

## The check
`pipeline/firstdrafts/doubts.py`. A shared doubt is an entry of A's unsure list and an entry of B's that are the same on
accent-blind, punctuation-blind keys, or where one is a single word found in the other. Recorded per unit as `e` in
`checks.json` with both lists; `checks.py score` adds it after (a)–(d). On the page every unit with a shared doubt gets
a line under its header: "Both translators unsure of: …".

## What it finds (current drafts, all seventeen works)
3,924 passages; 2,374 (60%) have at least one shared doubt. Of the 3,712 passages that pass today, 2,243 have one.
A sample of the words: rare drug and plant names (σφάγνου, κορύμβοις), personal names in recipes (Μαρκέλλας), hard forms
(διαδιδοῖ, συστραφῇ), and phrases the models could not construe.

## The decision (open)
1. **Report only** (`doubts.APPLY_TO_VERDICT = False`, as prepared): the line shows on every page, the verdicts and the
   counts the site quotes do not change. Nothing pre-registered changes.
2. **Count in the verdict** (`True`): a passage that passes (a)–(c) with a shared doubt reads "doubt", not "pass"; the
   verdict before is kept beside it (`verdict_without_e`). Passing passages fall from 3,712 to 1,469 of 3,924. This
   changes the pre-registered unit rule after the fact, so it must be adopted in a dated note before it is applied, both
   sets of verdicts reported, as was done for judge v0.3; and the site, READMEs, landing page (which asserts its example
   passages pass) and any printed text that quotes pass counts must change with it.

Either way, the shared-doubt words are the reading list for a scholar: about 4,000 places, each tied to a passage.

## Limit
The lists are the models' own report of doubt. A word neither model doubts can still be wrong; a shared doubt says where
to look, not that the rendering is wrong.
