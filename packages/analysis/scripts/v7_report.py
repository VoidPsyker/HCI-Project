"""Prepare screened, private v7 exports and reproduce report tables."""
import csv
from math import comb
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from navigation import MENUS, RATINGS, train


folder, model = map(Path, sys.argv[1:])
def read(name):
    with (folder / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


approved = list(read("eligible"))
people = {row["session_id"]: row["person"] for row in approved}
assert len(people) == len(approved)
assert len(set(people.values())) == len(people) and all(people.values())
events = [r for r in read("events") if r["session_id"] in people]
starts = [r for r in events if r["event_type"] == "session_start"]
assert {r["session_id"] for r in starts} == set(people)
assert all(json.loads(r["meta"])["protocol_version"] == "study-v7"
           and not json.loads(r["meta"])["fast_mode"] for r in starts)
key = lambda r: (r["session_id"], r["trial_id"])
block = lambda r: (r["session_id"], r["block_id"])
times = {key(r): r["t_server"] for r in events if r["event_type"] == "trial_start"}
checks = [r for r in read("checkins") if r["session_id"] in people
          and json.loads(r["meta"])["phase"] == "post_induction"]
ratings = {block(r): r for r in checks}
assert len(ratings) == len(checks)
rows = []
trials = {}
for r in read("trials"):
    if r["session_id"] not in people or r["practice"] != "0":
        continue
    assert r["synthetic"] == "0" and r["trial_end_count"] == "1" and key(r) not in trials
    check = ratings[block(r)]
    assert check["t_server"] < times[key(r)] and r["state_label"] == check["state_label"]
    trials[key(r)] = r
    rows.append(dict(person=people[r["session_id"]], menu=MENUS[ord(r["menu_id"]) - 65],
                     clue=int(r["difficulty"] == "Medium"), success=int(r["success"]),
                     seconds=float(r["completion_time_ms"])/1000 if r["success"] == "1" else "",
                     **{k: float(check[k]) for k in RATINGS}))
assert set(people) == {k[0] for k in trials}
source = folder / "screened.csv"
with source.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
train(source, model)

rng = np.random.default_rng(20261212)
ids = sorted(people.values())
draws = rng.integers(len(ids), size=(10000, len(ids)))
weights = np.array([np.bincount(d, minlength=len(ids)) for d in draws])
def ci(x):
    return np.round(np.nanpercentile(x, [2.5, 97.5]), 3)


def summary(group):
    ok = [r for r in group if r["success"]]
    counts = lambda g: np.array([sum(r["person"] == i for r in g) for i in ids])
    rate = (weights @ counts(ok)) / (weights @ counts(group))
    ordered = sorted(ok, key=lambda r: r["seconds"])
    values = np.array([r["seconds"] for r in ordered])
    cum = weights[:, [ids.index(r["person"]) for r in ordered]].cumsum(1)
    n = cum[:, -1:]
    med = (values[(cum >= (n+1)//2).argmax(1)] + values[(cum >= (n+2)//2).argmax(1)]) / 2
    med[n[:, 0] == 0] = np.nan
    print(len(ok), len(group), ci(rate*100), round(float(np.median(values)), 4), ci(med))
    return rate, med


summary(rows)
print("failures per person", Counter(sum(1-r["success"] for r in rows if r["person"] == p) for p in ids))
print("give-ups, timeouts", Counter((r["gave_up"], r["timed_out"]) for r in trials.values()))
for field, levels in [("menu", MENUS), ("clue", [0, 1])]:
    estimates = []
    for level in levels:
        print(level, end=" ")
        estimates.append(summary([r for r in rows if r[field] == level]))
    for j in range(1, len(levels)):
        print(levels[j], "vs first", ci(100*(estimates[j][0]-estimates[0][0])),
              ci(estimates[j][1]-estimates[0][1]))
signs = []
for field, levels in [("menu", MENUS), ("clue", [0, 1])]:
    for level in levels[1:]:
        diffs = []
        for person in ids:
            samples = [[r["seconds"] for r in rows if r["person"] == person and r[field] == x
                        and r["success"]] for x in (levels[0], level)]
            if all(samples):
                diffs.append(np.median(samples[1]) - np.median(samples[0]))
        pos = sum(d > 0 for d in diffs)
        neg = sum(d < 0 for d in diffs)
        n = pos + neg
        p = min(1, 2 * sum(comb(n, k) for k in range(min(pos, neg)+1)) / 2**n)
        signs.append((float(p), str(level), int(pos), int(neg)))
adjusted = 0
for j, (p, label, pos, neg) in enumerate(sorted(signs)):
    adjusted = min(1, max(adjusted, (len(signs)-j)*p))
    print("paired sign test", label, pos, neg, p, adjusted)

for state in RATINGS:
    group = [r for r in checks if r["state_label"] == state]
    print(state, len(group), np.mean([[float(r[k]) for k in RATINGS] for r in group], 0).round(3))
    for menu in "ABCDEF":
        g = [r for r in trials.values() if r["state_label"] == state and r["menu_id"] == menu]
        print(sum(int(r["success"]) for r in g), len(g), end=" / ")
    print()
for field in ["age_band", "gender", "education", "shopping_freq"]:
    print(field, Counter(r[field] for r in read("demographics") if r["session_id"] in people))
answers = [r for r in read("questionnaires") if r["session_id"] in people]
scores = []
for s in sorted({r["session_id"] for r in answers}):
    g = [r for r in answers if r["session_id"] == s]
    sus = [float(r["value"])-1 if int(r["item_id"][1:]) % 2 else 5-float(r["value"])
           for r in g if r["instrument"] == "SUS"]
    tlx = [float(r["value"]) for r in g if r["instrument"] == "NASA_TLX"]
    assert len(sus) == 10 and len(tlx) == 6
    scores.append([sum(sus)*2.5, np.mean(tlx)])
print(len(scores), np.mean(scores, 0), np.std(scores, 0, ddof=1), np.median(scores, 0))
print(Counter(r["text_value"] for r in answers if r["instrument"] == "PREFERENCE"))
gaze = [r for r in read("gaze_samples") if key(r) in trials]
assert len({(r["session_id"], r["seq"]) for r in gaze}) == len(gaze)
assert all(r["synthetic"] == "0" for r in gaze)
viewport = {key(r): (meta["viewport_width"], meta["viewport_height"])
            for r in events if r["event_type"] == "trial_start" and key(r) in trials
            for meta in [json.loads(r["meta"])]}
print("invalid reasons", Counter(r["invalid_reason"] for r in gaze))
recorded = set(map(key, gaze))
print("missing gaze", Counter(r["gaze_unavailable_reason"] for k,r in trials.items() if k not in recorded))
for menu in ["ABCDEF", *"ABCDEF"]:
    tasks = [r for r in trials.values() if r["menu_id"] in menu]
    print("clicks, backtracks, trials with backtracks", sum(int(r["clicks"]) for r in tasks),
          sum(int(r["backtracks"]) for r in tasks), sum(int(r["backtracks"]) > 0 for r in tasks))
    g = [r for r in gaze if trials[key(r)]["menu_id"] in menu]
    v = [r for r in g if r["valid"] == "1"]
    f = [r for r in v if r["finalized"] == "1"]
    print(menu, [(len(z), len(set(map(key, z))), len({r["session_id"] for r in z})) for z in [g,v,f]])
    print("median valid fraction", np.median([sum(r["valid"] == "1" for r in seq)/len(seq)
          for k in set(map(key, g)) for seq in [[r for r in g if key(r) == k]]]))
    for subset in (v, f):
        by_trial = {}
        for r in subset:
            width, height = viewport[key(r)]
            by_trial.setdefault(key(r), []).append([float(r["x_px"])/width, float(r["y_px"])/height])
        spreads = [np.std(points, axis=0) for points in by_trial.values() if len(points) > 1]
        print("spatial SD", len(spreads), np.median(spreads, axis=0).round(6))

after = {block(r): r for r in read("checkins") if r["session_id"] in people
         and json.loads(r["meta"])["phase"] == "post_trials"}
for state in RATINGS:
    pairs = [(float(r[state]), float(after[k][state])) for k, r in ratings.items()
             if r["state_label"] == state and k in after]
    print(state, len(pairs), np.mean(pairs, axis=0), np.mean([b-a for a,b in pairs]))

for menu in "ABCDEF":
    medians = []
    for state in RATINGS:
        times_s = [float(r["completion_time_ms"])/1000 for r in trials.values()
                   if r["menu_id"] == menu and r["state_label"] == state and r["success"] == "1"]
        medians.append(round(float(np.median(times_s)), 3) if times_s else None)
    print("Successful median seconds", menu, medians)
