"""Trend analysis: slope/month, % change, variability, jump vs drift."""
import math
import statistics
from datetime import date

from .models import Trend

# A marker counts as rising/falling when the fitted slope moves it by at
# least this fraction of its mean per month.
DIRECTION_PCT_PER_MONTH = 0.8


def _months(d0, d1):
    return max((d1 - d0).days / 30.44, 0.0)


def linear_slope(xs, ys):
    """Least-squares slope; 0.0 for degenerate input."""
    n = len(xs)
    if n < 2:
        return 0.0
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    denom = sum((x - mx) ** 2 for x in xs)
    if denom == 0:
        return 0.0
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / denom


def analyze_trend(patient_id, marker, points):
    """points: list of (iso_date, canonical_value), any order."""
    pts = sorted(points)
    if not pts:
        return None
    dates = [date.fromisoformat(d) for d, _ in pts]
    values = [v for _, v in pts]
    xs = [_months(dates[0], d) for d in dates]
    months = xs[-1]
    slope = linear_slope(xs, values)
    mean = statistics.fmean(values)
    pct_change = (values[-1] - values[0]) / values[0] * 100 if values[0] else 0.0
    cv = (statistics.pstdev(values) / mean * 100) if len(values) > 1 and mean else 0.0

    slope_pct = slope / mean * 100 if mean else 0.0
    if slope_pct >= DIRECTION_PCT_PER_MONTH:
        direction = "rising"
    elif slope_pct <= -DIRECTION_PCT_PER_MONTH:
        direction = "falling"
    else:
        direction = "stable"

    # Pattern: one step dominating total movement = sudden jump; steady
    # same-sign steps = gradual drift; high scatter, no direction = variable.
    steps = [abs(values[i + 1] - values[i]) for i in range(len(values) - 1)]
    total_step = sum(steps)
    biggest_share = (max(steps) / total_step) if total_step else 0.0
    if direction == "stable" and cv < 8:
        pattern = "stable"
    elif biggest_share >= 0.55 and len(values) >= 4:
        pattern = "sudden_jump"
    elif direction != "stable":
        pattern = "gradual_drift"
    else:
        pattern = "variable"

    return Trend(patient_id, marker, len(values), round(slope, 4),
                 round(pct_change, 2), round(cv, 2), direction, pattern,
                 values[0], values[-1], round(months, 2))


def group_points(results):
    """{(patient, marker): [(date, canonical), ...]} skipping abstains."""
    groups = {}
    for r in results:
        if r.canonical is None:
            continue
        groups.setdefault((r.patient_id, r.marker), []).append((r.visit_date, r.canonical))
    return groups
