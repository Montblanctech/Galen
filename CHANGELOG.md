# Changelog

All notable changes to this project. Format loosely follows Keep a Changelog; versions are
dated on release and each gets a Zenodo DOI.

## [Unreleased]

### Added: desk notes on the draft pages (2026-12-20)

For the 100 sampled passages, a line under the passage now opens to a third machine draft and the notes it left. This
draft was not made blind: the model had the neighbouring passages, Kühn's Latin, the LSJ entries of the hard words,
other places in Galen where they occur and, for Simple Drugs 6-11, Dioscorides, and it wrote down what decided each
choice. On Simple Drugs 6.1.1 the note on τρίψις records that Kühn's Latin takes it as the powder. The two published
renderings and the verdicts are unchanged. In a blind test the desk draft was not clearly better than a plain fresh
draft by the same model, so it is shown as evidence, not as a corrected text. Method, test and limits:
`firstdrafts_v06_desk_note.md`; code `pipeline/firstdrafts/desk.py`; data `desk_notes.json` in each work's folder.

### Added: Kühn's Latin on the draft pages, check (f) (2026-12-20)

Under a passage, a new line shows where a model reader, comparing both renderings with the Greek context and with the
Latin translation printed in Kühn's edition, found a rendering that does not fit: the Greek words, the Latin as the OCR
read it from the scans, the sense the check thinks fits, and its reason. Simple Drugs 6.1.1 (southernwood) now shows
Kühn's *pulvis* against the renderings' "rubbing" for τρίψις, the case Sean Coughlin reported. The renderings
themselves are unchanged and the check does not count in a passage's verdict. So far it has been run on a sample of
100 passages; 24 places in 19 passages are shown, in *Simple Drugs*, *Compound Drugs by Kind*, *Compound Drugs by
Place*, *Antidotes*, *On Plethora* and the commentary on *Regimen in Acute Diseases*. Method and limits:
`firstdrafts_v05_latin_note.md`; code `pipeline/firstdrafts/latin.py`; data `latin_check.json` in each work's folder.

### Corrected: translation credit on the drafts index (2026-12-16)

The drafts index (`first-drafts/`) said "Translations by William Pepperman". No person translated or edited the English:
every word of it is output of the two language models, and no human edit of the drafts is on record. It now says "The
English is machine translation by two Anthropic language models and has not been edited by a person. Prepared and
published by William Pepperman (Galen Density Project, Montblanc Tech LLC)." Changed in `landing.py`, which writes the
page, and in the published page. The printed volumes' credit ("translated with machine assistance; edited by William
Pepperman") is not changed here; it will be corrected in the next edition of the books.

### Corrected: chapter labels on the first section of a book or chapter (2026-12-15)

The label above 121 passages in 13 works listed a chapter the passage doesn't contain. It was always the chapter just
before, and usually the last chapter of the previous book, so a book's opening passage read like "K. XIII 946, ch. 6.17,
7.1" instead of "ch. 7.1". Cause: the same page-marker bug fixed for books on 2026-12-13. A page marker just before a new
book's or chapter's first `<div>` still carries the chapter before, and the label was taken from every token, markers
included. `units.py` and `generic.py` now take chapters from the words; the marker list is kept only for the id fallback,
so no unit id changes. The `chapters` field was corrected in each published `units.jsonl` (adversus-lycum 2,
comp-per-genera 16, comp-sec-locos 12, de-antidotis 4, de-humero 14, de-plenitudine 2, difficultate-respirationis 8,
in-hipp-acut 38, in-hipp-salubri 7, morbi-temporibus 2, purgantium-facultate 1, simpl-med-1-5 13, theriac-pisonem 2),
checked by re-splitting each First1KGreek text. Greek, English, checks and verdicts are unchanged. A new test checks
that no published passage lists a chapter of a book it isn't in.

