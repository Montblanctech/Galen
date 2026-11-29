# Composition of Drugs by Place: check (c) judge draw, note written before any model call

**Date:** 2026-11-28, committed with the prep, before the first back-translation or judge call of these checks.

## The draw
- Judge v0.3 (`firstdrafts_v03_judge_note.md`), as Simple Drugs 1-5 and 6-11: `checks.py build-judge --work comp-sec-locos
  --anchors v03 --seed 20261130`.
- **Seed 20261130**, chosen now and not changed afterwards. It is a new seed: 20261109 (Simple Drugs 1-5 first run and the
  v0.2 works), 20261111 (the v0.3 re-judging), 20261127 (Simple Drugs 1-5 repair run), 20261128 (Simple Drugs 6-11 first
  run) and 20261129 (Simple Drugs 6-11 repair run) are not reused.
- 15,166 items (15,146 real + 10 anchors + 10 plants), 1,517 groups of ten. Rendering A has 989 units (the refused unit
  K12.422-12.423 has no A rendering), B 990.
- Key outside the repository until every item is scored; then it is copied into this folder as
  `judge_key_PUBLISHED_AFTER_SCORING.csv` by `checks.py score`.

## Unchanged from Simple Drugs 1-5 and 6-11
Prompt, model (`claude-sonnet-5-5`, effort high, cc backend), groups of ten, whole LSJ entries, one
re-ask of unanswered items, the gate (20/20: 10 anchors `in_range`, 10 plants `out_of_range`), the in-range share
threshold (>= 0.80), the out-of-range threshold (<= 2 items per unit), and the unit rule: a unit fails when it fails
two of (a)-(c) (n/a counts neither way). Back-translation (a) and term agreement (b) as in `checks.py` THRESHOLDS.
Back-translation output cap 16,000 tokens, as in 6-11; a unit whose answer overruns it and comes back cut is re-sent
alone with 32,000 (nothing else changed), as in 6-11, and recorded. Parsing: the first line given for an item counts
(`checks.answers_from_groups`); later self-corrections in the same answer are not counted.

## If the gate fails
Check (c) is reported as `judge_failed_gate` and plays no part in the verdicts. Run 1 is scored as is and moved whole to
`judge_v03_run1_seed20261130/`. A repair section is written in this note before any repair call, with a new seed fixed
there (the next unused one), nothing else changed; all items are judged again, and both runs are kept and reported, as in
Simple Drugs 6-11. Items answered twice within one group with
different verdicts are disclosed.

## Addendum (2026-11-28 17:05Z), written before any judge call: the retried A rendering of K12.422-12.423
- After the prep commit rendering A of K12.422-12.423 (refused by the batch API on 2026-11-27, category
  "cyber") was sent once more: same model `claude-fable-5-1`, same prompt (prompt_sha256 967765ea…95dd and term memory equal
  to the refused row's), cc backend, 2026-11-28 15:03Z, `end_turn`. The row carries
  `retry_of: "api_batch refusal 2026-11-27"`; it replaces the refused row in `renderings_fable-5-1.jsonl` for the checks,
  and the refused row (an empty answer) is not kept in this folder. A now has 990 units.
- The draw is NOT rebuilt (rebuilding with seed 20261130 on the new term table would renumber, re-shuffle and regroup every
  item, i.e. a new draw). Instead the unit's 8 real A items are appended, built exactly as `cmd_build_judge` builds real
  items (same fields, same `judge_user` text, same system prompt): items **J15167-J15174** (term-table order, targets 6, 14,
  16, 30, 44, 64, 77, 91), one extra group **G01518** of 8 items, key rows appended to the key file outside the repository.
  The 15,166 items, the 1,517 groups, the 10 anchors, the 10 plants, the shuffle and every existing key row are unchanged
  byte for byte; the gate is the same 20 controls. Totals now 15,174 items (15,154 real), 1,518 groups.
- Known limit: G01518 holds items of one unit only (all other groups mix units); it is judged and scored under the same
  rules, and its 8 items can be read apart from the rest by item id.
- Also rebuilt with the retried row (deterministic, no model call): align.py (alignment changes for this unit only; in
  term_table.csv only this unit's 8 rows gain A columns, plus `memory_consistent_A` = y on K12.438-12.439:11 and
  K13.182:52, whose term memory came from this unit), fidelity A and names A (fidelity: the unit's old "numbers: missing"
  flag, raised by the empty English, goes; no new flag; names unchanged), and `bt_requests_A.jsonl` (990 requests).
  Back-translation A of the unit is sent with the other A units by the driver.

## Result (seed 20261130, scored 2026-11-29, after all calls)
- Gate: **20/20 passed** (10 anchors in range, 10 plants out of range) on the first draw, so check (c) counts in the
  verdicts and no repair draw was needed. The key is published as `judge_key_PUBLISHED_AFTER_SCORING.csv` (15,174 rows,
  the 8 addendum rows included).
- Unit verdicts with (a)+(b)+(c): **957 pass, 33 fail, 0 insufficient** (990 units).
- (c) units: 931 pass / 58 fail, 94.1% [92.49-95.44] (1 n/a: K12.804, no judged item). Items in range: A 7192/7577,
  94.9% [94.40-95.39] (293 out, 92 unsure); B 7196/7577, 95.0% [94.46-95.44] (281 out, 100 unsure).
- The retried unit K12.422-12.423 (addendum): (a) pass, (b) 3/8 fail, (c) 12/16 in range, 4 out, fail; unit verdict fail.
- Failing units: K12.385-12.386, 12.387-12.388, 12.413, 12.422-12.423, 12.435-12.436, 12.500-12.501, 12.533-12.534,
  12.587-12.588, 12.637-12.638, 12.647-12.648, 12.661, 12.664-12.665, 12.796-12.797, 12.846, 12.865-12.866,
  12.867-12.868, 12.881-12.882, 12.903-12.904, 12.933-12.934, 12.943-12.944, 12.968-12.969, 12.969-12.970,
  12.970-12.971, 12.973-12.974, 12.990-12.991, K13.6-13.7, 13.40-13.41, 13.167-13.168, 13.190-13.191, 13.219-13.220,
  13.226-13.227, 13.339-13.340, 13.340-13.341. Checks failed: (a)+(b) 18, (b)+(c) 13, (a)+(c) 1, all three 1.
- Items answered twice in one group: 23; two with different verdicts, both real items of rendering A, neither a control:
  J01857 (group G00972, unit K12.504-12.505) and J14087 (group G00175, unit K13.293-13.294), each first out_of_range,
  then in_range. The first line counts (`checks.answers_from_groups`, the rule of every earlier run); both units pass
  either way.
- Calls: 1,518 groups + 1 re-ask (7 items left out of one group's answer), claude-sonnet-5-5, cc backend,
  2026-11-29 08:16Z-11:16Z; every call `end_turn`.
