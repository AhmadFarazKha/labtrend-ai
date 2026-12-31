"""Labelled SYNTHETIC multi-visit lab panels. Seed 20261231.

No real patient data anywhere. Six synthetic patients, 8 visits each over
~14 months, 11 markers. Each patient has a designed story (stable,
worsening sugar/lipids, improving after lifestyle change, kidney drift,
thyroid drift, low blood count + vitamin D). Ground truth is recorded so
the benchmark can score flags, trend direction and delta checks honestly.

Messiness injected on purpose, like real report piles:
- some results reported in alternate units (mmol/L, umol/L, g/L, nmol/L)
- a few results with missing/unknown units (system must abstain)
- a few impossible single-visit jumps (possible sample errors)
"""
import random
from datetime import date, timedelta

from .markers import MARKERS
from .models import LabResult

SEED = 20261231

# patient -> {marker: (start, monthly_drift)} ; unlisted markers stay stable
STORIES = {
    "SYN-01": {},  # stable, healthy
    "SYN-02": {"hba1c": (5.9, 0.14), "glucose": (112, 3.2), "ldl": (128, 2.4),
               "triglycerides": (185, 6.0), "hdl": (44, -0.5)},
    "SYN-03": {"hba1c": (8.4, -0.22), "glucose": (178, -5.5), "ldl": (162, -3.4),
               "triglycerides": (260, -9.0), "hdl": (36, 0.8)},  # improving
    "SYN-04": {"creatinine": (1.05, 0.055), "egfr": (82, -1.9),
               "hemoglobin": (14.6, -0.09)},  # kidney drift
    "SYN-05": {"tsh": (3.1, 0.42), "vitamin_d": (24, -0.5), "ldl": (118, 1.2)},
    "SYN-06": {"hemoglobin": (12.4, -0.14), "vitamin_d": (19, 0.9),
               "alt": (44, 2.6), "triglycerides": (150, 3.0)},
}
BASELINES = {"hba1c": 5.2, "glucose": 92, "ldl": 88, "hdl": 52,
             "triglycerides": 110, "creatinine": 0.95, "egfr": 98,
             "alt": 30, "hemoglobin": 14.8, "tsh": 2.2, "vitamin_d": 38}
NOISE = {"hba1c": 0.08, "glucose": 4, "ldl": 5, "hdl": 2.5, "triglycerides": 12,
         "creatinine": 0.04, "egfr": 2.5, "alt": 4, "hemoglobin": 0.25,
         "tsh": 0.3, "vitamin_d": 2.0}
ALT_UNITS = {  # marker -> (unit, canonical->reported)
    "glucose": ("mmol/L", lambda v: v / 18.016),
    "ldl": ("mmol/L", lambda v: v / 38.67),
    "hdl": ("mmol/L", lambda v: v / 38.67),
    "triglycerides": ("mmol/L", lambda v: v / 88.57),
    "creatinine": ("umol/L", lambda v: v * 88.4),
    "hemoglobin": ("g/L", lambda v: v * 10),
    "vitamin_d": ("nmol/L", lambda v: v * 2.496),
    "hba1c": ("mmol/mol", lambda v: (v - 2.15) * 10.929),
}
# (patient, marker, visit_index, multiplier) impossible single-visit jumps
SAMPLE_ERRORS = [("SYN-02", "creatinine", 4, 3.8),
                 ("SYN-04", "hemoglobin", 5, 0.58),
                 ("SYN-05", "glucose", 3, 3.1),
                 ("SYN-06", "tsh", 6, 6.0)]
# (patient, marker, visit_index) unit dropped/garbled -> must abstain
BAD_UNITS = [("SYN-01", "glucose", 2, None), ("SYN-03", "ldl", 5, "mg%"),
             ("SYN-04", "vitamin_d", 1, None), ("SYN-06", "creatinine", 3, "units")]


def designed_direction(patient, marker):
    drift = STORIES[patient].get(marker, (BASELINES[marker], 0.0))[1]
    start = STORIES[patient].get(marker, (BASELINES[marker], 0.0))[0]
    pct_per_month = drift / start * 100 if start else 0
    if pct_per_month >= 0.8:
        return "rising"
    if pct_per_month <= -0.8:
        return "falling"
    return "stable"


def generate(seed=SEED):
    rng = random.Random(seed)
    results, truth = [], {"directions": {}, "sample_errors": [], "abstains": []}
    start = date(2025, 10, 6)
    visit_offsets = [0, 47, 96, 152, 211, 268, 334, 402]  # days, irregular
    bad = {(p, m, i): u for p, m, i, u in BAD_UNITS}
    errors = {(p, m, i): mult for p, m, i, mult in SAMPLE_ERRORS}

    for patient in STORIES:
        for marker in MARKERS:
            truth["directions"][f"{patient}|{marker}"] = designed_direction(patient, marker)
        for vi, offset in enumerate(visit_offsets):
            visit = start + timedelta(days=offset + rng.randint(-4, 4))
            months = offset / 30.44
            for marker in MARKERS:
                base, drift = STORIES[patient].get(marker, (BASELINES[marker], 0.0))
                true_value = base + drift * months + rng.gauss(0, NOISE[marker])
                reported_canonical = true_value
                injected = (patient, marker, vi) in errors
                if injected:
                    reported_canonical = true_value * errors[(patient, marker, vi)]
                    truth["sample_errors"].append(
                        {"patient": patient, "marker": marker, "visit": visit.isoformat()})
                # choose reported unit
                if (patient, marker, vi) in bad:
                    unit = bad[(patient, marker, vi)]
                    value = round(reported_canonical, 2)
                    truth["abstains"].append(
                        {"patient": patient, "marker": marker, "visit": visit.isoformat()})
                elif marker in ALT_UNITS and rng.random() < 0.35:
                    unit, to_reported = ALT_UNITS[marker]
                    value = round(to_reported(reported_canonical), 2)
                else:
                    unit = MARKERS[marker].canonical_unit
                    value = round(reported_canonical, 2)
                results.append(LabResult(patient, visit.isoformat(), marker,
                                         value, unit,
                                         true_canonical=round(true_value, 3),
                                         injected_sample_error=injected))
    return results, truth
