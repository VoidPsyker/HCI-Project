# Viva prep: Emotion-adaptive navigation (Meridian Timepieces)

Built from the Phase 3 deck + speaker notes, the Phase 3a report, the experimental plan, `ASSUMPTIONS.md`,
`docs/short-pilot.md`, the analysis docs and the code. **Caveat:** the real 306-search CSVs are not in this repo
(`exports/` holds only the 8-session *synthetic* seed export), so I checked the report's tables for internal
consistency (all sums, totals and deck numbers match) but could not recompute them from raw data.

---

## 1. The 60-second version

- **Question:** does the best menu layout depend on how the shopper feels, and could a shop switch menus to suit?
- **Instrument:** fictional watch store, 72 watches, 4 departments / 12 subcategories. Six menus (A bar, B sidebar,
  C mega, D fractal tiles, E icon grid, F radial lattice) over the *same* catalogue; only structure changes.
- **Design:** within-subject. Four mood scenarios (happy / frustrated / confused / bored), each = short induction →
  self-report → 3 scored searches → self-report → 7 s neutral reset. 12 scored searches per person. Server assigns
  conditions from a fixed counterbalanced schedule.
- **Result:** 232/306 found (75.8%). Mega menu highest success (82.0%), icon grid fastest (9.5 s median). Preference
  did not follow performance. Final protocol 95% success. Mood × menu patterns are exploratory.
- **Contribution:** a framework (observe → understand → select → render at task boundary → evaluate) that adapts
  *structure*, asks the user first, and keeps undo. Not implemented as an automatic policy yet.

## 2. Numbers to have in your head

| Thing | Value |
|---|---|
| Participants | 60 took part; 18 (30%) finished; 28 contributed usable searches (18 + 10 partial) |
| Searches | 306 main (240 completers + 66 partial); 237 practice kept separate |
| Overall success | 232/306 = 75.8%; median successful time 10.5 s (IQR 7.1–16.4) |
| By menu (success) | A 77.4 · B 72.0 · **C 82.0** · D 68.6 · E 78.4 · F 76.5 |
| By menu (median s) | A 9.9 · B 12.4 · C 11.0 · D 9.8 · **E 9.5** · F 11.1 |
| Back actions / attempt | **C 0.48** · B 0.74 · A 1.02 · E 1.39 · D 2.22 · F 2.57 |
| Protocol versions | v4 6.7% (1/15) · v5 48.2% (40/83) · v6 87.5% (77/88) · v7 95.0% (114/120) |
| Difficulty | Easy 84.4% · Medium 74.5% · Hard 32.3% (hard only in 6 early participants) |
| Mood (pooled) | happy 57/72 = 79% (fastest, 8.4 s) · frustrated 50/72 = 69.4% · confused 67/93 = 72% · bored 58/69 = 84.1% |
| SUS | mean 65.6, median 62.5, range 30–100 (n = 18, one last-used menu each) |
| NASA-TLX | mean 52.3; mental demand 61.4 highest; performance 40.0 lowest |
| Preference votes (18) | E 4 · F 4 · A 3 · D 3 · B 2 · C 1 · none 1 |
| Gaze | 75,338 samples, 19 people, 76.6% valid, linked to 213 main searches |
| Credibility (1–7) | happy 3.33 · frustrated 4.06 · confused 4.06 · bored 3.78 |

## 3. Weak spots: know these before they are asked

1. **No menu difference is statistically supported.** I ran a quick naive test on the report's counts (ignores
   repeated measures, so it is *generous*): χ² across the six menus = 3.15, df 5 (critical value 11.07), so p is
   well above .05. Wilson 95% CIs overlap almost entirely (C: 69–90%, D: 55–80%). C vs D, the extreme pair,
   Fisher p ≈ .17. The mood χ² = 5.3, df 3 (critical 7.81). Deck wording "Mega menu finds most" is a
   *descriptive* ranking, not a finding that C is better. Say that first, before they do.
