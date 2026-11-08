"""05b_diagrams.py -> architecture, data-flow, SOC and DR diagrams (PNG) in outputs/"""
import os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, "outputs")
NAVY = "#1F3864"

def box(ax, x, y, w, h, text, fc="#DAE8FC", ec="#6C8EBF", fs=7.5, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=0.8", fc=fc, ec=ec))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, fontweight="bold" if bold else "normal", wrap=True)

def arrow(ax, x1, y1, x2, y2, label="", c="#444"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", color=c, lw=1.2))
    if label: ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.2, label, fontsize=6.5, ha="center", color=c)

def new(title, w=12, h=7.2):
    fig, ax = plt.subplots(figsize=(w, h)); ax.set_xlim(0, 100); ax.set_ylim(0, 60); ax.axis("off"); ax.set_title(title, fontsize=11, fontweight="bold", color=NAVY); return fig, ax

def architecture():
    fig, ax = new("ASP organisation architecture - zones, data flows and trust boundaries")
    zones = [(1, 38, 23, 17, "Field / IoT (Purdue L0-1)", "#E1F5E1"), (26, 38, 23, 17, "Site OT (Purdue L2-3)", "#FFF2CC"),
             (51, 38, 20, 17, "OT DMZ (L3.5)", "#FCE4D6"), (73, 38, 26, 17, "Enterprise IT (L4-5)", "#DAE8FC"), (26, 2, 73, 27, "Cloud (PK region primary, second region standby)", "#EDE7F6")]
    for x, y, w, h, t, c in zones:
        ax.add_patch(Rectangle((x, y), w, h, fc=c, ec="#888", lw=1.2, alpha=.55)); ax.text(x + .8, y + h - 1.8, t, fontsize=8, fontweight="bold")
    box(ax, 3, 46, 9, 4, "Soil / weather\nsensors A03 A04"); box(ax, 13, 46, 9, 4, "Drones A13"); box(ax, 3, 40, 19, 4, "IoT gateway A05\n(certs, no default creds)", fs=7)
    box(ax, 28, 46, 9, 4, "PLCs / pumps\nA01"); box(ax, 38, 46, 9, 4, "OT monitor\nserver A02"); box(ax, 28, 40, 19, 4, "Engineering workstations A20", fs=7)
    box(ax, 53, 46, 16, 4, "OT jump host A17\n(MFA, recorded)"); box(ax, 53, 40, 16, 4, "Firewall A15\n(policy-as-code)")
    box(ax, 75, 46, 11, 4, "Identity A10"); box(ax, 87, 46, 11, 4, "PAM vault A18"); box(ax, 75, 40, 11, 4, "SIEM A11 / SOAR"); box(ax, 87, 40, 11, 4, "Email A09")
    box(ax, 28, 18, 20, 5, "Cloud platform A06\n(IoT ingest, ops DB A16)"); box(ax, 50, 18, 20, 5, "AI crop engine A07\n+ AI assistant A19"); box(ax, 72, 18, 25, 5, "Customer portal A14 + DB A08")
    box(ax, 28, 6, 20, 5, "Backups A12 (immutable,\nseparate credentials)", fc="#E1D5E7", ec="#9673A6"); box(ax, 50, 6, 20, 5, "Warm standby (DR region)", fc="#E1D5E7", ec="#9673A6")
    box(ax, 53, 31, 16, 4, "Vendors (named, time-boxed)", fc="#F8CECC", ec="#B85450")
    arrow(ax, 22, 42, 28, 42, "MQTT/TLS"); arrow(ax, 47, 48, 53, 48); arrow(ax, 69, 42, 75, 42, "logs")
    arrow(ax, 12, 40, 36, 23.5, "telemetry"); arrow(ax, 38, 18, 38, 11.2, "replicate")
    arrow(ax, 61, 35, 61, 40, "", "#B85450"); ax.text(72.5, 34.5, "vendor access via jump host only", fontsize=6.5, color="#B85450")
    fig.savefig(os.path.join(OUT, "diagram_architecture.png"), dpi=150, bbox_inches="tight"); plt.close(fig)

def dataflow():
    fig, ax = new("Data flow and protection points", h=5.2)
    seq = [("Sensors / drones\n(Confidential)", 2), ("IoT gateway\n(Critical)", 20), ("Cloud ingest\nTLS 1.2+", 38), ("Ops DB / platform\nAES-256 (Confidential)", 56), ("AI engine\n(Restricted)", 74), ("Agronomist review\n(human approval)", 90)]
    for t, x in seq: box(ax, x - 1, 30, 14, 8, t, fs=7)
    for (a, xa), (b, xb) in zip(seq, seq[1:]): arrow(ax, xa + 13, 34, xb - 1, 34)
    box(ax, 38, 10, 14, 8, "Customer portal\n+ DB (personal data)", fc="#FFF2CC", ec="#D6B656", fs=7); arrow(ax, 45, 30, 45, 18, "DB access logged")
    box(ax, 56, 10, 14, 8, "Immutable backup\n+ SIEM log store", fc="#E1D5E7", ec="#9673A6", fs=7); arrow(ax, 63, 30, 63, 18)
    box(ax, 74, 10, 14, 8, "Approved irrigation\ncommand -> OT (dual approval)", fc="#FCE4D6", ec="#C55A11", fs=6.5); arrow(ax, 96, 30, 82, 18)
    fig.savefig(os.path.join(OUT, "diagram_dataflow.png"), dpi=150, bbox_inches="tight"); plt.close(fig)

def soc():
    fig, ax = new("SOC / SIEM / SOAR architecture", h=5.8)
    cols = [("Log sources", ["Identity + PAM", "VPN / OT jump host", "OT monitor server", "Cloud audit logs", "EDR / email gateway", "Firewall (drift)"], 2),
            ("Collection", ["Collectors / agents", "Immutable log store", "Parsing + normalisation"], 27),
            ("Detection", ["SIEM correlation (Sigma rules)", "UEBA / IAM anomaly", "AI alert summary (human checks)"], 50),
            ("Response", ["SOAR playbooks", "Disable vendor account\n(after approval)", "Isolate OT zone (CISO)"], 74)]
    for t, items, x in cols:
        ax.text(x + 9, 55, t, ha="center", fontweight="bold", fontsize=9, color=NAVY)
        for i, it in enumerate(items): box(ax, x, 46 - i * 8.5, 20, 6, it, fs=7)
    for x in (23, 46, 70): arrow(ax, x, 33, x + 4, 33)
    ax.text(50, 4, "Tier 1 triage -> Tier 2 analysis -> SOC Manager confirms -> CISO declares P1/P2 -> IR plan (Section 13)", ha="center", fontsize=8)
    fig.savefig(os.path.join(OUT, "diagram_soc.png"), dpi=150, bbox_inches="tight"); plt.close(fig)

if __name__ == "__main__":
    architecture(); dataflow(); soc(); print("diagrams written")
