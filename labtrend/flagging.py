"""Reference-range flagging with abstention."""
from .markers import MARKERS, convert


def flag_value(marker_key, canonical):
    """Flag a canonical value. Abstains on unknown marker / missing value."""
    marker = MARKERS.get(marker_key)
    if marker is None or canonical is None:
        return "abstain"
    if canonical <= marker.crit_low:
        return "critical_low"
    if canonical >= marker.crit_high:
        return "critical_high"
    if canonical < marker.ref_low:
        return "low"
    if canonical > marker.ref_high:
        return "high"
    return "normal"


def normalize_and_flag(result):
    """Fill canonical + flag in place. Unknown/missing unit -> abstain,
    never guess a unit (a wrong guess can be 18x off for glucose)."""
    result.canonical = convert(result.marker, result.value, result.unit)
    result.flag = flag_value(result.marker, result.canonical)
    return result


def is_abnormal(flag):
    return flag in ("low", "high", "critical_low", "critical_high")


def severity(marker_key, canonical):
    """How far outside the reference range, in range-widths. 0 if normal."""
    marker = MARKERS[marker_key]
    width = max(marker.ref_high - marker.ref_low, 1e-9)
    if canonical is None:
        return 0.0
    if canonical > marker.ref_high:
        return (canonical - marker.ref_high) / width
    if canonical < marker.ref_low:
        return (marker.ref_low - canonical) / width
    return 0.0
