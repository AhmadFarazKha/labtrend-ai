"""Data models (stdlib dataclasses only)."""
from dataclasses import dataclass, field


@dataclass
class LabResult:
    patient_id: str
    visit_date: str          # ISO date, synthetic
    marker: str
    value: float             # as reported
    unit: str | None         # as reported; None/unknown -> abstain
    canonical: float | None = None   # filled by normalization
    flag: str = "abstain"    # low|normal|high|critical_low|critical_high|abstain
    # synthetic ground truth (never present for real data; demo only)
    true_canonical: float | None = None
    injected_sample_error: bool = False


@dataclass
class Trend:
    patient_id: str
    marker: str
    n: int
    slope_per_month: float
    pct_change: float
    variability_cv: float    # coefficient of variation %
    direction: str           # rising|falling|stable
    pattern: str             # gradual_drift|sudden_jump|stable|variable
    first_value: float
    last_value: float
    months: float


@dataclass
class DeltaAlert:
    patient_id: str
    marker: str
    visit_date: str
    previous: float
    current: float
    pct_change: float
    reason: str
    advice: str = "Possible sample/reporting error - repeat test suggested; discuss with your doctor. This is not a diagnosis."


@dataclass
class FollowUp:
    patient_id: str
    marker: str
    latest_value: float
    unit: str
    flag: str
    severity: float
    trend_direction: str
    slope_per_month: float
    score: float
    plain_en: str
    plain_ur: str
