"""
04_build_workbook.py -> registers/ASP_Master_Registers.xlsx
Five master registers (Asset, Risk, Control, Compliance, Evidence) + Data inventory, Findings,
Scoring, BC/DR, AI governance, Maturity and AI KPI sheets. Scores are live Excel formulas.
Run recalc afterwards:  python /mnt/skills/public/xlsx/scripts/recalc.py registers/ASP_Master_Registers.xlsx
"""
import csv, json, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import asp_data as D

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = json.load(open(os.path.join(ROOT, "outputs", "results.json")))
KPI = json.load(open(os.path.join(ROOT, "outputs", "ai_kpi.json")))
F = "Arial"
HDR = PatternFill("solid", start_color="1F3864"); HF = Font(name=F, bold=True, color="FFFFFF", size=10)
BF = Font(name=F, size=10); thin = Side(style="thin", color="BFBFBF"); BRD = Border(left=thin, right=thin, top=thin, bottom=thin)
GREEN = PatternFill("solid", start_color="C6EFCE"); AMBER = PatternFill("solid", start_color="FFEB9C"); RED = PatternFill("solid", start_color="FFC7CE")

wb = Workbook()

def sheet(name, headers, rows, widths=None, first=False):
    ws = wb.active if first else wb.create_sheet()
    ws.title = name
    ws.append(headers)
    for c in ws[1]:
        c.fill = HDR; c.font = HF; c.alignment = Alignment(wrap_text=True, vertical="center"); c.border = BRD
    for r in rows:
        ws.append(r)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = BF; c.border = BRD; c.alignment = Alignment(wrap_text=True, vertical="top")
    for i, h in enumerate(headers, 1):
        ws.column_dimensions[get_column_letter(i)].width = (widths[i - 1] if widths else 18)
    ws.freeze_panes = "A2"
    return ws

# 0 README
ws = wb.active; ws.title = "README"
lines = ["ASP - Master Registers (Final Project)", f"Assessment date: {D.ASSESSMENT_DATE}", "",
         "Sheets: Assets, Data, Risks, Controls, Compliance, Evidence, Findings, Scoring, BCDR, AI_Governance, Maturity, AI_KPI",
         "Blue text = input cells; black = formulas. Scores on 'Scoring' recalculate from the register sheets.",
         "Control status rule: pass-rate >= 95% Effective; 80-95% Partially effective; < 80% Ineffective.",
         "Requirement is 'Satisfied' only if every control mapped to it is Effective.",
         "Evidence files live in /evidence (SHA-256 recorded in the Evidence sheet)."]
for i, l in enumerate(lines, 1):
    ws.cell(i, 1, l).font = Font(name=F, bold=(i == 1), size=12 if i == 1 else 10)
ws.column_dimensions["A"].width = 110

# 1 Assets
sheet("Assets", ["ID", "Asset", "Owner", "Type", "Domain", "Criticality (1-5)", "Description"],
      [list(a) for a in D.ASSETS], [7, 36, 24, 16, 10, 12, 60])

# 2 Data inventory
sheet("Data", ["ID", "Data set", "Asset(s)", "Classification", "Owner", "Personal data", "Storage", "Retention"],
      [list(d) for d in D.DATA], [7, 40, 10, 14, 24, 10, 30, 22])

# 3 Risks (formulas)
rows = []
for i, r in enumerate(R["risks"], start=2):
    rows.append([r["id"], r["name"], r["asset"], r["L"], r["I"], f"=D{i}*E{i}",
                 f'=IF(F{i}>=20,"Critical",IF(F{i}>=15,"Very High",IF(F{i}>=10,"High",IF(F{i}>=5,"Medium","Low"))))',
                 r["treatment"], r["owner"], ", ".join(r["controls"]), round(r["ce_r"], 2), r["Lr"], r["Ir"], f"=L{i}*M{i}",
                 f'=IF(N{i}>=20,"Critical",IF(N{i}>=15,"Very High",IF(N{i}>=10,"High",IF(N{i}>=5,"Medium","Low"))))', r["target"], r["decision"], ", ".join(r["open_controls"]) or "-"])
ws = sheet("Risks", ["ID", "Risk", "Asset", "Likelihood", "Impact", "Inherent score", "Inherent rating", "Treatment", "Owner",
                     "Linked controls", "Control effect. (0-1)", "Residual L", "Residual I", "Residual score", "Residual rating", "Target (A2)", "Residual decision", "Open control gaps"],
           rows, [6, 52, 7, 9, 8, 9, 11, 22, 22, 26, 11, 9, 9, 9, 11, 9, 14, 14])
