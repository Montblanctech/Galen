# *De theriaca ad Pisonem* (On Theriac to Piso), attributed to Galen — machine first draft v0.1

**What this is.** A machine translation of *On Theriac to Piso*, a treatise on the antidote theriac addressed to one Piso, with the Greek beside it. The work comes down under Galen's name and its authorship is disputed. It is published outside the thirteen works of *Galen First Drafts* and is not counted among them; its work page is `docs/first-drafts/theriac-pisonem/`, with a flags line under each passage. Author of the drafts: William Pepperman (Galen Density Project, Montblanc Tech LLC).

**Unverified.** No scholar has read these drafts. They are for reading and for correction, not for quotation. The banner says so on every page; the apparatus says where to look, not that the text is right.

**Earlier translations we know of.** A scholar's English translation exists: R. Leigh, *On Theriac to Piso, Attributed to Galen: A Critical Edition with Translation and Commentary* (Brill, 2015 [2016]). A critical edition with a French translation: V. Boudon-Millot (2016). An unreviewed machine translation into English of Kühn XIV, the volume containing this work, was posted at Source Library (sourcelibrary.org) during 2026. The drafts were translated from Kühn's Greek alone.

## Source and units
- Greek: C. G. Kühn, *Claudii Galeni Opera Omnia* vol. XIV pp. 210–294 (Leipzig 1827), First1KGreek `urn:cts:greekLit:tlg0057.tlg079.1st1K-grc1`, CC BY-SA 4.0. Configs: `pipeline/firstdrafts/configs/theriac-pisonem.json` (the stages) and `configs/pages/theriac-pisonem.json` (the page).
- **85 passages** cut at Kühn's page breaks (each cut moved back to the end of a sentence; passages under 25 words joined to the next), ids `K14.<page>`. **13,038 Greek words**, **646 target words** chosen by the fixed rule of the other works.
- Andromachus' verses on theriac are not in this Greek text: at K14.232 the text announces them and nothing follows, so no passage holds them.

## Renderings
Each passage translated twice, independently: rendering A by `claude-fable-5-1`, rendering B by `claude-opus-5-5`, fresh context, with the neutral prompt of the other works (only the edition line and the page-marker example differ) and no glossary, through the Message Batches API. The checks were made through the Claude Code command-line tool, which adds a fixed preamble of its own to every prompt. Files: `requests.jsonl` (with `requests_README.md`), `renderings_fable-5-1.jsonl`, `renderings_opus-5-5.jsonl`, aligned sentence by sentence with the Greek in `alignment.json` (with the recipe-list alignment of the drug-recipe works).

## Checks (thresholds fixed before the run, as the other works)
- (a) Back-translation into Greek by `claude-sonnet-5-5`: 77 of 85 passages pass for A, 79 for B; **75 pass for both (88.2%, 95% interval 79.7–93.5)**.
- (b) Agreement of A and B on the target words: **528 of 646 (81.7%)**; 68 of 85 passages meet the 70% rule (80.0%).
- (c) Judge with the whole LSJ entry, salted with 10 planted errors and 10 controls (`JUDGE_SEED_NOTE.md`, written before any call). The pre-registered run (seed 20261202) **failed its control gate, 19 of 20**: one planted error (the English "points" set against ἥδυσμα, a relish or seasoning) was judged in range. The rule fixed before the run then sets check (c) aside, so that run's (c) verdicts were not used; on (a) and (b) alone it gave 61 passages pass, 21 mixed, 3 fail. It is kept unchanged in `judge_v03_run1_seed20261202/`. A second draw of the controls (seed 20261212, fixed in the note before any call; nothing else changed, all items judged again) **passed 20 of 20**; on it 81 of 84 passages pass (96.4%, 90.0–98.8), and 605 of 625 judged words of each rendering fall within the LSJ entry. A pass on a second draw is weaker evidence than a pass on the original draw.
- **Verdicts on (a)–(c), with the second draw: 81 passages pass, 4 fail** (K14.212–213, K14.247–248, K14.257–258, K14.284–285); all are kept (`checks.json`, `term_table.csv`).
- Flags, places for a reader to look, not confirmed errors: the fidelity check flags 4 of 448 sentence pairs in A (8.9 per 1,000) and 32 of 464 in B (69.0) (`fidelity_*.json`); the names check flags 23 pairs in A (51.3 per 1,000) and 18 in B (38.8) (`names_*.json`). They play no part in the verdicts.

One model family translates, back-translates and judges, so the checks share lineage with the translators.

## Shared doubts counted in the verdict (2026-12-13)
A new check (e) marks a passage "in doubt" when both translators listed the same Greek word as unsure (`firstdrafts_v04_doubt_note.md`). 65 of 85 passages have a shared doubt. Of the 81 passages that passed (a)–(c), 20 now pass and 61 are in doubt; the earlier verdicts are kept in `checks.json` (`verdict_without_e`).
