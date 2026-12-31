"""LabTrend AI tests. Synthetic data only; not a diagnosis tool."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from labtrend.benchmark import benchmark
from labtrend.delta import delta_checks
from labtrend.flagging import flag_value, normalize_and_flag, severity
from labtrend.followup import rank_followups
from labtrend.markers import MARKERS, convert
from labtrend.models import LabResult
from labtrend.pipeline import run
from labtrend.summary import summarize
from labtrend.synthetic import generate
from labtrend.trends import analyze_trend, linear_slope


def result(marker, value, unit, patient="T", date="2026-01-01"):
    return normalize_and_flag(LabResult(patient, date, marker, value, unit))


class TestConversion(unittest.TestCase):
    def test_glucose_mmol(self):
        self.assertAlmostEqual(convert("glucose", 5.5, "mmol/L"), 99.088, places=2)

    def test_glucose_mgdl_identity(self):
        self.assertEqual(convert("glucose", 95, "mg/dL"), 95)

    def test_ldl_mmol(self):
        self.assertAlmostEqual(convert("ldl", 2.6, "mmol/L"), 100.54, places=1)

    def test_creatinine_umol(self):
        self.assertAlmostEqual(convert("creatinine", 88.4, "umol/L"), 1.0, places=3)

    def test_hemoglobin_gl(self):
        self.assertAlmostEqual(convert("hemoglobin", 145, "g/L"), 14.5)

    def test_vitamin_d_nmol(self):
        self.assertAlmostEqual(convert("vitamin_d", 74.88, "nmol/L"), 30.0, places=1)

    def test_hba1c_mmol_mol_affine(self):
        self.assertAlmostEqual(convert("hba1c", 42, "mmol/mol"), 5.99, places=1)

    def test_triglycerides_mmol(self):
        self.assertAlmostEqual(convert("triglycerides", 1.7, "mmol/L"), 150.57, places=1)

    def test_missing_unit_abstains(self):
        self.assertIsNone(convert("glucose", 95, None))
        self.assertIsNone(convert("glucose", 95, ""))

    def test_unknown_unit_abstains(self):
        self.assertIsNone(convert("glucose", 95, "mg%"))

    def test_unknown_marker_abstains(self):
        self.assertIsNone(convert("mystery", 1, "mg/dL"))


class TestFlagging(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(result("glucose", 90, "mg/dL").flag, "normal")

    def test_high(self):
        self.assertEqual(result("glucose", 140, "mg/dL").flag, "high")

    def test_low(self):
        self.assertEqual(result("hemoglobin", 11.0, "g/dL").flag, "low")

    def test_critical_high(self):
        self.assertEqual(result("glucose", 450, "mg/dL").flag, "critical_high")

    def test_critical_low(self):
        self.assertEqual(result("egfr", 25, "mL/min/1.73m2").flag, "critical_low")

    def test_abstain_flag(self):
        self.assertEqual(result("glucose", 90, None).flag, "abstain")

    def test_flag_value_none(self):
        self.assertEqual(flag_value("glucose", None), "abstain")

    def test_severity_zero_when_normal(self):
        self.assertEqual(severity("glucose", 90), 0.0)

    def test_severity_grows_outside_range(self):
        self.assertGreater(severity("glucose", 200), severity("glucose", 120))


class TestTrends(unittest.TestCase):
    def test_slope_positive(self):
        self.assertAlmostEqual(linear_slope([0, 1, 2], [1, 3, 5]), 2.0)

    def test_slope_degenerate(self):
        self.assertEqual(linear_slope([1], [5]), 0.0)
        self.assertEqual(linear_slope([2, 2], [1, 9]), 0.0)

    def test_rising_drift(self):
        pts = [(f"2026-0{i+1}-01", 5.0 + 0.3 * i) for i in range(6)]
        t = analyze_trend("T", "hba1c", pts)
        self.assertEqual(t.direction, "rising")
        self.assertEqual(t.pattern, "gradual_drift")
        self.assertGreater(t.slope_per_month, 0)

    def test_falling(self):
        pts = [(f"2026-0{i+1}-01", 9.0 - 0.4 * i) for i in range(6)]
        self.assertEqual(analyze_trend("T", "hba1c", pts).direction, "falling")

    def test_stable(self):
        pts = [(f"2026-0{i+1}-01", 5.2 + (0.03 if i % 2 else -0.03)) for i in range(6)]
        t = analyze_trend("T", "hba1c", pts)
        self.assertEqual(t.direction, "stable")
        self.assertEqual(t.pattern, "stable")

    def test_pct_change_and_cv(self):
        pts = [("2026-01-01", 100.0), ("2026-07-01", 150.0)]
        t = analyze_trend("T", "glucose", pts)
        self.assertAlmostEqual(t.pct_change, 50.0)
        self.assertGreater(t.variability_cv, 0)

    def test_empty_points(self):
        self.assertIsNone(analyze_trend("T", "glucose", []))


class TestDelta(unittest.TestCase):
    def series(self, values, marker="creatinine", unit="mg/dL"):
        return [result(marker, v, unit, date=f"2026-0{i+1}-01")
                for i, v in enumerate(values)]

    def test_impossible_jump_reverts(self):
        alerts, suspects = delta_checks(self.series([1.0, 1.05, 3.9, 1.02]))
        self.assertEqual(len(alerts), 1)
        self.assertIn(("T", "creatinine", "2026-03-01"), suspects)
        self.assertIn("repeat test", alerts[0].advice)

    def test_gradual_change_no_alert(self):
        alerts, _ = delta_checks(self.series([1.0, 1.1, 1.2, 1.3]))
        self.assertEqual(alerts, [])

    def test_implausible_value_alerts(self):
        alerts, suspects = delta_checks(self.series([14.0], "hemoglobin", "g/dL")
                                        + self.series([40.0], "hemoglobin", "g/dL"))
        self.assertTrue(alerts)

    def test_small_absolute_change_no_alert(self):
        # 60% relative but tiny absolute creatinine change: no delta alert
        alerts, _ = delta_checks(self.series([0.5, 0.8]))
        self.assertEqual(alerts, [])


class TestSyntheticAndPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = run()

    def test_deterministic_seed(self):
        a, _ = generate()
        b, _ = generate()
        self.assertEqual([(r.patient_id, r.marker, r.value) for r in a],
                         [(r.patient_id, r.marker, r.value) for r in b])

    def test_shape(self):
        self.assertEqual(self.out["meta"]["patients"], 6)
        self.assertEqual(self.out["meta"]["results"], 6 * 8 * 11)
        self.assertEqual(self.out["meta"]["markers"], 11)

    def test_abstains_match_injected(self):
        b = self.out["benchmark"]
        self.assertEqual(b["abstains"], b["expected_abstains"])
        self.assertGreater(b["abstains"], 0)

    def test_flag_f1_high(self):
        self.assertGreaterEqual(self.out["benchmark"]["flag_f1"], 0.9)

    def test_trend_accuracy_reasonable(self):
        self.assertGreaterEqual(
            self.out["benchmark"]["trend_direction_accuracy"], 0.75)

    def test_delta_recall(self):
        self.assertGreaterEqual(self.out["benchmark"]["delta_recall"], 0.75)

    def test_followups_sorted_and_abnormal(self):
        scores = [f["score"] for f in self.out["followups_top10"]]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertTrue(all(f["flag"] != "normal"
                            for f in self.out["followups_top10"]))

    def test_summaries_both_languages_with_disclaimer(self):
        for s in self.out["summaries"].values():
            self.assertIn("not a diagnosis", s["en"])
            self.assertIn("ڈاکٹر", s["ur"])

    def test_no_real_patient_claims(self):
        self.assertIn("SYNTHETIC", self.out["meta"]["data"])


class TestFollowupAndSummary(unittest.TestCase):
    def test_rank_excludes_suspects_and_normals(self):
        rows = [result("hba1c", 9.0, "%", date="2026-01-01"),
                result("glucose", 90, "mg/dL", date="2026-01-01")]
        ranked = rank_followups(rows, [], {("T", "hba1c", "2026-01-01")})
        self.assertEqual(ranked, [])

    def test_summary_english(self):
        text = summarize("T", [], [], 5, "en")
        self.assertIn("Nothing was outside", text)

    def test_summary_urdu(self):
        text = summarize("T", [], [], 5, "ur")
        self.assertIn("خلاصہ", text)

    def test_all_markers_have_plain_names(self):
        for m in MARKERS.values():
            self.assertTrue(m.plain_en and m.plain_ur)


if __name__ == "__main__":
    unittest.main()
