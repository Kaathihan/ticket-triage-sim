"""Command-line interface and simulation orchestrator for ticket-triage-sim."""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

from ticket_triage_sim import __version__
from ticket_triage_sim.enrich import enrich_ticket
from ticket_triage_sim.fixtures import write_sample_fixtures
from ticket_triage_sim.models import (
    PRIORITY_RANK,
    STATUS_RANK,
    RoutingRule,
    SimulationReport,
    SLAContract,
    Ticket,
    TriagedTicket,
)
from ticket_triage_sim.report import render_console, render_json, render_markdown
from ticket_triage_sim.rules import route_ticket
from ticket_triage_sim.sla import compute_sla_metrics, parse_iso_utc, predict_queue_saturation


def run_simulation(
    tickets: list[Ticket],
    slas: list[SLAContract],
    rules: list[RoutingRule],
    now: datetime,
) -> SimulationReport:
    """Run deterministic routing, SLA evaluation, queue prediction, and auto-enrichment."""
    now_utc = now.astimezone(timezone.utc) if now.tzinfo else now.replace(tzinfo=timezone.utc)
    sla_by_client = {s.client_id: s for s in slas}

    staged: list[dict[str, object]] = []
    queue_items: dict[str, list[dict[str, object]]] = defaultdict(list)

    for ticket in tickets:
        contract = sla_by_client.get(ticket.client_id)
        routed_queue, matched_rules, routing_reason = route_ticket(ticket, contract, rules)
        budget_m, elapsed_m, remaining_m, remaining_pct, sla_status = compute_sla_metrics(
            ticket, contract, now_utc
        )
        enrichment = enrich_ticket(ticket, routed_queue)

        item = {
            "ticket": ticket,
            "contract": contract,
            "routed_queue": routed_queue,
            "matched_rules": matched_rules,
            "routing_reason": routing_reason,
            "budget_minutes": budget_m,
            "elapsed_minutes": elapsed_m,
            "remaining_minutes": remaining_m,
            "remaining_pct": remaining_pct,
            "sla_status": sla_status,
            "enrichment": enrichment,
            # Fields used by predict_queue_saturation
            "ticket_id": ticket.ticket_id,
            "priority": ticket.priority,
        }
        staged.append(item)
        queue_items[routed_queue].append(item)

    ticket_predictions, queue_saturation = predict_queue_saturation(queue_items)

    triaged: list[TriagedTicket] = []
    counts = {"BREACHED": 0, "AT_RISK": 0, "ON_TRACK": 0, "predicted_additional_breaches": 0}

    for item in staged:
        ticket = item["ticket"]  # type: ignore[assignment]
        contract = item["contract"]  # type: ignore[assignment]
        sla_status = str(item["sla_status"])
        pos, wait_m, will_breach = ticket_predictions[ticket.ticket_id]

        counts[sla_status] = counts.get(sla_status, 0) + 1
        if sla_status != "BREACHED" and will_breach:
            counts["predicted_additional_breaches"] += 1

        triaged.append(
            TriagedTicket(
                ticket_id=ticket.ticket_id,
                client_id=ticket.client_id,
                client_name=ticket.client_name,
                client_tier=contract.contract_tier if contract else "Standard",
                subject=ticket.subject,
                category=ticket.category,
                priority=ticket.priority,
                vip=ticket.vip,
                routed_queue=str(item["routed_queue"]),
                matched_rules=list(item["matched_rules"]),  # type: ignore[arg-type]
                routing_reason=str(item["routing_reason"]),
                sla_budget_minutes=int(item["budget_minutes"]),  # type: ignore[arg-type]
                elapsed_minutes=float(item["elapsed_minutes"]),  # type: ignore[arg-type]
                remaining_minutes=float(item["remaining_minutes"]),  # type: ignore[arg-type]
                remaining_pct=float(item["remaining_pct"]),  # type: ignore[arg-type]
                sla_status=sla_status,
                predicted_breach_in_queue=will_breach,
                queue_position=pos,
                estimated_wait_minutes=wait_m,
                enrichment=item["enrichment"],  # type: ignore[arg-type]
            )
        )

    triaged.sort(
        key=lambda t: (
            STATUS_RANK.get(t.sla_status, 99),
            t.remaining_minutes,
            PRIORITY_RANK.get(t.priority, 99),
            t.ticket_id,
        )
    )

    return SimulationReport(
        simulated_at=now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        total_tickets=len(triaged),
        summary_counts=counts,
        queue_saturation=queue_saturation,
        tickets=triaged,
    )


def _load_json_list(path: Path) -> list[dict[str, object]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError(f"Expected JSON array in {path}")
    return data


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ticket-triage-sim",
        description="Deterministic PSA Ticket Routing, SLA Breach Predictor & Auto-Enrichment Pipeline.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_p = subparsers.add_parser(
        "init-sample",
        help="Generate realistic sample tickets.json, slas.json, and rules.json.",
    )
    init_p.add_argument("--out-dir", type=Path, default=Path("./sample"), help="Output directory (default: ./sample)")
    init_p.add_argument("--now", type=str, default=None, help="Optional ISO-8601 UTC reference timestamp")

    sim_p = subparsers.add_parser(
        "simulate",
        help="Run deterministic routing, SLA breach prediction, and auto-enrichment.",
    )
    sim_p.add_argument("--tickets", type=Path, required=True, help="Path to tickets.json")
    sim_p.add_argument("--slas", type=Path, required=True, help="Path to slas.json")
    sim_p.add_argument("--rules", type=Path, required=True, help="Path to rules.json")
    sim_p.add_argument("--now", type=str, default=None, help="ISO-8601 evaluation timestamp (default: current UTC)")
    sim_p.add_argument("--md", type=Path, default=None, help="Write Markdown report to file")
    sim_p.add_argument("--json", type=Path, default=None, help="Write JSON report to file")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "init-sample":
        ref_now = parse_iso_utc(args.now) if args.now else datetime.now(timezone.utc)
        t_path, s_path, r_path = write_sample_fixtures(args.out_dir, now=ref_now)
        print(f"Generated sample fixtures in {args.out_dir}:")
        print(f"  - {t_path}")
        print(f"  - {s_path}")
        print(f"  - {r_path}")
        return 0

    if args.command == "simulate":
        now_dt = parse_iso_utc(args.now) if args.now else datetime.now(timezone.utc)
        tickets = [Ticket.from_dict(d) for d in _load_json_list(args.tickets)]
        slas = [SLAContract.from_dict(d) for d in _load_json_list(args.slas)]
        rules = [RoutingRule.from_dict(d) for d in _load_json_list(args.rules)]

        report = run_simulation(tickets=tickets, slas=slas, rules=rules, now=now_dt)

        if args.md:
            args.md.parent.mkdir(parents=True, exist_ok=True)
            args.md.write_text(render_markdown(report), encoding="utf-8")

        if args.json:
            args.json.parent.mkdir(parents=True, exist_ok=True)
            args.json.write_text(render_json(report), encoding="utf-8")

        print(render_console(report))
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
