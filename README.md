# LabTrend AI — Lab-Report Trend Guardian

> **Synthetic demo data only. Educational trend summary — NOT a diagnosis,
> NOT treatment advice.** Always discuss your real reports with your doctor.
> No real patient data is used anywhere in this project.

A single lab report says "high". Eight reports over a year say something far
more useful: *getting better, drifting worse, stable — or looking at a lab
error.* LabTrend AI turns a pile of multi-visit lab panels into that story:
unit-safe flagging, delta checks for possible sample errors, trend analysis,
and a ranked "discuss with your doctor first" list in plain English and Urdu.

![HbA1c trends](outputs/hba1c_trends.png)

## The problem

Real report piles are messy in ways that silently break naive tools:

- **Mixed units** — glucose in mg/dL from one lab, mmol/L from another
  (18× apart); creatinine in µmol/L; HbA1c in mmol/mol instead of %.
- **Missing/unknown units** — a number with no unit is a guess waiting to
  happen. LabTrend **abstains** instead of guessing.
- **Sample/reporting errors** — one bad tube looks like a sudden health
  crash. Delta checks flag impossible jumps as *"repeat test suggested"*,
  never as a diagnosis, and exclude them from trends.
- **No story** — families keep paper reports for years; nobody sees drift.

## Features

- **11 markers**: HbA1c, fasting glucose, LDL, HDL, triglycerides,
  creatinine, eGFR, ALT, hemoglobin, TSH, vitamin D — each with canonical
  unit, reference/critical ranges, plausible bounds, plain-language names
  in English and Urdu.
- **Unit normalization**: mg/dL ↔ mmol/L, µmol/L, g/L, nmol/L, and the
  affine HbA1c mmol/mol → % conversion. Missing/unknown unit → abstain.
- **Reference-range flagging**: low / normal / high / critical, with a
  severity score in range-widths outside the reference band.
- **Trend analysis**: least-squares slope per month, % change, variability
  (CV), direction (rising/falling/stable), and pattern classification —
  gradual drift vs sudden jump vs stable vs variable.
- **Delta checks**: impossible consecutive jumps (relative + absolute
  thresholds per marker) and physiologically implausible values, with
  revert-next-visit detection as the classic sample-error signature.
- **Risk-ranked follow-ups**: latest abnormal markers ranked by
  severity × (1 + adverse-trend bonus + critical bonus).
- **Plain-language summaries** in English and Urdu (Arabic script), no
  jargon, doctor-first framing, disclaimer in every summary.
- **Labelled benchmark**: flag precision/recall/F1, trend-direction
  accuracy, delta-check precision/recall against synthetic ground truth.
- **Dashboard** (`index.html`) with a language switcher —
  English | Urdu | Arabic | Chinese, one language at a time, RTL for
  Urdu/Arabic, choice persisted in `localStorage`.
- **Pure Python stdlib core** — no dependencies to run the analysis.
  Pillow + ffmpeg are used only for charts/videos.

## How it works

```mermaid
flowchart LR
    A[Multi-visit lab panels<br/>mixed / missing units] --> B[Normalize units<br/>abstain if unknown]
    B --> C[Flag vs reference ranges]
    C --> D[Delta checks<br/>possible sample errors]
    D --> E[Trends: slope/month<br/>drift vs sudden jump]
    E --> F[Ranked follow-ups<br/>severity x adverse trend]
    F --> G[Plain English + Urdu summary<br/>discuss with your doctor]
    D -. excluded from trends .-> E
```

## Measured results (real run, seed 20261231)

Synthetic cohort: **6 patients × 8 visits × 11 markers = 528 results**,
with designed stories (stable, worsening sugar/lipids, improving,
kidney drift, thyroid drift, low blood count), alternate-unit reporting,
4 missing/unknown units, and 4 injected impossible sample errors.

