# On Theriac, to Piso (De theriaca ad Pisonem): check (c) judge draw, note written before any model call

**Date:** 2026-11-28, committed with the prep, before the first back-translation or judge call of these checks.

## The draw
- Judge v0.3 (`firstdrafts_v03_judge_note.md`), as Simple Drugs 1-5 and 6-11 and Comp. by Place: `checks.py build-judge --work theriac-pisonem
  --anchors v03 --seed 20261202`.
- **Seed 20261202**, chosen now and not changed afterwards. It is a new seed: 20261109, 20261111, 20261127, 20261128,
  20261129 and 20261130 (earlier runs) are not reused, and 20261131 is left free for a Comp. by Place repair draw, which
  runs at the same time. On Antidotes takes 20261201, On Theriac, to Piso 20261202.
- 1,270 items (1,250 real + 10 anchors + 10 plants), 127 groups of ten. Both renderings have all 85 units.
- Key outside the repository until every item is scored; then it is copied into this folder as
  `judge_key_PUBLISHED_AFTER_SCORING.csv` by `checks.py score`.

## Unchanged from Simple Drugs 1-5, 6-11 and Comp. by Place
Prompt, model (`claude-sonnet-5-5`, effort high, cc backend), groups of ten, whole LSJ entries, one
re-ask of unanswered items, the gate (20/20: 10 anchors `in_range`, 10 plants `out_of_range`), the in-range share
threshold (>= 0.80), the out-of-range threshold (<= 2 items per unit), and the unit rule: a unit fails when it fails
two of (a)-(c) (n/a counts neither way). Back-translation (a) and term agreement (b) as in `checks.py` THRESHOLDS.
Back-translation output cap 16,000 tokens; a unit whose answer overruns it and comes back cut is re-sent alone with
32,000 (nothing else changed) and recorded. Parsing: the first line given for an item counts
(`checks.answers_from_groups`); later self-corrections in the same answer are not counted.

The alignment these checks read is the one rebuilt in this branch with the recipe-list path (11/16 fix), before any call.

## If the gate fails
Check (c) is reported as `judge_failed_gate` and plays no part in the verdicts. Run 1 is scored as is and moved whole to
`judge_v03_run1_seed20261202/`. One repair draw follows with the seed fixed here and now, **20261212**, nothing else
changed; all items are judged again, and both runs are kept and reported. Items answered twice within one group with
different verdicts are disclosed. There is no second repair draw.

## First run result (seed 20261202, scored 2026-11-28 23:15Z)
**Gate 19/20, failed.** The miss: plant J01266 (unit K14.246-247, target 135, ἡδύσματος, lemma ἥδυσμα "relish,
seasoning, sauce"; planted English "points", taken from K14.244-245 target 10), group G00009. The judge's line:
`in_range`, note "relish/seasoning; 'points' is a poor gloss but the context is seasoning, not other senses." It gave no
correction later in the answer. By the rule above check (c) is `judge_failed_gate` and the verdicts rest on (a) and (b):
61 pass, 21 mixed, 3 fail (K14.247-248, K14.257-258, K14.284-285). (a) 75/85 pass, 88.2%; (b) 68/85, 80.0%; term-level
agreement 528/646, 81.7%. Items in range, exploratory: A 611/625 (12 out, 2 unsure), B 606/625 (19 out).
No item was answered twice within one group. All its files are in `judge_v03_run1_seed20261202/` (with its
`checks.json` and its published key); nothing in it is changed.

## Repair run, written before any repair call
- Only the draw changes: `checks.py build-judge --work theriac-pisonem --anchors v03 --seed 20261212` (new anchors, new
  plants, new shuffle and grouping). **Seed 20261212**, fixed above before the first run and not changed; not used by any
  earlier run. Key outside the repository until scored.
- All 1,270 items are judged again, so gate and items come from the same run.
- Unchanged: prompt, model, effort, backend, groups of ten, whole LSJ entries, re-ask, the gate (20/20), the thresholds,
  the unit rule and the parsing rule (the first line given for an item counts).
- Known limit: a second draw after a failed gate raises the chance of passing by chance alone. The first run stays on
  record beside this one, and this run is reported under its own label ("repair run"). If its gate fails as well, (c)
  stays unused and both failures are reported. There is no third draw.

## Result of the repair run (seed 20261212, scored 2026-11-28 23:30Z, after all calls)
- Gate: **20/20 passed** (10 anchors in range, 10 plants out of range). Check (c) therefore counts in the verdicts of this
  run. The first run (seed 20261202, gate 19/20 failed) stays on record unchanged in `judge_v03_run1_seed20261202/`.
- Unit verdicts with (a)+(b)+(c): **81 pass, 4 fail**. First run, (a)+(b) only: 61 pass, 21 mixed, 3 fail.
- (c) units: 81 pass / 3 fail, 96.4% [90.02-98.78] (1 n/a, K14.210). Items in range: A 605/625 (17 out, 3 unsure);
  B 605/625 (17 out, 3 unsure). First run, exploratory: A 611/625, B 606/625.
- Failing units: K14.212-213 (b, c), K14.247-248 (a, b), K14.257-258 (a, b), K14.284-285 (a, b, c).
- No item was answered twice within one group.
