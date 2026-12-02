# ticket-triage-sim

[![CI](https://github.com/Kaathihan/ticket-triage-sim/actions/workflows/ci.yml/badge.svg)](https://github.com/Kaathihan/ticket-triage-sim/actions/workflows/ci.yml)
[![CodeQL](https://github.com/Kaathihan/ticket-triage-sim/actions/workflows/codeql.yml/badge.svg)](https://github.com/Kaathihan/ticket-triage-sim/actions/workflows/codeql.yml)

Deterministic PSA ticket router, SLA breach predictor, and diagnostic command enricher for MSPs. Python 3.11+, zero runtime dependencies.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg">
  <img alt="ticket-triage-sim terminal preview" src="assets/hero-dark.svg" width="880">
</picture>

`ticket-triage-sim` evaluates rules in `(priority_order, rule_id)` order with automatic `+1` VIP tier escalation, calculates SLA budgets (`BREACHED`, `AT_RISK` under 25%, `ON_TRACK`), simulates FIFO-by-urgency queue drain, and attaches copy-pasteable CLI commands (`msp-snap`, `dns-flightcheck`, `iam-blast`, `cutover-ops`, `restore-prove`, `cloud-drift-diff`, `msp-evidence`) from extracted host, user, and domain context.

## How it works

```mermaid
flowchart LR
    A["PSA Ticket Queue (tickets.json)"] --> B["Deterministic Rules Engine (rules.py)"]
    C["Client SLA Contracts (slas.json)"] --> B
    D["Routing & Escalation Rules (rules.json)"] --> B
    B -->|"Tier 1 / Tier 2 / Tier 3 / Security-IR"| E["Exact SLA Budget Calculator (sla.py)"]
    C --> E
    E -->|"BREACHED / AT_RISK (<25%) / ON_TRACK"| F["Queue Saturation & Breach Predictor"]
    B --> G["Auto-Enrichment Engine (enrich.py)"]
    G -->|"msp-snap / dns-flightcheck / iam-blast / cutover-ops"| H["Report Renderer (report.py)"]
    F --> H
    H --> I["Console / triage.md / triage.json"]
```

## Install

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
```

## Usage

Generate sample `tickets.json`, `slas.json`, and `rules.json` fixtures:

```bash
.venv/bin/ticket-triage-sim init-sample --out-dir ./sample
```

Run triage, SLA breach prediction, and command enrichment:

```bash
.venv/bin/ticket-triage-sim simulate \
  --tickets ./sample/tickets.json \
  --slas ./sample/slas.json \
  --rules ./sample/rules.json \
  --md ./triage.md \
  --json ./triage.json
```

Pass `--now 2026-12-01T12:00:00Z` for reproducible point-in-time runs.

## Examples

Run [`examples/demo.sh`](examples/demo.sh) (or [`examples/demo.ps1`](examples/demo.ps1) on Windows). See [`examples/sample-triage-report.md`](examples/sample-triage-report.md) for sample output.

## Tests

```bash
.venv/bin/pytest -q
```

12 tests covering routing rules, SLA budget math, queue drain prediction, command enrichment, and CLI output.

## Security

See [SECURITY.md](SECURITY.md) for the threat model, controls, known limits, and vulnerability reporting.