2. **The mood × menu table is 24 cells of 10–18 searches.** Exploratory, and it already flipped between protocol
   versions (the report's own happy-scenario sensitivity table: A 8/12 pooled vs 3/4 final; C slowest in final).
3. **"Mood" is the assigned scenario, not measured affect.** Credibility ratings are mediocre (3.3–4.1 / 7).
   The code has a manipulation check (`manipulationCheckPassed`: SAM valence/arousal thresholds + the discrete
   item must agree), but the deck/report do not report how many inductions passed. Prepare to say what fraction
   worked, or admit it is not reported and why you called them "assigned scenarios".
4. **70% non-completion (42/60).** The report does not explain it. Have an answer: session length, induction
   burden, technical failure (webcam), or the early protocol versions being broken? Check the abort/stop reasons
   in your events export before the viva.
5. **Protocol improvement is confounded.** v4 → v7 changed task wording, timing, and task mix with different
   people. The slide already says "alongside, not proof of cause"; repeat that. Also v7 has only 10 people.
6. **Dropouts are not random.** Block orders put confused never last and frustrated never first, so partial
   sessions over-represent early blocks (note confused has 93 searches vs 69–72 for the others). Dropout may
   correlate with mood or menu.
7. **SUS is thin.** One last-used menu per completer: 1–6 forms per menu (C 2, D 2, E 2, F 1). D "fractal" scores
   93.8 SUS from two people yet has the lowest success. Do not read SUS by menu. Overall 65.6 is below the
   commonly cited ~68 average, so "usable but not great".
8. **Preference question has weak exposure.** Each menu was used about twice, so votes (n=18, range 1–4) are
   not strong evidence either way. The mega menu's 1 vote could be 18 people's noise.
9. **Gaze is only quality-checked, not analysed.** No calibration error, AOI geometry or fixations in the export;
   no pupil data. The 50 fps gate failed with webcam + menu animation (43.6 fps; 30 fps with FaceMesh + Menu D).
   Gaze did **not** inform any menu conclusion, and you should say so.
10. **Research question 2 (predict mood from behaviour) is unanswered.** The decision tree trained on the early
    export: 36 usable rows, 3 participants, all labelled "mixed" → single-leaf tree = majority baseline. H5 is
    *not evaluable*. Say "unevaluated, here is what data it needs", not "it failed".
11. **Plan vs what was run.** Plan: 48–72 people, 24 trials, ~90 min, SUS per menu, 120 s trials, Latin/Williams
    squares. Run: ~15 min, 12 scored trials, SUS once, 60 s limit, custom 24-slot schedule. The reason for the
    cut is not written down in the repo, so settle your answer. All of it is logged in `ASSUMPTIONS.md` and `docs/short-pilot.md`; cite them.
12. **Sample-size claims.** The plan's power table (e.g. N = 48 gives 51% power for f = 0.10 on the 6×4
    interaction) means this pilot is *underpowered by design*; it tests the method.
13. **Participant counting.** Report says 60 participants, but exported events show 53 IDs, 49 with assignments,
    7 of the 60 not linked to events. They are disclosed; know the reconciliation story.
14. **Ethics.** README says ethics approval and validated induction clips are still open. If asked how you ran
    real participants, have the answer ready (course project, approval status, consent wording, withdrawal
    deletes all data). Do not guess here; check with your group.
15. **Deck slide 2 wording.** "Each was put in a happy, frustrated, confused or bored scenario" reads as
    between-subjects. It was within-subject: every participant did all four. Fix the sentence or say it aloud.
16. **Speaker-note claim "users should keep a say"** is a design inference from performance ≠ preference, not a
    tested result.

## 4. Likely questions and answers

### Design and method

