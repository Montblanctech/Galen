# Galen, *De antidotis* (On Antidotes), books 1–2 — machine first draft v0.1

**What this is.** A machine translation of both books of *On Antidotes*, Galen's work on compound remedies taken by mouth, theriac and mithridatium among them, with the Greek beside it. It is published outside the thirteen works of *Galen First Drafts* and is not counted among them; its work page is `docs/first-drafts/de-antidotis/`, one page per book, with a flags line under each passage. Author of the drafts: William Pepperman (Galen Density Project, Montblanc Tech LLC).

**Unverified.** No scholar has read these drafts. They are for reading and for correction, not for quotation. The banner says so on every page; the apparatus says where to look, not that the text is right.

**Earlier translations we know of.** No complete published translation into English by a scholar. Book 1, chapters 1–5 and 7: English by S. Mucci, with an edition of the Greek of those chapters (PhD thesis, Warwick, 2023). The whole work: a German translation by L. Winkler (Marburg dissertation, 1980, unpublished). An unreviewed machine translation into English of Kühn XIV, the volume containing this work, was posted at Source Library (sourcelibrary.org) during 2026. The drafts were translated from Kühn's Greek alone.

## Source and units
- Greek: C. G. Kühn, *Claudii Galeni Opera Omnia* vol. XIV pp. 1–209 (Leipzig 1827), First1KGreek `urn:cts:greekLit:tlg0057.tlg078.1st1K-grc1`, CC BY-SA 4.0. Configs: `pipeline/firstdrafts/configs/de-antidotis.json` (the stages) and `configs/pages/de-antidotis.json` (the page).
- **209 passages** cut at Kühn's page breaks (each cut moved back to the end of a sentence; passages under 25 words joined to the next), ids `K14.<page>`. **28,014 Greek words**, **1,651 target words** chosen by the fixed rule of the other works.

## Renderings
Each passage translated twice, independently: rendering A by `claude-fable-5-1`, rendering B by `claude-opus-5-5`, fresh context, with the neutral prompt of the other works (only the edition line and the page-marker example differ) and no glossary. The renderings and all the checks were made through the Claude Code command-line tool, which adds a fixed preamble of its own to every prompt, so the context the models saw is not identical to an API run. 209 of 209 passages for each rendering, no refusals. Files: `requests.jsonl` (with `requests_README.md`), `renderings_fable-5-1.jsonl`, `renderings_opus-5-5.jsonl`, aligned sentence by sentence with the Greek in `alignment.json` (with the recipe-list alignment of the drug-recipe works, so that an abbreviated measure such as δραχ. does not end a sentence).

## Checks (thresholds fixed before the run, as the other works)
- (a) Back-translation into Greek by `claude-sonnet-5-5`: 200 of 209 passages pass for A, 204 for B; **199 pass for both (95.2%, 95% interval 91.4–97.4)**.
- (b) Agreement of A and B on the target words: **1,288 of 1,651 (78.0%)**; 158 of 209 passages meet the 70% rule (75.6%).
- (c) Judge with the whole LSJ entry, salted with 10 planted errors and 10 controls (`JUDGE_SEED_NOTE.md`, written before any call; seed 20261201). The gate **passed 20 of 20 on the first draw**, so no repair draw was made. 198 of 209 passages pass (94.7%, 90.8–97.0). Judged words: A 1,513 in range, 28 out, 49 unsure; B 1,509 in range, 37 out, 44 unsure.
- **Verdicts on (a)–(c): 206 passages pass, 3 fail** (K14.21–22 and K14.35–36, the second in Andromachus' poem, fail (a) and (b); K14.87–88 fails (a) and (c)); all are kept (`checks.json`, `term_table.csv`).
- Flags, places for a reader to look, not confirmed errors: the fidelity check flags 117 of 1,890 sentence pairs in A (61.9 per 1,000) and 122 of 1,942 in B (62.8) (`fidelity_*.json`); the names check flags 191 pairs in A (101.1 per 1,000) and 197 in B (101.4) (`names_*.json`). They play no part in the verdicts.

One model family translates, back-translates and judges, so the checks share lineage with the translators.

## Book openings under the wrong book, corrected (2026-12-13)
A Kühn page marker just before a book's first `<div>` still carries the previous book, and `units.py` read a unit's books from every token, markers included, so a unit holding a book's title and first lines listed two books and was filed under the first. 1 unit were on the wrong book page: K14.106. Their `books` field in `units.jsonl` now names only the book their words belong to, and the book pages are rebuilt; the Greek, renderings and checks of these units are unchanged. Found in the audit that followed Sean Coughlin's report of the same fault in *Simple Drugs* books 6–11; see `CHANGELOG.md`. The printed volume set from these drafts carries the same misplacement.

## Shared doubts counted in the verdict (2026-12-13)
A new check (e) marks a passage "in doubt" when both translators listed the same Greek word as unsure (`firstdrafts_v04_doubt_note.md`). 167 of 209 passages have a shared doubt. Of the 206 passages that passed (a)–(c), 41 now pass and 165 are in doubt; the earlier verdicts are kept in `checks.json` (`verdict_without_e`).
