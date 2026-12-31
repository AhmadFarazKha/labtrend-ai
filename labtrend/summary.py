"""Plain-language summaries in English and Urdu. No jargon, no diagnosis."""

DISCLAIMER_EN = ("This is an educational summary of synthetic demo data, not a "
                 "diagnosis. Always discuss your real reports with your doctor.")
DISCLAIMER_UR = ("یہ مصنوعی ڈیمو ڈیٹا کا تعلیمی خلاصہ ہے، تشخیص نہیں۔ "
                 "اپنی اصل رپورٹس ہمیشہ اپنے ڈاکٹر سے ضرور زیرِ بحث لائیں۔")


def summarize(patient, followups, alerts, normal_count, lang="en"):
    mine = [f for f in followups if f.patient_id == patient]
    my_alerts = [a for a in alerts if a.patient_id == patient]
    if lang == "ur":
        lines = [f"مریض {patient} کا سادہ خلاصہ (مصنوعی ڈیٹا):"]
        if mine:
            lines.append("ڈاکٹر سے سب سے پہلے ان باتوں پر گفتگو کریں:")
            for f in mine[:3]:
                trend = {"rising": "بڑھ رہا ہے", "falling": "کم ہو رہا ہے",
                         "stable": "تقریباً مستحکم ہے"}[f.trend_direction]
                lines.append(f"- {f.plain_ur}: تازہ قدر {f.latest_value} {f.unit}، {trend}۔")
        else:
            lines.append("کوئی قدر معمول کی حد سے باہر نہیں ملی۔")
        if my_alerts:
            lines.append(f"{len(my_alerts)} قدر اچانک بہت بدلی ہوئی لگی؛ ممکن ہے نمونے کی غلطی ہو، "
                         "دوبارہ ٹیسٹ کروانا بہتر ہوگا۔")
        lines.append(f"معمول کی حد میں موجود قدریں: {normal_count}۔")
        lines.append(DISCLAIMER_UR)
        return "\n".join(lines)

    lines = [f"Plain summary for {patient} (synthetic data):"]
    if mine:
        lines.append("Discuss these with your doctor first:")
        for f in mine[:3]:
            lines.append(f"- Your {f.plain_en} is {f.latest_value} {f.unit} "
                         f"and is {f.trend_direction} over time.")
    else:
        lines.append("Nothing was outside the usual range.")
    if my_alerts:
        lines.append(f"{len(my_alerts)} value(s) jumped suddenly in a way that "
                     "looks like a possible sample error - a repeat test is suggested.")
    lines.append(f"Values inside the usual range: {normal_count}.")
    lines.append(DISCLAIMER_EN)
    return "\n".join(lines)
