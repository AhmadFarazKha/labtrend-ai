"""End-to-end pipeline: normalize -> flag -> delta -> trends -> follow-ups."""
from collections import Counter

from .benchmark import benchmark
from .delta import delta_checks
from .flagging import normalize_and_flag
from .followup import rank_followups
from .summary import summarize
from .synthetic import generate
from .trends import analyze_trend, group_points


def run(seed=20261231):
    results, truth = generate(seed)
    for r in results:
        normalize_and_flag(r)

    alerts, suspects = delta_checks(results)

    # Trends exclude suspected sample errors so one bad tube cannot fake
    # a "trend"; the alert still tells the user to repeat that test.
    clean = [r for r in results
             if (r.patient_id, r.marker, r.visit_date) not in suspects]
    trends = []
    for (patient, marker), points in sorted(group_points(clean).items()):
        trend = analyze_trend(patient, marker, points)
        if trend:
            trends.append(trend)

    followups = rank_followups(results, trends, suspects)
    bench = benchmark(results, trends, alerts, truth)
    flag_counts = Counter(r.flag for r in results)
    patients = sorted({r.patient_id for r in results})

    summaries = {}
    for patient in patients:
        normal = sum(1 for r in results
                     if r.patient_id == patient and r.flag == "normal")
        summaries[patient] = {
            "en": summarize(patient, followups, alerts, normal, "en"),
            "ur": summarize(patient, followups, alerts, normal, "ur"),
        }

    return {
        "meta": {
            "project": "LabTrend AI",
            "data": "SYNTHETIC labelled demo data - no real patients",
            "disclaimer": "Educational trend summary only, NOT a diagnosis. "
                          "Discuss real reports with your doctor.",
            "seed": seed,
            "patients": len(patients),
            "results": len(results),
            "markers": len({r.marker for r in results}),
            "visits_per_patient": 8,
        },
        "flag_counts": dict(sorted(flag_counts.items())),
        "benchmark": bench,
        "delta_alerts": [vars(a) for a in alerts],
        "followups_top10": [vars(f) for f in followups[:10]],
        "trends_notable": [vars(t) for t in trends if t.direction != "stable"],
        "summaries": summaries,
        "_results": results, "_trends": trends, "_followups": followups,
        "_alerts": alerts,
    }
