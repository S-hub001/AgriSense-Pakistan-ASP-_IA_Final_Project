# Deliverables required by the project plan and where they are

## Final project components ("Final deliverables" table in the plan)
| Component | Where |
|---|---|
| Organization architecture | Report s.2; outputs/diagram_architecture.png |
| Governance structure | Report s.3; diagrams/governance_structure.drawio |
| Asset inventory | Report s.4; registers/ASP_Master_Registers.xlsx (Assets) |
| Data inventory | Report s.4.1; workbook (Data) |
| Risk register | Report s.5; workbook (Risks) |
| Risk calculations | Report s.5 (L x I, residual formula); workbook formulas |
| Risk treatment | Report s.5.2 (inherent treatment + residual decision Accept/Monitor/Mitigate) |
| Framework selection | Report s.6 |
| Control matrix | Report s.7; workbook (Controls) |
| PISF mapping | Report s.6 (domain level) |
| Compliance assessment | Report s.8; workbook (Compliance) |
| Audit plan | Report s.9 (Requirement > Control > Evidence > Test > Finding > Recommendation) |
| IAM architecture | Report s.10 |
| Data protection architecture | Report s.11; outputs/diagram_dataflow.png |
| BIA, RTO/RPO | Report s.12; workbook (BCDR) |
| DR architecture | Report s.12 (Primary > Replication > Backup > DR site) |
| Incident response plan | Report s.13 |
| SOC architecture | Report s.13; outputs/diagram_soc.png; siem_soar/ |
| AI governance | Report s.14; docs/AI_Governance_Policy.md |
| Cloud security | Report s.16 |
| IoT/OT security | Report s.17 |
| Supply-chain assessment | Report s.18 |
| Maturity assessment | Report s.8 (radar + table) |
| 3-year roadmap | Report s.20 |
| Executive dashboard (one page) | outputs/CISO_Executive_Dashboard.pdf/.png; outputs/ASP_Interactive_Dashboard.html |

Also required: PQC readiness (report s.19, docs/PQC_Migration_Plan.md), supply-chain assessment, cloud security.

## Five master registers
Asset, Risk, Control, Compliance, Evidence - all sheets of registers/ASP_Master_Registers.xlsx.

## Scoring system ("produce real numbers")
Risk = L x I; CE = effective / applicable controls x 100; Compliance = satisfied / applicable requirements x 100;
Maturity M = sum of scores / number of dimensions; AI readiness = obtained / maximum x 10 - all on the workbook Scoring sheet.

## AI automation requirement
| Item | Where |
|---|---|
| Working prototype with demonstrable output | code/03_ai_compliance_assistant.py -> outputs/ai_mapping_output.csv |
| One-page AI Automation Card | Report s.15 |
| Evaluation of effectiveness, limitations, security risks, governance | Report s.14-15 |
| AI Automation KPI (before/after) | Report s.15; workbook (AI_KPI); dashboard |
| AI Trust Score | Report s.15; ai_kpi.json |
| AI governance of own AI (risk table) | Report s.14.1 |
| Human oversight and accountability | human_verified = PENDING column; Report s.15 |

## Assignment deliverables
| Assignment | Deliverable |
|---|---|
| 1 Know Your Organization | 10-15 page foundation report (Group22_Assignment1.docx) |
| 2 Build the Assurance Program | GRC Compliance & Assurance Report (Group22_Assignment2.docx) |
| 3 Protect, Recover and Respond | Operational Resilience & Incident Response Package (Group22_Assignment3-1.pdf) |
| 4 Future Cybersecurity Readiness | Audit of another group's organization (not part of this repository) |
| Final project | This repository |

Note: the viva is taken for all submissions.
