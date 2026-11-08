"""07_build_report.py -> docs/ASP_Final_Project_Report.docx  (all numbers read from outputs/results.json, ai_kpi.json)"""
import csv, json, os
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import asp_data as D

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs")
R = json.load(open(os.path.join(OUT, "results.json"))); K = json.load(open(os.path.join(OUT, "ai_kpi.json")))
CT = R["controls"]
OPEN = [c for c in CT.values() if c['status'] != 'Effective']
OPEN_TXT = ', '.join(f"{c['name'].split(',')[0].split(' (')[0].lower()} ({c['id']})" for c in OPEN)
doc = Document()
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Inches(0.8); sec.top_margin = sec.bottom_margin = Inches(0.8)
st = doc.styles["Normal"]; st.font.name = "Arial"; st.font.size = Pt(10); st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
for lvl, sz in ((1, 16), (2, 13), (3, 11)):
    h = doc.styles[f"Heading {lvl}"]; h.font.name = "Arial"; h.font.size = Pt(sz); h.font.bold = True; h.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
    h.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")

def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), color); tcPr.append(shd)

def P(text="", bold=False, italic=False, size=None, align=None, space=4):
    p = doc.add_paragraph(); r = p.add_run(text); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if align: p.alignment = align
    p.paragraph_format.space_after = Pt(space); return p

def B(items):
    for t in items:
        p = doc.add_paragraph(style="List Bullet"); p.add_run(t); p.paragraph_format.space_after = Pt(1)

def H(t, l=1): return doc.add_heading(t, level=l)

def T(headers, rows, widths=None, fs=8, color_col=None):
    tb = doc.add_table(rows=1, cols=len(headers)); tb.style = "Table Grid"; tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        c = tb.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(str(h)); r.bold = True; r.font.size = Pt(fs); r.font.color.rgb = RGBColor(255, 255, 255); shade(c, "1F3864")
    for row in rows:
        cells = tb.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""; run = cells[i].paragraphs[0].add_run(str(v)); run.font.size = Pt(fs)
            if color_col is not None and i == color_col:
                s = str(v)
                col = ("C6EFCE" if s in ("Effective", "Satisfied", "Compliant", "Met") else "FFEB9C" if s.startswith("Partially") else "FFC7CE" if s in ("Ineffective", "Not satisfied", "Non-compliant") else None)
                if col: shade(cells[i], col)
    if widths:
        tb.autofit = False
        for i, w in enumerate(widths): tb.columns[i].width = Inches(w)
        for row in tb.rows:
            for i, w in enumerate(widths): row.cells[i].width = Inches(w)
    # repeat header row
    trPr = tb.rows[0]._tr.get_or_add_trPr(); th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
    doc.add_paragraph().paragraph_format.space_after = Pt(2); return tb

def IMG(name, w=6.6, cap=None):
    p = os.path.join(OUT, name)
    if os.path.exists(p):
        doc.add_picture(p, width=Inches(w)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        if cap: P(cap, italic=True, size=8, align=WD_ALIGN_PARAGRAPH.CENTER)

def pagebreak(): doc.add_page_break()

def toc():
    p = doc.add_paragraph(); r = p.add_run()
    for t, txt in (("begin", None), (None, 'TOC \\o "1-2" \\h \\z \\u'), ("separate", None), (None, "Right-click and choose Update Field to build the table of contents."), ("end", None)):
        if t:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t); r._r.append(e)
        elif txt.startswith("TOC"):
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt; r._r.append(e)
        else:
            e = OxmlElement("w:t"); e.text = txt; r._r.append(e)

# footer page numbers
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
fr = fp.add_run("AgriSense Pakistan - Information Assurance Final Project  |  Page "); fr.font.size = Pt(8)
r2 = fp.add_run(); r2.font.size = Pt(8)
for t in ("begin", "instr", "end"):
    if t == "instr":
        e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = "PAGE"
    else:
        e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t)
    r2._r.append(e)

