# LinkedIn post — LabTrend AI (attach media/presentation.mp4)

Your lab reports are telling a story over time. Most of us only ever read one page of it.

I built LabTrend AI, a trend guardian for lab reports. It takes multi-visit lab panels — HbA1c, fasting glucose, cholesterol, kidney and liver markers, thyroid, vitamin D — and answers the questions a single report cannot: am I getting better, drifting worse, stable… or looking at a lab error?

The messy parts are where the engineering lives. Reports arrive in mixed units (glucose in mg/dL from one lab, mmol/L from another — 18x apart), sometimes with no unit at all. My system normalizes units safely and abstains rather than guessing. Delta checks catch impossible jumps and say "repeat test suggested" instead of pretending to diagnose. Then it ranks what to discuss with your doctor first, by severity and trend, and explains it in plain English and Urdu.

Measured on labelled synthetic data (6 patients × 8 visits × 11 markers = 528 results): flagging F1 1.00, trend-direction accuracy 92.4% (61/66 series), all 4 injected sample errors caught, and 4/4 safe abstains on missing units. 44 tests, pure Python stdlib core, complete open-source code, 4-language dashboard.

To be clear: this is an educational trend summary on synthetic data, not a diagnosis. That honesty is a feature, not a footnote.

Simple version: imagine your father's sugar reports from the last two years kept in a drawer. This tool lines them up, shows whether sugar is slowly rising, warns if one report looks like a lab mistake, and tells you which two things to ask the doctor about first — in easy Urdu, so the whole family understands.

سادہ الفاظ میں: اگر گھر میں دو سال کی شوگر رپورٹس دراز میں پڑی ہوں تو یہ نظام انہیں ترتیب دے کر دکھاتا ہے کہ شوگر آہستہ آہستہ بڑھ رہی ہے یا کم ہو رہی ہے، کون سی رپورٹ لیب کی غلطی لگتی ہے، اور ڈاکٹر سے پہلے کن باتوں پر گفتگو کرنی چاہیے — آسان اردو میں، تاکہ پورا خاندان سمجھ سکے۔

I'm Ahmad Faraz Khan, Senior Full-Stack AI Engineer based in Islamabad, working with teams in Rawalpindi, across Pakistan, and remote worldwide. I build production AI systems — RAG, LLM agents, computer vision, document AI and full-stack AI products — with measured results and honest limits. Open to roles: AI Engineer, Machine Learning Engineer, Forward Deployed Engineer and Full-Stack AI roles, remote worldwide and on-site.

Code: github.com/AhmadFarazKha/labtrend-ai

#ArtificialIntelligence #MachineLearning #HealthTech #MedicalAI #DocumentAI #Python #DataScience #LLM #AIEngineer #SoftwareEngineering #DigitalHealth #HealthInformatics #OpenSource #BuildInPublic #Islamabad #Rawalpindi #Pakistan #RemoteWork #TechForGood #UrduAI
