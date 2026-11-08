"""
01_generate_evidence.py
Creates one evidence file per control in ../evidence/ (the audit sample, with PASS/FAIL per item),
copies the source assignment documents, and writes evidence_manifest.csv (SHA-256 per file).
Seeded so results are reproducible. Exception counts come from asp_data.SAMPLES.
"""
import csv, hashlib, os, random, shutil, datetime as dt
import asp_data as D

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(ROOT, "evidence")
os.makedirs(EV, exist_ok=True)
rng = random.Random(2026)
def seed_for(cid):
    global rng
    rng = random.Random(f"asp-2026-{cid}")
START, END = dt.date(2026, 10, 15), dt.date(2026, 11, 5)
OWNER = {c[0]: c[3] for c in D.CONTROLS}

def rdate():
    return (START + dt.timedelta(days=rng.randint(0, (END - START).days))).isoformat()

FAIL_NOTE = {
 "C01":"Account created 3 days earlier; MFA enrolment still pending","C02":"Session checked out without ticket reference",
 "C04":"Access retained after role change; removed on audit request","C08":"Rule older than 90 days without review",
 "C09":"Host logging gap of 2 days (collector restarted)","C10":"Device still on batch certificate; unique cert scheduled",
 "C11":"Second sensor installed but comparison alert not enabled","C12":"Configuration drift from baseline (geofence / storage encryption)",
 "C13":"Firmware two versions behind; exception not yet approved","C15":"Storage bucket missing one baseline tag/setting",
 "C17":"Database account missing from last access-list review","C18":"Data set not yet labelled",
 "C21":"Emergency change applied before commit; drift alert raised and closed","C24":"Weekly drift report issued late / input check disabled",
 "C25":"Approval recorded after the action was executed","C27":"Hourly incremental job failed once and re-ran",
 "C28":"Recovery time exceeded target (OT monitoring server rebuild)","C29":"Failover step exceeded planned time",
 "C31":"Use case implemented but not yet tuned","C33":"Staff member failed phishing simulation; retraining assigned",
 "C34":"Signature verified but BOM entry incomplete","C35":"No migration plan yet for this algorithm class","C39":"Playbook step not yet exercised in a tabletop (second scenario scheduled)",
 "C37":"Asset found in field survey, not yet in inventory",
}
PASS_NOTE = "Check satisfied"

# rich, control-specific details for the key controls (keeps files realistic)
def detail(cid, i, fail):
    if cid == "C02":  return {"user": f"admin{rng.randint(1,9)}", "target": rng.choice(["OT jump host","cloud console","SIEM","backup vault"]), "duration_h": round(rng.uniform(0.3, 3.8), 1), "ticket": "" if fail else f"CHG-{4000+i}"}
    if cid == "C03":  return {"account_type": rng.choice(["admin","service","emergency","root"]), "owner": f"owner{rng.randint(1,12)}", "last_review": "2026-10-31"}
    if cid == "C05":  return {"vendor": rng.choice(["IrriTech","PumpSys","SensorNet","DroneWorks"]), "named_user": f"v.eng{rng.randint(1,9)}", "window": "approved", "recorded": "yes"}
    if cid == "C06":  return {"vendor": ["IrriTech","PumpSys","SensorNet","DroneWorks","CloudHost PK","DDoSShield","MailSecure","BackupVault","SOC-Tools","IdentityCo","GatewayCo","PLC Partners","AgriSat","AI-Model Hub"][i % 14], "contract_clause": "yes", "breach_notice_h": 48}
    if cid == "C08":  return {"rule_id": f"FW-{1000+i}", "src_zone": rng.choice(["IT","Cloud","JumpHost"]), "dst_zone": "OT", "port": rng.choice([443,502,22,3389]), "last_review_days": 120 if fail else rng.randint(5, 80)}
    if cid == "C10":  return {"device": f"GW-{i:03d}", "cert_type": "batch" if fail else "unique", "default_cred": "no"}
    if cid == "C12":  return {"drone": f"DR-{i+1:02d}", "baseline_ver": "v1.2", "drift_item": "geofence/storage" if fail else "none", "footage_encrypted": "no" if fail and i % 2 else "yes"}
    if cid == "C13":  return {"device": f"FW-{i:03d}", "firmware": "n-2" if fail else "current", "exception": "none" if fail else "n/a"}
    if cid == "C24":  return {"week": f"2026-W{39+i%7}", "report": "late/missing" if fail else "on time", "input_check": "off" if fail and i % 2 else "on"}
    if cid == "C25":  return {"recommendation": f"IRR-{600+i}", "approver": f"agronomist{rng.randint(1,4)}", "approved_before_action": "no" if fail else "yes"}
    if cid == "C28":  return {"system": rng.choice(["OT config","IoT gateway config","Identity","Ops DB","Cloud platform"]) if not fail else "OT monitoring server rebuild", "target_h": 2.0, "actual_h": 2.3 if fail else round(rng.uniform(0.4, 1.8), 1)}
    if cid == "C29":  return {"step": f"failover step {i+1}", "planned_min": 15, "actual_min": 22 if fail else rng.randint(6, 15)}
    if cid == "C35":  return {"algorithm_class": ["RSA-2048 certificates","ECDH TLS key exchange","VPN IKE (DH)","code-signing (ECDSA)","device certificates","SSH keys","JWT signing","backup encryption (AES-256)","disk encryption (AES-256)","hash functions (SHA-256)"][i % 10], "pq_status": "no plan" if fail else ("symmetric/hash: acceptable (AES-256 / SHA-256)" if i % 10 in (7, 8, 9) else "inventoried; covered by approved PQC migration plan (docs/PQC_Migration_Plan.md)")}
    return {}

