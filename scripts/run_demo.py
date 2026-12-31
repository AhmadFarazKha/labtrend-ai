#!/usr/bin/env python3
"""Run LabTrend AI on labelled synthetic data; write outputs/ + charts."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from labtrend.pipeline import run


def main():
    out = run()
    results, followups = out.pop("_results"), out.pop("_followups")
    out.pop("_trends"); out.pop("_alerts")
    outputs = ROOT / "outputs"
    outputs.mkdir(exist_ok=True)
    (outputs / "results.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    try:
        from labtrend.charts import flag_chart, followup_chart, hba1c_chart
        hba1c_chart(results, outputs / "hba1c_trends.png")
        flag_chart(out["flag_counts"], outputs / "flag_counts.png")
        followup_chart(followups, outputs / "followup_ranking.png")
        charts = "3 PNG charts written"
    except ImportError:
        charts = "Pillow not installed - charts skipped (pip install Pillow)"

    b, m = out["benchmark"], out["meta"]
    print("LabTrend AI - SYNTHETIC demo (not a diagnosis)")
    print(f"patients={m['patients']} results={m['results']} markers={m['markers']} seed={m['seed']}")
    print(f"flags={out['flag_counts']}")
    print(f"flag precision={b['flag_precision']} recall={b['flag_recall']} F1={b['flag_f1']}")
    print(f"trend-direction accuracy={b['trend_direction_accuracy']} "
          f"({b['trend_series_correct']}/{b['trend_series_scored']} series)")
    print(f"delta-check precision={b['delta_precision']} recall={b['delta_recall']} "
          f"alerts={b['delta_alerts']} injected={b['injected_sample_errors']}")
    print(f"abstains={b['abstains']} (expected {b['expected_abstains']})")
    print("top follow-ups:")
    for f in out["followups_top10"][:5]:
        print(f"  {f['patient_id']} {f['marker']} {f['latest_value']}{f['unit']} "
              f"{f['flag']} {f['trend_direction']} score={f['score']}")
    print(charts)
    print("wrote outputs/results.json")


if __name__ == "__main__":
    main()