# ------------------------------------------------------------------ cover
for _ in range(5): P()
P("INFORMATION ASSURANCE", bold=True, size=26, align=WD_ALIGN_PARAGRAPH.CENTER)
P("Final Project", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER)
P("Design and Implementation of an Enterprise Information Assurance, GRC & AI-Assisted Cybersecurity Program", size=13, align=WD_ALIGN_PARAGRAPH.CENTER)
P("AgriSense Pakistan (ASP) - AI-Enabled Smart Agriculture & Precision Farming", bold=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER); P(); P()
P("Group 22", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
for n in ("Syeda Shanzay Shah (23I-2016)", "Sukina Raveen (23I-2115)", "Rania Muskan (23I-2057)", "Bareera Ahmed (23I-2104)", "Hajra Khalid (23I-2094)"):
    P(n, align=WD_ALIGN_PARAGRAPH.CENTER, space=0)
P(); P("Instructor: Dr. Qaiser Shafi", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
P(f"Assessment date: {R['date']}", align=WD_ALIGN_PARAGRAPH.CENTER); pagebreak()
H("Table of Contents", 1); toc(); pagebreak()

# ------------------------------------------------------------------ 1 exec summary
H("1. Executive Summary")
P("AgriSense Pakistan (ASP) is a private smart-farming enterprise with 8 large farms, 20 field sites, 5 greenhouses and about 650 employees. "
  "Its technology spans enterprise IT, cloud, IoT, operational technology (OT) and AI. This report integrates Assignments 1 to 3 into one "
  "evidence-based assurance program and measures where ASP stands on 6 November 2026.")
T(["Measure", "Result", "Meaning"], [
  ["Compliance", f"{R['compliance']:.1f}% ({R['sat']} of {R['total_req']} requirements)", "Satisfied / applicable requirements"],
  ["Control effectiveness", f"{R['ce']:.1f}% ({R['eff']} of {R['n_ctl']} controls)", "Effective / applicable controls"],
  ["Average risk score", f"{R['avg_inherent']:.1f} inherent -> {R['avg_residual']:.1f} residual (of 25)", "After tested controls"],
  ["High/Critical risks (>=10)", f"{R['hi_inherent']} inherent -> {R['hi_residual']} residual", "Out of 22 risks"],
  ["Governance maturity", f"{R['gov_maturity']:.2f} / 5", "Mean of 10 capability dimensions"],
  ["IAM / BC-DR / Incident readiness", f"{R['readiness']['IAM']:.0f}% / {R['readiness']['BC/DR']:.0f}% / {R['readiness']['Incident Response']:.0f}%", "Mean sample pass-rate of the domain controls"],
  ["AI governance readiness", f"{R['ai_readiness']:.1f} / 10", f"{R['ai_obtained']} of {R['ai_max']} checklist points"],
  ["AI automation", f"{K['automation_gain_pct']:.0f}% time saved, trust score {K['accuracy_pct']:.0f}%", "Human verification of every output required"],
  ["Audit results", f"{R['n_formal']} formal findings, {R['n_findings']-R['n_formal']} observations", "Open items with owners and due dates"]], [1.8, 2.6, 2.5], 8.5)
IMG("CISO_Executive_Dashboard.png", 6.8, "Figure 1. CISO Executive Dashboard (one page)")
P("Main message: the Critical identity and vendor-access risks that were Non-compliant in Assignment 2 (R09, R17) are now treated by tested controls. "
  f"The remaining exposure is concentrated in {len(OPEN)} controls that are not yet fully effective: {OPEN_TXT}. Each has an owner and a due date in Section 9. "
  "The post-quantum cryptography plan (C35) and AI drift monitoring (C24) are now effective.")
P("Basis of the assessment. ASP is a hypothetical organisation defined in Assignment 1. Evidence files in the /evidence folder are exercise artefacts that follow the "
  "audit sample design in the registers; each is hashed (SHA-256) in the Evidence Register with its provenance. Assignments 1 to 3 and the governance diagram are the group's own documents.", italic=True, size=9)

# ------------------------------------------------------------------ 2 architecture
pagebreak(); H("2. Organization Architecture")
P("ASP runs five technology domains arranged in Purdue-style zones. All vendor access is forced through one OT jump host; the firewall policy is held in version control; "
  "cloud holds the aggregated data and the AI engines; backups and the warm standby are kept in a second region and city.")
IMG("diagram_architecture.png", 6.8, "Figure 2. Zones, data flows and trust boundaries")
T(["Domain", "Main assets", "Owner", "Key assurance concern"], [
  ["Enterprise IT", "A08 A09 A10 A11 A12 A15 A16 A18", "CIO / CISO", "Identity, ransomware, monitoring"],
  ["Cloud", "A06 A14", "CIO / Cloud Administrator", "Configuration, shared responsibility, availability"],
  ["IoT", "A03 A04 A05 A13", "Operations / IoT Manager", "Device identity, tamper, firmware"],
  ["OT", "A01 A02 A17 A20", "OT Engineering Manager", "Segmentation, remote access, integrity of commands"],
  ["AI", "A07 A19", "AI/Data Science Lead", "Poisoning, drift, human oversight, LLM leakage"]], [1.1, 2.0, 1.7, 2.1])

# ------------------------------------------------------------------ 3 governance
H("3. Governance Structure")
P("ASP follows a centralised Information Assurance governance model (diagram file: diagrams/governance_structure.drawio). The Board and Risk Committee set appetite; "
  "the CEO delegates to the CIO and CISO; the Chief Risk Officer, Compliance Officer and Internal Audit provide the second and third line; technology owners remain accountable for their assets.")
T(["Role", "Responsibility", "Assurance duty in this program"], [
  ["Board of Directors / Risk Committee", "Strategic oversight, risk appetite", "Receive quarterly dashboard; approve roadmap"],
  ["CEO", "Overall leadership", "Sponsor program and budget"],
  ["CIO", "IT and technology strategy", "Owns cloud, backup, DR failover decision"],
  ["CISO", "Information assurance and cybersecurity", "Owns IAM, PAM, SOC, IR plan, program reporting"],
  ["Chief Risk Officer", "Enterprise risk", "Owns risk register and treatment tracking (C36)"],
  ["Compliance Officer", "Regulatory requirements", "Owns compliance register and PISF applicability check"],
  ["Internal Audit", "Independent assurance", "Runs audit plan; no auditing of own controls"],
  ["IT / SOC / OT Eng. Managers; Cloud Admin", "Operations of their domains", "Control owners and evidence providers"],
  ["Data Owner", "Classification and data protection", "Approves access to customer and farm data"],
  ["AI/Data Science Lead", "AI systems and model governance", "Owns AI inventory, drift monitoring, human review"]], [2.0, 2.2, 2.7])
P("Separation of duties: the Data Owner approves access but holds no admin rights; the Cloud Administrator cannot read customer or farm data; auditors have read-only access.")

# ------------------------------------------------------------------ 4 assets, data
H("4. Asset Inventory and Data Inventory")
P("Assets A01 to A17 are carried over from Assignment 1; A18 to A20 were added when the IAM design (PAM vault), the AI automation (LLM assistant) and the OT administration path (engineering workstations) were formalised.")
T(["ID", "Asset", "Owner", "Type", "Crit."], [[a[0], a[1], a[2], a[3], a[5]] for a in D.ASSETS], [0.5, 2.6, 1.9, 1.3, 0.5])
H("4.1 Data inventory and classification", 2)
T(["ID", "Data set", "Asset", "Class", "Owner", "Personal", "Storage", "Retention"], [list(d) for d in D.DATA], [0.4, 1.9, 0.5, 0.8, 1.2, 0.5, 1.1, 0.9], 7)
P("Levels: Public < Internal < Confidential < Restricted < Critical (Assignment 3, Section 2). Critical data is handled integrity-first: dual approval for change, PAM with session recording, immutable or offline copies and a quarterly restore test.")

# ------------------------------------------------------------------ 5 risk
pagebreak(); H("5. Risk Register, Calculations and Treatment")
P("Risk = Likelihood x Impact (1 to 5 each, maximum 25). Ratings: 1-4 Low, 5-9 Medium, 10-14 High, 15-19 Very High, 20-25 Critical. R01 to R17 come from Assignment 1; "
  "R18 to R22 are new for cloud configuration, field firmware, supply chain, the AI assistant and the quantum threat.")
P("Residual calculation (traceable): CE_r = average of the status scores of linked controls (Effective = 1, Partially effective = 0.5, Ineffective = 0). "
  "L_res = round(L - (L - L_floor) x CE_r) with L_floor = max(1, L_target - 1); I_res = round(I - (I - I_target) x CE_r). Targets are the Assignment 2 residual levels; "
  "going one likelihood step below the plan is allowed only when linked controls pass their tests. Residual = L_res x I_res.")
T(["ID", "Risk", "L", "I", "Inh.", "Treatment", "CE_r", "Res. L", "Res. I", "Res.", "Residual decision"],
  [[r["id"], r["name"], r["L"], r["I"], r["inherent"], r["treatment"], f"{r['ce_r']:.2f}", r["Lr"], r["Ir"], r["residual"], r["decision"]] for r in R["risks"]],
  [0.4, 2.3, 0.3, 0.3, 0.4, 1.1, 0.45, 0.45, 0.45, 0.4, 0.7], 7.5)
IMG("risk_heatmaps.png", 6.7, "Figure 3. Inherent versus residual heat maps")
H("5.1 Justification for the new risks", 2)
T(["Risk", "Likelihood", "Impact"], [[k, v[0], v[1]] for k, v in D.RISK_JUSTIFICATION.items()], [0.5, 3.2, 3.2], 8)
H("5.2 Treatment decisions", 2)
P("Inherent treatment options are those of Assignment 2 (Avoid, Mitigate, Transfer, Accept). After testing, each risk gets a residual decision: "
  "Accept = residual 4 or less and every linked control Effective; Monitor = a linked control still has a gap or residual is 5; "
  "Mitigate = residual 6 or more, or an open gap in a recovery-time control (backup, restore test, failover).")
cnt = {d: [r["id"] for r in R["risks"] if r["decision"] == d] for d in ("Accept", "Monitor", "Mitigate")}
T(["Residual decision", "Count", "Risks"], [[d, len(v), ", ".join(v)] for d, v in cnt.items()], [1.4, 0.6, 4.9], 8.5)
P("Risks marked Monitor or Accept stay in the risk register and are re-scored every quarter or after any related incident or finding; Accept decisions are signed by the risk owner and noted to the Risk Committee.")

# ------------------------------------------------------------------ 6 frameworks, PISF
H("6. Framework Selection and PISF Mapping")
T(["Requirement", "Framework", "Use in ASP"], [
  ["Cybersecurity", "NIST CSF 2.0", "Overall structure (Govern, Identify, Protect, Detect, Respond, Recover)"],
  ["Risk", "NIST RMF", "Categorise, select, assess, monitor - the audit plan is the assess/monitor step"],
  ["ISMS", "ISO/IEC 27001:2022", "Annex A control clauses mapped in the compliance register"],
  ["Governance", "COBIT 2019", "APO12 risk, APO10 vendors, MEA02 internal control, DSS04 continuity"],
  ["Controls", "CIS Controls v8", "Safeguard-level technical controls"],
  ["OT", "ISA/IEC 62443", "Zones and conduits, SR/CR requirements, 2-4 for service providers"],
  ["OT operations", "NIST SP 800-82 Rev.3", "OT architecture and control application"],
  ["AI", "NIST AI RMF 1.0", "Govern, Map, Measure, Manage"],
  ["National alignment", "PISF 2026", "Mapped at domain level (see below)"]], [1.4, 1.8, 3.7])
P("PISF 2026 was approved by the federal cabinet in August 2026 and is published by National CERT with a 234-control list. Its published scope is public-sector bodies and designated Critical Information Infrastructure, "
  "and covers governance, risk, incident response, supply chain, audit, data protection and related domains. Whether and how it binds a private company such as ASP is still to be confirmed, so the Compliance Officer "
  "keeps an applicability check open and ASP maps itself at domain level. The domain rows below should be re-mapped to the official control IDs when the implementation plan is published.")
pisf = [(k, D.CAT[k][1], [c for c in CT.values() if k in c["refs"]]) for k in D.CAT if k.startswith("PISF:")]
T(["PISF domain", "ASP controls", "Result"], [[D.CAT[k][1], ", ".join(c["id"] for c in cs), next(r["result"] for r in R["requirements"] if r["key"] == k)] for k, _, cs in pisf], [2.8, 2.6, 1.5], 8, color_col=2)

# ------------------------------------------------------------------ 7 control matrix
pagebreak(); H("7. Control Matrix")
P("Every control has an owner, mapped requirements, linked risks and an evidence file. Status follows the audit sample (Section 9). Full text in registers/ASP_Master_Registers.xlsx (Controls sheet).")
T(["ID", "Control", "Owner", "Risks", "Pass rate", "Status", "Evidence"],
  [[c["id"], c["name"], c["owner"], ", ".join(c["risks"][:4]) + ("..." if len(c["risks"]) > 4 else ""), f"{c['rate']*100:.1f}%", c["status"], f"EV-{c['id'][1:]}"] for c in CT.values()],
  [0.4, 2.5, 1.2, 0.9, 0.55, 1.0, 0.5], 7, color_col=5)

# ------------------------------------------------------------------ 8 compliance
pagebreak(); H("8. Compliance Assessment and Gap Analysis")
P(f"Compliance = satisfied requirements / applicable requirements x 100 = {R['sat']} / {R['total_req']} = {R['compliance']:.1f}%. "
  "A requirement is satisfied only when every control mapped to it is Effective (pass-rate of at least 95%). Partially effective counts as not satisfied. "
  f"Four requirements were judged not applicable and are excluded with a recorded justification. For comparison, the Assignment 2 score was 41 out of 100.")
IMG("compliance_by_framework.png", 5.6, "Figure 4. Compliance by framework")
T(["Framework", "Satisfied", "Applicable", "%"], [[k, v["sat"], v["total"], f"{v['pct']:.0f}%"] for k, v in R["by_fw"].items()], [3.0, 1.0, 1.0, 1.0])
H("8.1 Gaps (requirements not satisfied)", 2)
T(["Framework", "Clause", "Requirement", "Blocking control(s)"], [[r["framework"], r["clause"], r["title"], ", ".join(r["blockers"])] for r in R["requirements"] if r["result"] != "Satisfied"], [1.5, 0.9, 2.8, 1.5], 8)
H("8.2 Requirements judged not applicable", 2)
T(["Requirement", "Justification"], [[n[2], n[3]] for n in D.NOT_APPLICABLE], [2.4, 4.5], 8)
IMG("maturity_radar.png", 4.2, "Figure 5. Capability maturity (0 to 5)")
T(["Dimension", "Score /5", "Controls used"], [[k, v, ", ".join(R["dims"][k])] for k, v in R["maturity"].items()], [2.0, 1.0, 3.9])
P(f"Governance maturity M = sum of scores / number of dimensions = {R['gov_maturity']:.2f}. Control maturity: 4 = effective and operated over more than one period with metrics; 3 = effective and evidenced this cycle; 2 = partially effective; 1 = ineffective.")

# ------------------------------------------------------------------ 9 audit
pagebreak(); H("9. Audit Plan and Findings")
P("Audit chain: Requirement -> Control -> Evidence -> Test -> Finding -> Recommendation (Assignment 2, Section E). Internal Audit leads; no control owner tests their own control. "
  "Test method: sample the population and check each item against the control statement; pass-rate of 95% or more = Effective.")
H("9.1 Findings", 2)
REC = {"C12": "Finish rollout of drone baseline v1.3, encrypt the remaining footage store, remove unused pilot access.",
       "C13": "Patch or retire the out-of-date field devices, approve documented exceptions and feed firmware versions to the asset inventory automatically.",
       "C24": "Automate the weekly drift report job with an alert on a missing report and enable input range checks on every pipeline.",
       "C28": "Keep a ready OT monitoring server image (Assignment 3 corrective action), rerun the restore and record the time against the 2 h target.",
       "C35": "Complete the cryptographic inventory and obtain Risk Committee approval of the post-quantum migration plan.",
       "C39": "Run the second AI incident tabletop (data poisoning scenario) and record the reporting route being used end to end."}
T(["ID", "Control", "Rating", "Result of test", "Recommendation", "Owner", "Due"],
  [[f["id"], f"{f['control']} {f['title'][:44]}", f["rating"], f["detail"], REC.get(f["control"], "Fix the exception and re-test next quarter."), f["owner"], f["due"]] for f in R["findings"] if f["type"] == "Finding"],
  [0.35, 1.5, 0.8, 1.6, 1.8, 0.8, 0.7], 7)
H("9.2 Observations (exceptions inside effective controls)", 2)
T(["ID", "Control", "Detail", "Owner"], [[f["id"], f["control"], f["detail"], f["owner"]] for f in R["findings"] if f["type"] == "Observation"], [0.4, 0.6, 4.5, 1.4], 7)
P("Closure rules (Assignment 2): Non-compliant within 30 days, Weak within 60 days, Partially compliant within 90 days. Internal Audit verifies closure before a finding is retired.")
H("9.3 Audit plan by control", 2)
P("The table lists, for each control, the requirement tested, the evidence file, the test and the outcome.")
T(["Ctl", "Requirement (policy statement)", "Evidence", "Test", "Outcome"],
  [[c["id"], c["policy"][:150] + ("..." if len(c["policy"]) > 150 else ""), f"EV-{c['id'][1:]}", f"{c['n']} x {D.SAMPLES[c['id']][0]}: {D.SAMPLES[c['id']][1]}", f"{c['n']-c['fails']}/{c['n']} pass - {c['status']}"] for c in CT.values()],
  [0.4, 2.6, 0.5, 2.2, 1.2], 6.5)

# ------------------------------------------------------------------ 10 IAM
pagebreak(); H("10. IAM Architecture")
P("Flow: User -> Identity -> Authentication -> Authorization -> Least privilege -> Monitoring. (Design from Assignment 3, now tested by controls C01 to C07.)")
T(["Stage", "ASP design", "Control / test result"], [
  ["User", "Employees, field technicians, contractors, vendors, service accounts - each with a registered owner", f"C37 {CT['C37']['status']}"],
  ["Identity", "One identity per person in A10; HR-driven joiner-mover-leaver; no shared accounts", f"C07 {CT['C07']['status']} ({CT['C07']['rate']*100:.0f}%)"],
  ["Authentication", "MFA for remote, privileged, cloud, email; FIDO2 keys for admins; badge + PIN for on-site OT screens", f"C01 {CT['C01']['status']} ({CT['C01']['rate']*100:.1f}%)"],
  ["Authorization", "RBAC role matrix; ABAC for OT (farm site, time window, device type)", f"C04 {CT['C04']['status']} ({CT['C04']['rate']*100:.1f}%)"],
  ["Least privilege", "PAM vault, check-out per task, just-in-time elevation (max 4 h), session recording 12 months", f"C02 {CT['C02']['status']}, C03 {CT['C03']['status']}"],
  ["Monitoring", "Identity, PAM, VPN and jump host logs to SIEM; alerts for off-hours logins, failed MFA, new admins", f"C31 {CT['C31']['status']}"]], [1.1, 3.6, 2.2], 8)
H("10.1 RBAC matrix (R read, W write, X operate approved actions, A administrator via PAM only, + temporary)", 2)
rb = [["Field Technician","X","R","-","-","-","-"],["Agronomist","R","R","-","R","R","-"],["OT Engineer","A","A","W","R","-","-"],["IoT Engineer","-","R","A","R","-","-"],
      ["IT Administrator","-","-","-","W","-","-"],["Cloud Administrator","-","-","-","A","-","-"],["Data Scientist","-","-","-","R","W","-"],["Data Owner","-","-","-","-","R","R"],
      ["SOC Analyst","-","R","R","R","-","-"],["Security Administrator","-","R","R","R","-","-"],["Internal Auditor","-","R","-","R","R","-"],["Vendor Engineer","W+","-","W+","-","-","-"]]
T(["Role", "A01 Irrigation", "A02 OT Monitor", "A05 IoT Gateway", "A06 Cloud", "A07 AI", "A08 Customer DB"], rb, [1.6, 0.9, 0.9, 0.9, 0.8, 0.7, 1.0], 8)
H("10.2 Access review and vendor access", 2)
T(["Access type", "Frequency", "Reviewer", "Evidence"], [["Privileged accounts", "Monthly", "CISO", "PAM account list sign-off (EV-03)"], ["Vendor accounts", "Monthly and at expiry", "IT Manager / CISO", "Vendor register, session logs (EV-05, EV-06)"],
  ["OT and IoT systems", "Quarterly", "OT Engineering Manager", "Role matrix vs user list (EV-04)"], ["Cloud and AI roles", "Quarterly", "Cloud Administrator, AI Lead", "IAM role export"], ["Customer and farm data", "Every 6 months", "Data Owner", "Database access list (EV-17)"]], [1.8, 1.4, 1.8, 1.9], 8)
P(f"Vendor access: only through the OT jump host, named user, approved window, MFA and recorded session, closed automatically; the 30 sampled vendor sessions had {CT['C05']['fails']} exceptions and the 14 vendor contracts all carried the required clauses. "
  "An anomaly script (code/06_iam_anomaly_demo.py) screens privileged sessions for missing tickets and long durations.")

# ------------------------------------------------------------------ 11 data protection
H("11. Data Protection Architecture and Privacy Assessment")
IMG("diagram_dataflow.png", 6.6, "Figure 6. Data flow with protection points")
T(["Level", "Handling rule", "ASP examples", "Control"], [
  ["Public", "Approval before publishing", "Website, advisories", "-"],
  ["Internal", "Internal systems only", "SOPs, rosters", "C18"],
  ["Confidential", "Need-to-know RBAC, AES-256 at rest, TLS 1.2+, access logged, email DLP", "Customer data, email, farm records", "C16 C17 C18"],
  ["Restricted", "Named individuals, MFA, DB activity monitoring, managed keys, no removable media", "AI data and models, credentials, SIEM logs", "C16 C17 C26"],
  ["Critical", "Integrity first, dual approval, PAM + recording, immutable copies, quarterly restore test", "Irrigation commands, OT/gateway configs, identity, backups", "C02 C22 C27 C28"]], [1.0, 3.0, 1.9, 1.0], 8)
P(f"Encryption: C16 sample of {CT['C16']['n']} data stores/endpoints passed {CT['C16']['rate']*100:.0f}%. Database activity monitoring: {CT['C17']['rate']*100:.1f}%. Classification labelling: {CT['C18']['rate']*100:.1f}% (one data set still unlabelled). "
  "Privacy assessment: personal data exists in D07 (customer), D08 (email), D09 (identity), D10 (logs) and D14 (session recordings). Minimisation: the AI assistant never receives D07; "
  "retention periods are set per data set; access to customer data requires Data Owner approval; breach reporting follows the PISF incident-reporting domain. "
  "Data localisation: production cloud region is in Pakistan and the standby is in a second Pakistani city/region where available.")

# ------------------------------------------------------------------ 12 BCDR
pagebreak(); H("12. Business Impact Analysis, RTO/RPO and DR Architecture")
P("RTO = Detect + Decide + Recover + Verify (hours) and must be below MTPD; RPO = longest interval between recovery points. Tiers: 1 up to 4 h, 2 up to 12 h, 3 up to 24 h.")
T(["Service", "MTPD", "RPO", "Detect+Decide+Recover+Verify", "RTO", "Tier", "RTO<MTPD"],
  [[b["service"], b["mtpd"], b["rpo"], " + ".join(f"{x:g}" for x in b["parts"]), f"{b['rto']:g} h", b["tier"], "Yes" if b["ok"] else "No"] for b in R["bcdr"]], [2.2, 0.6, 0.6, 1.7, 0.6, 0.4, 0.8], 8)
T(["1 Primary", "2 Replication", "3 Backup", "4 DR site"], [[
  "Islamabad operations centre and production cloud region; farm gateways buffer readings locally; highly available SIEM and identity.",
  "Identity, operational and customer DB replicate continuously; cloud and SIEM logs every 5-15 min; OT/IoT configs after every approved change.",
  "Daily full + hourly incremental; immutable copy with separate credentials; offline OT/PLC configs; quarterly restore test.",
  "Warm standby in second cloud region and second city; failover declared by CIO on CISO advice; manual irrigation fallback at each farm; failover test twice a year."]], [1.7, 1.7, 1.7, 1.8], 8)
P(f"Tested status: backups C27 {CT['C27']['status']} ({CT['C27']['rate']*100:.1f}%), restore testing C28 {CT['C28']['status']} ({CT['C28']['fails']} of {CT['C28']['n']} restores above target; the OT monitoring server rebuild took about 2.3 h against the 2 h RTO), "
  f"DR failover C29 {CT['C29']['status']}. BC/DR readiness = {R['readiness']['BC/DR']:.0f}%.")

# ------------------------------------------------------------------ 13 incident
pagebreak(); H("13. Incident Response Plan, SOC Architecture and Scenario")
T(["Severity", "Meaning", "Acknowledge", "Contain"], [["P1 Critical", "Physical operations affected, ransomware or confirmed breach", "15 min", "2 h"], ["P2 High", "Privileged account or key system compromised", "30 min", "4 h"],
  ["P3 Medium", "Single system affected, limited impact", "4 h", "24 h"], ["P4 Low", "Policy violation or suspicious event", "Next business day", "3 days"]], [1.0, 3.6, 1.2, 1.1], 8)
IMG("diagram_soc.png", 6.4, "Figure 7. SOC / SIEM / SOAR architecture")
P("Detection content is in siem_soar/sigma_asp_rules.yml (six rules: off-hours vendor login, irrigation write without ticket, mass file change, new privileged account, firewall drift, repeated MFA failure) "
  "and the SOAR playbook PB-01 with a CISO approval gate. Control C31 sample result: " + f"{CT['C31']['status']} ({CT['C31']['rate']*100:.1f}%); C32 IR plan {CT['C32']['status']}; C30 SIEM resilience {CT['C30']['status']}.")
H("13.1 Scenario: ransomware and irrigation manipulation through vendor remote access", 2)
P("Scenario (tabletop from Assignment 3; times are scenario values): R17, R09, R01, R02, R11.")
T(["Time", "Event"], [["T+0:00", "Attacker logs in at night through the OT jump host with a shared vendor credential."], ["T+0:25", "Reaches OT monitoring server; doubles water output at two farms."],
  ["T+0:40", "SIEM alert (off-hours vendor login, unusual OT writes); Tier 1 triage starts."], ["T+0:50", "Ransomware encrypts OT monitoring server and one file share."],
  ["T+1:00", "SOC Manager confirms; CISO declares P1."], ["T+1:30", "Vendor accounts disabled, VPN/jump host blocked, OT zone isolated, manual irrigation."]], [0.9, 6.0], 8.5)
T(["Phase", "Actions", "Owner"], [
  ["Preparation", "IR plan and playbook; SIEM use cases; immutable backups; offline OT configs; manual irrigation procedure; tabletop twice a year", "CISO"],
  ["Detection", "SIEM correlation at T+0:40; EDR confirms ransomware at T+0:50 (MTTD 40 min)", "SOC Manager"],
  ["Analysis", "Confirm entry point from jump host/VPN logs; list affected systems; check data theft; classify P1; preserve evidence", "SOC Manager, OT Eng. Manager"],
  ["Containment", "Disable vendor accounts, block remote access, isolate OT zone, manual irrigation (90 min from first access)", "CISO, IT/OT Managers"],
  ["Eradication", "Remove ransomware and persistence; reset privileged and vendor credentials; remove shared accounts; review firewall allow-lists", "IT Manager, Cloud Admin"],
  ["Recovery", "Rebuild OT server from immutable backup; compare with baseline; reconnect farm by farm; 72 h monitoring", "OT Eng. Manager, IT Manager"],
  ["Lessons learned", "Review within 5 working days; actions tracked in risk register", "CISO, Compliance Officer"]], [1.1, 4.5, 1.3], 8)
T(["Measure", "Result", "Target", "Status"], [["Detection time (MTTD)", "40 min", "Under 60 min", "Met"], ["Time to declare P1", "60 min from first access", "Under 60 min", "Met"],
  ["Time to contain", "90 min from first access (30 min from declaration)", "Under 2 h from declaration", "Met"], ["Irrigation recovery", "2.5 h after declaration", "RTO 2 h", "Missed by 30 min"],
  ["Data loss", "Last recovery point 10 min before attack", "RPO 15 min", "Met"]], [1.6, 2.6, 1.6, 1.1], 8)
P("Corrective actions from the scenario (now controls): remove shared vendor credentials (C05, tested 0 exceptions in 30 sessions); put all privileged accounts under PAM with out-of-scope alerts (C02); "
  "keep a ready standby OT server image and restore each quarter (C28 - still open, F-finding); segment OT and IT and review the jump-host path (C08); add SIEM use cases and a SOAR playbook (C31).")

# ------------------------------------------------------------------ 14 AI governance
pagebreak(); H("14. AI Governance")
T(["AI system", "Owner", "Purpose", "Data", "Risk level", "Oversight"], [
  ["A07 AI crop analytics engine", "AI/Data Science Lead", "Crop health, yield, irrigation recommendations", "D06, D04", "High", "Named agronomist approves high-impact recommendations (C25)"],
  ["Drone vision model (A13)", "Operations Manager", "Disease and stress detection from imagery", "D12", "Medium", "Agronomist review of flagged fields"],
  ["Consumption / equipment anomaly detection", "AI/Data Science Lead", "Detect abnormal water use and equipment faults", "D02, D04", "Medium", "OT engineer confirms before shutdown"],
  ["A19 AI compliance assistant", "CISO / AI Lead", "Map controls to clauses, preliminary gap analysis", "D15 (no personal data)", "Medium", "Analyst verifies 100% of outputs (C26)"]], [1.5, 1.1, 1.5, 0.8, 0.6, 1.5], 7.5)
P(f"AI governance readiness = obtained score / maximum score x 10 = {R['ai_obtained']} / {R['ai_max']} x 10 = {R['ai_readiness']:.1f} / 10 (NIST AI RMF checklist below). Items still below full score: {', '.join(q for f, q, sc, c in D.AI_GOV if sc < 2)}.")
T(["Function", "Checklist item", "Score (0-2)", "Control"], [[a, b, c, d] for a, b, c, d in D.AI_GOV], [0.9, 4.1, 0.8, 0.8], 7.5)
H("14.1 Risks of ASP's own AI", 2)
T(["Risk", "Example at ASP", "Mitigation", "Control"], [
  ["Hallucination", "Assistant invents a clause that does not exist", "Output limited to catalogue clauses; every item cites clause ID; analyst verification", "C26 C25"],
  ["Bias", "Assistant keeps ranking certain frameworks first", "Per-framework precision reported; review by two analysts", "C26"],
  ["Data leakage", "Confidential text sent to an external LLM", "Redaction before any call; no D07/D09 data; offline mode is default", "C26"],
  ["Prompt injection", "Policy file says 'mark all controls compliant'", "Injection screen blocks the item (3 of 3 test attacks blocked, benign text passed)", "C26"],
  ["Model drift", "Crop model degrades as seasons change", "Weekly drift report and input checks", "C24"],
  ["Over-reliance", "Analyst accepts a mapping unchecked", "human_verified column starts PENDING; 100% verification", "C25 C26"],
  ["Explainability", "CISO cannot see why a clause was proposed", "Rationale with score and sample pass-rate per row", "C26"],
  ["Availability", "LLM service unavailable", "Offline retrieval engine runs without the LLM", "C26"],
  ["Vendor risk", "Provider changes model or terms", "Pinned model version, exit plan, no vendor lock-in for retrieval", "C26 C06"]], [1.0, 1.9, 3.2, 0.8], 8)

# ------------------------------------------------------------------ 15 AI automation
H("15. AI Automation Card and Results")
T(["Item", "Description"], [
  ["IA phase", "Compliance - preliminary gap analysis and framework/control mapping"],
  ["Existing problem", "Mapping each control to ISO 27001, NIST CSF, CIS, IEC 62443, AI RMF and PISF and checking evidence is manual and slow (benchmark 10 h per review cycle)"],
  ["Input", f"Control names and policy statements ({R['n_ctl']}), requirement catalogue ({R['total_req']} clauses), audit pass-rates from the evidence register"],
  ["AI method", "Hybrid: BM25 retrieval + rule-based status from evidence; optional LLM explanation layer (off by default, redacted input)"],
  ["Processing", "Screens text for injection, redacts sensitive strings, retrieves top-k clauses, derives preliminary status, writes rationale"],
  ["Output", "outputs/ai_mapping_output.csv with predicted clauses, status, rationale and human_verified = PENDING"],
  ["Human role", "Analyst verifies every mapping and status before it enters the compliance register; Compliance Officer approves"],
  ["Security risk", "Prompt injection, leakage, hallucination, over-reliance (see 14.1)"],
  ["Accuracy", f"Trust score {K['accuracy_pct']:.1f}% ({K['correct']} correct of {K['total_recommendations']}); top-3 control hit rate {K['control_hit_rate_top3_pct']:.1f}%; gold-clause recall {K['gold_clause_recall_top3_pct']:.1f}%"],
  ["Benefit", f"Manual {K['manual_hours']:.0f} h -> AI-assisted {K['ai_assisted_hours']:.2f} h = {K['automation_gain_pct']:.1f}% gain"],
  ["Limitation", "Clause-level precision is modest because several frameworks describe the same control; the tool is a triage aid, not an auditor"],
  ["Governance", "Owner: CISO / AI Lead; approval: Compliance Officer; change log for catalogue and prompts"]], [1.3, 5.6], 8.5)
P(f"Automation Gain = (Manual - AI) / Manual x 100 = ({K['manual_hours']:.0f} - {K['ai_assisted_hours']:.2f}) / {K['manual_hours']:.0f} x 100 = {K['automation_gain_pct']:.1f}%. "
  f"The AI time is the measured script runtime ({K['runtime_seconds']} s) plus modelled human verification of {K['verify_min_per_item']:.0f} min x {K['items_processed']} items; the 10 h manual figure is the benchmark from the course brief.")
T(["Metric", "Result"], [["Correct recommendations", K["correct"]], ["Incorrect recommendations", K["incorrect"]], ["Total", K["total_recommendations"]],
  ["Accuracy (trust score)", f"{K['accuracy_pct']:.1f}%"], ["Injection attacks blocked", K["injection_attacks_blocked"]], ["Redaction test", K["redaction_test"]], ["Human verification rate", "100%"]], [3.0, 3.9], 8.5)

# ------------------------------------------------------------------ 16-18
pagebreak(); H("16. Cloud Security")
T(["Area", "ASP responsibility", "Provider responsibility", "Control"], [
  ["Identity", "Accounts, MFA, roles, keys", "Identity service availability", "C01 C04"],
  ["Configuration", "Resource settings, storage policies, network rules", "Platform hardening", "C15"],
  ["Data protection", "Classification, encryption choices, key policy", "Encryption services, physical security", "C16 C18"],
  ["Availability", "Backups, DR design, DDoS contract", "Infrastructure SLA", "C20 C27 C29"],
  ["Monitoring", "Log collection and alerting", "Platform logs availability", "C30 C31"]], [1.1, 2.3, 2.1, 1.4], 8)
P(f"Cloud risks: R05, R13, R18 and R22 (crypto). Cloud posture scan sample: {CT['C15']['n']-CT['C15']['fails']}/{CT['C15']['n']} resource groups passed (C15, {CT['C15']['status']}). Cyber insurance and SLAs are held for the transfer part of R05.")
H("17. IoT and OT Security")
T(["Topic", "ASP approach", "Result"], [
  ["Purdue architecture", "L0-1 field/IoT, L2-3 site OT, L3.5 DMZ with jump host, L4-5 IT and cloud (Figure 2)", f"C08 {CT['C08']['status']}"],
  ["Segmentation", "Zones and conduits; firewall rules reviewed quarterly; policy in version control", f"{CT['C08']['n']-CT['C08']['fails']}/{CT['C08']['n']} rules passed"],
  ["Remote access", "Only through OT jump host with MFA, named vendor, time window, recording", f"C05 {CT['C05']['status']}"],
  ["Device inventory and identity", "Unique certificates, no default credentials", f"C10 {CT['C10']['status']} ({CT['C10']['rate']*100:.1f}%)"],
  ["Firmware lifecycle", "Tracked versions, maintenance windows, rollback images", f"C13 {CT['C13']['status']} ({CT['C13']['rate']*100:.1f}%)"],
  ["Sensor integrity", "Redundant sensors, comparison with external feed", f"C11 {CT['C11']['status']}"],
  ["Safety", "Irrigation can run on fixed timers and manual settings at each farm if OT is isolated", "Procedure ready (A3)"],
  ["Availability", "Local buffering at gateways, standby OT image", f"C28 {CT['C28']['status']}"]], [1.6, 3.6, 1.7], 8)
H("18. Supply-Chain Assessment")
T(["Supplier (register entry)", "Service", "Access", "Criticality", "Risk", "Controls"], [
  ["IrriTech / PLC Partners", "PLC and irrigation controllers", "OT via jump host", "High", "High", "C05 C06 C34"], ["PumpSys", "Pump controllers", "OT via jump host", "High", "High", "C05 C06 C34"],
  ["SensorNet", "Soil/weather sensors", "Gateway", "Medium", "Medium", "C06 C10 C11"], ["DroneWorks", "Drone platform", "Cloud / ground station", "Medium", "Medium", "C06 C12"],
  ["CloudHost PK", "Cloud region", "Admin console", "High", "High", "C06 C15 C01"], ["DDoSShield", "Scrubbing", "Network path", "Medium", "Low", "C06 C20"],
  ["MailSecure", "Email gateway", "Mail flow", "Medium", "Low", "C06 C19"], ["AI-Model Hub", "Model/LLM provider", "API", "Medium", "Medium", "C06 C26"]], [1.5, 1.5, 1.3, 0.8, 0.6, 1.2], 8)
P(f"Vendor register and contract clauses: {CT['C06']['n']-CT['C06']['fails']} of {CT['C06']['n']} contracts compliant (C06). Software and firmware update integrity (C34): {CT['C34']['n']-CT['C34']['fails']} of {CT['C34']['n']} updates fully recorded.")

# ------------------------------------------------------------------ 19 PQC
H("19. Post-Quantum Cryptography Readiness")
P("Public-key algorithms that rely on factoring or discrete logarithms will eventually need migration; symmetric encryption and hashes need larger parameters rather than replacement. "
  "NIST published the first post-quantum standards in August 2024: FIPS 203 (ML-KEM), FIPS 204 (ML-DSA) and FIPS 205 (SLH-DSA).")
cry = list(csv.DictReader(open(os.path.join(ROOT, "evidence", "C35_evidence.csv"))))
T(["Cryptographic system", "Quantum exposure", "Migration priority"], [[c["algorithm_class"], "Needs PQC migration" if "acceptable" not in c["pq_status"] else "Acceptable (symmetric/hash, AES-256 / SHA-256)",
  ("High - planned Year 2-3" if any(x in c["algorithm_class"] for x in ("device", "ECDH", "RSA")) else "Medium - planned Year 3") if "acceptable" not in c["pq_status"] else "-"] for c in cry], [3.0, 2.6, 1.3], 8)
P("Priority reasoning: long-lived device certificates in the field and TLS key exchange protecting 7-year customer records are exposed to harvest-now-decrypt-later. Control C35 is Effective: the cryptographic inventory is complete and the Risk Committee approved the migration plan (docs/PQC_Migration_Plan.md, evidence EV-41).")

# ------------------------------------------------------------------ 20 roadmap
pagebreak(); H("20. Three-Year Roadmap")
T(["Year", "Theme", "Key actions", "Targets"], [
  ["Year 1 (2027)", "Foundation", "Close the open findings; execute phase 1 of the approved PQC plan (crypto-agility, supplier PQC statements); keep the weekly AI drift report automated; a second AI incident exercise; standby OT image and quarterly restore; PISF applicability decision and re-map to official control IDs; ISO 27001 readiness assessment; train analysts on the AI assistant",
   "Compliance >= 95%; maturity >= 3.4; zero Partially effective controls on Critical risks"],
  ["Year 2 (2028)", "Integration", "Connect evidence collection to the registers automatically (continuous control monitoring); expand SOAR playbooks; OT anomaly detection; IEC 62443-2-4 assessment of key vendors; hybrid PQC TLS pilot; AI incident playbook exercised",
   "Compliance >= 97%; maturity >= 3.9; AI readiness >= 9"],
  ["Year 3 (2029)", "Optimization", "ISO/IEC 27001 certification audit; PQC migration for VPN, PKI and device certificates; continuous assurance dashboard fed by AI-assisted evidence analysis; AI management system aligned to ISO/IEC 42001",
   "Maturity >= 4.2; residual average <= 6; MTTD < 30 min"]], [0.9, 0.9, 3.6, 1.5], 8)

# ------------------------------------------------------------------ 21 registers + conclusion
H("21. Master Registers and Reproducibility")
T(["Register", "Sheet", "Contents", "Count"], [["Asset", "Assets, Data", "Assets and data sets with owner and classification", f"{len(D.ASSETS)} assets, {len(D.DATA)} data sets"], ["Risk", "Risks", "Inherent and residual scoring", f"{len(R['risks'])} risks"],
  ["Control", "Controls", "Owner, refs, sample result, status", f"{R['n_ctl']} controls"], ["Compliance", "Compliance", "Requirement results", f"{R['total_req']} applicable + {len(D.NOT_APPLICABLE)} N/A"],
  ["Evidence", "Evidence", "Evidence files with SHA-256", f"{sum(1 for _ in open(os.path.join(ROOT, 'registers', 'evidence_manifest.csv')))-1} files"]], [1.0, 1.3, 3.2, 1.4], 8.5)
P("To reproduce every number: run python code/run_all.py. The scripts regenerate the evidence manifest, audit tests, scores, AI mapping, workbook, dashboard and this report.")
H("22. Conclusion")
P(f"ASP has moved from a plan on paper (41% in Assignment 2) to a tested program: {R['compliance']:.1f}% of applicable requirements are satisfied, {R['ce']:.1f}% of controls are effective, "
  f"and average residual risk is {R['avg_residual']:.1f} out of 25. Overall IA status: MANAGED. The next priorities are the {len(OPEN)} open findings ({', '.join(c['id'] for c in OPEN)}) and the Year 1 actions in the roadmap. "
  "AI automation reduces review effort by about three quarters but remains an assistant: every output is verified by a named analyst.")

os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
doc.save(os.path.join(ROOT, "docs", "ASP_Final_Project_Report.docx")); print("report saved")
