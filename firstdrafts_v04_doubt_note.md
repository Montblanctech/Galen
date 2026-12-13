# First Drafts: shared doubts as check (e) — adopted 2026-12-13

Proposed and adopted on 2026-12-13. William Pepperman chose option 2 below (count shared doubts in the verdict) the same day, after reading the numbers. This note was written before the rule was applied to the verdicts; the verdicts before it are kept in every `checks.json` (`verdict_without_e`, `unit_verdicts_without_e`) and reported beside the new ones here.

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

## The decision (adopted: option 2)
1. **Report only** (`doubts.APPLY_TO_VERDICT = False`; not chosen): the line shows on every page, the verdicts and the
   counts the site quotes do not change. Nothing pre-registered changes.
2. **Count in the verdict** (`True`; chosen): a passage that passes (a)–(c) with a shared doubt reads "doubt", not "pass"; the
   verdict before is kept beside it (`verdict_without_e`). Passing passages fall from 3,712 to 1,469 of 3,924. This
   changes the pre-registered unit rule after the fact, so it must be adopted in a dated note before it is applied, both
   sets of verdicts reported, as was done for judge v0.3; and the site, READMEs, landing page (which asserts its example
   passages pass) and any printed text that quotes pass counts must change with it.

Either way, the shared-doubt words are the reading list for a scholar: about 4,000 places, each tied to a passage.

## Applied (2026-12-13)
`doubts.APPLY_TO_VERDICT = True`; `doubts.py apply <all works> --verdict` was run on the stored `checks.json` of all seventeen works (*Simple Drugs* as books 1–5 and 6–11). No translation, back-translation or judge call was repeated: (e) reads the unsure lists the translators returned when the passages were drafted. All pages and the landing, library and method pages were rebuilt (`--build-date 2026-12-13`). The landing page's example passages are now required to pass (a)–(c), not (e), and the method page says what "in doubt" means; the scholarly table gains an "In doubt" column.

Old and new verdicts, side by side ("pass on (a)–(c)" is the verdict before this note; "in doubt" = passed (a)–(c) with a shared doubt; fail, mixed and cannot-be-scored are unchanged):

| Work (folder) | Passages | Pass on (a)–(c) | Pass with (e) | In doubt | Any shared doubt |
|---|---:|---:|---:|---:|---:|
| `adversus-lycum` | 50 | 47 | 6 | 41 | 44 |
| `adversus-typos` | 38 | 28 | 18 | 10 | 19 |
| `comp-per-genera` | 697 | 661 | 223 | 438 | 468 |
| `comp-sec-locos` | 990 | 957 | 260 | 697 | 723 |
| `de-antidotis` | 209 | 206 | 41 | 165 | 167 |
| `de-comate` | 23 | 14 | 2 | 12 | 17 |
| `de-humero` | 77 | 73 | 9 | 64 | 67 |
| `de-plenitudine` | 71 | 66 | 29 | 37 | 40 |
| `difficultate-respirationis` | 207 | 191 | 114 | 77 | 82 |
| `hirudinibus` | 6 | 6 | 0 | 6 | 6 |
| `in-hipp-acut` | 405 | 366 | 172 | 194 | 219 |
| `in-hipp-salubri` | 51 | 47 | 26 | 21 | 23 |
| `morbi-temporibus` | 23 | 23 | 11 | 12 | 12 |
| `purgantium-facultate` | 20 | 19 | 10 | 9 | 9 |
| `quos-quibus` | 14 | 10 | 2 | 8 | 8 |
| `simpl-med-1-5` | 410 | 396 | 195 | 201 | 210 |
| `simpl-med-6-11` | 548 | 521 | 331 | 190 | 195 |
| `theriac-pisonem` | 85 | 81 | 20 | 61 | 65 |
| **All** | **3924** | **3712** | **1469** | **2243** | |

*Simple Drugs* books 6–11 are counted as they stand, before the re-drafting the book-opening correction calls for (see CHANGELOG).

## Limit
The lists are the models' own report of doubt. A word neither model doubts can still be wrong; a shared doubt says where
to look, not that the rendering is wrong.
