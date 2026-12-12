"""Fit or score exploratory navigation models using privately screened v7 rows."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

MENUS = ["Horizontal bar", "Vertical sidebar", "Mega menu", "Fractal tiles",
         "Icon grid", "Radial lattice"]
RATINGS = ["happy", "frustrated", "confused", "bored"]
SPECS = ["task", "menu", "emotion", "interaction"]


def features(x, spec, center, scale):
    # Columns are clue indicator, menu index and four post-induction ratings.
    clue = x[:, :1]
    menu = np.eye(6)[x[:, 1].astype(int)]
    z = (x[:, 2:] - center) / scale
    parts = [np.ones_like(clue), clue]
    if spec != "task":
        parts.extend([menu, menu * clue])
    if spec in ("emotion", "interaction"):
        parts.append(z)
    if spec == "interaction":
        parts.append((menu[:, :, None] * z[:, None, :]).reshape(len(x), -1))
    return np.column_stack(parts)


def sigmoid(x):
    return np.exp(-np.logaddexp(0, -x))


def fit(x, y, spec):
    center = x[:, 2:].mean(0)
    scale = x[:, 2:].std(0)
    scale[scale == 0] = 1
    a = features(x, spec, center, scale)
    # Fixed L2 penalty, intercept unpenalized. No tuning on validation folds.
    penalty = np.eye(a.shape[1])
    penalty[0, 0] = 0
    w = np.zeros(a.shape[1])
    ok = y[:, 0] == 1
    if ok.all() or not ok.any():
        raise ValueError("Training needs both outcomes")
    for _ in range(100):
        p = sigmoid(a @ w)
        h = a.T @ ((p * (1 - p))[:, None] * a) + penalty
        step = np.linalg.solve(h, a.T @ (p - y[:, 0]) + penalty @ w)
        w -= step
        if np.linalg.norm(step) < 1e-8:
            break
    else:
        raise ArithmeticError("Logistic fit did not converge")
    b = a[ok]
    v = np.linalg.solve(b.T @ b + penalty, b.T @ np.log(y[ok, 1]))
    return dict(spec=spec, center=center.tolist(), scale=scale.tolist(),
                logistic=w.tolist(), log_seconds=v.tolist(), ratings=RATINGS, menus=MENUS)


def predict(model, x):
    a = features(x, model["spec"], model["center"], model["scale"])
    return np.column_stack([sigmoid(a @ model["logistic"]), np.exp(a @ model["log_seconds"])])


def neighbors(x, y, test):
    # Same layout, nearest in task and affect. Include ties at the boundary.
    scale = x.std(0)
    scale[scale == 0] = 1
    predictions = []
    for row in test:
        same = x[:, 1] == row[1]
        distance = np.linalg.norm((x[same] - row) / scale, axis=1)
        outcomes = y[same]
        estimates = []
        for j in (0, 1):
            valid = np.isfinite(outcomes[:, j])
            k = int(np.ceil(np.sqrt(valid.sum())))
            cutoff = np.sort(distance[valid])[k - 1]
            values = outcomes[valid & (distance <= cutoff), j]
            estimates.append(np.mean(values) if j == 0 else np.median(values))
        predictions.append(estimates)
    return np.asarray(predictions)


def train(source, output):
    with source.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or any(not r["person"].strip() for r in rows):
        raise ValueError("Each row needs a participant group")
    groups = np.array([r["person"] for r in rows])
    x = np.array([[r["clue"], MENUS.index(r["menu"]), *[r[k] for k in RATINGS]]
                  for r in rows], float)
    y = np.array([[r["success"], r["seconds"] if int(r["success"]) else np.nan] for r in rows], float)
    ok = y[:, 0] == 1
    if not (np.isfinite(x).all() and np.isin(x[:, 0], [0, 1]).all()
            and ((x[:, 2:] >= 1) & (x[:, 2:] <= 7)).all()
            and np.isin(y[:, 0], [0, 1]).all()
            and np.isfinite(y[ok, 1]).all() and (y[ok, 1] > 0).all()):
        raise ValueError("Invalid training data")
    metrics = {}
    for spec in ["constant", *SPECS, "neighbors"]:
        pred = np.empty_like(y)
        for person in np.unique(groups):
            test = groups == person
            if spec == "constant":
                pred[test] = [y[~test, 0].mean(), np.median(y[~test & ok, 1])]
            elif spec == "neighbors":
                pred[test] = neighbors(x[~test], y[~test], x[test])
            else:
                pred[test] = predict(fit(x[~test], y[~test], spec), x[test])
        metrics[spec] = dict(brier=float(np.mean((pred[:, 0] - y[:, 0]) ** 2)),
                             mae_seconds=float(np.mean(abs(pred[ok, 1] - y[ok, 1]))))
    result = dict(people=len(set(groups)), searches=len(x), successes=int(ok.sum()),
                  leave_one_person_out=metrics, model=fit(x, y, "interaction"))
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("model", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--train", type=Path)
    mode.add_argument("--score", nargs=5, type=float, metavar=("CLUE", *RATINGS))
    args = parser.parse_args()
    if args.train:
        train(args.train, args.model)
    else:
        if args.score[0] not in (0, 1) or not all(1 <= v <= 7 for v in args.score[1:]):
            parser.error("Use task type 0 or 1 followed by four ratings from 1 to 7")
        model = json.loads(args.model.read_text(encoding="utf-8"))["model"]
        x = np.array([[args.score[0], j, *args.score[1:]] for j in range(6)])
        estimates = predict(model, x)
        for j in sorted(range(6), key=lambda j: (-estimates[j, 0], estimates[j, 1])):
            print(f"{MENUS[j]}  success={estimates[j, 0]:.3f}  "
                  f"successful geometric mean={estimates[j, 1]:.2f}s")


