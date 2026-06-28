# ticket-triage-sim

Deterministic PSA Ticket Routing, SLA Breach Predictor & Auto-Enrichment Pipeline for Managed Service Providers (MSPs).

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

## Testing

```bash
.venv/bin/pytest
```

## Security

See [SECURITY.md](SECURITY.md) for the threat model, security controls, known limits, and private vulnerability reporting.
