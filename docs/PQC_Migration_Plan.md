# ASP Post-Quantum Cryptography (PQC) Migration Plan
Owner: CISO | Approver: Risk Committee | Risk addressed: R22 | Control: C35 | Version 1.0

## 1. Purpose
Protect ASP data that must stay confidential for many years (customer contracts, 7-year retention; device identities) against
"harvest now, decrypt later" attacks, and avoid a rushed migration when quantum-safe algorithms become mandatory.

## 2. Standards followed
NIST FIPS 203 (ML-KEM, key establishment), FIPS 204 (ML-DSA, signatures) and FIPS 205 (SLH-DSA, hash-based signatures), published August 2024.
Symmetric AES-256 and SHA-256 stay in use; they need no replacement.

## 3. Cryptographic inventory (summary; full list in evidence/C35_evidence.csv)
| Class | Where used | Quantum exposure | Target |
|---|---|---|---|
| RSA-2048 certificates | Portal, internal PKI | Broken by quantum factoring | ML-DSA / hybrid certificates |
| ECDH key exchange | TLS to portal and cloud | Broken | Hybrid X25519 + ML-KEM |
| IKE Diffie-Hellman | VPN, jump host | Broken | Hybrid IKEv2 with ML-KEM |
| ECDSA code signing | Firmware and update signing | Broken | ML-DSA or SLH-DSA |
| Device certificates | Gateways and field devices (long-lived) | Broken - highest priority | Crypto-agile re-issue with PQC-capable CA |
| SSH keys, JWT signing | Admin access, APIs | Broken | ML-DSA-capable libraries |
| AES-256 (disk, backup) | Data at rest | Acceptable | Keep |
| SHA-256 | Integrity, hashing | Acceptable | Keep |

## 4. Phased plan
| Phase | When | Actions |
|---|---|---|
| 0 Inventory and approval | Done (this plan) | Inventory complete; plan approved; owners named |
| 1 Crypto-agility | Year 1 | Require supplier statements of PQC roadmap in new contracts; make algorithms configurable in ASP-built scripts; no new long-lived RSA/ECC device certificates without a re-issue path |
| 2 Pilot | Year 2 | Hybrid TLS on a non-critical endpoint; test gateway firmware with larger certificate sizes; lab test of hybrid VPN |
| 3 Migration | Year 3 | Migrate VPN, PKI and device certificates in order of data lifetime; retire classical-only keys |

## 5. Governance
Quarterly review by the CISO; status in the CISO dashboard; vendors asked for PQC readiness at each contract renewal (control C06).
