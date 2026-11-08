"""05_dashboard.py -> outputs/CISO_Executive_Dashboard.(png|pdf) + supporting charts"""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs")
R = json.load(open(os.path.join(OUT, "results.json")))
K = json.load(open(os.path.join(OUT, "ai_kpi.json")))
NAVY, GREY = "#1F3864", "#595959"

def band(v, good, ok):
    return "#2E7D32" if v >= good else ("#F9A825" if v >= ok else "#C62828")

def dashboard():
    fig = plt.figure(figsize=(11.69, 8.27)); ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 100)
    ax.add_patch(Rectangle((0, 92), 100, 8, color=NAVY))
    ax.text(2, 96, "ENTERPRISE INFORMATION ASSURANCE DASHBOARD  |  AgriSense Pakistan (ASP)", color="white", fontsize=15, fontweight="bold", va="center")
    ax.text(98, 96, f"Assessment date {R['date']}", color="white", fontsize=9, ha="right", va="center")

    top = sorted(R["risks"], key=lambda r: (-r["residual"], -r["inherent"]))[:5]
    status = "MANAGED" if (R["gov_maturity"] >= 3.0 and R["compliance"] >= 85) else "DEVELOPING"
    tiles = [
     ("Governance Maturity", f"{R['gov_maturity']:.1f} / 5", band(R["gov_maturity"], 3.5, 2.5)),
     ("Overall Risk Score (residual)", f"{R['avg_residual']:.1f} / 25", band(25 - R["avg_residual"] * 2, 16, 10)),
     ("High / Critical Risks", f"{R['hi_residual']} (inherent {R['hi_inherent']})", band(10 - R["hi_residual"], 8, 5)),
     ("Control Effectiveness", f"{R['ce']:.1f}%", band(R["ce"], 85, 70)),
     ("Compliance", f"{R['compliance']:.1f}%", band(R["compliance"], 90, 75)),
     ("Audit Findings", f"{R['n_findings']}  ({R['n_formal']} formal)", band(10 - R["n_formal"], 8, 5)),
     ("Critical Control Gaps", f"{len(R['crit_gaps'])}", band(10 - len(R["crit_gaps"]) * 2, 8, 5)),
     ("IAM Readiness", f"{R['readiness']['IAM']:.0f}%", band(R["readiness"]["IAM"], 90, 75)),
     ("BC/DR Readiness", f"{R['readiness']['BC/DR']:.0f}%", band(R["readiness"]["BC/DR"], 90, 75)),
     ("Incident Readiness", f"{R['readiness']['Incident Response']:.0f}%", band(R["readiness"]["Incident Response"], 90, 75)),
     ("AI Governance Readiness", f"{R['ai_readiness']:.1f} / 10", band(R["ai_readiness"], 8, 6)),
     ("AI Automation Impact", f"{K['automation_gain_pct']:.0f}% time saved", band(K["automation_gain_pct"], 50, 25)),
    ]
    w, h = 23.5, 11
    for i, (lab, val, col) in enumerate(tiles):
        r, c = divmod(i, 4)
        x = 1.5 + c * 24.6; y = 78 - r * 13.5
        ax.add_patch(Rectangle((x, y), w, h, facecolor="#F2F2F2", edgecolor="#BFBFBF"))
        ax.add_patch(Rectangle((x, y), 1.1, h, color=col))
        ax.text(x + 2.2, y + h - 3, lab, fontsize=8.5, color=GREY, va="center")
        ax.text(x + 2.2, y + 3.8, val, fontsize=15, fontweight="bold", color=NAVY, va="center")

    ax.text(1.5, 37, "TOP 5 RISKS (residual score, inherent in brackets)", fontsize=10, fontweight="bold", color=NAVY)
    for i, r in enumerate(top):
        ax.text(2, 33 - i * 3.2, f"{i+1}. {r['id']} {r['name'][:52]}  -  {r['residual']} ({r['inherent']})", fontsize=8.2)
    ax.text(51, 37, "TOP 5 RECOMMENDATIONS", fontsize=10, fontweight="bold", color=NAVY)
    recs = ["Close drone baseline and OT restore-time findings (C12, C28)", "Finish weekly AI drift reporting and input checks (C24)",
            "Patch/retire out-of-date field firmware (C13)", "Approve and start PQC migration plan (C35)", "Keep PAM, vendor MFA and segmentation tested quarterly"]
    for i, t in enumerate(recs):
        ax.text(52, 33 - i * 3.2, f"{i+1}. {t}", fontsize=8.2)

    ax.add_patch(Rectangle((1.5, 9), 97, 1.2, color="#BFBFBF"))
    ax.text(1.5, 14.5, "AI AUTOMATION  -  Preliminary compliance & control mapping assistant", fontsize=10, fontweight="bold", color=NAVY)
    ax.text(2, 11.2, (f"Manual review {K['manual_hours']:.0f} h  ->  AI-assisted {K['ai_assisted_hours']:.1f} h   |   Gain {K['automation_gain_pct']:.0f}%   |   "
                      f"Trust score {K['accuracy_pct']:.0f}% ({K['correct']}/{K['total_recommendations']})   |   Top-3 hit rate {K['control_hit_rate_top3_pct']:.0f}%   |   Human approval: REQUIRED (100%)"), fontsize=8.4)
    ax.text(1.5, 5.5, f"Overall IA Status:  {status}", fontsize=13, fontweight="bold", color=band(1 if status == "MANAGED" else 0, 1, 0.5))
    ax.text(98.5, 5.5, "Values are computed from the evidence register (registers/ASP_Master_Registers.xlsx)", fontsize=7, ha="right", color=GREY)
    ax.text(1.5, 1.8, "Compliance = satisfied / applicable requirements; CE = effective / applicable controls; maturity = mean of 10 dimensions (0-5).", fontsize=7, color=GREY)
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(OUT, f"CISO_Executive_Dashboard.{ext}"), dpi=170)
    plt.close(fig)

