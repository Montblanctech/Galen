# Galen Corpus Infrastructure: Galen First Drafts, Census, Terminology Density Map and Lemmatizer Benchmarks

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.21561962.svg)](https://doi.org/10.5281/zenodo.21561962)

**Galen in English: machine first drafts.** Thirteen works of Galen with no complete published English translation by a scholar that we know of, published as machine first drafts by William Pepperman: unverified, with the Greek, two renderings, a term table, and the failed units and the units in doubt (both models unsure of the same word) marked on every page. Several of them also have an unreviewed machine translation into English at Source Library (sourcelibrary.org), posted during 2026; each work's page says which. [Read them on the project site](https://galenreader.com/first-drafts/), and see [what the drafts say](https://galenreader.com/findings/): 678 items (people, lost books, recipes, cases) found in them, each linked to its passage.

- [*Against Lycus*](https://galenreader.com/first-drafts/adversus-lycum/) (Adversus Lycum)
- [*On the Composition of Drugs by Kind*](https://galenreader.com/first-drafts/comp-per-genera/) (De compositione medicamentorum per genera)
- [*On Leeches, Revulsion, Cupping, Incision and Scarification*](https://galenreader.com/first-drafts/hirudinibus/) (De hirudinibus, revulsione, cucurbitula, incisione et scarificatione)
- [*Whom to Purge, with Which Cathartic Drugs, and When*](https://galenreader.com/first-drafts/quos-quibus/) (Quos quibus catharticis medicamentis et quando purgare oporteat)
- [*On the Power of Purgative Drugs*](https://galenreader.com/first-drafts/purgantium-facultate/) (De purgantium medicamentorum facultate)
- [*On the Periods of the Whole Disease*](https://galenreader.com/first-drafts/morbi-temporibus/) (De totius morbi temporibus)
- [*Commentary on Hippocrates' (or Polybus') Regimen in Health for Private Persons*](https://galenreader.com/first-drafts/in-hipp-salubri/) (In Hippocratis vel Polybi opus De salubri victus ratione privatorum commentarius)
- [*On the Shoulder Dislocated in Ways Hippocrates Did Not See*](https://galenreader.com/first-drafts/de-humero/) (De humero iis modis prolapso quos Hippocrates non vidit)
- [*On Difficulty of Breathing*](https://galenreader.com/first-drafts/difficultate-respirationis/) (De difficultate respirationis)

Listed apart on the site, made the same way but not counted among the thirteen: [*On the Mixtures and Powers of Simple Drugs*](https://galenreader.com/first-drafts/simpl-med/), [*On the Composition of Drugs by Place*](https://galenreader.com/first-drafts/comp-sec-locos/), [*On Antidotes*](https://galenreader.com/first-drafts/de-antidotis/) and [*On Theriac to Piso*](https://galenreader.com/first-drafts/theriac-pisonem/) (attributed to Galen; authorship disputed). The site, [galenreader.com](https://galenreader.com/), counts all seventeen together: 561,867 words of Greek in 3,924 passages. Its home page also announces *The Galen Reader*, the five drug works set as four printed volumes (paperback, hardcover and Kindle), forthcoming: the same drafts, credited "translated with machine assistance; edited by William Pepperman" and marked on the title page as unchecked machine translations.

Reproducible infrastructure for making the Galenic corpus without scholarly English translation legible as a problem for
translators and machine-translation research. Two phases, released together as of v2.0:

- **Phase 1 — Digital-coverage census**: a structured, machine-readable census of the Galenic
  Greek corpus as digitized in Open Greek and Latin's **First1KGreek**: **103 editions across 97
  distinct works** (~2.4M words of Greek), with CTS URNs, word counts, working subject
  categories, and reader links.
- **Phase 2 — Terminology density map**: a config-driven pipeline (extraction → odyCy
  lemmatization → log-likelihood keyness against a 19.7M-token non-Galen reference → LSJ
  cross-reference) producing a **four-way classification** of candidate-hard vocabulary along
  two frequency axes (medical Galen × Galen's own disjoint non-medical works) and a prioritized
  **punch list of 1,433 thin-gloss candidate terms**. Motivated by Zainaldin et al.'s finding
  that terminology rarity predicts MT failure on Galen (r = −.97): this maps *which* vocabulary,
  per lemma, corpus-wide.

The preprint describing Phase 2 is in [`paper/`](paper/) (`main.pdf`).

**v3.0 (2026-11-07) — Phase 3 v0 and the LSJ-Gold benchmark.** The punch list is re-tiered from
a headword map and a blind reader pass (`outputs/phase3/punch_list_v3.csv`: thin 615,
thin_contested 84, artifact_suspect 602, real_no_perseus_lsj 108, real_contested 24); two
pre-registered probes report negative results (an LSJ-first-gloss glossary makes translations
worse; polysemy does not predict instability); and the project ships **LSJ-Gold**, a benchmark of
lemmatizer accuracy on the words the dictionary itself cites: **70,033 relocated loci over 54
authors** (1.0, the stable release), CC BY 4.0, with a [standing leaderboard](docs/lsj-gold/index.html) and a pip-installable
[audit kit](audit-kit/) (`greek-lemma-audit lsjgold`) so any system can be scored the same way.
Stoicheia, a 2026 diffusion tagger, matches the lexicographer's headword 93.1% of the time and Dilemma (lexicon-first) 93.0%, a tie;
Stanza-Perseus 85.1%, odyCy 82.8% and Stanza-PROIEL 79.9%, the four neural systems on the same 67,479 loci
(Stoicheia is above Dilemma on Homer 95.5, Aeschylus 94.5 and Sophocles 97.1; just below on Plato and Herodotus; well below on
Hippocrates, 79.6 to 96.1). On headwords LSJ cites only once: Dilemma 92.9%, Stoicheia 79.0%, the treebank-trained systems 60%.
0.1.1 corrects 0.1 (93,926 loci), which also counted a token matching any word of a phrase LSJ quotes; 0.1.2 counts a repeated locus once and reads the weakest loci; 1.0, the stable release, reads every locus with a reason for doubt (3,249 in two rounds, blind, salted, a third reader deciding splits), samples the rest and states its residual error (about 0.6%), and is frozen. See [`release/lsj-gold-1.0/README.md`](release/lsj-gold-1.0/README.md). Details: [`CHANGELOG.md`](CHANGELOG.md), [`galen-density-map/data/qc/lsjgold/README.md`](galen-density-map/data/qc/lsjgold/README.md).

**LS-Gold 1.0 (2026-11-11, stable) — the Latin twin of LSJ-Gold.** The words Lewis & Short (1879) cites for a headword, relocated into the Perseus canonical-latinLit editions and checked by two independent offline analysers (Collatinus and Whitaker's Words): **157,855 loci over 33 authors, 20,782 headwords**, CC BY-SA 4.0 (L&S's licence), with a [leaderboard](docs/ls-gold/index.html) built the same way as the Greek one. Every locus with a reason for doubt was read blind by two readers and a third deciding splits (5,098 loci in two rounds); 744 wrong golds were dropped, the rest sampled (residual about 0.3%), and the set is frozen ([`release/ls-gold-1.0/README.md`](release/ls-gold-1.0/README.md)). LatinCy 85.3%, CLTK 84.4%, Stanza la-proiel 75.9%, la-perseus 65.8%, la-ittb 65.6%, la-llct 44.6%, all on the same loci; on headwords L&S cites once the neural systems lose 15–25 points and the lexicon-backed ones do not, the same shape as the Greek table. Details: [`galen-density-map/data/qc/lsgold/README.md`](galen-density-map/data/qc/lsgold/README.md).

## Contents

| Path | What |
|---|---|
| [`phase1/galen_ogl_census.csv`](phase1/galen_ogl_census.csv) | The census — flat table, one row per edition |
| [`phase1/galen_ogl_census.json`](phase1/galen_ogl_census.json) | Same data plus a summary block, for programmatic use |
| [`phase1/README_phase1_census.md`](phase1/README_phase1_census.md) | Census schema, results, and caveats |
| [`galen-density-map/pipeline/`](galen-density-map/pipeline/) | The Phase 2 pipeline, stages 01–10 plus the `h3m/` accuracy-validation suite |
| [`galen-density-map/outputs/punch_list.csv`](galen-density-map/outputs/punch_list.csv) | The 1,433-term punch list (lemma, frequencies, keyness, LSJ tier, attested contexts) |
| [`galen-density-map/outputs/four_way_classification.csv`](galen-density-map/outputs/four_way_classification.csv) | Four-way classification of 12,538 lemmas |
| [`galen-density-map/outputs/`](galen-density-map/outputs/) | Keyness scores, per-corpus lemma frequencies, audited exclusion logs, QC summary |
| [`galen-density-map/data/qc/`](galen-density-map/data/qc/) | QC artifacts, incl. `h3m/` machine-bounded lemmatizer-accuracy measurements + METHODS |
| [`galen-density-map/outputs/phase3/`](galen-density-map/outputs/phase3/) | Phase 3 v0: attributed punch list, headword map, blind reader pass, `punch_list_v3.csv` |
| [`galen-density-map/data/qc/lsjgold/`](galen-density-map/data/qc/lsjgold/) | **LSJ-Gold**: the benchmark (`lsj_gold_v1_0.csv`, 70,033 loci; earlier versions beside it; 0.1 `lsj_gold_v0.csv`, 93,926), scores, validation and reading sheets, README |
| [`release/lsj-gold-1.0/`](release/lsj-gold-1.0/) | LSJ-Gold 1.0, the stable release (CSV, schema, scores, leaderboard JSON, reading ledger, residual error, dropped rows, CC BY 4.0, checksums); [`0.1.2`](release/lsj-gold-0.1.2/), [`0.1.1`](release/lsj-gold-0.1.1/) and [`0.1`](release/lsj-gold-0.1/) are kept as published |
| [`docs/lsj-gold/`](docs/lsj-gold/) | The leaderboard page and JSON (GitHub Pages) |
| [`galen-density-map/data/qc/lsgold/`](galen-density-map/data/qc/lsgold/) | **LS-Gold**: the Latin twin (`ls_gold_v1_0.csv`, 157,855 Lewis & Short loci over 33 authors; v0 `ls_gold_v0.csv` beside it), scores, reading ledger (`grind/`), README; release folder [`release/ls-gold-1.0/`](release/ls-gold-1.0/) |
| [`galen-density-map/pipeline/lsgold/`](galen-density-map/pipeline/lsgold/) | The LS-Gold pipeline: fetch and tokenize the Perseus Latin editions, relocate, two-oracle validation, score, leaderboard |
| [`docs/ls-gold/`](docs/ls-gold/) | The Latin leaderboard page and JSON (GitHub Pages) |
| [`docs/first-drafts/`](docs/first-drafts/) | **Galen First Drafts**: machine English first drafts of thirteen works with no complete published English translation by a scholar known to us (Source Library's unreviewed machine English of 2026 is named per work), unverified, with the Greek, two renderings, term table and check marks; the [drafts index](docs/first-drafts/index.html) lists every work (author William Pepperman) |
| [`galen-density-map/pipeline/firstdrafts/`](galen-density-map/pipeline/firstdrafts/) | The First Drafts pipeline (units, renderings, alignment, term table, three pre-registered checks, page) and its spec; since 2026-11-12 driven by a work config, so it runs on any Greek or Latin text with a TEI edition and a lexicon ([RECIPE.md](galen-density-map/pipeline/firstdrafts/RECIPE.md)) |
| [`docs/method/`](docs/method/) | **The method on other texts**: tests of the pipeline on texts that already have a human English translation, scored against it; first, Vitruvius, *On Architecture* book 3 (Latin), against Morgan 1914. Not new translations, and not counted among the First Drafts works |
| [`docs/first-drafts/terms/`](docs/first-drafts/terms/) | **The term index**: every key term across the thirteen drafts, how each rendering gave it, where the renderings differ between works, with links to the passages |
| [`docs/tools/autocorrect/`](docs/tools/autocorrect/) | **Ancient Greek autocorrect**: word division and misreading flags for papyrus readings, in the browser; a plausibility check from word counts, not an edition |
| [`mcp/`](mcp/) | **An MCP server**: lets an AI assistant query the drafts, the term index and LSJ-Gold / LS-Gold directly; runs on your own machine (`uvx --from "git+https://github.com/Montblanctech/Galen#subdirectory=mcp" galen-mcp`) |
| [`galen-density-map/outputs/review_sheets/`](galen-density-map/outputs/review_sheets/) | **Review worksheets**: printable sheets for a scholar's half-hour read of each draft, and a scorer for returned sheets |
| [`phase1/README_translation_status.md`](phase1/README_translation_status.md) | Translation status of every census work (english / other modern / partial / none), with sources |
| [`audit-kit/`](audit-kit/) | `greek-lemma-audit`: Morpheus floor, cross-system agreement, LSJ gold, blind sheets, `lsjgold` scoring (MIT, on PyPI) |
| [`galen-density-map/outputs/t1/`](galen-density-map/outputs/t1/) | Fifty-author convention table and per-author lemmatizer recommendations |
| [`docs/terms/`](docs/terms/) | Term Explorer pages (Galen and three further authors) |
| [`galen-density-map/data/qc/mt2026/`](galen-density-map/data/qc/mt2026/) | MT-2026 probes: consistency, constrained terminology, polysemy (all pre-registered, all reported) |
| [`paper/main.pdf`](paper/main.pdf) | The Phase 2 preprint (ACL-style, XeLaTeX) |
| [`SOURCES.md`](SOURCES.md) | Per-field provenance |
| [`CHANGELOG.md`](CHANGELOG.md) | Version history |

## Lemmatizer accuracy (measured, not assumed)

Every frequency inherits odyCy's error rate, so we bound it three ways (details:
[`galen-density-map/data/qc/h3m/METHODS.md`](galen-density-map/data/qc/h3m/METHODS.md), paper §5):
**89.5%** of analyzable medical tokens carry a Morpheus-admissible lemma (rule-based floor);
cross-system agreement with Stanza is 82.9% pairwise / 94.2% vs-consensus (optimistic, shared
treebanks); on **1,850** gold loci mined from LSJ's own Galen citations, odyCy matches the
lexicographer's headword **62.3%** accent-blind — a rare-stratum accuracy that independently
confirms the rarity→failure pattern. Error is **reported, never patched**. v3.0 adds a fourth bound, **M5**, two blind model readers on the salted
human protocol (83.3% / 81.7%, κ 0.94), and widens the gold to **LSJ-Gold** across 54 authors, where
(in 1.0) the lexicon-first Dilemma and the 2026 Stoicheia tagger are level at 93.0–93.1%, followed by Stanza-Perseus 85.1%, odyCy 82.8% (63.2% on Hippocrates) and Stanza-PROIEL 79.9%. Across 50 First1K
authors, 71% of odyCy–Dilemma disagreement is the article convention (`outputs/t1/`).

## Reproducibility

Model (`grc_odycy_joint_trf` 0.7.0), spaCy, and all dependencies are pinned
([`galen-density-map/requirements.txt`](galen-density-map/requirements.txt)); every stage is
config-driven ([`config.yaml`](galen-density-map/config.yaml)) and independently re-runnable.
Large regenerable intermediates (raw TEI, lemmatized JSONL, the 60MB reference lemma-frequency
JSON) are not in git; the reference frequencies are attached to the [v2.0 GitHub release](https://github.com/Montblanctech/Galen/releases/tag/v2.0)
(`lemma_frequency_reference.json.gz`), and everything else regenerates from the pipeline.

## Scope

Phase 1 is a **digital-availability census** — what Greek text is digitized, and where. It does
not carry translation status, authenticity classification, non-Greek (Arabic/Syriac) witnesses,
or critical-edition status. Two fields — `kuhn_volume_approx` and `category` — are
approximate/author-assigned; read the caveats in the [census README](phase1/README_phase1_census.md)
before citing them. Phase 2 is **compile-and-attribute infrastructure**: it makes no translation
and adjudicates no Greek word's meaning; contested judgments are surfaced for specialists, with
fields left blank for a future community-compiled Phase 3.

## Citing

Cite the concept DOI (always resolves to the latest version):
[doi:10.5281/zenodo.21561962](https://doi.org/10.5281/zenodo.21561962); this version (3.5.0, 2026-11-14) is [doi:10.5281/zenodo.24217217](https://doi.org/10.5281/zenodo.24217217).
See also [`CITATION.cff`](CITATION.cff) — GitHub shows a "Cite this repository" button.

## License

- Data products: **CC-BY-4.0** (see [`LICENSE-DATA`](LICENSE-DATA))
- Code: **MIT** (see [`LICENSE`](LICENSE))
