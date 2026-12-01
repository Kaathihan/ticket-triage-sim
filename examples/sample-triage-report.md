# PSA Ticket Triage & SLA Simulation Report

- **Simulated At (UTC):** `2026-12-01T19:44:21Z`
- **Total Tickets:** 12
- **BREACHED:** 1
- **AT_RISK (<25% budget remaining):** 6
- **ON_TRACK:** 5
- **Predicted Additional Breaches in Queue:** 3

## Queue Saturation & Breach Risk

| Queue | Tickets | Breached | At Risk | On Track | Agents | Avg Handle (m) | Drain (m) | Add'l Breaches | Saturation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Security-IR | 2 | 1 | 1 | 0 | 1 | 40 | 80 | 1 | **CRITICAL** |
| Tier 3 | 2 | 0 | 2 | 0 | 1 | 45 | 90 | 1 | **CRITICAL** |
| Tier 2 | 5 | 0 | 3 | 2 | 2 | 30 | 90 | 1 | **CRITICAL** |
| Tier 1 | 3 | 0 | 0 | 3 | 3 | 15 | 15 | 0 | **LOW** |

## Triaged Ticket Queue

| Ticket | Client (Tier) | Pri | VIP | Routed Queue | Pos | Wait (m) | Budget (m) | Remaining (m / %) | Status | Queue Risk |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| `INC-1041` | Acme Financial Group (Platinum) | P1 | Yes | Security-IR | #1 | 0 | 11 | -7.0 (-63.7%) | **BREACHED** | WILL_BREACH |
| `INC-1047` | Acme Financial Group (Platinum) | P1 | No | Tier 3 | #1 | 0 | 15 | 3.0 (19.9%) | **AT_RISK** | OK |
| `INC-1043` | Pinecrest Legal LLP (Platinum) | P2 | Yes | Tier 3 | #2 | 45 | 34 | 6.0 (17.6%) | **AT_RISK** | WILL_BREACH |
| `INC-1044` | Acme Financial Group (Platinum) | P2 | No | Tier 2 | #1 | 0 | 45 | 7.0 (15.5%) | **AT_RISK** | OK |
| `INC-1046` | Northbyte Health Partners (Gold) | P2 | No | Tier 2 | #2 | 0 | 60 | 8.0 (13.3%) | **AT_RISK** | OK |
| `INC-1042` | Northbyte Health Partners (Gold) | P2 | No | Security-IR | #2 | 40 | 60 | 12.0 (20.0%) | **AT_RISK** | WILL_BREACH |
| `INC-1049` | Pinecrest Legal LLP (Platinum) | P3 | Yes | Tier 2 | #3 | 30 | 135 | 25.0 (18.5%) | **AT_RISK** | WILL_BREACH |
| `INC-1045` | Summit Logistics LLC (Silver) | P2 | No | Tier 2 | #4 | 30 | 90 | 70.0 (77.8%) | **ON_TRACK** | OK |
| `INC-1051` | Northbyte Health Partners (Gold) | P3 | No | Tier 1 | #1 | 0 | 240 | 210.0 (87.5%) | **ON_TRACK** | OK |
| `INC-1048` | Summit Logistics LLC (Silver) | P3 | No | Tier 2 | #5 | 60 | 360 | 270.0 (75.0%) | **ON_TRACK** | OK |
| `INC-1052` | Acme Financial Group (Platinum) | P4 | No | Tier 1 | #2 | 0 | 360 | 300.0 (83.3%) | **ON_TRACK** | OK |
| `INC-1050` | Summit Logistics LLC (Silver) | P4 | No | Tier 1 | #3 | 0 | 720 | 675.0 (93.8%) | **ON_TRACK** | OK |

## Auto-Enrichment Diagnostic Playbook

| Ticket | Routed Queue | Tool | Recommended Command | Rationale |
| --- | --- | --- | --- | --- |
| `INC-1041` | Security-IR | `iam-blast` | `iam-blast offboard --user cfo@acmefin.com --revoke-sessions --ticket INC-1041` | Identity compromise / BEC indicator detected; revoke active tokens and audit sign-in blast radius. |
| `INC-1047` | Tier 3 | `cloud-drift-diff` | `cloud-drift-diff scan --client ACME-FIN --ticket INC-1047` | Cloud infrastructure or policy issue; diff live cloud state against baseline IaC. |
| `INC-1043` | Tier 3 | `msp-snap` | `msp-snap capture --host pine-mp-01 --ticket INC-1043` | Endpoint or network symptom; capture local DNS, TLS, route, and interface flight-recorder snapshot. |
| `INC-1044` | Tier 2 | `dns-flightcheck` | `dns-flightcheck audit --domain acmefin.com --ticket INC-1044` | DNS or email authentication issue; audit MX, SPF, DKIM, DMARC, and resolver propagation. |
| `INC-1046` | Tier 2 | `iam-blast` | `iam-blast offboard --user m.chen@northbytehealth.org --ticket INC-1046` | Identity lifecycle / access event; verify session revocation, MFA state, and SaaS app grants. |
| `INC-1042` | Security-IR | `msp-evidence` | `msp-evidence collect --host north-bill-02 --ticket INC-1042` | Endpoint security incident detected; capture tamper-evident forensic evidence bundle before remediation. |
| `INC-1049` | Tier 2 | `msp-snap` | `msp-snap capture --host pine-assoc-14 --ticket INC-1049` | Endpoint or network symptom; capture local DNS, TLS, route, and interface flight-recorder snapshot. |
| `INC-1045` | Tier 2 | `cutover-ops` | `cutover-ops verify --domain summitlogistics.io --ticket INC-1045` | Cutover / migration event; validate pre/post-flight DNS, TLS, and endpoint reachability. |
| `INC-1051` | Tier 1 | `msp-snap` | `msp-snap capture --host north-ap-wingb --ticket INC-1051` | Endpoint or network symptom; capture local DNS, TLS, route, and interface flight-recorder snapshot. |
| `INC-1048` | Tier 2 | `restore-prove` | `restore-prove verify --host summit-wms-db01 --ticket INC-1048` | Backup / recovery request; run automated restore integrity and RPO verification. |
| `INC-1052` | Tier 1 | `msp-snap` | `msp-snap capture --host acme-wkst-new01 --ticket INC-1052` | Endpoint or network symptom; capture local DNS, TLS, route, and interface flight-recorder snapshot. |
| `INC-1050` | Tier 1 | `msp-snap` | `msp-snap capture --host summit-dock4-pc --ticket INC-1050` | Endpoint or network symptom; capture local DNS, TLS, route, and interface flight-recorder snapshot. |
