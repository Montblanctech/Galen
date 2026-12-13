# Galen, *De compositione medicamentorum secundum locos* (On the Composition of Drugs by Place), books 1–10 — machine first draft v0.1

**What this is.** A machine translation of all ten books of *On the Composition of Drugs by Place*, Galen's recipes arranged by the part of the body they treat, from head to foot, with the Greek beside it. It is published outside the thirteen works of *Galen First Drafts* and is not counted among them; its work page is `docs/first-drafts/comp-sec-locos/`, one page per book, with a flags line under each passage. Author of the drafts: William Pepperman (Galen Density Project, Montblanc Tech LLC).

**Unverified.** No scholar has read these drafts. They are for reading and for correction, not for quotation. The banner says so on every page; the apparatus says where to look, not that the text is right.

**Earlier translations we know of.** No complete published translation into English by a scholar. Book 2: a Spanish translation by G. Santana Henríquez. A French edition by A. Guardasole for the Collection des Universités de France has been reported as in preparation. An unreviewed machine translation into English of Kühn XII and XIII, the volumes containing this work, was posted at Source Library (sourcelibrary.org) during 2026. The drafts were translated from the Greek alone.

## Source and units
- Greek: C. G. Kühn, *Claudii Galeni Opera Omnia* vol. XII p. 378 to vol. XIII p. 361 (Leipzig 1826–27), First1KGreek `urn:cts:greekLit:tlg0057.tlg076.1st1K-grc1`, CC BY-SA 4.0, page breaks written as volume.page (`[12.378]` is vol. XII p. 378). Configs: `pipeline/firstdrafts/configs/comp-sec-locos.json` (the stages) and `configs/pages/comp-sec-locos.json` (the page).
- **990 passages** cut at Kühn's page breaks (each cut moved back to the end of a sentence; passages under 25 words joined to the next), ids `K<vol>.<page>`. **144,152 Greek words**, **7,823 target words** chosen by the fixed rule of the other works.

## Renderings
Each passage translated twice, independently: rendering A by `claude-fable-5-1`, rendering B by `claude-opus-5-5`, fresh context, with the neutral prompt of the other works (only the edition line and the page-marker example differ) and no glossary. Books 1–4 went through the Message Batches API; books 5–10 through the Claude Code command-line tool, which adds a fixed preamble of its own to every prompt, so the context the models saw there is not identical to an API run. Same requests, prompts and models in both. Rendering A refused one passage on the batch API, K12.422–12.423 (a recipe with coded drug names); it was sent once more through the command-line tool with the same prompt and term memory, and that rendering is the one published (`retry_of` in its row). Files: `requests.jsonl` (with `requests_README.md`), `renderings_fable-5-1.jsonl`, `renderings_opus-5-5.jsonl`, aligned sentence by sentence with the Greek in `alignment.json`.

## Checks (thresholds fixed before the run, as the other works)
All checks were made through the Claude Code command-line tool, with `claude-sonnet-5-5`.
- (a) Back-translation into Greek: 965 of 990 passages pass for A (97.5%), 962 for B (97.2%); **947 pass for both (95.7%, 95% interval 94.2–96.8)**.
- (b) Agreement of A and B on the target words: **6,017 of 7,823 (76.9%, 76.0–77.8)**; 730 of 990 passages meet the 70% rule (73.7%).
- (c) Judge with the whole LSJ entry, salted with 10 planted errors and 10 controls (`JUDGE_SEED_NOTE.md`, written before any call; seed 20261130). The gate **passed 20 of 20 on the first draw**, so no repair draw was made. 931 of 989 passages pass (94.1%, 92.5–95.4; one passage has no judged item); 94.9% of A's and 95.0% of B's judged words fall within the LSJ entry. The eight judge items of the re-sent passage K12.422–12.423 were added to the draw as one extra group before any judge call, without changing the rest (addendum in the note). Items answered twice within one answer: 23, two of them with two different verdicts; the first answer counted each time.
- **Verdicts on (a)–(c): 957 passages pass, 33 fail, none cannot be scored**; all are kept (`checks.json`, `term_table.csv`).
- Flags, places for a reader to look, not confirmed errors: the fidelity check flags 310 of 6,983 sentence pairs in A (44.4 per 1,000) and 381 of 7,423 in B (51.3) (`fidelity_*.json`); the names check flags 691 pairs in A (99.0 per 1,000) and 729 in B (98.2) (`names_*.json`). They play no part in the verdicts.

## Change in the checks
The fidelity and names checks strip this work's volume.page markers (such as `[12.378]`) as well as plain page markers; before this fix almost every passage was flagged for an added number. The other works' results are unchanged.

One model family translates, back-translates and judges, so the checks share lineage with the translators.

## Book openings under the wrong book, corrected (2026-12-13)
A Kühn page marker just before a book's first `<div>` still carries the previous book, and `units.py` read a unit's books from every token, markers included, so a unit holding a book's title and first lines listed two books and was filed under the first. 9 units were on the wrong book page: K12.498, K12.599, K12.696, K12.804, K12.894, K13.1, K13.116, K13.228, K13.321. Their `books` field in `units.jsonl` now names only the book their words belong to, and the book pages are rebuilt; the Greek, renderings and checks of these units are unchanged. Found in the audit that followed Sean Coughlin's report of the same fault in *Simple Drugs* books 6–11; see `CHANGELOG.md`. The printed volume set from these drafts carries the same misplacement.

## Shared doubts counted in the verdict (2026-12-13)
A new check (e) marks a passage "in doubt" when both translators listed the same Greek word as unsure (`firstdrafts_v04_doubt_note.md`). 723 of 990 passages have a shared doubt. Of the 957 passages that passed (a)–(c), 260 now pass and 697 are in doubt; the earlier verdicts are kept in `checks.json` (`verdict_without_e`).