def heatmaps():
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.6))
    for a, key, title in ((axs[0], "inherent", "Inherent risk (Assignment 1/2 scoring)"), (axs[1], "residual", "Residual risk (after tested controls)")):
        grid = np.zeros((5, 5)); lab = [[[] for _ in range(5)] for _ in range(5)]
        for r in R["risks"]:
            l, i = (r["L"], r["I"]) if key == "inherent" else (r["Lr"], r["Ir"])
            grid[l - 1, i - 1] += 1; lab[l - 1][i - 1].append(r["id"][1:])
        for l in range(5):
            for i in range(5):
                s = (l + 1) * (i + 1)
                col = "#C62828" if s >= 20 else "#EF6C00" if s >= 15 else "#F9A825" if s >= 10 else "#9CCC65" if s >= 5 else "#C5E1A5"
                a.add_patch(Rectangle((i, l), 1, 1, facecolor=col, edgecolor="white"))
                if lab[l][i]:
                    a.text(i + .5, l + .5, ",".join(lab[l][i]), ha="center", va="center", fontsize=5.5, fontweight="bold")
        a.set_xlim(0, 5); a.set_ylim(0, 5); a.set_xticks(np.arange(.5, 5)); a.set_xticklabels(range(1, 6)); a.set_yticks(np.arange(.5, 5)); a.set_yticklabels(range(1, 6))
        a.set_xlabel("Impact"); a.set_ylabel("Likelihood"); a.set_title(title, fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "risk_heatmaps.png"), dpi=160); plt.close(fig)

def compliance_chart():
    fig, ax = plt.subplots(figsize=(8, 4))
    names = list(R["by_fw"]); vals = [R["by_fw"][n]["pct"] for n in names]
    cols = ["#2E7D32" if v >= 90 else "#F9A825" if v >= 75 else "#EF6C00" if v >= 50 else "#C62828" for v in vals]
    ax.barh(names, vals, color=cols); ax.set_xlim(0, 100); ax.invert_yaxis()
    for i, n in enumerate(names):
        ax.text(vals[i] + 1, i, f"{vals[i]:.0f}%  ({R['by_fw'][n]['sat']}/{R['by_fw'][n]['total']})", va="center", fontsize=8)
    ax.axvline(R["compliance"], color=NAVY, ls="--"); ax.text(R["compliance"], -.7, f"Overall {R['compliance']:.1f}%", color=NAVY, fontsize=8, ha="center")
    ax.set_title("Compliance by framework (satisfied / applicable)", fontsize=10); fig.tight_layout()
    fig.savefig(os.path.join(OUT, "compliance_by_framework.png"), dpi=160); plt.close(fig)

def maturity_chart():
    names = list(R["maturity"]); vals = [R["maturity"][n] for n in names]
    ang = np.linspace(0, 2 * np.pi, len(names), endpoint=False).tolist(); v = vals + vals[:1]; ang += ang[:1]
    fig = plt.figure(figsize=(6.2, 5.4)); ax = fig.add_subplot(111, polar=True)
    ax.plot(ang, v, color=NAVY, lw=2); ax.fill(ang, v, color=NAVY, alpha=.25)
    ax.set_xticks(ang[:-1]); ax.set_xticklabels(names, fontsize=8); ax.set_ylim(0, 5); ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_title(f"Maturity by capability (mean {R['gov_maturity']:.2f}/5)", fontsize=10, pad=18)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "maturity_radar.png"), dpi=160); plt.close(fig)

if __name__ == "__main__":
    dashboard(); heatmaps(); compliance_chart(); maturity_chart(); print("charts written to", OUT)