n_r = len(rows) + 1
for i in range(2, n_r + 1):
    for col in (4, 5, 12, 13): ws.cell(i, col).font = Font(name=F, size=10, color="0000FF")
    v = ws.cell(i, 17).value
    ws.cell(i, 17).fill = RED if v == "Mitigate" else (AMBER if v == "Monitor" else GREEN)

# 4 Controls (formulas)
rows = []
for i, c in enumerate(R["controls"].values(), start=2):
    rows.append([c["id"], c["name"], c["domain"], c["owner"], ", ".join(c["risks"][:6]) + (" ..." if len(c["risks"]) > 6 else ""),
                 "; ".join(c["refs"]), c["n"], c["fails"], f"=(G{i}-H{i})/G{i}",
                 f'=IF(I{i}>=0.95,"Effective",IF(I{i}>=0.8,"Partially effective","Ineffective"))', c["maturity"], f"EV-{c['id'][1:]}"])
ws = sheet("Controls", ["ID", "Control", "Domain", "Owner", "Risks", "Requirement refs", "Sample n", "Exceptions", "Pass rate", "Status",
                        "Maturity (0-5)", "Evidence"], rows, [6, 52, 14, 22, 20, 50, 8, 10, 9, 18, 10, 9])
for i in range(2, len(rows) + 2):
    ws.cell(i, 9).number_format = "0.0%"
    for col in (7, 8): ws.cell(i, col).font = Font(name=F, size=10, color="0000FF")

# 5 Compliance register
rows = []
for r in R["requirements"]:
    rows.append([r["key"], r["framework"], r["clause"], r["title"], ", ".join(r["controls"]), r["result"], ", ".join(r["blockers"]) or "-"])
for k, fw, title, why in D.NOT_APPLICABLE:
    rows.append([k, fw, "-", title, "-", "Not applicable", why])
ws = sheet("Compliance", ["Key", "Framework", "Clause", "Requirement", "Mapped controls", "Result", "Blocking controls / N-A justification"],
           rows, [20, 22, 14, 44, 24, 14, 60])
for i in range(2, len(rows) + 2):
    v = ws.cell(i, 6).value
    ws.cell(i, 6).fill = GREEN if v == "Satisfied" else (RED if v == "Not satisfied" else PatternFill("solid", start_color="D9D9D9"))
n_c = len(rows) + 1

# 6 Evidence
rows = []
for r in csv.DictReader(open(os.path.join(ROOT, "registers", "evidence_manifest.csv"))):
    src = "Group assignment document" if r["file"].startswith("source_documents") else "Audit sample file (exercise artefact)"
    rows.append([r["evidence_id"], r["control_ids"], "evidence/" + r["file"], r["description"], src,
                 "Oct-Nov 2026", "Internal Audit", "Pending reviewer sign-off", r["sha256"]])
sheet("Evidence", ["Evidence ID", "Control(s)", "File", "Description", "Provenance", "Period", "Collected by", "Review status", "SHA-256"],
      rows, [10, 14, 38, 50, 30, 12, 14, 22, 66])

# 7 Findings
rows = [[f["id"], f["control"], f["title"], f["type"], f["rating"], f["detail"], f["owner"], f["due"], "Open"] for f in R["findings"]]
sheet("Findings", ["ID", "Control", "Title", "Type", "Rating", "Detail", "Owner", "Due", "Status"], rows, [6, 8, 44, 11, 20, 60, 22, 11, 8])

# 8 Scoring
ws = wb.create_sheet("Scoring")
nC = len(R["controls"]) + 1
items = [
 ("Risk: average inherent score", f"=AVERAGE(Risks!F2:F{n_r})", "L x I, mean of all risks"),
 ("Risk: average residual score (current)", f"=AVERAGE(Risks!N2:N{n_r})", "after tested control effectiveness"),
 ("High/Critical inherent risks (>=10)", f'=COUNTIF(Risks!F2:F{n_r},">=10")', ""),
 ("High/Critical residual risks (>=10)", f'=COUNTIF(Risks!N2:N{n_r},">=10")', ""),
 ("Control effectiveness %", f'=COUNTIF(Controls!J2:J{nC},"Effective")/COUNTA(Controls!A2:A{nC})*100', "Effective / applicable x 100"),
 ("Compliance %", f'=COUNTIF(Compliance!F2:F{n_c},"Satisfied")/(COUNTIF(Compliance!F2:F{n_c},"Satisfied")+COUNTIF(Compliance!F2:F{n_c},"Not satisfied"))*100', "Satisfied / applicable x 100"),
 ("Audit findings (formal)", f'=COUNTIF(Findings!D2:D{len(R["findings"])+1},"Finding")', "non-effective controls"),
 ("Audit observations", f'=COUNTIF(Findings!D2:D{len(R["findings"])+1},"Observation")', "exceptions inside effective controls"),
 ("Governance maturity (mean of 10 dimensions)", "=AVERAGE(Maturity!B2:B11)", "scale 0-5"),
 ("AI governance readiness /10", "=AI_Governance!F22", "obtained / maximum x 10"),
 ("AI automation gain %", "=AI_KPI!B7", "(manual - AI) / manual x 100"),
 ("AI trust score %", "=AI_KPI!B11", "correct / total recommendations"),
]
ws.append(["Metric", "Value", "Definition"])
for c in ws[1]: c.fill = HDR; c.font = HF
for it in items: ws.append(list(it))
for row in ws.iter_rows(min_row=2):
    for c in row: c.font = BF; c.border = BRD
