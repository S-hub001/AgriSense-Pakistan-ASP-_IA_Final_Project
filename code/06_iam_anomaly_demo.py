"""06_iam_anomaly_demo.py - tiny IAM anomaly detector over the PAM/vendor evidence (supports C31/R09/R17).
Flags privileged sessions with no ticket or unusually long duration; writes outputs/iam_anomalies.csv"""
import csv, os, statistics
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = list(csv.DictReader(open(os.path.join(ROOT, "evidence", "C02_evidence.csv"))))
dur = [float(r["duration_h"]) for r in rows]; mu, sd = statistics.mean(dur), statistics.pstdev(dur) or 1
out = []
for r in rows:
    z = (float(r["duration_h"]) - mu) / sd
    reasons = [x for x, c in (("no change ticket", not r["ticket"]), ("duration z>1.5", z > 1.5), ("duration > 4h JIT limit", float(r["duration_h"]) > 4)) if c]
    if reasons: out.append(dict(sample_id=r["sample_id"], user=r["user"], target=r["target"], duration_h=r["duration_h"], reasons="; ".join(reasons)))
with open(os.path.join(ROOT, "outputs", "iam_anomalies.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["sample_id", "user", "target", "duration_h", "reasons"]); w.writeheader(); w.writerows(out)
print(len(out), "anomalous sessions of", len(rows))