**Why a watch store, why six menus?** Fictional brand removes prior-knowledge effects. Six structures cover common
patterns (bar, sidebar, mega) and the two literature-driven ones: fractal adaptive menus (Sahraoui et al.,
EICS '25) and the horizontal vs vertical eye-tracking paper (*Eyes Bring out Effectiveness*). Same labels and
products everywhere so only structure varies. C needs 2 clicks, the rest 3 (checked by the 432-path test).

**Why these four emotions and how were they induced?** Happy (puppy clip), frustrated (real searches in a plain shop
list for watches whose details are hidden), confused (45 s search for an item the shop doesn't stock; debriefed),
bored (repetitive price confirmation with early-exit). Changed from the plan's inductions because pilot
participants found the *searches themselves* frustrating/confusing. Mild, short, debrief, neutral reset, distress
>6/10 stops the session.

**Why within-subject?** Menu skill varies a lot between people; each person serving as own control gives power at
small N. Cost: carry-over → neutral resets, counterbalancing (state order, menu rows, task rotation), confused
before frustrated, 7 s resets.

**Why did you not use the 90-minute design?** The docs set a ~15-minute target (`docs/short-pilot.md`) but do not record
the reason. Agree your answer with your team (likely recruitment and fatigue). Trade-off: fewer trials per cell, SUS once.

**How were conditions assigned?** Server-side, from a fixed 24-sequence schedule (not random), filling the least
used slot, so every 24 people cover every menu × emotion pair equally. `npm run audit:balance` reports balance.

**What's a "success" and how is time measured?** Reaching the correct product page within 60 s (45 s for practice).
Time = median `completion_time_ms` of *successful* searches only, so failures are excluded from time and counted
in success. Timeout vs give-up are recorded separately.

**Why median and not mean?** Skewed time distribution; small samples.

### Analysis and statistics

**Is the mega menu really best?** Descriptively highest (82%) and fewest backtracks (0.48), plausible since it is a
2-click design. But differences between menus are not significant on this sample; the strongest claim I can defend
is "C was never worse than other menus and backtracked least; larger study needed". See weak spot 1.

**What analysis would you run properly?** Planned: mixed-effects logistic (success) and linear on log time, menu ×
state interaction as fixed effects, participant and target as random effects; LRT for H1, 95% CIs;
Holm/FDR on focused contrasts. `pilot_variance.R` (lme4) is the scaffold; on the synthetic export it returned
`not_estimable`. Needs the real data, which is not finished.

**Why pool across protocol versions?** To keep every observed search. That is a limitation: v5–v7 differ in wording
and timing and the table in the report lets you see success by version. A version-adjusted model is the fix.

**Why is "hard" success only 32%?** Hard tasks were in early versions only (six participants), when wording was
vague; hard tasks were dropped from scored searches because the wording relied on hidden details.

**Backtracks, errors?** 31.7% of attempts had any wrong-selection flag; 77% correct first department; mean path
efficiency 0.85. D and F produce the most back steps (2.2 / 2.6), probably because the zoom and ring layouts hide
current location. Report recommendation: visible location, predictable back.

### Results

**Performance vs preference?** Fastest/most reliable ≠ liked. Preference votes spread across five menus.
Possible reasons: icon cards look friendly, mega menu is dense, short exposure. Implication: let users keep
control.

**Why does the fractal menu have the best SUS but worst success?** n = 2 SUS forms, and the rated menu is the last used.
Cannot be generalised. If pressed: novelty, visual appeal, ratings of an experience that includes the
session's last 3 searches only.

**What does mood do?** Pooled, bored highest success (84%), frustrated lowest (69%), happy fastest. Confused is
the interesting one: sidebar B 7/14 vs icon grid 13/16 (the sidebar-discoverability comments back this). All
exploratory.

**Do the qualitative comments support the numbers?** Yes: vague task wording (P24, P49) matches high mental
demand; sidebar discoverability (P41); hidden task card on small viewports (P47); icon grid liked (P40, P32).
Only 12 completers wrote text (33 of 54 entries).

### Gaze and ML

**What did gaze add?** Feasibility only: webcam gaze was recorded at 76.6% valid; calibration error and AOI
geometry were not in the export, so no dwell/fixation analysis. WebGazer typically ~4° error is too coarse
for small menu targets; the plan's 1.5° gate was dropped to "recorded, not a gate" for that reason.

**Why not infer emotion from the webcam/face?** Deliberate: privacy, ethics, validity. Mood is self-reported
(valence/arousal + discrete items). Raw video is never stored.

**What is the ML part?** A shallow decision tree (scikit-learn) over trial features (time, clicks, backtracks,
category switches, wrong-department/subcategory/leaf) to predict reported mood; leave-one-participant-out;
compared with majority baseline. Pilot data gave a one-leaf tree (all labels "mixed"), so it is a pipeline
that is ready but not a result. The plan's richer model (L2 logistic regression + LightGBM check, 70%
confidence threshold, switch only between tasks) is future work.

**Where does RL come in?** *Integrating Human Feedback into an RL-based Adaptive UI* (Gaspar-Figueiredo et al.)
motivated a per-user policy that updates from feedback. You do not claim a trained RL policy. It is the long-term
selection step.

### Framework

**Walk through the loop.** Observe (time, errors, backtracks, usable gaze) + Understand (reported mood, task,
user choice) → Select 1 of 6 menus → Render only at a task boundary, preserving category/product/pin, with undo →
Evaluate (success, speed, workload, switch cost) → update selection.
**What is implemented?** Static renderers, logging, scoring, export, researcher console; automatic selection
and post-switch evaluation are the next study. **How would you validate?** Fixed menu vs user choice vs adaptive
switching under one protocol, repeated measures, switch cost measured on matched tasks.

**Why switch only between tasks?** Avoids disorientation mid-task and keeps a stable mental model; the report notes
wrong turns and backtracking.

**What if the mood estimate is wrong?** Keep the current/user-chosen menu when the state is uncertain or mixed;
never force a label. This follows from "rankings change with protocol".

### Engineering (they may ask who built what)

- Monorepo: React + Vite web app, Fastify (Node) server with SQLite behind a `Repository` interface,
  packages `taxonomy`, `scoring`, `analysis`. Docker and Vercel (demo only; no persistence, not for research).
- Quality evidence in `tests/ACCEPTANCE-REPORT.md`: 222 unit tests, scoring 100% coverage, 432/432 menu paths
  (72 products × 6 menus), axe accessibility, keyboard and motion tests. These prove the instrument works, not
  that the findings are right.
- Exports are CSV + JSONL with SHA-256 manifest; synthetic data flagged and excluded from analysis.

## 5. Things worth rehearsing out loud

1. State limitations *before* being asked: "This is a pilot; menu differences are not statistically
   significant; the value is the instrument, the protocol lessons and a framework to test next."
2. Distinguish **completion** (18/60, 30%) from **task success** (75.8%). They answer different questions.
3. Be able to explain *why* success jumped v4 → v7 without claiming a cause (wording specificity, timing, task
   mix, and different people).
4. One-line answer for each slide: what it shows, one number, one caveat.
5. If challenged on a number, go to the report table, not memory. Section 3 of the report has everything per menu.

## 6. To do before the viva

- [ ] Check abort/stop reasons for the 42 non-completers (weak spot 4).
- [ ] Find the fraction of inductions that passed the manipulation check (weak spot 3).
- [ ] Reconcile 60 vs 53/49 participants (weak spot 13) with your teammates.
- [ ] Confirm the ethics/approval story and who ran the sessions (weak spot 14).
- [ ] Decide whether to fix deck slide 2 wording (weak spot 15) and soften "finds most" on slide 3.
- [ ] Skim the three cited papers' abstracts (fractal menus, horizontal vs vertical eye tracking, RL + human
      feedback); text versions are in `tmp/pdfs/`.
- [ ] Run `npm run dev`, open `/lab`, and be able to show each menu live in under a minute.