for r in range(2, len(items) + 2): ws.cell(r, 2).number_format = "0.00"
ws.column_dimensions["A"].width = 46; ws.column_dimensions["B"].width = 14; ws.column_dimensions["C"].width = 46

# 9 BCDR
rows = []
for i, b in enumerate(R["bcdr"], start=2):
    p = b["parts"]
    rows.append([b["service"], float(b["mtpd"].split()[0]), b["rpo"], p[0], p[1], p[2], p[3], f"=SUM(D{i}:G{i})",
                 f'=IF(H{i}<B{i},"RTO < MTPD","CHECK")', f'=IF(H{i}<=4,1,IF(H{i}<=12,2,3))'])
sheet("BCDR", ["Service", "MTPD (h)", "RPO", "Detect (h)", "Decide (h)", "Recover (h)", "Verify (h)", "RTO (h)", "Check", "Tier"], rows,
      [44, 9, 9, 10, 10, 11, 10, 9, 13, 6])

# 10 AI governance
rows = [[f, q, s, f"C{c[1:]}" if False else c, ""] for f, q, s, c in D.AI_GOV]
ws = sheet("AI_Governance", ["Function", "Question", "Score (0-2)", "Linked control", "", "Result"], [[a, b, c, d, ""] for a, b, c, d, _ in rows], [12, 60, 11, 12, 4, 14])
n = len(rows) + 1
ws.cell(n + 1, 2, "Obtained"); ws.cell(n + 1, 3, f"=SUM(C2:C{n})")
ws.cell(n + 2, 2, "Maximum"); ws.cell(n + 2, 3, f"=2*COUNTA(B2:B{n})")
ws.cell(n + 1, 6, "AI readiness /10:"); ws.cell(n + 2, 6, f"=C{n+1}/C{n+2}*10")
# Scoring sheet refers to F22 (n+2 with n=21 rows incl header -> 20 items => n=21 -> F23?) keep explicit:
ref_row = n + 2
wb["Scoring"]["B11"] = f"=AI_Governance!F{ref_row}"
for r in range(2, n + 3):
    for c in ws[r]: c.font = BF

# 11 Maturity
rows = [[k, v, ", ".join(R["dims"][k])] for k, v in R["maturity"].items()]
sheet("Maturity", ["Dimension", "Score (0-5)", "Controls used (mean of control maturity)"], rows, [24, 12, 50])

# 12 AI KPI
ws = wb.create_sheet("AI_KPI")
data = [("Manual review time (h)", KPI["manual_hours"]), ("Verification min per item (modelled)", KPI["verify_min_per_item"]),
        ("Items processed", KPI["items_processed"]), ("Script runtime (s)", KPI["runtime_seconds"]),
        ("AI-assisted time (h)", "=ROUND(B4*B3/60+B5/3600,2)"), ("Automation gain %", "=(B2-B6)/B2*100"),
        ("Correct recommendations", KPI["correct"]), ("Incorrect recommendations", KPI["incorrect"]),
        ("Total", "=B8+B9"), ("Trust score % (accuracy)", "=B8/B10*100"),
        ("Top-3 control hit rate %", KPI["control_hit_rate_top3_pct"]), ("Human verification rate %", KPI["human_verification_rate_pct"])]
ws.append(["Metric", "Value"])
for c in ws[1]: c.fill = HDR; c.font = HF
for d in data: ws.append(list(d))
for row in ws.iter_rows(min_row=2):
    for c in row: c.font = BF; c.border = BRD
ws.column_dimensions["A"].width = 40; ws.column_dimensions["B"].width = 14
# fix Scoring references to AI_KPI rows (gain at B7, trust at B11)
wb["Scoring"]["B12"] = "=AI_KPI!B7"; wb["Scoring"]["B13"] = "=AI_KPI!B11"
wb["Scoring"]["B11"] = f"=AI_Governance!F{ref_row}"

out = os.path.join(ROOT, "registers", "ASP_Master_Registers.xlsx")
wb.save(out); print("saved", out)
