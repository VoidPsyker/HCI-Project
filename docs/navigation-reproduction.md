# Structural navigation study

The six-page PDF is the reviewed layout. Navigation-Revised.tex is editable IEEEtran conference source. Compile it twice with pdfLaTeX from docs with all four figure PDFs present. The distributed PDF was rendered separately because this environment lacked a working TeX bundle. Verify pagination after typesetting or editing. Figure 1 uses the screenshots from the supplied revision.

## Run inference

Use Python 3.11 or later and NumPy 2.x. From the repository root run

```sh
python packages/analysis/scripts/navigation.py docs/navigation-model.json --score 1 3 3 3 3
```

Supply 0 for a named prompt or 1 for a clue, then happiness, frustration, confusion and boredom on the original 1–7 scales. The example should return the horizontal bar first (0.922, 10.74 s). Scores sort by success probability with conditional geometric mean time breaking ties. This is an offline demonstration. Menu-specific emotion effects performed worse than the menu/task baseline on both outcomes. No automated switching is enabled.

## Reproduce the analysis privately

Use the dedicated invitation cohort from the verified v7 snapshot. Retain one reviewed session per participant. Match the private invitation register to sessions, use the latest completed submission, otherwise the most progressed attempt, and use the latest for ties. Exclude development, shared links, earlier protocols, synthetic rows and practice. Include partial scored sessions. Resolve identity privately before running the scripts. The export alone cannot establish identity.

In a private directory outside Git, supply events.csv, checkins.csv, trials.csv, gaze_samples.csv, questionnaires.csv and demographics.csv from the same export and eligible.csv with columns session_id,person. Use a distinct pseudonym for each approved person. For identical bootstrap draws use zero-based integers in ascending session-ID order. Do not publish this mapping or the resulting screened.csv. Run without Python optimization so input checks remain active.

```sh
python packages/analysis/scripts/v7_report.py PRIVATE_DIR rebuilt.json
python packages/analysis/scripts/navigation.py refit.json --train PRIVATE_DIR/screened.csv
```

The first command prints aggregate results, writes the private training table and fits the model. The second command repeats training from that table alone. Its fields are person, menu (display name), clue, success, seconds (blank on failure) and the four named ratings. In this v7 task bank the four Medium items R03, R06, R09 and R12 are clues. This mapping requires review for any new bank.

The model file contains counts, out-of-fold metrics, feature order, scaling parameters and fitted coefficients. It contains no examples or participant identifiers. The training pipeline excludes each participant from preprocessing and fitting when predicting their outcomes. The released interaction model is refitted on the full screened cohort. Its estimates cannot establish causal gains from switching menus.

## Analysis audit

- Restored the requested title and author contacts. Retained the faculty advisor and six named layouts. Reviewed protocol history at 938eec4, 8473575, ed7fe26, 375421c, 8a807e9 and 388de08.
- Recomputed demographics, 222 searches, 74 blocks, 17 questionnaire sets and the 24 scenario-by-menu cells. Sessions were grouped for 10,000 bootstrap replicates. Holm adjustment covers six paired sign tests.
- Used the stored gaze validity flags and trial viewport dimensions. Reported full coverage and a finalized-only comparison. The single-point search counts toward coverage only.
- Evaluated constant, task, menu, shared emotion, interaction, nearest-neighbor, Gaussian kernel and bagged tree models. Table V averages 20 shuffled five-fold participant partitions. The JSON also contains between-partition standard deviations and all 19-fold results. AUC compares positive and negative cases within test folds, weighting by pair count. Reported success and time separately.
- The live dashboard could not be refreshed. The analysis applies only to the verified export. The sample comprises 19 men aged 18–24. External validation remains outstanding.