def make(cid):
    seed_for(cid)
    unit, check, n, k = D.SAMPLES[cid]
    fails = set(rng.sample(range(n), k))
    rows = []
    for i in range(n):
        f = i in fails
        r = {"sample_id": f"{cid}-S{i+1:03d}", "sample_unit": unit, "check": check,
             "owner": OWNER[cid], "date_tested": rdate(), "tester": "Internal Audit"}
        r.update(detail(cid, i, f))
        r["result"] = "FAIL" if f else "PASS"
        r["note"] = FAIL_NOTE.get(cid, "Exception") if f else PASS_NOTE
        rows.append(r)
    path = os.path.join(EV, f"{cid}_evidence.csv")
    keys = []
    for r in rows:
        for kx in r:
            if kx not in keys: keys.append(kx)
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(rows)
    return path

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(65536), b""): h.update(b)
    return h.hexdigest()

def main():
    manifest = []
    for c in D.CONTROLS:
        p = make(c[0])
        manifest.append((f"EV-{c[0][1:]}", c[0], os.path.basename(p), "Audit sample test results (CSV)", sha(p)))
    # source documents already produced by the group (assignments 1-3) and governance diagram
    src = os.path.join(EV, "source_documents"); os.makedirs(src, exist_ok=True)
    srcdocs = [("Group22_Assignment1.docx","A1 organisation profile, governance, asset & risk register","C37,C36"),
               ("Group22_Assignment2.docx","A2 risk treatment, framework selection, control matrix, audit plan","C36"),
               ("Group22_Assignment3-1.pdf","A3 IAM, data classification, BIA/RTO/RPO, DR, incident scenario","C32,C29,C18,C02"),
               ("governance_structure.drawio","Governance structure diagram","C36")]
    docs_dir = os.path.join(ROOT, "docs")
    n = 41
    for fn, desc, ctl in (("PQC_Migration_Plan.md", "Approved PQC migration plan (C35)", "C35"), ("AI_Governance_Policy.md", "AI governance policy (C23, C25, C26, C38, C39)", "C23,C25,C26,C38,C39")):
        d = os.path.join(docs_dir, fn)
        if os.path.exists(d):
            manifest.append((f"EV-{n}", ctl, f"../docs/{fn}", desc, sha(d))); n += 1
    for fn, desc, ctl in srcdocs:
        s = os.path.join("/mnt/user-data/uploads", fn)
        if os.path.exists(s):
            d = os.path.join(src, fn); shutil.copy(s, d)
            manifest.append((f"EV-{n}", ctl, f"source_documents/{fn}", desc, sha(d))); n += 1
    with open(os.path.join(ROOT, "registers", "evidence_manifest.csv"), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["evidence_id", "control_ids", "file", "description", "sha256"]); w.writerows(manifest)
    print(f"{len(manifest)} evidence files written to {EV}")

if __name__ == "__main__":
    main()
