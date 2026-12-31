"""Marker registry: canonical units, reference ranges, conversions.

Reference ranges are common adult teaching values for a synthetic demo.
They are NOT a substitute for the reporting laboratory's own ranges and
must never be used to diagnose anyone. See README disclaimer.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Marker:
    key: str
    name: str
    plain_en: str
    plain_ur: str
    canonical_unit: str
    ref_low: float
    ref_high: float
    crit_low: float
    crit_high: float
    plausible_low: float
    plausible_high: float
    # unit -> multiplier to canonical (linear conversions only)
    conversions: dict
    worse_when: str  # "high", "low", "both"
    delta_pct: float  # consecutive % change that triggers a delta check
    delta_abs: float  # ...and at least this absolute change


MARKERS = {
    m.key: m for m in [
        Marker("hba1c", "HbA1c", "long-term blood sugar average", "لمبے عرصے کی اوسط شوگر",
               "%", 4.0, 5.6, 3.0, 10.0, 2.0, 20.0, {"%": 1.0}, "high", 25.0, 1.5),
        Marker("glucose", "Fasting glucose", "blood sugar after fasting", "خالی پیٹ شوگر",
               "mg/dL", 70.0, 99.0, 54.0, 400.0, 20.0, 900.0,
               {"mg/dL": 1.0, "mmol/L": 18.016}, "both", 60.0, 60.0),
        Marker("ldl", "LDL cholesterol", "'bad' cholesterol", "نقصان دہ کولیسٹرول",
               "mg/dL", 50.0, 99.0, 20.0, 190.0, 10.0, 400.0,
               {"mg/dL": 1.0, "mmol/L": 38.67}, "high", 60.0, 50.0),
        Marker("hdl", "HDL cholesterol", "'good' cholesterol", "فائدہ مند کولیسٹرول",
               "mg/dL", 40.0, 100.0, 20.0, 150.0, 5.0, 200.0,
               {"mg/dL": 1.0, "mmol/L": 38.67}, "low", 60.0, 25.0),
        Marker("triglycerides", "Triglycerides", "blood fats", "خون کی چربی",
               "mg/dL", 50.0, 149.0, 25.0, 500.0, 10.0, 2000.0,
               {"mg/dL": 1.0, "mmol/L": 88.57}, "high", 80.0, 120.0),
        Marker("creatinine", "Creatinine", "kidney waste marker", "گردے کی کارکردگی کا نشان",
               "mg/dL", 0.7, 1.3, 0.3, 3.0, 0.1, 15.0,
               {"mg/dL": 1.0, "umol/L": 1.0 / 88.4, "µmol/L": 1.0 / 88.4}, "high", 50.0, 0.5),
        Marker("egfr", "eGFR", "kidney filtering estimate", "گردے کی صفائی کا اندازہ",
               "mL/min/1.73m2", 90.0, 120.0, 30.0, 150.0, 3.0, 200.0,
               {"mL/min/1.73m2": 1.0}, "low", 40.0, 25.0),
        Marker("alt", "ALT", "liver enzyme", "جگر کا انزائم",
               "U/L", 7.0, 56.0, 3.0, 200.0, 1.0, 2000.0,
               {"U/L": 1.0, "IU/L": 1.0}, "high", 100.0, 60.0),
        Marker("hemoglobin", "Hemoglobin", "blood oxygen carrier", "خون میں آکسیجن لے جانے والا حصہ",
               "g/dL", 13.0, 17.0, 7.0, 20.0, 3.0, 25.0,
               {"g/dL": 1.0, "g/L": 0.1}, "both", 25.0, 2.5),
        Marker("tsh", "TSH", "thyroid control signal", "تھائرائیڈ کا اشارہ",
               "mIU/L", 0.4, 4.5, 0.1, 20.0, 0.01, 100.0,
               {"mIU/L": 1.0, "uIU/mL": 1.0, "µIU/mL": 1.0}, "both", 100.0, 4.0),
        Marker("vitamin_d", "Vitamin D", "vitamin D level", "وٹامن ڈی کی مقدار",
               "ng/mL", 30.0, 100.0, 10.0, 150.0, 3.0, 300.0,
               {"ng/mL": 1.0, "nmol/L": 1.0 / 2.496}, "low", 70.0, 25.0),
    ]
}


def convert(marker_key, value, unit):
    """Return canonical value, or None to abstain (missing/unknown unit).

    HbA1c mmol/mol (IFCC) -> % (NGSP) is affine, not linear:
    % = mmol/mol / 10.929 + 2.15.
    """
    marker = MARKERS.get(marker_key)
    if marker is None or value is None or unit is None:
        return None
    unit = str(unit).strip()
    if not unit:
        return None
    if marker_key == "hba1c" and unit == "mmol/mol":
        return value / 10.929 + 2.15
    factor = marker.conversions.get(unit)
    if factor is None:
        return None
    return value * factor