### Corrected: wrong book numbers in the drafts' book headings (2026-12-15)
- **What was wrong.** The Greek heads some books with a letter counted as its place in the alphabet (ΒΙΒΛΙΟΝ Ζ for book 6, Η for 7, Θ for 8, Ι for 9, Κ for 10, Λ for 11). Where the drafts read the letter as a Greek numeral instead (Ζ = 7, Η = 8, … Λ = 30), their English heading names the wrong book. 16 headings across three works: *Simple Drugs* books 6–11, A on 7.pr and 8.pr, B on 6.pr, 7.pr, 8.pr, 9.pr and 11.pr ("Book 30 [Λ]"); *Composition of Drugs by Kind*, A on book 7, B on books 6 and 7; *Composition of Drugs by Place*, A on books 6 and 8, B on books 6–9. Every other book heading in all seventeen works was read and names its own book.
- **Fixed on the page.** `page.py` (`BOOK_HEAD_FIX`) puts the right book number in those 16 headings on the pages and in `data.json`. Each fix names the exact wrong heading, so a fresh draft is left alone. The renderings, back-translations, checks and verdicts are unchanged (the translators' own doubt notes on these letters still show), and the Greek is shown as the edition prints it.
- Pages of the three works rebuilt; nothing else on the site changes but the sitemap dates.

### Changed: shared doubts as check (e), counted in the verdict (2026-12-13)
- `pipeline/firstdrafts/doubts.py`: the source words both translators listed as unsure, per passage, recorded as `e` in `checks.json` by `checks.py score` and shown on the page ("Both translators unsure of: …"). Prompted by Sean Coughlin's reading of *Simple Drugs* 6.1.1, which passed all three checks although both translators had listed τρίψις and εἰληφυῖα as unsure.
- **Adopted in the verdict** (`doubts.APPLY_TO_VERDICT = True`), in a dated note written first (`firstdrafts_v04_doubt_note.md`): a passage that passes (a)–(c) but has a shared doubt reads "in doubt", not "pass". This changes the pre-registered unit rule after the fact, so both sets of verdicts are kept and reported side by side. Across all seventeen works, passing passages fall from 3,712 to 1,469 of 3,924; 2,243 are now in doubt. No model was called again.
- Pages, landing, library and method pages rebuilt; the method page explains the new verdict and the scholarly table has an "In doubt" column. Each work's README has a dated section with its own counts.

### Corrected: the book prefaces of *Simple Drugs* 6–11 drafted and checked again (2026-12-14)
- **Simple Drugs, books 6–11** now has the units of the corrected splitter, 553 passages (548 before): the six prefaces are passages of their own (6.pr to 11.pr; book 6's preface, 1,411 Greek words, is drafted for the first time), the five entries that had carried a preface (6.9.8, 7.12.32, 8.24.2, 9.3.40, 10.2.30) hold only their own words, and 8.24.2 is joined to 8.24.1. The eleven passages were drafted again by the same two models with the same prompt and matched to their units word for word on the Greek; every other passage is unchanged.
- **Checks on the eleven.** (a) all pass. (b) eight meet the 70% rule; 7.pr, 7.12.32 and 9.3.40 do not. (c) they were judged on a small sheet of their own, whose control gate failed 19 of 20, so check (c) is recorded as not available for them. `checks.py` can build, judge and score such a sheet beside the main one (`--units`, `--judge-tag`, `score --extra-judge`; tests in `tests/test_firstdrafts_checks_scoring.py`). With check (e): 330 pass, 193 in doubt, 24 fail, 3 mixed, 3 cannot be scored. Details in the work's README.
- ***Commentary on Regimen in Acute Diseases***: the opening of book 2 (K. XV 514, 34 Greek words), dropped by the same fault, is drafted, checked and on the page: 406 passages.
- Pages of both works, the library page and the term index rebuilt; the term index's links for the 24 openings moved on 2026-12-13 now point to the right book page.
- **Printed volumes.** The interiors of the four volumes were read against this list: every opening named in the entry below already stands in its own book under its heading, and Vol. I has the six prefaces of books 6–11 in place. The statement below that the print files carry the misplacements was written before they were read, and is wrong.

### Corrected: book openings filed under the wrong book, and a credit (2026-12-13)
Reported by Sean Coughlin (Czech Academy of Sciences) by email on 2026-12-13, for *Simple Drugs*; every work was then audited.

- **What was wrong.** Two faults in the unit splitters put the start of a book under the book before it:
  - Page-based works (`units.py`, and `generic.py` in page mode): a Kühn page marker just before a book's first `<div>` still carries the previous book, and a unit's books were read from every token in it, markers included. A unit holding a book's title and first lines therefore listed two books, and `page.py` files a unit under its first. 24 units were on the wrong book page: *Composition of Drugs by Kind* 6 (K13.458, K13.562, K13.652, K13.763, K13.859, K13.946), *Composition of Drugs by Place* 9 (K12.498, K12.599, K12.696, K12.804, K12.894, K13.1, K13.116, K13.228, K13.321), *On Antidotes* 1 (K14.106), *On Difficulty of Breathing* 2 (K7.825, K7.888-889), *Commentary on Regimen in Acute Diseases* 2 (K15.626, K15.732), *Simple Drugs* books 1–5 4 (K11.459, K11.540, K11.619, K11.704). Each holds the book title and its first one or two sentences (27–189 Greek words). In the *Commentary on Regimen in Acute Diseases* the unit with the title of book 2 and its first lemma (34 Greek words, K. XV 514) listed books 1 and 2 and was dropped by the keep filter (books 2–4): it was never drafted.
  - Section-based works (`generic.py`): the text between a book's `<div>` and its first section, the book's preface, had no marker of its own, so it was glued to the last entry of the book before. In *Simple Drugs* books 6–11 the prefaces of books 7–11 sat in 6.9.8, 7.12.32, 8.24.2, 9.3.40 and 10.2.30, and book 6's preface (1,411 Greek words), glued to book 5, was dropped by the keep filter (books 6–11): it was never drafted.
- **Fixed.** `units.py` and `generic.py` take a unit's books from its words, not its markers. A unit level in a `generic.py` config may carry `marker_ref`, which opens a unit where that level starts; `simpl-med-6-11.json` sets `"marker_ref": "{book}.pr"`, so the prefaces are units of their own (6.pr to 11.pr), and a short entry just before a preface joins the entry before it (8.24.2 into 8.24.1). Regression tests in `tests/test_firstdrafts_generic.py`.
- **Data and pages.** The `books` field of the 24 units is corrected in their `units.jsonl` (their Greek, renderings and checks are unchanged, so nothing is re-drafted) and the book pages of the six works are rebuilt: each opening is now on its own book's page. Not yet done: *Simple Drugs* books 6–11 keep their old units until the six prefaces and the five shortened entries (and 8.24.1) are drafted and checked again, and the opening of book 2 of the *Commentary on Regimen in Acute Diseases* has still to be drafted. Until then those pages carry the fault as reported.
- **How it was checked.** Every word of the Greek of all seventeen works was aligned with the units against the First1KGreek TEI: nothing else is missing, repeated or under the wrong book. Rebuilding the pages from the unchanged repository first reproduced the published pages byte for byte (all but the sitemap date), so the rebuilt pages differ only by the correction.
- **Printed volumes.** *The Galen Reader* volumes are set from the same drafts, so each carries the same misplacements: Vol. I (*Simple Drugs*: the four openings of books 2–5, the prefaces of books 7–11 under the last entry of the book before, the preface of book 6 missing), Vol. II (six book openings), Vol. III (nine), Vol. IV (one, in *On Antidotes*; *On Theriac to Piso* is clean). The print files are not in this repository and were not read.
- **Credit.** The *Simple Drugs* pages, `data.json`, the work config and the books 6–11 README credit the English of the prefaces of books 6–11 and the first two entries of book 6 to Sean Coughlin (they said "M. Coughlin"), at his request.

### Corrected: the project's record matches the site (2026-12-03)
- `README.md`, `CITATION.cff`, `.zenodo.json` and `mcp/README.md` link to galenreader.com (the GitHub Pages address only redirects there since 2026-12-01); the README cites the current version (3.5.0, doi:10.5281/zenodo.24217217; it said 3.0.0) and carries the Zenodo title, as does `CITATION.cff` (it still said "Galen Corpus Terminology Density Map"; a `url` field is added). All four now say that four drug works are listed apart on the site and not counted among the thirteen (seventeen works, 561,867 words of Greek in all), and the README names the forthcoming printed volumes the site announces. `mcp/README.md` no longer says the works "have never been translated into English" (missed in the 2026-11-26 correction).

### Added: three works listed apart (2026-11-29)
- **First Drafts pages for *On the Composition of Drugs by Place*** (`docs/first-drafts/comp-sec-locos/`, books 1–10, 990 passages, Kühn XII 378 – XIII 361), ***On Antidotes*** (`de-antidotis/`, books 1–2, 209 passages, Kühn XIV 1–209) and ***On Theriac to Piso***, attributed to Galen (`theriac-pisonem/`, 85 passages, Kühn XIV 210–294): the Greek, both renderings, the verdict and a flags line under each passage, with the data, checks and READMEs in `outputs/firstdrafts/<slug>/`. Like *Simple Drugs*, they are listed apart on the drafts index and not counted among the thirteen works. Verdicts: 957 of 990, 206 of 209 and 81 of 85 passages pass; the theriac judge gate failed 19 of 20 on its pre-registered draw and passed 20 of 20 on the repair draw, and both runs are reported.
- Page configs for one-part works in `pipeline/firstdrafts/configs/pages/`; `page.py`, `landing.py` and `term_index.py` read them. The term index now covers 16 works (the thirteen and these three; *Simple Drugs* is still left out, as its later books cite entries rather than Kühn pages); two-volume loci are cited with the volume (K. XII 378).

### Corrected: translation claims (2026-11-26)
- The site, the README, `CITATION.cff`, `.zenodo.json`, the MCP server text and every First Drafts page and work README no longer say "first English translation", "in English for the first time" or "no English translation". During 2026 Source Library (sourcelibrary.org) posted unreviewed machine translations into English (Gemini, draft status) of Kühn XI–XIV and of several Latin editions of Galen. Where they cover one of our works, the work's page now says: no published translation into English by a scholar that we know of, and names the Source Library volume and when it went online. Works where Source Library has nothing say so, with the date of the check (2026-11-26). The other-language facts are unchanged.
- Covered: *On Leeches*, *Whom to Purge*, *On the Power of Purgative Drugs* (Kühn XI, since April 2026); *Composition of Drugs by Kind* (Kühn XIII, March–October 2026); *Against Lycus* (Latin version, Giunta 1565, June–November 2026); *On Coma* and *On Difficulty of Breathing* (medieval Latin versions, Venice 1490, since June 2026); *Commentary on Regimen in Acute Diseases* II–IV (medieval Latin version, Articella 1483, since April 2026). Listed in a contents page only: *On the Periods of the Whole Disease*. Not found: *Against Those Who Wrote on Types*, *On Plethora*, *On the Shoulder*, *Commentary on Healthy Regimen*.
- The headline is now "Galen in English: machine first drafts" (was "Galen in English for the first time"); the share card is redrawn. The census notes (`phase1/`) name the Source Library translations and do not count them as translations.

### Added
- **Ancient spellings in the autocorrect and the flagger** (`pipeline/t2b_spelling_data.py`, `t2b_spelling.py`, `t2b_spelling_eval.py`; rules in `outputs/t2b/spelling_rules.json`; built into `t2b-wasm`): scribes spelled by ear (ει for ι, ο for ω, ν for γ before κ, ο for οι before a vowel), and a word spelled that way is not an error. 253 spelling rules and their rates were learned from the regularizations the editors of papyri.info (DDbDP and DCLP, CC BY 3.0) recorded beside what the scribe wrote: 87,605 word pairs from the train documents, only sound changes kept (grammar and abbreviations left out). A word unattested as written that one rule turns into an attested word is kept as written and its usual form and spelling are named; an attested word is read as written; a rule that would change a common ending is not used. On held-out papyri a misspelled word's first reading is the editor's form 56% of the time (23% before), and word division of lines as written rises from 0.805 to 0.833 F1. On the literary test set the change is within one line in 480.
- **The writer's habits**: a text that uses a spelling far more often than the papyri do (Poisson test at 1 in 1,000) has it accepted as that writer's habit, and the page lists the habits above the lines (Philodemus: ποη- for ποιη- 23 times, 11% against 1.2% in the papyri; assimilated nasals in the *Rhetoric*).
- Flags say when a proposed correction is also a known spelling of the word, and when an unattested word is a regular ending on an attested stem.

### Fixed
- **Philodemus flagger**: a full stop after a word was read as a Leiden dot (an unread letter), so 486 words were never checked; words split by a line end or a stray bracket in the digital text are joined (38); a lone letter that is not a word is skipped. With the spelling layer, flags fall from 697 to 624 of 18,592 words, and the probable slips among the 30 strongest double, from 5 to 10, in a non-specialist's reading.

## [3.5.0] — 2026-11-14

### Added
- **Ancient Greek autocorrect** (`docs/tools/autocorrect/`, engine in `t2b-wasm/`, reference in `pipeline/t2b_scorer.py`, results in `outputs/t2b/`): paste a papyrus reading as letters in a row and the page proposes word breaks, alternative readings, and letters that look misread (the shape classes Α/Λ/Δ, Ε/Θ/Ο/Σ, Η/Ν, Ι/Τ, or one lost letter per word). It is a plausibility check from word and word-pair counts in First1KGreek, not an edition, and it runs entirely in the browser (WebAssembly; the text never leaves the page). Tested on 480 held-out lines with injected errors; the Rust engine gives the same best reading as the Python reference on all 2,520 test inputs.
- **An MCP server for the drafts** (`mcp/`): any MCP-capable assistant (Claude Desktop, Claude Code, Cursor) can list the works, search the terms, get a term's renderings across works, get a passage by Kühn citation with both renderings and the checks, and look up a form in LSJ-Gold or LS-Gold. It runs on the user's own machine, installs from this repository, and reads only the published data (cached after first use). Answers are short by default and carry the page link to cite.
- **The First Drafts pipeline runs on any Greek or Latin text** (`pipeline/firstdrafts/generic.py`, work configs in `configs/`, `RECIPE.md`): every stage reads a work config (edition, citation system, language, lexicon) instead of Galen's facts. Latin uses LatinCy with Collatinus as fallback and Lewis & Short as the lexicon; target words for a new text are chosen by lexicon rarity. The Galen path is unchanged: units, targets, prompts and pages of all published works regenerate byte for byte.
- **The method on other texts** (`docs/method/`): Vitruvius, *De architectura* book 3 (Krohn's Teubner text, 29 passages, 4,059 Latin words), drafted by the same two models with the same checks and thresholds. (a) 27 of 29 units pass; (b) 77.5% term agreement; (c) the salted Lewis & Short judge passed its 20/20 gate; (d) against M. H. Morgan's 1914 translation (public domain; 51 of 54 sections scored; loci and counts only, the text is not copied): 64.0% and 66.0%, beside the Galen calibration's 63.5% and 66.4%. 6 units fail two or more checks; all are kept and marked. A test of the method, not a new translation; it does not count among the First Drafts works. Outputs in `outputs/firstdrafts/vitruvius-3/`.
- **The term index** (`docs/first-drafts/terms/`, `pipeline/firstdrafts/term_index.py`, data in `outputs/firstdrafts/_index/`): every target term across the thirteen drafts, with its LSJ first sense, its Kühn loci linked to the passages, how each rendering gave it in each work, and a flag where the usual rendering differs between works. The grouping into drugs, anatomy, diseases and qualities is a keyword heuristic and is labelled as one.
- **Review worksheets for a scholar's read** (`pipeline/review_sheets.py`, `outputs/review_sheets/`): about ten passages per work, chosen by a seeded rule (most term disagreement, failing checks, random controls), printable, with the two renderings unlabelled and a scorer for returned sheets. The answer key is not in the repository; the build regenerates it.
- **A site link checker** (`pipeline/firstdrafts/site_check.py`, `tests/test_site_links.py`): internal links and anchors, links into the repository, titles, descriptions, share tags, `lang`, and the sitemap.

### Changed
- **Site fixes from an audit**: a meta description on every page, column labels no longer use heading tags out of order, the source column carries its language, and three text colours were darkened to pass the contrast minimum. No draft text or check result changed.

### Fixed
- **Philodemus flags** (`pipeline/t2b_flag.py`, `outputs/t2b/`): word-pair lookups used 32-bit ids on Windows, which overflowed, so many context scores used the wrong pairs. Rerun: 697 of 18,194 words flagged (3.8%; the first run gave 781). The hand-read of the top 30 is redone on the corrected run: 18 are sound words, rare or spelled otherwise (13 of them the Herculanean ποη- for ποιη-), 5 probable slips in the digital text, 4 words split across a line end, 2 stray letters, 1 false alarm (10 on the first run).

## [3.4.0] — 2026-11-11

### Changed
- **LS-Gold 1.0, the stable Latin release** (`release/ls-gold-1.0/`, `pipeline/lsgold/grind_la.py`, `release_ls_1_0.py`, record in `data/qc/lsgold/grind/`): 157,855 loci over 33 authors (v0: 161,032 rows). A locus repeated in Lewis & Short counts once (2,433 rows). Every locus with a reason for doubt was read blind by two readers (Claude Opus and Sonnet) with salted anchors and near-miss plants, a third deciding splits, under rules committed before reading: the loci every system misses (1,338: 307 wrong golds), the quoted-route loci (467: 30), the tokens gold under two headwords, and, after a pre-registered trigger fired, all 2,353 loci where only the lexicon baselines match (276 wrong, homographs the context rules out). 5,098 loci in two rounds; every gate passed. The rest was sampled: about 420 wrong golds may remain (about 0.3%). Frozen. Every system rescored: LatinCy 85.3, CLTK 84.4, Stanza la-proiel 75.9; order unchanged.

## [3.3.0] — 2026-11-11

### Changed
- **LSJ-Gold 1.0, the stable release** (`release/lsj-gold-1.0/`, `pipeline/lsjgold/grind.py`, `release_1_0.py`, record in `data/qc/lsjgold/grind/`): 70,033 loci over 54 authors. Every locus with a reason for doubt was read blind by two readers (Claude Opus and Sonnet) with salted anchors and near-miss plants, a third reader deciding splits, under rules committed before any answer: the loci every system misses (894: 303 wrong golds), the loci where only Dilemma matches (1,031: 30), the tokens gold under two headwords, and everything 0.1.2 had dropped or set aside (sheet 3 re-read with LSJ's filing conventions stated: 116 of 163 back). 3,249 loci in two rounds; every gate passed. The strata not read in full were sampled (900 loci): about 400 wrong golds may remain (95% range 123–1,330), about 0.6%. Frozen: later corrections are numbered errata. Every system rescored: Stoicheia 93.1, Dilemma 93.0, Stanza-Perseus 85.1, odyCy 82.8, Stanza-PROIEL 79.9.
- Audit kit 0.4.0 packages LSJ-Gold 1.0; leaderboard, failure catalogue, medical gap and coverage rebuilt on it.
- Facts check: a posted text that names the version its figures belong to is listed as superseded, not stale.

## [3.2.0] — 2026-11-11

### Changed
- **LSJ-Gold 0.1.2** (`release/lsj-gold-0.1.2/`, `pipeline/lsjgold/recheck_0_1_2.py`, `release_0_1_2.py`, record in `data/qc/lsjgold/recheck_0_1_2/`): 70,198 loci over 54 authors (0.1.1: 71,974). (1) The 652 loci that rested only on the single word LSJ quotes where Dilemma gives the form another lemma were read blind by two readers (Claude Opus and Sonnet) with salted anchors and near-miss plants, under a rule fixed before reading: kept only if both say yes. 339 kept, 313 dropped; one sheet failed its anchor gate twice and all its 163 loci are dropped, as the rule says. (2) 1,364 rows that repeated a locus are removed: those loci counted twice. (3) 49 tokens gold under two different headwords (99 rows) are set aside. Every system rescored on the same outputs: Stoicheia 92.8, Dilemma 92.8, Stanza-Perseus 84.8, odyCy 82.5, Stanza-PROIEL 79.6. The read touched only loci Dilemma disagreed with, so Dilemma's once-cited figure rises most (89.0 to 92.3); the release card gives a sensitivity figure and a sample read of kept and dropped loci. 0.1 and 0.1.1 stay as published.
- Audit kit 0.3.2: packaged gold is LSJ-Gold 0.1.2. The leaderboard, failure catalogue, medical-gap package and coverage page are rebuilt on it.

### Added
- **Headline figures from one file** (`galen-density-map/facts.json`, `pipeline/facts.py`): every headline figure (works drafted, Greek words, findings, LSJ-Gold and LS-Gold sizes and scores, lexicon pairs, census totals) is computed from the files it describes; the front page reads it. `facts.py check` fails on any public text that still carries an old value of a figure, or a phrase naming a figure that does not match; it runs on every pull request (`.github/workflows/facts-check.yml`). History kept on purpose is listed, line by line, in `facts_allow.tsv`.
- **Census checked against the files** (`phase1/census_file_check.py`): three columns (`greek_words_in_file`, `books_in_file`, `catalog_note`) beside Open Greek and Latin's catalog values. Six catalog entries disagree with their files; the worst, *De simplicium medicamentorum* (tlg075), is catalogued as books I–VI and 66,926 words but holds books I–XI and 133,948 Greek words. The census note that First1KGreek carries only books I–VI was wrong and is corrected.
- **Methods note** for Galen First Drafts, published as a preprint: doi:10.5281/zenodo.24146103 (linked from the front page and the drafts index).

### Fixed (after a sample read against the Greek, 2026-11-11; record: `firstdrafts_sample_read_2026-11-11.md`)
- Front page: the 1,433-word list was described as checked by hand; it was sorted by machine (Dilemma and two model readers). 'No entry at all' is now 'no entry in the digital LSJ'. The works heading no longer says every work is in Galen's own voice; *On Leeches* is marked as probably pseudo-Galenic (Ecca 2021) on its card and page. The method says what the translators were given. The check marks are described as automated agreement tests that do not certify a passage. The footer cites the concept DOI only.
- Work pages: what square brackets, Greek in parentheses and remarks on doubtful readings are; a broken '[None]' page marker (Regimen in Health K. XV 178) no longer shown.
- Findings catalogue: six items corrected and marked (one summary that misstated the Greek, one note that misdiagnosed a numeral, one wrong category, two attestation notes that contradicted their evidence, one summary that added a modern diagnosis); the attestation check is described as made by model researchers; the reader's confidence is labelled as such.
- Cycle-4 work READMEs said direct mode; the runs were batch, as every row records.
- LS-Gold README: known residual errors from the quoted-form route (about 15 of 161,032 loci).
- Stale figures found by the new check: the audit kit paper gave the packaged LSJ-Gold as 93,926 loci (0.1; the kit ships 0.1.1, 71,974); the LS-Gold README compared against LSJ-Gold 0.1 (93,926 loci; Dilemma 83.8% on once-cited headwords) instead of 0.1.1 (71,974; 89.0%); the README's First Drafts row named only the first nine works, and its release row pointed at LSJ-Gold 0.1.
- Share-card tags and their JSON-LD are now rewritten on every build, so changed counts reach every page.
- `data/qc/h3m/METHODS.md`: placeholder words left where control identifiers were removed now read as sentences.

## [3.1.3] — 2026-11-11

### Fixed
- **LSJ-Gold lexicon 0.1.2** (`release/lsj-gold-lexicon-0.1.2/`, `pipeline/lsjgold/lexicon_review.py`): 0.1.1 with its weakest 617 pairs set aside in `review_pairs.tsv`: the 616 pairs that rest only on the single word LSJ quotes and that Dilemma 1.3.15 lemmatizes differently, and one pair found wrong by reading (πόλεων under πολύς). In samples read, 10 of 68 such pairs were wrong (LSJ quoting a related word, e.g. δήμαρχος in the entry δημαρχέω), against 1 of 132 Morpheus-validated pairs where Dilemma differs and none of 80 quoted-only pairs where it agrees. 29,241 pairs remain; Dilemma only sets pairs aside, never adds or changes one. The README also states the homograph limit (ἄξειν is listed under ἄγνυμι, the only headword LSJ cites it for). 0.1 and 0.1.1 unchanged.
- Known residual errors in LSJ-Gold 0.1.1, stated in the lexicon 0.1.2 README: the 651 loci behind the 616 quoted-only pairs are of the same kind, so roughly 100 of 71,974 loci (about 0.1%) may carry a wrong gold. LSJ-Gold 0.1.1's files are unchanged (its README is covered by its checksums).

## [3.1.2] — 2026-11-11

### Fixed
- **Greek word count of Galen First Drafts: 244,007, not 257,016.** The count for *Commentary on Regimen in Acute Diseases* used the whole TEI file (67,039 words), which includes book I; only books II–IV were drafted (54,030 words). The front page, the drafts index, the work's pages and README, the share card, CITATION.cff and the Zenodo description now give the drafted words (`common.draft_words`).
- **Licence of the drafts: CC BY-SA 4.0.** The work pages said CC BY 4.0 for the renderings; they translate a CC BY-SA 4.0 text, so they are CC BY-SA 4.0, as CITATION.cff already said.

## [3.1.1] — 2026-11-11

### Fixed
- **LSJ-Gold 0.1.1** (`release/lsj-gold-0.1.1/`, `pipeline/lsjgold/erratum_0_1_1.py`): 0.1 counted a locus as validated by LSJ's quoted form when its token matched any word of a quoted phrase, so some golds were a neighbouring word (Iliad 9:130 καὶ gold κάμνω). 0.1.1 keeps a quoted locus only when LSJ quotes that single word, and never on a quoted prefix such as "προσ-" (2 loci): 71,974 of 93,926 loci, rows unedited, the 21,952 dropped listed beside them. All five systems rescored on the same outputs (`score.py --from-scored`, which reproduces 0.1 exactly on the 0.1 gold): Stoicheia 92.3, Dilemma 92.3, Stanza-Perseus 84.3, odyCy 82.0, Stanza-PROIEL 79.1. Leaderboard, failure catalogues and medical gap regenerated; audit kit 0.3.1 ships the 0.1.1 gold. 0.1 stays citable at doi:10.5281/zenodo.24046260.
- **LSJ-Gold lexicon 0.1.1** (`release/lsj-gold-lexicon-0.1.1/`): the form → lemma list rebuilt from LSJ-Gold 0.1.1 with 0.1's rules and held-out hash. 29,858 pairs over 10,325 headwords (0.1: 45,886): the 16,397 pairs that rested only on a phrase match leave the lexicon and are kept, flagged, in `phrase_only_pairs.tsv` with Dilemma 1.3.15's lemma beside each (it agrees on 14,428); 369 forms that a phrase match had made ambiguous now resolve (περὶ → περί). 0.1 stays as it was.
- `pipeline/firstdrafts/api_backend.py`: the key file is read from `ANTHROPIC_KEY_FILE` (default `~/.anthropic/key`); no local path in the code.

## [3.1.0] — 2026-11-11

### Changed
- **What the drafts say: a findings catalogue** (`docs/findings/`, `galen-density-map/outputs/firstdrafts/findings/`, `pipeline/firstdrafts/findings_check.py`, `findings_page.py`): 678 items (people, lost authors and works, Galen's own works and life, recipes, cases, procedures, places and events, daily life and measures, claims, and doubts about the draft or the Greek) found by six model readers in the thirteen drafts. Every quotation was checked verbatim against the draft and every Greek word against the passage; summaries are not checked by a scholar, and the page says so. Ordered by a model reader's 1–5 judgement of general interest (`rank.jsonl`); the page opens on the 28 highlights and the front page shows six of them. Visits to the site are now counted with Cloudflare Web Analytics (no cookies, no personal data), noted in the footer.
- **Galen First Drafts cycle 4, addendum: *Against Those Who Wrote on Types or on Periods (of Fever)*** (Kühn VII 475–512, 38 units; `outputs/firstdrafts/adversus-typos/`): no English found (Spanish: García Sola 2010). Judge gate 19/20: the judge accepted a plant ('twenty-four' for κέρδος, 'gain') while its own note called it mismatched; a judge error, so (c) is unused for this work by the pre-registered rule. Unit verdicts 28 pass, 7 mixed, 1 fail, 2 insufficient.
- **Galen First Drafts cycle 4: three more works** (`firstdrafts_v02_cycle4_note.md`, `galen-density-map/outputs/firstdrafts/{de-comate,de-plenitudine,in-hipp-acut}/`, `docs/first-drafts/<slug>/`): *On Coma according to Hippocrates* (Kühn VII 643–665, 23 units), *On Plethora* (VII 513–583, 71 units) and books II–IV of the *Commentary on Hippocrates' Regimen in Acute Diseases* (XV 515–919, 405 units; book I, which has a French translation, left out), chosen after a literature check that ruled out five other candidates (De differentiis febrium, the pulse Synopsis, De crisibus, De antidotis, In Hipp. Aphorismos). Run in batch mode with judge v0.3. Judge gate 20/20 for On Plethora and the commentary; 19/20 for On Coma, where the one miss is a plant the judge rightly accepted (README), so (c) is unused there by the pre-registered rule. Unit verdicts: On Coma 14 pass, 8 mixed, 1 fail; On Plethora 66 pass, 4 fail, 1 insufficient; the commentary 366 pass, 37 fail, 1 mixed, 1 insufficient. `units.py` gained a book filter; `api_backend.py` sends positional custom ids in batch mode.
- **Check (d) against further human translations (exploratory)** (`pipeline/firstdrafts/reference_extra.py`): *Composition of Drugs by Kind* against 40 passages of Manuela Marai's own translations in her 2023 Warwick thesis (text not redistributed; loci and counts in `checks_reference_thesis_marai2023.json`): rendering A 60.9%, B 62.3%, close to the calibration result. *On Difficulty of Breathing* against A. A. Long's English of K. VII 781–782 (CC BY 4.0): A 2 of 14 targets, B 3 of 14; mostly register, and one error of sense (τραχεῖαι ἀρτηρίαι rendered 'rough arteries' for the windpipe), recorded in the README.
- **Corrected: translation status of the nine First Drafts works** (`phase1/translation_sources/overrides.csv`, `phase1/galen_ogl_census.csv`, every work's README and page): a literature check on 2026-11-10 that set out to falsify each claim found no complete English translation of any of the nine, so each remains, to our knowledge, the first complete English one. It also found earlier partial English (Composition of Drugs by Kind: Baker 1574, book 3, from a French epitome; Marai 2023, thesis excerpts; ten reference passages; On Difficulty of Breathing: one paragraph, Long 2021; On the Shoulder Dislocated: a short passage, Meiggs) and earlier translations in other languages (Against Lycus: Spanish, Cerezo Magán 2023; On the Shoulder Dislocated: Italian, Abballe 1972, as part of the Joints commentary; On Leeches: Italian, Ecca 2021; Whom to Purge: French, Bussemaker and Daremberg 1854, in their Oribasius). Wording that said 'no translation in any modern language' or 'never published in English' for those works is withdrawn; each work's page now names its earlier translations. The Composition of Drugs by Kind README, which was still the pre-run record, is replaced by the run's README with the calibration result.
- The project site's front page and the README now open with Galen First Drafts, the nine works with a link to each; the front page no longer says it holds no translation. README v3.0 paragraph corrected: LSJ-Gold covers 54 authors, not 17.

### Added
- **LS-Gold v0 — the Latin twin of LSJ-Gold** (`galen-density-map/pipeline/lsgold/`, `galen-density-map/data/qc/lsgold/`, `docs/ls-gold/`): Lewis & Short's 253,107 CTS-tagged citations into 162 works held by Perseus canonical-latinLit (173 editions fetched and tokenized by `fetch_editions.py` / `tokenize_editions.py`, 5.4M tokens) relocated by `relocate_la.py` into **161,032 gold loci over 33 authors, 20,830 headwords** (63.6% located; ambiguous 15,059; not located 70,169; locator not in edition 6,847), each validated by Collatinus or Whitaker's Words (`oracle.py`) or by L&S's own quoted form. Blind relocation check (`validation/`, 60 random + 10 anchors + 10 plants, two model readers): 60/60 and 60/60, controls 20/20 each; key published after scoring. Eight systems cached over the whole corpus (`latin_caches.py`) and scored (`score_la.py`): LatinCy la_core_web_lg 84.94%, CLTK 1.5 backoff 83.96%, Stanza 1.15 la-proiel 75.47% / la-perseus 65.46% / la-ittb 65.26% / la-llct 44.40%, with Collatinus-first (82.26%) and Whitaker-first (81.38%) as partly circular baselines. On headwords cited once the neural systems fall 15–25 points below their frequent-headword figure and the lexicon-backed ones do not. Leaderboard page and JSON (`leaderboard_la.py`); `v01_quote_anchor_spec.md` pre-registers the next relocation change (quote-anchored window for the 70k not-located citations) with predictions. Homograph digits are dropped by the comparison key (documented in the README's honesty section). No human reader yet.
- `pipeline/lsjgold/validation_score.py`: date stamp taken from the clock instead of a constant.
- **Galen First Drafts v0.1** (`galen-density-map/pipeline/firstdrafts/`, `galen-density-map/outputs/firstdrafts/`, `docs/first-drafts/`): machine first translations of Galenic works with no complete English translation, published as drafts with their apparatus. First work *Against Lycus* (Kühn XVIIIA 196–245, 7,452 Greek words, 50 units): two independent renderings (claude-fable-5-1, claude-opus-5-5; same neutral prompt, no glossary), sentence alignment, a term table of 350 technical terms tied to 345 LSJ entries and the punch list, and three pre-registered checks (`firstdrafts_v0_spec.md`): back-translation term recall 44/50 units pass; A/B term agreement 78.9%, 37/50 units pass; the salted LSJ judge failed its 20/20 gate (all 10 planted errors caught, 4 of 10 anchors rejected because the mechanical first-gloss extractor produced non-glosses) and is reported unused. Unit verdicts 33 pass / 15 mixed / 2 fail, all kept and marked. Every page carries "Machine first draft, unverified". No scholar has checked it.
- **Galen First Drafts v0.2 — cycle 2 prepared, not run** (`firstdrafts_v02_spec.md`, `galen-density-map/pipeline/firstdrafts/api_backend.py`, `reference.py`, `galen-density-map/outputs/firstdrafts/comp-per-genera/`): the one Claude API backend for translators, back-translator and judge (key from the environment or a key file, never logged; resume from existing JSONL; backoff; direct or Message-Batch mode), the v0.2 fixes (anchors validated as English glosses from the first LSJ sense, whole LSJ entries to the judge, term memory across units as context with consistency reported, per-unit timestamps), and *Composition of Drugs by Kind* (Kühn XIII 362–1058, 697 units, 104,760 Greek words, 5,476 targets, 97.7% with an LSJ entry) with Zainaldin et al.'s ten CC BY reference passages fetched with their licence and mapped to 33 calibration units for a new check (d), reference agreement. No model call made.
- **Galen First Drafts v0.2: *Composition of Drugs by Kind*** (Kühn XIII 362–1058, 104,760 Greek words, 697 units, seven book pages under `docs/first-drafts/comp-per-genera/`): the first complete English translation of the work, as a machine draft with apparatus, rendered on the Claude API. Back-translation 95.8% of units pass; two-model term agreement 77.8%; agreement with the only human reference (ten passages, Zainaldin et al. 2026) 63.5% and 66.4%, above the pre-registered 60%; the salted dictionary judge failed its gate (12/20) and is reported unused. 478 pass, 206 mixed, 9 fail, 4 insufficient, all published and marked. Pages now split by book for works over 120 units; every page carries the author line (William Pepperman) and a citation.
- **Galen First Drafts v0.2 — cycle 3: 7 more works** (`firstdrafts_v02_cycle3_note.md`, `galen-density-map/outputs/firstdrafts/<slug>/`, `docs/first-drafts/<slug>/`): 7 of the eight works that the census listed as `translation_status = none` when cycle 3 was prepared now have machine first drafts with their apparatus, and the eighth, *In Hipp. De natura hominis*, stopped with rendering A at 152 of 173 units (the 11/09 prior-translation check later found a complete English translation of *In Hipp. De natura hominis*, Lewis & Beach 1998, and a complete Italian one of *De hirudinibus*, Ecca 2021; the census and READMEs say so), run on the API in direct mode under the unchanged v0.2 spec and thresholds (A `claude-fable-5-1`, B `claude-opus-5-5`, back-translation and salted LSJ judge `claude-sonnet-5-5`; check (d) not run). *De hirudinibus, revulsione, cucurbitula, incisione et scarificatione* (On Leeches, Revulsion, Cupping, Incision and Scarification; Kühn XI 317–322, 6 units, 704 Greek words, 42 targets): (a) 6/6 units pass, (b) term agreement 88.1%, 5/6 units pass, (c) judge gate 16/20 failed, reported unused; verdicts 5 pass / 1 mixed / 0 fail · *Quos quibus catharticis medicamentis et quando purgare oporteat* (Whom to Purge, with Which Cathartic Drugs, and When; Kühn XI 343–356, 14 units, 1,999 Greek words, 101 targets): (a) 11/14 units pass, (b) term agreement 82.18%, 11/14 units pass, (c) judge gate 16/20 failed, reported unused; verdicts 9 pass / 4 mixed / 1 fail · *De purgantium medicamentorum facultate* (On the Power of Purgative Drugs; Kühn XI 323–342, 20 units, 2,980 Greek words, 158 targets): (a) 19/20 units pass, (b) term agreement 70.25%, 9/20 units pass, (c) judge gate 16/20 failed, reported unused; verdicts 9 pass / 10 mixed / 1 fail · *De totius morbi temporibus* (On the Periods of the Whole Disease; Kühn VII 440–462, 23 units, 3,545 Greek words, 166 targets): (a) 22/23 units pass, (b) term agreement 78.92%, 16/23 units pass, (c) judge gate 20/20 passed, 20/23 units pass; verdicts 23 pass / 0 mixed / 0 fail · *In Hippocratis vel Polybi opus De salubri victus ratione privatorum commentarius* (Commentary on Hippocrates' (or Polybus') Regimen in Health for Private Persons; Kühn XV 174–223, 51 units, 6,840 Greek words, 311 targets): (a) 45/51 units pass, (b) term agreement 77.49%, 36/51 units pass, (c) judge gate 17/20 failed, reported unused; verdicts 32 pass / 17 mixed / 2 fail · *De humero iis modis prolapso quos Hippocrates non vidit* (On the Shoulder Dislocated in Ways Hippocrates Did Not See; Kühn XVIIIA 346–423, 77 units, 9,831 Greek words, 473 targets): (a) 69/77 units pass, (b) term agreement 68.5%, 39/77 units pass, (c) judge gate 19/20 failed, reported unused; verdicts 33 pass / 42 mixed / 2 fail · *De difficultate respirationis* (On Difficulty of Breathing; Kühn VII 753–960, 207 units, 31,901 Greek words, 1,541 targets): (a) 187/206 units pass, (b) term agreement 72.29%, 119/207 units pass, (c) judge gate 15/20 failed, reported unused; verdicts 108 pass / 91 mixed / 8 fail. Every page carries the banner, the author line (William Pepperman, Galen Density Project, Montblanc Tech LLC) and a citation line; the series index lists every work. `units.py`: a trailing wordless page segment joins the previous unit. No scholar has checked any of it.
- **Census translation status** (`phase1/galen_ogl_census.csv`, `README_translation_status.md`): `translation_status` / `translation_source` / `translation_note` for all 103 edition rows from the Galenus verbatim catalogue checked against Fichtner's *Corpus Galenicum*: english 66 works, other modern language 15, partial 4, none 10 (193,644 Greek words, led by *Composition of Drugs by Kind*), unknown 2.

## [3.0.0] — 2026-11-07

### Added
- **M5 — machine-adjudicated lemmatizer accuracy** (`galen-density-map/data/qc/h3m/m5/`,
  `pipeline/h3m/m5_build_sheets.py`, `m5_score.py`, spec `m5_llm_adjudication_spec.md`): the
  salted human protocol run blind by two frontier models in separate sessions; both passed the
  13-control gate 13/13; frozen random-60 marked correct at 83.33% / 81.67% (Wilson 95%
  71.97–90.69 / 70.08–89.44), κ 0.942. The 942 cross-system disagreement tokens adjudicated
  system-blind (`m5_disagreement_resolution.csv`). Reported in the paper §5 under its own label;
  never pooled with M1–M3; the human two-reader check stays planned.
- **Phase 3 v0 — attributed punch list** (`galen-density-map/outputs/phase3/`,
  `pipeline/11_phase3_attribution.py`, spec `phase3_v0_spec.md`): for each of the 1,433 punch-list
  lemmas, the full attested concordance, Kühn loci, the Perseus LSJ entry text, the
  medical-tradition footprint by TLG author (Hippocrates, Dioscorides, Oribasius, Aetius, Paulus,
  Aretaeus) from the same-model reference corpus, and the machine QC flags. Attribution only: no
  glosses, no adjudication.
- **MT-2026 consistency probe** (`galen-density-map/data/qc/mt2026/`, `pipeline/mt2026/`, spec
  `mt2026_consistency_probe_spec.md`, pre-registered before stage 2 ran): two blind translators
  (two 2026 models) on 40 density-stratified passages from *De temperamentis* and *De
  compositione medicamentorum per genera*; term-rendering disagreement on 153 punch-list targets
  vs 153 matched controls, passage-level correlation with punch-list density. **Negative result, reported:** punch-list
  targets 10.46% disagreement vs controls 9.80% (difference 0.65 points, 95% CI −6.1 to +7.4);
  Spearman ρ 0.12 at passage level. Renderings wobble on sense-loaded ordinary words and on
  unit/preparation conventions, not on the rare technical lexicon. `mt2026_summary.json`,
  `mt2026_result.md`, `term_disagreements.csv`.
- **T0 — Open Greek sensitivity check** (`galen-density-map/outputs/t0/`, `pipeline/t0_opengreek_sensitivity.py`): keyness recomputed with the Dilemma lemmatizer on both sides against the 61M-token Open Greek reference and its 19M First1K subset. Reference size barely moves the map (ρ 0.946); the lemmatizer does: 899 of 1,433 punch-list lemmas are not Dilemma headwords, 690 of the 734 `absent`-tier rows. The `absent` tier is re-labelled artifact-suspect in this version.
- `ROADMAP.md`: the standing list the project now works from.

### Changed
- `paper/main.tex`: §5 gains the machine-adjudicated paragraph; Limitations gains its caveat.
- `h3_qc_protocol.md`, `galen-density-map/data/qc/h3m/METHODS.md`: M5 status and pins.

- **Absent-tier headword map and blind reader pass** (stages 12/12b/12c, `outputs/phase3/README_headword_map.md`): Dilemma re-lemmatizes 85.1% of the 734 `absent` punch lemmas to LSJ headwords; two blind model readers call 83.4% / 83.8% artifacts (κ 0.881, all controls caught); 108 consensus real headwords without a Perseus-LSJ entry. Report only; v3.0 carries classes, headwords and verdicts as attributed columns.
- **Audit kit v0.2** (`audit-kit/`): live odyCy, Stanza ×2 and Dilemma; Greek-only alignment; article-convention-neutral figures beside strict; first cross-system LSJ-gold table (Dilemma 95.2% vs neural ~60%).
- **punch_list_v3.csv** (stage 13): the 1,433 rows re-tiered from the headword map and the reader pass (thin 615, thin_contested 84, artifact_suspect 602, real_no_perseus_lsj 108, real_contested 24) with attributed headwords; `real_headwords_no_perseus_lsj.csv`.
- **Audit kit v0.2.x**: Stoicheia adapter (live), GreTa adapter (unavailable with reason), `batches` command, Dilemma memoisation.
- **Constrained-terminology demonstration** (plan §10, pre-registered; `data/qc/mt2026/constrained/`): LSJ-first-gloss glossary obeyed 100% by both translators, term disagreement 23% → 3.8%, other targets unchanged, two blind judges preferred the no-glossary translation in 73–78% of decided pairs. Negative result, reported: a glossary needs a scholar's equivalents, not dictionary definitions.
- **Polysemy probe** (ROADMAP 9, pre-registered; `data/qc/mt2026/polysemy/`): three model families × two runs over 310 targets; polysemy_risk is *not* less stable than genuinely_hard (all differences point the other way, none significant); uncertainty flags track the medical-only class. Negative result, reported; the paper's polysemy sentence is withdrawn.
- **LSJ-Gold v0.3.1** (`galen-density-map/data/qc/lsjgold/`, `pipeline/lsjgold/`, spec `lsj_gold_benchmark_spec.md`, release folder `release/lsj-gold-0.1/`, CC BY 4.0): a benchmark of lemmatizer accuracy on the dictionary-cited stratum of Ancient Greek. Every Perseus-LSJ citation of a held work (First1KGreek editions plus 257 Perseus editions, 5.1M tokens) is relocated into the text and validated by Morpheus or by LSJ's quoted form: **93,926 loci over 54 authors** (Homer 20,329, Aeschylus 7,776, Herodotus 7,627, Plato 7,590, Euripides 7,284, Sophocles 6,694, Aristophanes 5,974, Xenophon 5,934, Thucydides 5,155, Demosthenes 3,530, Hippocrates 2,654 …), each row carrying its provenance. Dilemma matches the headword 90.1% [87.6–88.0] accent-blind (Hippocrates 94.9; the Hellenistic and late epic poets lowest: Oppian 77.4, Apollonius Rhodius 79.9, Nonnus 81.9); odyCy 76.6 on the 63,679 loci its caches cover (Homer 76.5, Herodotus 82.3, Sophocles 82.6, Hippocrates 61.7). Relocation checked blind twice: 60/60 random and 20/20 controls on the v0 loci (`validation/`); on the enlarged set 57/60 and 56/60 with both control gates passed (`validation_v03/`), the three rejected loci exposing a quoted-form weakness that became rule v0.3.1 (a quoted form must share the headword's first letters; 2,536 loci dropped, Dilemma 87.8 → 90.1); the loci are the same 93,926 for every system, so the rows are directly comparable; the aligner was rebuilt the same day (Laws 4% → 98%, Herodotus 18% → 99.6%, Strabo 4% → 97%, Euripides 56% → 99%; `align_check.py`). Stanza 1.14 scored on 90,452 loci with caches built on the project's token stream: Perseus model 79.6% [79.3–79.8], PROIEL 72.0% [71.7–72.3]; by how often LSJ cites the headword, once-cited loci fall to 83.8% (Dilemma), 53.3% (Stanza-Perseus), 52.6% (odyCy), 50.8% (Stanza-PROIEL) against 90.7 / 82.5 / 78.0 / 74.5 on headwords cited six or more times. Stoicheia (2026 diffusion tagger-parser) scored on 36,542 loci with caches built the same way: 87.6% [87.2–87.9] (Aeschylus 93.1, Sophocles 94.4, Plato 89.8, Homer 88.4, Herodotus 84.7, Hippocrates 78.3; once-cited headwords 75.0): the first neural system level with the lexicon-first one on tragedy and epic, 5 points behind on Herodotus and 16 on medical prose. Open, reported: Stoicheia on the remaining 57,000 loci (about 14 hours of CPU).
- **LSJ-Gold leaderboard** (`docs/lsj-gold/`, `pipeline/lsjgold/leaderboard.py`): a standing page and JSON regenerated by one command; every row carries N and a Wilson 95% interval; a version is the gold file's row count and date and never changes inside itself.
- **Audit kit 0.3.0** (`audit-kit/`, MIT): `greek-lemma-audit lsjgold --system-cache DIR` scores any system's token caches on LSJ-Gold with the gold CSV shipped inside the wheel; Stoicheia adapter, `batches`, `papyri-scan` and `--papyri-normalise` (Leiden-bracket clean-up: on Philodemus 13–15% of tokens carry brackets, alignment loss 15% → 4%, one odyCy lemma in five changes).
- **Fifty-author convention table** (`outputs/t1/`): across 50 First1K authors 71% of odyCy–Dilemma disagreement is the article convention; the 11.6% "other" is the real queue. `RECOMMENDATIONS.md`: which lemmatizer for which author, by a stated rule applied mechanically (Dilemma 40, odyCy 7, either 5, insufficient data 14).
- **Term Explorer** (`docs/galen-terms/`, `docs/terms/<tlg>/`): a static page per author (Galen; Diophantus, Philoponus, Philodemus from the T3 term maps): keyness, LSJ tier, Dilemma headword, punch/v3 label, contexts, loci. Built from existing outputs only; no glosses.
- **T3 per-author term maps** (`outputs/t3/`) and **T4 papyrological audit** (`outputs/t4/`, Philodemus).

## [2.0.0] — 2026-08-29

### Added — Phase 2: terminology density map, four-way classification, punch list, preprint
- `galen-density-map/`: the full config-driven pipeline (stages 01–10: fetch, extract,
  lemmatize, frequency, keyness, LSJ cross-reference, punch list, QC, four-way
  classification, accuracy sampling), with library versions and the odyCy model
  (`grc_odycy_joint_trf` 0.7.0) pinned.
- Deliverables under `galen-density-map/outputs/`: `punch_list.csv` (1,433 thin-gloss
  candidate terms with attested contexts), `four_way_classification.csv` (12,538 lemmas along
  medical × disjoint-non-medical axes), keyness scores, per-corpus lemma frequencies, audited
  exclusion logs, and `qc_summary.json`. The 60MB regenerable reference lemma-frequency JSON
  is attached to the v2.0 GitHub release (gzipped) rather than tracked in git.
- **Machine-bounded lemmatizer accuracy** (`galen-density-map/data/qc/h3m/` + pipeline
  `h3m/`): Morpheus admissibility floor (89.51% of analyzable medical tokens), Stanza
  cross-system agreement (82.89% pairwise / 94.17% vs-consensus), and a 1,850-item gold
  standard mined from LSJ's own Galen citations (62.32% accent-blind / 53.95% strict on the
  rare stratum, with a full mismatch taxonomy). Methods and per-measurement caveats in
  `h3m/METHODS.md`; the human spot-check design is summarized in `h3m/PROTOCOL_NOTE.md`.
- `paper/`: the Phase 2 preprint (ACL-style XeLaTeX, `main.pdf`, 6 pp) and `references.bib`.

### Known limitations (stated, not hidden)
- Lemmatizer error is **reported, not patched**: fragmentation, consistently-wrong irregular
  lemmas, and rare-stratum degradation (62.32% on LSJ-cited loci) are documented and carried
  into the paper's limitations; no Greek lexical judgment is applied by machine.
- The four-way `polysemy_risk` quadrant is a candidate difficulty class, not a confirmed one;
  whether it degrades MT is explicitly open (paper §6).
- Phase 1 census caveats below still apply.

## [1.0.0] — 2026-07-25

### Added — Phase 1: First1KGreek digital-coverage census of Galen
- `phase1/galen_ogl_census.csv` and `.json`: a structured inventory of every Galen
  (TLG `tlg0057`) edition digitized in machine-readable Greek by OpenGreekAndLatin /
  First1KGreek — **103 editions across 97 distinct works**, ~2.4M words of Greek.
- Nine fields per edition: `tlg_number`, `edition_suffix`, `urn`, `title`, `languages`,
  `wordcount`, `kuhn_volume_approx`, `category`, `scaife_url`.
- `phase1/README_phase1_census.md` — schema, result (green-light gate for Phase 2), and caveats.
- `SOURCES.md` — per-field provenance.
- Packaging: `LICENSE` (MIT, code), CC-BY-4.0 for data products, `CITATION.cff`.

### Known limitations (stated, not hidden)
- `kuhn_volume_approx` is an unverified best-effort mapping — not for scholarly citation until
  checked against a proper concordance.
- `category` is an author-assigned filtering bucket, not a citable taxonomy.
- Greek only; no Arabic/Syriac witnesses, no translation/authenticity/critical-edition status.
- Scope is *digital availability*, not the full plan-§8 corpus census.

### Notes
- Phase 2 (terminology density map) is in development on a separate branch and is **not** part
  of this release; its punch list is a draft with a measured-error caveat pending a
  Greek-literate lemmatizer spot-check.
