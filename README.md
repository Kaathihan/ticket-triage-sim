# ticket-triage-sim

[![CI](https://github.com/Kaathihan/ticket-triage-sim/actions/workflows/ci.yml/badge.svg)](https://github.com/Kaathihan/ticket-triage-sim/actions/workflows/ci.yml)
[![CodeQL](https://github.com/Kaathihan/ticket-triage-sim/actions/workflows/codeql.yml/badge.svg)](https://github.com/Kaathihan/ticket-triage-sim/actions/workflows/codeql.yml)

Deterministic PSA Ticket Routing, SLA Breach Predictor & Auto-Enrichment Pipeline for Managed Service Providers (MSPs).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg">
  <img alt="ticket-triage-sim terminal preview" src="assets/hero-dark.svg" width="880">
</picture>

Zero runtime dependencies. Pure Python >= 3.11 standard library.

## Architecture & Triage Pipeline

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

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Quick Start

1. **Generate sample PSA fixtures** (`tickets.json`, `slas.json`, `rules.json`):

```bash
ticket-triage-sim init-sample --out-dir ./sample
```

2. **Run deterministic triage, SLA breach prediction, and auto-enrichment**:

```bash
ticket-triage-sim simulate \
  --tickets ./sample/tickets.json \
  --slas ./sample/slas.json \
  --rules ./sample/rules.json \
  --md ./triage.md \
  --json ./triage.json
```

Pass `--now 2026-12-01T12:00:00Z` for reproducible point-in-time simulations.

## Core Capabilities

- **Deterministic Classification & Routing (`rules.py`)**: Evaluates rules in `(priority_order, rule_id)` order using category, keyword, priority, client tier, and VIP predicates, plus automatic `+1` tier escalation for VIPs.
- **Exact SLA Budget & Queue Saturation (`sla.py`)**: Computes elapsed and remaining SLA minutes (with optional VIP budget multipliers), flags `BREACHED`, `AT_RISK` (`< 25%` remaining), or `ON_TRACK`, and simulates FIFO-by-urgency queue drain to predict additional in-queue SLA breaches.
- **Auto-Enrichment (`enrich.py`)**: Attaches copy-pasteable MSP diagnostic commands (`msp-snap capture`, `dns-flightcheck audit`, `iam-blast offboard`, `cutover-ops verify`, `restore-prove verify`, `cloud-drift-diff scan`, `msp-evidence collect`) with extracted host/user/domain context.
- **Reporting (`report.py`)**: Outputs terminal summaries, structured JSON (`--json`), and GitHub-flavored Markdown reports (`--md`).

## Field Use Cases

### 1. Morning Service Desk Standup & SLA Breach Prevention
- **Scenario**: A 40-ticket MSP queue has mixed VIP requests, expiring domain/DNS alerts, and overnight backup failures competing for engineer time.
- **Command**: `ticket-triage-sim simulate --tickets tickets.json --slas slas.json --rules rules.json --md standup.md`
- **Outcome**: Flags `BREACHED` and `AT_RISK` (`<25%` budget) tickets, applies automatic `+1` VIP tier escalation, and predicts downstream queue-saturation breaches.

### 2. Auto-Enriching Security-IR & Offboarding Tickets with Runbook Commands
- **Scenario**: Tier 1 dispatchers lose 15+ minutes per ticket manually looking up hostnames, domains, and which CLI diagnostic tool to run.
- **Command**: `ticket-triage-sim simulate --tickets queue.json --slas slas.json --rules rules.json --json triage.json`
- **Outcome**: Attaches ready-to-run `iam-blast offboard`, `dns-flightcheck audit`, `msp-snap capture`, or `restore-prove verify` commands populated with extracted host/user/domain context.

### 3. Reproducible Post-Incident SLA & Staffing Capacity Modeling
- **Scenario**: Operations leadership wants to replay yesterday's peak ticket surge to test whether updated routing rules prevent SLA breaches.
- **Command**: `ticket-triage-sim simulate --tickets surge.json --slas slas.json --rules new-rules.json --now 2026-12-01T12:00:00Z --md replay.md`
- **Outcome**: Produces deterministic point-in-time routing and SLA drain metrics so rule changes can be validated before deploying to production PSA.

## Runnable Examples

Self-contained demo scripts and sample outputs are available in [`examples/`](examples/):

- [`examples/demo.sh`](examples/demo.sh) — macOS/Linux bash script that runs `init-sample` and `simulate` in a temporary directory.
- [`examples/demo.ps1`](examples/demo.ps1) — Windows PowerShell equivalent.
- [`examples/sample-triage-report.md`](examples/sample-triage-report.md) — Sample PSA ticket triage & SLA simulation report.

```bash
./examples/demo.sh
```

## Testing

```bash
.venv/bin/pytest
```

## Security

See [SECURITY.md](SECURITY.md) for the threat model, security controls, known limits, and private vulnerability reporting.
