"""Delta checks: impossible jumps = possible sample/reporting error.

A delta alert NEVER diagnoses. It only says: this change is too large and
too fast to trust at face value - repeat the test and ask your doctor.
"""
from .markers import MARKERS
from .models import DeltaAlert


def delta_checks(results):
    """results: normalized LabResults. Returns (alerts, suspect_keys).

    suspect_keys = {(patient, marker, visit_date)} of results that look
    like sample errors, so trends/follow-ups can exclude them.
    """
    groups = {}
    for r in results:
        if r.canonical is not None:
            groups.setdefault((r.patient_id, r.marker), []).append(r)

    alerts, suspects = [], set()
    for (patient, marker), rows in groups.items():
        rows.sort(key=lambda r: r.visit_date)
        m = MARKERS[marker]
        for i, r in enumerate(rows):
            # physiologically implausible value
            if not (m.plausible_low <= r.canonical <= m.plausible_high):
                alerts.append(DeltaAlert(patient, marker, r.visit_date,
                                         rows[i - 1].canonical if i else r.canonical,
                                         r.canonical, 0.0,
                                         "value outside plausible range"))
                suspects.add((patient, marker, r.visit_date))
                continue
            if i == 0:
                continue
            if (patient, marker, rows[i - 1].visit_date) in suspects:
                continue  # return-to-baseline after a suspected sample error
            prev = rows[i - 1].canonical
            if prev == 0:
                continue
            pct = (r.canonical - prev) / abs(prev) * 100
            if abs(pct) >= m.delta_pct and abs(r.canonical - prev) >= m.delta_abs:
                # Reverts next visit -> classic sample-error signature.
                reverts = (i + 1 < len(rows)
                           and abs(rows[i + 1].canonical - prev)
                           <= 0.25 * abs(r.canonical - prev))
                reason = ("sudden jump that reverts next visit"
                          if reverts else "sudden jump vs previous visit")
                alerts.append(DeltaAlert(patient, marker, r.visit_date,
                                         round(prev, 3), round(r.canonical, 3),
                                         round(pct, 1), reason))
                if reverts:
                    suspects.add((patient, marker, r.visit_date))
    return alerts, suspects
