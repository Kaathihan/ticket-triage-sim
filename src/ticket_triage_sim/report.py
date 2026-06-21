"""Report formatters (JSON, Markdown, and Console) for simulation results."""

from __future__ import annotations

import json

from ticket_triage_sim.models import SimulationReport


def render_json(report: SimulationReport) -> str:
    """Serialize a SimulationReport as formatted JSON."""
    return json.dumps(report.to_dict(), indent=2) + "\n"


def render_markdown(report: SimulationReport) -> str:
    """Render a SimulationReport as a GitHub-flavored Markdown report."""
    counts = report.summary_counts
    lines: list[str] = [
        "# PSA Ticket Triage & SLA Simulation Report",
        "",
        f"- **Simulated At (UTC):** `{report.simulated_at}`",
        f"- **Total Tickets:** {report.total_tickets}",
        f"- **BREACHED:** {counts.get('BREACHED', 0)}",
        f"- **AT_RISK (<25% budget remaining):** {counts.get('AT_RISK', 0)}",
        f"- **ON_TRACK:** {counts.get('ON_TRACK', 0)}",
        f"- **Predicted Additional Breaches in Queue:** {counts.get('predicted_additional_breaches', 0)}",
        "",
        "## Queue Saturation & Breach Risk",
        "",
        "| Queue | Tickets | Breached | At Risk | On Track | Agents | Avg Handle (m) | Drain (m) | Add'l Breaches | Saturation |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]

    for q in report.queue_saturation:
        lines.append(
            f"| {q.queue} | {q.ticket_count} | {q.breached_count} | {q.at_risk_count} | "
            f"{q.on_track_count} | {q.capacity_agents} | {q.avg_handle_minutes:.0f} | "
            f"{q.estimated_drain_minutes:.0f} | {q.predicted_additional_breaches} | **{q.saturation_level}** |"
        )

    lines.extend(
        [
            "",
            "## Triaged Ticket Queue",
            "",
            "| Ticket | Client (Tier) | Pri | VIP | Routed Queue | Pos | Wait (m) | Budget (m) | Remaining (m / %) | Status | Queue Risk |",
            "| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |",
        ]
    )

    for t in report.tickets:
        vip_badge = "Yes" if t.vip else "No"
        risk_badge = "WILL_BREACH" if t.predicted_breach_in_queue else "OK"
        lines.append(
            f"| `{t.ticket_id}` | {t.client_name} ({t.client_tier}) | {t.priority} | {vip_badge} | "
            f"{t.routed_queue} | #{t.queue_position} | {t.estimated_wait_minutes:.0f} | "
            f"{t.sla_budget_minutes} | {t.remaining_minutes:.1f} ({t.remaining_pct:.1f}%) | "
            f"**{t.sla_status}** | {risk_badge} |"
        )

    lines.extend(
        [
            "",
            "## Auto-Enrichment Diagnostic Playbook",
            "",
            "| Ticket | Routed Queue | Tool | Recommended Command | Rationale |",
            "| --- | --- | --- | --- | --- |",
        ]
    )

    for t in report.tickets:
        lines.append(
            f"| `{t.ticket_id}` | {t.routed_queue} | `{t.enrichment.tool}` | "
            f"`{t.enrichment.command}` | {t.enrichment.rationale} |"
        )

    lines.append("")
    return "\n".join(lines)


def render_console(report: SimulationReport) -> str:
    """Render a concise terminal summary of the simulation."""
    c = report.summary_counts
    lines: list[str] = [
        f"PSA Triage Simulation @ {report.simulated_at}",
        (
            f"Tickets: {report.total_tickets} | "
            f"BREACHED: {c.get('BREACHED', 0)} | "
            f"AT_RISK: {c.get('AT_RISK', 0)} | "
            f"ON_TRACK: {c.get('ON_TRACK', 0)} | "
            f"Predicted Queue Breaches: {c.get('predicted_additional_breaches', 0)}"
        ),
        "",
        "Queue Saturation:",
    ]
    for q in report.queue_saturation:
        lines.append(
            f"  - {q.queue:<12} count={q.ticket_count:<2} drain={q.estimated_drain_minutes:>5.0f}m "
            f"breached={q.breached_count} at_risk={q.at_risk_count} "
            f"addl_breach={q.predicted_additional_breaches} [{q.saturation_level}]"
        )

    lines.append("")
    lines.append("Top Tickets (by urgency):")
    for t in report.tickets:
        vip_tag = " [VIP]" if t.vip else ""
        lines.append(
            f"  - {t.ticket_id} ({t.priority}{vip_tag}) -> {t.routed_queue} (#{t.queue_position}) | "
            f"{t.sla_status} ({t.remaining_minutes:.1f}m / {t.remaining_pct:.1f}%) | "
            f"cmd: {t.enrichment.command}"
        )

    return "\n".join(lines)
