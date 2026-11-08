# ASP AI Governance Policy
Owner: CISO / AI Lead | Approver: Risk Committee | Controls: C23 C25 C26 C38 C39 | Version 1.0 (aligned to NIST AI RMF 1.0)

## 1. Scope
All AI systems used by ASP: A07 crop analytics engine, drone vision model, anomaly detection, A19 AI compliance assistant, and any external LLM service.

## 2. Principles (trustworthy AI)
Valid and reliable; safe; secure and resilient; accountable and transparent; explainable; privacy-enhanced; fair with harmful bias managed.

## 3. Rules
1. Every AI system is in the AI inventory with an owner, purpose, data used, risk level and approval status (C23).
2. Purpose, users, impact and applicable laws are documented before use: Pakistan Prevention of Electronic Crimes Act, applicable data-protection requirements and PISF domains (C38).
3. High-impact recommendations (irrigation changes, purchasing) are approved by a named person before action and the approval is recorded (C25).
4. External LLM use: input is redacted and screened for hidden instructions, no customer, credential or key data is sent, prompts and answers are logged (C26).
5. Models are monitored in production: input checks and a weekly drift report; a missing report raises an alert (C24).
6. AI errors and incidents are reported through the security incident route; the AI playbook is exercised at least twice a year (C39).
7. If the AI is unavailable, the manual process is used (fixed irrigation timers; analyst mapping by hand).
8. Changes to models, prompts and catalogues are version-logged and approved by the owner.

## 4. Roles
Risk Committee approves policy; CISO owns assurance and incident route; AI Lead owns systems and monitoring; Data Owner approves any personal data use; Compliance Officer checks legal mapping.

## 5. Review
Annual, or after any AI incident.
