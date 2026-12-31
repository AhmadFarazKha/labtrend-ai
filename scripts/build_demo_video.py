#!/usr/bin/env python3
"""Build media/presentation.mp4 (~30s) and media/workflow.mp4 (~25s),
1280x720, Pillow frames + ffmpeg, from the REAL demo run numbers.
All data shown is SYNTHETIC. Educational only - not a diagnosis.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 10


def font(size, bold=True):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    try:
        return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{name}", size)
    except Exception:
        return ImageFont.load_default()


def base(bg=(10, 55, 75)):
    img = Image.new("RGB", (W, H), bg)
    return img, ImageDraw.Draw(img)


def wrap(d, text, xy, fnt, fill, width=1120, gap=10):
    x, y = xy
    words, line = text.split(), ""
    for word in words:
        trial = f"{line} {word}".strip()
        if d.textlength(trial, font=fnt) > width and line:
            d.text((x, y), line, font=fnt, fill=fill)
            y += fnt.size + gap
            line = word
        else:
            line = trial
    if line:
        d.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + gap
    return y


def footer(d, text="SYNTHETIC data - educational only, NOT a diagnosis. Discuss real reports with your doctor."):
    d.text((60, 665), text, font=font(21, False), fill=(255, 214, 140))


def load_results():
    path = ROOT / "outputs" / "results.json"
    if not path.exists():
        subprocess.run([sys.executable, str(ROOT / "scripts" / "run_demo.py")],
                       check=True, cwd=ROOT)
    return json.loads(path.read_text(encoding="utf-8"))


def presentation_scenes(r):
    b, m = r["benchmark"], r["meta"]
    scenes = []

    img, d = base((8, 90, 110))  # hook
    d.text((60, 60), "LabTrend AI", font=font(78), fill=(255, 255, 255))
    wrap(d, "Your lab reports are a story over time - not single numbers.",
         (60, 175), font(40), (190, 240, 255))
    wrap(d, "One report says 'high'. Eight reports say whether you are "
            "getting better, drifting worse, or looking at a lab error.",
         (60, 300), font(31, False), (235, 248, 255))
    d.rounded_rectangle([60, 470, 1220, 600], 18, fill=(255, 255, 255))
    d.text((95, 495), "Trend guardian for lab reports", font=font(36), fill=(8, 90, 110))
    d.text((95, 545), "English + Urdu plain summaries - discuss with your doctor",
           font=font(26, False), fill=(60, 90, 110))
    footer(d); scenes.append(img)

    img, d = base()  # problem
    d.text((60, 50), "The real-world mess", font=font(48), fill=(255, 255, 255))
    rows = [("MIXED UNITS", "glucose in mg/dL here, mmol/L there - 18x apart"),
            ("MISSING UNITS", "a number with no unit is a guess waiting to happen"),
            ("SAMPLE ERRORS", "one bad tube looks like a sudden health crash"),
            ("NO STORY", "families keep paper reports; nobody sees the trend")]
    y = 150
    for name, desc in rows:
        d.rounded_rectangle([60, y, 1220, y + 100], 16, fill=(18, 75, 95),
                            outline=(90, 200, 220), width=3)
        d.text((95, y + 28), name, font=font(32), fill=(140, 230, 255))
        d.text((470, y + 34), desc, font=font(25, False), fill=(240, 250, 255))
        y += 122
    footer(d); scenes.append(img)

    img, d = base()  # real chart
    d.text((60, 40), "Real output: HbA1c story per synthetic patient",
           font=font(38), fill=(255, 255, 255))
    chart = Image.open(ROOT / "outputs" / "hba1c_trends.png").resize((1160, 540))
    img.paste(chart, (60, 115)); footer(d); scenes.append(img)

    img, d = base()  # innovation
    d.text((60, 50), "What is different here?", font=font(48), fill=(255, 255, 255))
    points = ["Abstains on missing/unknown units - never guesses",
              "Delta checks catch impossible jumps: 'repeat test suggested'",
              "Follow-ups ranked by severity x adverse trend",
              "Plain English + Urdu summaries, doctor-first framing",
              "Scored against labelled ground truth, not vibes"]
    y = 160
    for p in points:
        d.ellipse([70, y + 12, 92, y + 34], fill=(46, 204, 113))
        y = wrap(d, p, (120, y), font(31), (240, 250, 255), width=1060) + 22
    footer(d); scenes.append(img)

    img, d = base((10, 70, 60))  # measured results
    d.text((60, 50), "Measured on labelled synthetic data", font=font(44),
           fill=(255, 255, 255))
    stats = [(f"{m['results']}", "results, 6 patients x 8 visits x 11 markers"),
             (f"F1 {b['flag_f1']}", f"flag precision {b['flag_precision']} / recall {b['flag_recall']}"),
             (f"{int(b['trend_direction_accuracy'] * 100)}%",
              f"trend direction ({b['trend_series_correct']}/{b['trend_series_scored']} series)"),
             (f"{b['delta_alerts']}/{b['injected_sample_errors']}",
              "delta alerts vs injected sample errors"),
             (f"{b['abstains']}", "safe abstains on missing/unknown units")]
    y = 145
    for big, small in stats:
        d.text((70, y), big, font=font(40), fill=(140, 255, 200))
        d.text((430, y + 8), small, font=font(27, False), fill=(240, 255, 248))
        y += 92
    footer(d); scenes.append(img)

    img, d = base((8, 90, 110))  # close / success framing
    d.text((60, 70), "Built, tested, measured.", font=font(54), fill=(255, 255, 255))
    wrap(d, "Complete open-source code, 30+ tests, real charts, honest limits. "
            "This is the proof-of-work standard I bring to every AI build.",
         (60, 170), font(32, False), (225, 245, 255))
    d.rounded_rectangle([60, 360, 1220, 500], 18, fill=(255, 255, 255))
    d.text((95, 390), "github.com/AhmadFarazKha/labtrend-ai", font=font(38),
           fill=(8, 90, 110))
    d.text((95, 445), "Ahmad Faraz Khan - open to AI roles, Islamabad / remote worldwide",
           font=font(25, False), fill=(60, 90, 110))
    footer(d); scenes.append(img)
    return scenes


def workflow_scenes(r):
    b = r["benchmark"]
    steps = [
        ("1  INPUT", "Multi-visit lab panels arrive as reported: mixed units, "
         "missing units, occasional impossible values. Synthetic demo: "
         f"{r['meta']['results']} results."),
        ("2  NORMALIZE + FLAG", "Units converted to one canonical scale "
         "(mg/dL, mmol/L, umol/L, g/L, nmol/L, HbA1c mmol/mol). "
         "Missing/unknown unit -> abstain, never guess."),
        ("3  DELTA CHECK", "Impossible jumps flagged as possible sample "
         "errors: 'repeat test suggested'. Excluded from trends so one "
         "bad tube cannot fake a story."),
        ("4  TRENDS", "Slope per month, % change, variability; gradual "
         "drift separated from sudden jump for every patient-marker series."),
        ("5  OUTPUT", f"Ranked follow-ups (severity x trend), plain English + "
         f"Urdu summaries, benchmark F1 {b['flag_f1']}, charts + JSON. "
         "Doctor-first, never a diagnosis."),
    ]
    scenes = []
    for i, (title, body) in enumerate(steps):
        img, d = base((12, 60, 85))
        d.text((60, 55), "LabTrend AI workflow", font=font(34), fill=(150, 220, 240))
        for j in range(len(steps)):
            color = (46, 204, 113) if j <= i else (70, 110, 130)
            d.rounded_rectangle([60 + j * 230, 130, 260 + j * 230, 150], 8, fill=color)
        d.text((60, 210), title, font=font(52), fill=(255, 255, 255))
        wrap(d, body, (60, 310), font(33, False), (235, 248, 255))
        footer(d); scenes.append(img)
    return scenes


def encode(scenes, seconds_each, out_path):
    with tempfile.TemporaryDirectory() as tmp:
        frame = 0
        for scene in scenes:
            for k in range(int(seconds_each * FPS)):
                # gentle zoom so every scene moves
                zoom = 1.0 + 0.035 * k / max(int(seconds_each * FPS) - 1, 1)
                cw, ch = int(W / zoom), int(H / zoom)
                x, y = (W - cw) // 2, (H - ch) // 2
                scene.crop((x, y, x + cw, y + ch)).resize((W, H)).save(
                    f"{tmp}/f{frame:05d}.png")
                frame += 1
        subprocess.run(
            ["ffmpeg", "-y", "-framerate", str(FPS), "-i", f"{tmp}/f%05d.png",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
             "-movflags", "+faststart", str(out_path)],
            check=True, capture_output=True)
    print(f"wrote {out_path} ({len(scenes) * seconds_each:.0f}s planned)")


def main():
    results = load_results()
    media = ROOT / "media"
    media.mkdir(exist_ok=True)
    encode(presentation_scenes(results), 5.0, media / "presentation.mp4")
    encode(workflow_scenes(results), 5.0, media / "workflow.mp4")


if __name__ == "__main__":
    main()
