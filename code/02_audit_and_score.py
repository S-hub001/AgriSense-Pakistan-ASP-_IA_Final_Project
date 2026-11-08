"""
02_audit_and_score.py
Reads every evidence file, runs the audit test (pass-rate of the sample), derives
control effectiveness, requirement compliance, residual risk, maturity and readiness,
and writes outputs/results.json (consumed by workbook, dashboard and report builders).

Rules (documented in the report):
  pass-rate >= 95%  -> Effective            (counts as satisfied)
  80% <= rate < 95% -> Partially effective  (NOT counted as satisfied)
  rate < 80%        -> Ineffective
  CE%          = effective controls / applicable controls x 100
  Compliance%  = satisfied requirements / applicable requirements x 100
                 (a requirement is satisfied only if ALL controls mapped to it are Effective)
"""
import csv, json, math, os, datetime as dt
import asp_data as D

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(ROOT, "evidence")
OUT = os.path.join(ROOT, "outputs"); os.makedirs(OUT, exist_ok=True)

def rhu(x):  # round half up
    return int(math.floor(x + 0.5))

def status_of(rate):
    return "Effective" if rate >= 0.95 else ("Partially effective" if rate >= 0.80 else "Ineffective")

def main():
    ctl = {}
    for c in D.CONTROLS:
        cid = c[0]
        rows = list(csv.DictReader(open(os.path.join(EV, f"{cid}_evidence.csv"))))
        n = len(rows); fails = [r for r in rows if r["result"] == "FAIL"]
        rate = (n - len(fails)) / n
        st = status_of(rate)
        mat = c[7] if st == "Effective" else (2 if st == "Partially effective" else 1)
        ctl[cid] = dict(id=cid, name=c[1], domain=c[2], owner=c[3], risks=c[4].split(","), refs=c[5],
                        policy=c[6], n=n, fails=len(fails), rate=rate, status=st, maturity=mat,
                        fail_ids=[r["sample_id"] for r in fails], fail_note=(fails[0]["note"] if fails else ""))

    # ---- requirements / compliance
    req = {}
    for cid, c in ctl.items():
        for r in c["refs"]:
            req.setdefault(r, []).append(cid)
    reqs = []
    for key, cids in req.items():
        fw = D.FW[key.split(":")[0]]; clause, title, desc = D.CAT[key]
        sat = all(ctl[x]["status"] == "Effective" for x in cids)
        reqs.append(dict(key=key, framework=fw, clause=clause, title=title, controls=cids,
                         result="Satisfied" if sat else "Not satisfied",
                         blockers=[x for x in cids if ctl[x]["status"] != "Effective"]))
    sat = sum(r["result"] == "Satisfied" for r in reqs)
    compliance = 100 * sat / len(reqs)
    by_fw = {}
    for r in reqs:
        d = by_fw.setdefault(r["framework"], [0, 0]); d[1] += 1; d[0] += r["result"] == "Satisfied"
    by_fw = {k: dict(sat=v[0], total=v[1], pct=100 * v[0] / v[1]) for k, v in by_fw.items()}

    eff = sum(c["status"] == "Effective" for c in ctl.values())
    ce = 100 * eff / len(ctl)

    # ---- residual risk (traceable formula)
    # CE_r = mean status score of linked controls (Effective 1, Partially 0.5, Ineffective 0).
    # L_res moves from inherent L toward (target L - 1, min 1) as CE_r -> 1: fully tested controls justify going one step below the plan.
    # I_res moves from inherent I toward the Assignment 2 target impact (impact is reduced by backups, insurance, segmentation).
    risks = []
    for r in D.RISKS:
        rid, name, asset, L, I, treat, owner, tL, tI, dom = r
        linked = [c for c in ctl.values() if rid in c["risks"] and c["id"] != "C36"]
        score = {"Effective": 1.0, "Partially effective": 0.5, "Ineffective": 0.0}
        cer = sum(score[c["status"]] for c in linked) / len(linked)
        floorL = max(1, tL - 1)
        Lr = max(floorL, rhu(L - (L - floorL) * cer)); Ir = max(tI, rhu(I - (I - tI) * cer))
        open_ctl = [c["id"] for c in linked if c["status"] != "Effective"]
        resid = Lr * Ir
        # residual decision rule: Mitigate = residual >= 6, or an open gap in a recovery-time control (BC/DR);
        # Monitor = any other open control gap or residual 5; Accept = residual <= 4 with all linked controls Effective
        if resid >= 6 or any(c in ("C27", "C28", "C29") for c in open_ctl):
            decision = "Mitigate"
        elif open_ctl or resid >= 5:
            decision = "Monitor"
        else:
            decision = "Accept"
        risks.append(dict(id=rid, name=name, asset=asset, L=L, I=I, inherent=L * I, treatment=treat, owner=owner,
                          target_L=tL, target_I=tI, target=tL * tI, controls=[c["id"] for c in linked],
                          ce_r=cer, Lr=Lr, Ir=Ir, residual=resid, domain=dom, open_controls=open_ctl, decision=decision))
    avg_res = sum(r["residual"] for r in risks) / len(risks)
    avg_inh = sum(r["inherent"] for r in risks) / len(risks)
    hi_inh = sum(r["inherent"] >= 10 for r in risks)
    hi_res = sum(r["residual"] >= 10 for r in risks)

    # ---- maturity
    DIMS = {"Governance": ["C36", "C37", "C33"], "Risk Management": ["C36", "C37", "C15"],
            "IAM": ["C01", "C02", "C03", "C04", "C05", "C07"], "Data Protection": ["C16", "C17", "C18", "C22", "C35"],
            "Incident Response": ["C30", "C31", "C32"], "BC/DR": ["C27", "C28", "C29"],
            "AI Governance": ["C23", "C24", "C25", "C26"], "OT Security": ["C08", "C09", "C10", "C11", "C13", "C14"],
            "Supply Chain": ["C06", "C34", "C05"], "Audit": ["C36", "C22"]}
    mat = {k: round(sum(ctl[x]["maturity"] for x in v) / len(v), 1) for k, v in DIMS.items()}
    gov_m = round(sum(mat.values()) / len(mat), 2)
    ready = {k: round(100 * sum(ctl[x]["rate"] for x in DIMS[k]) / len(DIMS[k]), 1) for k in ("IAM", "BC/DR", "Incident Response")}

    # ---- AI governance readiness
    ai_obt = sum(x[2] for x in D.AI_GOV); ai_max = 2 * len(D.AI_GOV)
    ai_ready = round(ai_obt / ai_max * 10, 2)

    # ---- findings
    today = dt.datetime.strptime(D.ASSESSMENT_DATE, "%d-%m-%Y").date()

    days = {"Ineffective": 30, "Partially effective": 90}
    findings = []; k = 1
    for c in ctl.values():
        if c["status"] != "Effective":
            findings.append(dict(id=f"F{k:02d}", control=c["id"], title=c["name"], type="Finding",
                                 rating="Non-compliant" if c["status"] == "Ineffective" else "Partially compliant",
                                 detail=f"{c['fails']} of {c['n']} samples failed ({c['rate']*100:.1f}% pass). {c['fail_note']}",
                                 owner=c["owner"], due=(today + dt.timedelta(days=days[c["status"]])).isoformat())); k += 1
    for c in ctl.values():
        if c["status"] == "Effective" and c["fails"] > 0:
            findings.append(dict(id=f"F{k:02d}", control=c["id"], title=c["name"], type="Observation", rating="Compliant (observation)",
                                 detail=f"{c['fails']} of {c['n']} samples failed ({c['rate']*100:.1f}% pass). {c['fail_note']}",
                                 owner=c["owner"], due=(today + dt.timedelta(days=90)).isoformat())); k += 1
    nf = sum(f["type"] == "Finding" for f in findings)
    inh = {r["id"]: r["inherent"] for r in risks}
    crit_gaps = [c["id"] for c in ctl.values() if c["status"] != "Effective" and any(inh[x] >= 12 for x in c["risks"] if x in inh and len(c["risks"]) < 20)]

    # ---- BC/DR calc
    bcdr = []
    for name, mtpd, rpo, parts, tier in D.BIA:
        rto = sum(parts); mt = float(mtpd.split()[0])
        bcdr.append(dict(service=name, mtpd=mtpd, rpo=rpo, parts=parts, rto=rto, tier=tier, ok=rto < mt))

    res = dict(date=D.ASSESSMENT_DATE, controls=ctl, requirements=reqs, compliance=round(compliance, 2),
               sat=sat, total_req=len(reqs), by_fw=by_fw, ce=round(ce, 2), eff=eff, n_ctl=len(ctl),
               risks=risks, avg_residual=round(avg_res, 2), avg_inherent=round(avg_inh, 2), hi_inherent=hi_inh, hi_residual=hi_res,
               maturity=mat, gov_maturity=gov_m, dims=DIMS, readiness=ready, ai_obtained=ai_obt, ai_max=ai_max,
               ai_readiness=ai_ready, findings=findings, n_findings=len(findings), n_formal=nf, crit_gaps=crit_gaps,
               bcdr=bcdr)
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print(f"Controls effective {eff}/{len(ctl)} = CE {ce:.1f}%")
    print(f"Requirements satisfied {sat}/{len(reqs)} = Compliance {compliance:.2f}%")
    print("Residual decisions:", {d: sum(r["decision"] == d for r in risks) for d in ("Accept", "Monitor", "Mitigate")}, [r["id"] for r in risks if r["decision"] == "Mitigate"])
    print(f"Avg inherent {avg_inh:.2f} -> avg residual {avg_res:.2f}; High+ residual risks {hi_res}")
    print(f"Maturity {gov_m}  {mat}")
    print(f"Readiness {ready}  AI readiness {ai_ready}/10  findings {len(findings)} (formal {nf})  crit gaps {crit_gaps}")

if __name__ == "__main__":
    main()
