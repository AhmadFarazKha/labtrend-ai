"""PNG charts from real run output (Pillow; demo tooling only)."""
from PIL import Image, ImageDraw, ImageFont

COLORS = [(231, 76, 60), (52, 152, 219), (46, 204, 113),
          (243, 156, 18), (155, 89, 182), (26, 188, 156)]


def _font(size, bold=True):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    try:
        return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{name}", size)
    except Exception:
        return ImageFont.load_default()


def hba1c_chart(results, path):
    """HbA1c trajectories per synthetic patient with reference band."""
    W, H = 1100, 620
    img = Image.new("RGB", (W, H), (250, 252, 255))
    d = ImageDraw.Draw(img)
    d.text((40, 25), "HbA1c trend per synthetic patient (reference 4.0-5.6%)",
           font=_font(26), fill=(20, 40, 60))
    x0, y0, x1, y1 = 90, 90, 1040, 520
    lo, hi = 3.5, 10.0

    def Y(v):
        return y1 - (v - lo) / (hi - lo) * (y1 - y0)

    d.rectangle([x0, Y(5.6), x1, Y(4.0)], fill=(215, 245, 225))
    for v in (4, 5, 6, 7, 8, 9, 10):
        d.line([x0, Y(v), x1, Y(v)], fill=(225, 232, 240))
        d.text((45, Y(v) - 12), f"{v}%", font=_font(18, False), fill=(90, 110, 130))
    patients = sorted({r.patient_id for r in results})
    for idx, patient in enumerate(patients):
        rows = sorted([r for r in results if r.patient_id == patient
                       and r.marker == "hba1c" and r.canonical is not None],
                      key=lambda r: r.visit_date)
        pts = [(x0 + i * (x1 - x0) / max(len(rows) - 1, 1), Y(r.canonical))
               for i, r in enumerate(rows)]
        d.line(pts, fill=COLORS[idx], width=4)
        for p in pts:
            d.ellipse([p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6], fill=COLORS[idx])
        d.text((x0 + idx * 160, 545), patient, font=_font(20), fill=COLORS[idx])
    d.text((40, 580), "SYNTHETIC data - educational only, not a diagnosis.",
           font=_font(18, False), fill=(160, 90, 20))
    img.save(path)


def flag_chart(flag_counts, path):
    W, H = 1100, 560
    img = Image.new("RGB", (W, H), (250, 252, 255))
    d = ImageDraw.Draw(img)
    d.text((40, 25), "Reference-range flags across all synthetic results",
           font=_font(26), fill=(20, 40, 60))
    order = ["normal", "low", "high", "critical_low", "critical_high", "abstain"]
    palette = {"normal": (46, 204, 113), "low": (52, 152, 219),
               "high": (243, 156, 18), "critical_low": (155, 89, 182),
               "critical_high": (231, 76, 60), "abstain": (140, 150, 160)}
    peak = max(flag_counts.values()) if flag_counts else 1
    y = 100
    for key in order:
        value = flag_counts.get(key, 0)
        d.text((40, y + 8), key, font=_font(21), fill=(20, 40, 60))
        d.rounded_rectangle([300, y, 300 + int(680 * value / peak), y + 44],
                            8, fill=palette[key])
        d.text((310 + int(680 * value / peak), y + 8), str(value),
               font=_font(21), fill=(20, 40, 60))
        y += 68
    d.text((40, y + 10), "Abstain = missing/unknown unit; the system refuses to guess.",
           font=_font(18, False), fill=(90, 110, 130))
    img.save(path)


def followup_chart(followups, path):
    W, H = 1100, 620
    img = Image.new("RGB", (W, H), (250, 252, 255))
    d = ImageDraw.Draw(img)
    d.text((40, 25), "Top follow-ups to discuss with a doctor (severity x trend)",
           font=_font(25), fill=(20, 40, 60))
    top = followups[:8]
    peak = max((f.score for f in top), default=1) or 1
    y = 90
    for i, f in enumerate(top):
        label = f"{f.patient_id} {f.marker} {f.latest_value}{f.unit} {f.trend_direction}"
        d.text((40, y + 6), label, font=_font(19), fill=(20, 40, 60))
        d.rounded_rectangle([40, y + 34, 40 + int(900 * f.score / peak), y + 54],
                            6, fill=COLORS[i % len(COLORS)])
        d.text((55 + int(900 * f.score / peak), y + 32), f"{f.score:.2f}",
               font=_font(18), fill=(20, 40, 60))
        y += 62
    d.text((40, y + 8), "Synthetic data. Ranking aid only - not a diagnosis or treatment advice.",
           font=_font(18, False), fill=(160, 90, 20))
    img.save(path)
