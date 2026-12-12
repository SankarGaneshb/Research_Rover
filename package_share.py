"""Package all executive visuals, dashboard, and code into an easy-to-share bundle."""

import os
import base64
import zipfile
from pathlib import Path

ROVER_DIR = Path(__file__).resolve().parent
BRAIN_DIR = Path(os.environ.get("RESEARCH_ROVER_CHARTS_DIR", ROVER_DIR / "JAK2_Presentation_Pack" / "visual_charts"))

# 1. Base64-encode the 4 images
img_names = [
    "radar_scorecard_comparison.png",
    "sweetspot_quadrant_analysis.png",
    "kinome_selectivity_comparison.png",
    "screening_attrition_funnel.png"
]
imgs = {}
for name in img_names:
    p = BRAIN_DIR / name
    if p.exists():
        with open(p, "rb") as f:
            imgs[name] = "data:image/png;base64," + base64.b64encode(f.read()).decode("utf-8")
    else:
        imgs[name] = ""

# 2. Build self-contained HTML report
html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>JAK2 Kinase Inhibitor TPP & Multi-Agent Screening Funnel</title>
  <style>
    body {{
      background-color: #0f172a;
      color: #f8fafc;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      margin: 0;
      padding: 24px;
      line-height: 1.6;
    }}
    .container {{
      max-width: 1040px;
      margin: 0 auto;
    }}
    .card {{
      background-color: #1e293b;
      border: 1px solid #334155;
      border-radius: 16px;
      padding: 24px;
      margin-bottom: 24px;
      box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2);
    }}
    .badge {{
      display: inline-block;
      padding: 4px 12px;
      border-radius: 9999px;
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
    }}
    .badge-blue {{ background-color: rgba(59, 130, 246, 0.15); color: #60a5fa; border: 1px solid rgba(59, 130, 246, 0.3); }}
    .badge-green {{ background-color: rgba(16, 185, 129, 0.15); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.3); }}
    .badge-rose {{ background-color: rgba(239, 68, 68, 0.15); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.3); }}
    .badge-amber {{ background-color: rgba(245, 158, 11, 0.15); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.3); }}
    .grid-2 {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
      gap: 20px;
    }}
    .grid-4 {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 16px;
    }}
    .kpi {{
      background-color: #0b1120;
      border: 1px solid #334155;
      border-radius: 12px;
      padding: 16px;
    }}
    .kpi-title {{ font-size: 12px; color: #94a3b8; text-transform: uppercase; }}
    .kpi-val {{ font-size: 24px; font-weight: 800; margin-top: 4px; }}
    .img-box {{
      text-align: center;
      margin: 14px 0;
      border-radius: 12px;
      overflow: hidden;
      border: 1px solid #334155;
      background-color: #0b1120;
      padding: 12px;
    }}
    .img-box img {{
      max-width: 100%;
      height: auto;
      border-radius: 8px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      margin-top: 12px;
      font-size: 14px;
    }}
    th, td {{
      padding: 12px 14px;
      text-align: left;
      border-bottom: 1px solid #334155;
    }}
    th {{
      background-color: #0b1120;
      color: #94a3b8;
      font-size: 12px;
      text-transform: uppercase;
    }}
  </style>
</head>
<body>
  <div class="container">

    <!-- Executive Title & KPIs -->
    <div class="card">
      <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:12px;">
        <div>
          <span class="badge badge-blue">Illustrative Research Triage Demo</span>
          <h1 style="font-size:26px; font-weight:800; margin-top:8px;">JAK2 Kinase Inhibitor Portfolio Triage</h1>
          <p style="color:#94a3b8; font-size:14px; margin-top:4px;">
            Target Product Profile (TPP) &amp; Multi-Agent Screening Cascade (Synthetic Demo — Requires Expert Review &amp; Experimental Confirmation)
          </p>
        </div>
        <div style="text-align:right;">
          <div style="font-size:12px; color:#94a3b8;">Target Indication</div>
          <div style="font-weight:700; color:#34d399;">MPN Oncology (JAK2 Selective — Prototype)</div>
        </div>
      </div>

      <div class="grid-4" style="margin-top:20px;">
        <div class="kpi">
          <div class="kpi-title">Demo Analogs</div>
          <div class="kpi-val">3 Illustrative</div>
        </div>
        <div class="kpi">
          <div class="kpi-title">Provenance Status</div>
          <div class="kpi-val" style="color:#fbbf24;">Synthetic / Hold</div>
        </div>
        <div class="kpi">
          <div class="kpi-title">Top Demo MPO</div>
          <div class="kpi-val" style="color:#60a5fa;">Illustrative</div>
        </div>
        <div class="kpi">
          <div class="kpi-title">Decision Scope</div>
          <div class="kpi-val" style="color:#f87171;">Triage Only</div>
        </div>
      </div>
    </div>

    <!-- 4 Visual Decision Figures -->
    <div class="card">
      <h2 style="font-size:18px; font-weight:700; margin-bottom:6px;">Executive Decision Graphics</h2>
      <p style="color:#94a3b8; font-size:14px; margin-bottom:20px;">
        Visual breakdown showing how the AI screening funnel eliminates toxic, greasy, and non-selective compounds early.
      </p>

      <div class="grid-2">
        <div>
          <h3 style="font-size:15px; font-weight:700; margin-bottom:4px;">1. The 5-Pillar Radar Scorecard</h3>
          <p style="font-size:12px; color:#94a3b8;">Target: Outer green ring shows balanced fit across Potency, Selectivity, and Liver Safety.</p>
          <div class="img-box"><img src="{imgs['radar_scorecard_comparison.png']}" alt="Radar Chart"></div>
        </div>

        <div>
          <h3 style="font-size:15px; font-weight:700; margin-bottom:4px;">2. The Drug-Hunter's Sweet Spot</h3>
          <p style="font-size:12px; color:#94a3b8;">Separates true binding efficiency (top-left) from greasy artificial potency (top-right).</p>
          <div class="img-box"><img src="{imgs['sweetspot_quadrant_analysis.png']}" alt="Sweet Spot Quadrant"></div>
        </div>

        <div>
          <h3 style="font-size:15px; font-weight:700; margin-bottom:4px;">3. Kinome Isoform Selectivity</h3>
          <p style="font-size:12px; color:#94a3b8;">Log scale: Low bar on JAK2 = high potency; tall bars on JAK1/3 = immune system preserved.</p>
          <div class="img-box"><img src="{imgs['kinome_selectivity_comparison.png']}" alt="Kinome Selectivity"></div>
        </div>

        <div>
          <h3 style="font-size:15px; font-weight:700; margin-bottom:4px;">4. Conceptual Stage-Gate Funnel (Hypothetical)</h3>
          <p style="font-size:12px; color:#94a3b8;">Illustrative conceptual triage cascade; not observed experimental attrition or in vivo authorization.</p>
          <div class="img-box"><img src="{imgs['screening_attrition_funnel.png']}" alt="Attrition Funnel"></div>
        </div>
      </div>
    </div>

    <!-- Candidate Comparison Table -->
    <div class="card">
      <h2 style="font-size:18px; font-weight:700; margin-bottom:12px;">Candidate Comparison Matrix</h2>
      <div style="overflow-x:auto;">
        <table>
          <thead>
            <tr>
              <th>Molecule</th>
              <th>Target Potency (JAK2)</th>
              <th>Kinome Selectivity</th>
              <th>Lipophilicity (cLogP)</th>
              <th>Liver Safety / DILI</th>
              <th>MPO Score</th>
              <th>Gate Decision</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>JAK2-LEAD-001</strong><br><span style="color:#fbbf24; font-size:12px;">Illustrative Demo (No Assay Provenance)</span></td>
              <td><strong>6.2 nM</strong> (Demo)</td>
              <td><strong>45x - 73x</strong> (Demo)</td>
              <td>2.3 (Balanced)</td>
              <td><span class="badge badge-green">DEMO CLEAN</span></td>
              <td><strong>0.999</strong></td>
              <td><span class="badge badge-amber">HOLD (ILLUSTRATIVE DEMO)</span></td>
            </tr>
            <tr>
              <td><strong>JAK2-GREASY-TRAP-002</strong><br><span style="color:#fbbf24; font-size:12px;">Lipophilicity Trap Demo</span></td>
              <td>4.1 nM (Demo)</td>
              <td>8.5x (Pan-JAK Hit)</td>
              <td>4.6 (Lipophilic Trap)</td>
              <td><span class="badge badge-rose">CYP &amp; hERG Veto</span></td>
              <td>0.456</td>
              <td><span class="badge badge-rose">REJECT (Critical Liability)</span></td>
            </tr>
            <tr>
              <td><strong>JAK2-TOX-ALERT-003</strong><br><span style="color:#f87171; font-size:12px;">Reactive / DILI Alert Demo</span></td>
              <td>12.0 nM (Demo)</td>
              <td>35x - 56x (Demo)</td>
              <td>2.8 (Balanced)</td>
              <td><span class="badge badge-rose">DILI / GSH Alert</span></td>
              <td>0.796</td>
              <td><span class="badge badge-rose">REJECT (Safety Veto)</span></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div style="text-align:center; color:#94a3b8; font-size:12px; margin-top:20px;">
      Prototype decision-support triage output generated by Research_Rover (Google ADK). Illustrative demo only — requires expert medicinal-chemistry review and experimental confirmation; not an authorization for animal or clinical studies.
    </div>

  </div>
</body>
</html>
"""

html_out = ROVER_DIR / "Executive_JAK2_Report.html"
with open(html_out, "w", encoding="utf-8") as f:
    f.write(html_template)
print(f"Generated standalone report: {html_out}")

# Create ZIP bundle
zip_out = ROVER_DIR / "JAK2_Presentation_Pack.zip"
with zipfile.ZipFile(zip_out, "w", zipfile.ZIP_DEFLATED) as zf:
    zf.write(html_out, arcname="Executive_JAK2_Report.html")
    for name in img_names:
        img_p = BRAIN_DIR / name
        if img_p.exists():
            zf.write(img_p, arcname=f"visual_charts/{name}")
    zf.write(ROVER_DIR / "requirements.txt", arcname="requirements.txt")
    if (ROVER_DIR / "pyproject.toml").exists():
        zf.write(ROVER_DIR / "pyproject.toml", arcname="pyproject.toml")
    # Add docs/ directory
    for root, dirs, files in os.walk(ROVER_DIR / "docs"):
        for file in files:
            p = Path(root) / file
            rel = p.relative_to(ROVER_DIR)
            zf.write(p, arcname=str(rel))

    # Add jak2_adk package
    for root, dirs, files in os.walk(ROVER_DIR / "jak2_adk"):
        for file in files:
            p = Path(root) / file
            rel = p.relative_to(ROVER_DIR)
            zf.write(p, arcname=str(rel))

print(f"Generated ZIP package: {zip_out}")
