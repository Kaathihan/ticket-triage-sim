# Security Policy — ticket-triage-sim

## What needs protecting

`ticket-triage-sim` runs deterministic PSA ticket routing, SLA breach prediction, and diagnostic command auto-enrichment from `tickets.json` and `slas.json`.

- **Assets at risk:** Client ticket metadata (hostnames, usernames, domains) and generated enrichment commands.
- **Threat actors & vectors:** Untrusted ticket descriptions containing shell metacharacters (`;`, `&&`, `$()`, backticks) that could cause command injection if injected unquoted into suggested CLI commands (`enrich.py`); Markdown/HTML injection in triage reports.

## Security controls

| Control | How it works | Framework mapping |
|---|---|---|
| Deterministic rule engine without eval/shell execution (`rules.py`, `enrich.py`) | Evaluates ticket rules purely in Python without `eval()`, `exec()`, or executing suggested commands. | OWASP A03 (Injection) |
| Zero external runtime dependencies | Python 3.11+ standard library only. | OWASP A06, SLSA |
| CI/CD & supply-chain hardening | SHA-pinned GitHub Actions, `permissions: {}` default-deny, `persist-credentials: false`, CodeQL (`security-extended`), and Dependabot 7-day cooldown. | SLSA, OWASP A05 / A06 |

## Secrets & credentials handling

Do not include customer passwords or secrets in `tickets.json` fixtures or inputs. `ticket-triage-sim` requires no PSA API keys.

## Known limits

- Enrichment outputs copy-pasteable CLI command suggestions as text; operators must review extracted host/user/domain values before running them in a shell.
- Input ticket PII is passed through to JSON/Markdown reports without redaction.

## Reporting a vulnerability

Please report security vulnerabilities privately via GitHub Security Advisories rather than opening a public issue:

- **Private advisory:** https://github.com/Kaathihan/ticket-triage-sim/security/advisories/new