| Metric | Result |
|---|---|
| Flag precision / recall / F1 | **1.00 / 1.00 / 1.00** (TP 131, FP 0, FN 0, TN 389) |
| Trend-direction accuracy | **92.4%** (61/66 patient-marker series) |
| Delta-check precision / recall | **1.00 / 1.00** (4 alerts, 4 injected errors) |
| Safe abstains | **4 / 4** missing-or-unknown-unit results |
| Flag distribution | normal 389 · high 95 · low 39 · critical-high 1 · abstain 4 |

Honesty note: flag F1 of 1.00 is expected here — flagging is rule-based
against the same reference ranges used to label the synthetic truth, so the
real test is unit handling and abstention, which the benchmark isolates.
Trend direction (92.4%) is the genuinely hard part: noise makes some
slow drifts read as "stable". Full numbers in `outputs/results.json`.

Top follow-up from the run: SYN-02 fasting glucose 161.72 mg/dL, rising
(score 3.46), followed by HbA1c 7.78% rising — exactly the designed
"worsening" story, ranked above isolated single-marker abnormalities.

![Flag counts](outputs/flag_counts.png)
![Follow-up ranking](outputs/followup_ranking.png)

## Quick start

### Linux / macOS

```bash
git clone https://github.com/AhmadFarazKha/labtrend-ai.git
cd labtrend-ai
python3 scripts/run_demo.py            # core is stdlib-only
python3 -m unittest discover -s tests  # 44 tests
pip install Pillow                     # optional: charts + videos
python3 scripts/build_demo_video.py    # needs ffmpeg on PATH
```

### Windows (PowerShell)

```powershell
git clone https://github.com/AhmadFarazKha/labtrend-ai.git
cd labtrend-ai
py scripts\run_demo.py
py -m unittest discover -s tests
py -m pip install Pillow               # optional: charts + videos
py scripts\build_demo_video.py         # needs ffmpeg on PATH
```

Open `index.html` in a browser for the dashboard (works from `file://`).

## Usage (library)

```python
from labtrend.pipeline import run
out = run(seed=20261231)
print(out["benchmark"])
print(out["summaries"]["SYN-02"]["ur"])   # plain-Urdu summary
```

## Project structure

```
labtrend/    markers · models · synthetic · flagging · trends · delta
             followup · summary · benchmark · pipeline · charts
scripts/     run_demo.py · build_demo_video.py
tests/       44 unittest tests
outputs/     results.json + 3 PNG charts (real run)
media/       presentation.mp4 (30s) · workflow.mp4 (25s), 1280x720
index.html   4-language dashboard
```

## Limitations — read this

- **Not a diagnosis.** Reference ranges are common adult teaching values,
  not your laboratory's ranges; real ranges vary by lab, age, sex,
  pregnancy, medication and context this demo does not model.
- **Synthetic data only.** Performance numbers describe behaviour on
  labelled synthetic panels, not clinical accuracy.
- Delta thresholds are heuristics; real delta-check limits are
  lab-specific. A flagged jump means "repeat and ask", nothing more.
- No OCR/PDF ingestion yet — inputs are structured values. That is the
  document-AI step on the roadmap, with human verification before use.

## Roadmap

- Report photo/PDF ingestion (OCR + structured extraction) with a
  verify-before-save screen; abstain on low-confidence fields.
- Age/sex-aware reference ranges supplied by the reporting lab.
- Medication and symptom context entered by the user, shown to the doctor
  alongside trends — still no diagnosis, by design.
- Exportable one-page doctor-visit brief (English/Urdu).

## Credits & licenses

- Built by **Ahmad Faraz Khan** — Senior Full-Stack AI Engineer,
  Islamabad, Pakistan. Open to AI roles (remote worldwide and on-site).
- Original code, MIT License (see `LICENSE`). Python standard library;
  Pillow (HPND) and ffmpeg (LGPL/GPL) used only as demo tooling.
- Synthetic data generated in-repo (`labtrend/synthetic.py`, seed 20261231).

## Author

**Ahmad Faraz Khan** · github.com/AhmadFarazKha · Islamabad, Pakistan ·
open to roles — remote worldwide, hybrid, and on-site.
