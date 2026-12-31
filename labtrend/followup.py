"""Risk-ranked follow-up list: what to discuss with your doctor first.

Score = severity (range-widths outside reference) x (1 + adverse-trend
bonus). Suspected sample errors are excluded - they need a repeat test,
not a discussion about a possibly-wrong number.
"""
from .flagging import severity
from .markers import MARKERS
from .models import FollowUp


def _adverse(marker, direction):
    worse = MARKERS[marker].worse_when
    if worse == "high":
        return direction == "rising"
    if worse == "low":
        return direction == "falling"
    return direction in ("rising", "falling")


def rank_followups(results, trends, suspects):
    latest = {}
    for r in results:
        if r.canonical is None or (r.patient_id, r.marker, r.visit_date) in suspects:
            continue
        key = (r.patient_id, r.marker)
        if key not in latest or r.visit_date > latest[key].visit_date:
            latest[key] = r

    trend_map = {(t.patient_id, t.marker): t for t in trends}
    followups = []
    for (patient, marker), r in latest.items():
        sev = severity(marker, r.canonical)
        if sev <= 0:
            continue
        trend = trend_map.get((patient, marker))
        direction = trend.direction if trend else "stable"
        bonus = 0.6 if _adverse(marker, direction) else 0.0
        if r.flag.startswith("critical"):
            bonus += 1.0
        m = MARKERS[marker]
        followups.append(FollowUp(
            patient, marker, round(r.canonical, 3), m.canonical_unit, r.flag,
            round(sev, 3), direction,
            trend.slope_per_month if trend else 0.0,
            round(sev * (1 + bonus), 3), m.plain_en, m.plain_ur))
    return sorted(followups, key=lambda f: -f.score)
