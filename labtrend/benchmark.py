"""Benchmark against labelled synthetic ground truth.

Flag scores are computed on clean results (excluding injected sample
errors and abstains, which are scored separately) so each failure mode is
measured where it belongs instead of being averaged away.
"""
from .flagging import flag_value, is_abnormal


def _prf(tp, fp, fn):
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return round(precision, 4), round(recall, 4), round(f1, 4)


def benchmark(results, trends, alerts, truth):
    tp = fp = fn = tn = 0
    for r in results:
        if r.flag == "abstain" or r.injected_sample_error:
            continue
        predicted = is_abnormal(r.flag)
        actual = is_abnormal(flag_value(r.marker, r.true_canonical))
        if predicted and actual:
            tp += 1
        elif predicted:
            fp += 1
        elif actual:
            fn += 1
        else:
            tn += 1
    precision, recall, f1 = _prf(tp, fp, fn)

    correct = total = 0
    for t in trends:
        expected = truth["directions"].get(f"{t.patient_id}|{t.marker}")
        if expected is None:
            continue
        total += 1
        correct += int(t.direction == expected)

    alert_keys = {(a.patient_id, a.marker, a.visit_date) for a in alerts}
    injected = {(s["patient"], s["marker"], s["visit"]) for s in truth["sample_errors"]}
    delta_tp = len(alert_keys & injected)
    d_precision, d_recall, d_f1 = _prf(delta_tp, len(alert_keys - injected),
                                       len(injected - alert_keys))

    abstained = sum(1 for r in results if r.flag == "abstain")
    return {
        "flag_precision": precision, "flag_recall": recall, "flag_f1": f1,
        "flag_counts": {"tp": tp, "fp": fp, "fn": fn, "tn": tn},
        "trend_direction_accuracy": round(correct / total, 4) if total else 0.0,
        "trend_series_scored": total, "trend_series_correct": correct,
        "delta_precision": d_precision, "delta_recall": d_recall, "delta_f1": d_f1,
        "delta_alerts": len(alerts), "injected_sample_errors": len(injected),
        "abstains": abstained, "expected_abstains": len(truth["abstains"]),
    }
