"""run_all.py - regenerates the entire project from asp_data.py. Usage: python code/run_all.py"""
import subprocess, sys, os
here = os.path.dirname(os.path.abspath(__file__))
steps = ["01_generate_evidence.py", "02_audit_and_score.py", "03_ai_compliance_assistant.py", "04_build_workbook.py",
         "05_dashboard.py", "05b_diagrams.py", "06_iam_anomaly_demo.py", "07_build_report.py", "08_build_html_dashboard.py"]
for s in steps:
    print("==>", s); subprocess.run([sys.executable, os.path.join(here, s)], cwd=here, check=True)
print("Done. Optional: recalc workbook (LibreOffice) so cached formula values are stored.")
