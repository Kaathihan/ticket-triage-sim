"""SLA budget calculation and queue saturation / breach risk prediction."""

from __future__ import annotations

import math
from datetime import datetime, timezone

from ticket_triage_sim.models import (
    PRIORITY_RANK,
    QUEUE_ORDER,
    STATUS_RANK,
    QueueSaturation,
    SLAContract,
    Ticket,
)

DEFAULT_RESPONSE_MINUTES: dict[str, int] = {
    "P1": 15,
    "P2": 60,
    "P3": 240,
    "P4": 480,
}

DEFAULT_QUEUE_CAPACITY: dict[str, tuple[int, float]] = {
    "Security-IR": (1, 40.0),
    "Tier 3": (1, 45.0),
    "Tier 2": (2, 30.0),
    "Tier 1": (3, 15.0),
}


def parse_iso_utc(timestamp: str) -> datetime:
    """Parse an ISO-8601 timestamp into a timezone-aware UTC datetime."""
    normalized = timestamp.strip()
    if normalized.endswith("Z"):
        normalized = normalized[:-1] + "+00:00"
    dt = datetime.fromisoformat(normalized)
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def compute_sla_metrics(
    ticket: Ticket,
    contract: SLAContract | None,
    now: datetime,
) -> tuple[int, float, float, float, str]:
    """Compute exact SLA budget, elapsed, remaining minutes, percentage, and status.

    Returns (budget_minutes, elapsed_minutes, remaining_minutes, remaining_pct, sla_status).
    """
    priority = ticket.priority.upper()
    if contract is not None and priority in contract.response_minutes:
        base_budget = contract.response_minutes[priority]
    else:
        base_budget = DEFAULT_RESPONSE_MINUTES.get(priority, 240)

    if contract is not None and ticket.vip and contract.vip_multiplier != 1.0:
        budget_minutes = max(1, int(round(base_budget * contract.vip_multiplier)))
    else:
        budget_minutes = max(1, int(base_budget))

    created_dt = parse_iso_utc(ticket.created_at)
    now_utc = now.astimezone(timezone.utc) if now.tzinfo else now.replace(tzinfo=timezone.utc)
    elapsed_minutes = round(max(0.0, (now_utc - created_dt).total_seconds() / 60.0), 2)
    remaining_minutes = round(budget_minutes - elapsed_minutes, 2)
    remaining_pct = round((remaining_minutes / budget_minutes) * 100.0, 2)

    if remaining_minutes <= 0.0:
        sla_status = "BREACHED"
    elif remaining_pct < 25.0:
        sla_status = "AT_RISK"
    else:
        sla_status = "ON_TRACK"

    return budget_minutes, elapsed_minutes, remaining_minutes, remaining_pct, sla_status


def predict_queue_saturation(
    queue_items: dict[str, list[dict[str, object]]],
    queue_capacity: dict[str, tuple[int, float]] | None = None,
) -> tuple[dict[str, tuple[int, float, bool]], list[QueueSaturation]]:
    """Simulate FIFO-by-urgency queue processing and predict breach risk.

    `queue_items` maps queue name -> list of dicts containing at least:
    `ticket_id`, `sla_status`, `remaining_minutes`, `priority`.

    Returns:
        - per-ticket mapping: ticket_id -> (queue_position, estimated_wait_minutes, predicted_breach_in_queue)
        - list of QueueSaturation summaries ordered by QUEUE_ORDER
    """
    capacities = queue_capacity or DEFAULT_QUEUE_CAPACITY
    ticket_predictions: dict[str, tuple[int, float, bool]] = {}
    saturation_list: list[QueueSaturation] = []

    all_queues = list(QUEUE_ORDER) + [q for q in sorted(queue_items) if q not in QUEUE_ORDER]

    for queue in all_queues:
        items = list(queue_items.get(queue, []))
        agents, avg_handle = capacities.get(queue, (1, 30.0))
        agents = max(1, agents)

        items.sort(
            key=lambda item: (
                STATUS_RANK.get(str(item["sla_status"]), 99),
                float(item["remaining_minutes"]),  # type: ignore[arg-type]
                PRIORITY_RANK.get(str(item["priority"]).upper(), 99),
                str(item["ticket_id"]),
            )
        )

        breached_count = 0
        at_risk_count = 0
        on_track_count = 0
        additional_breaches = 0

        for idx, item in enumerate(items, start=1):
            tid = str(item["ticket_id"])
            status = str(item["sla_status"])
            remaining = float(item["remaining_minutes"])  # type: ignore[arg-type]

            if status == "BREACHED":
                breached_count += 1
            elif status == "AT_RISK":
                at_risk_count += 1
            else:
                on_track_count += 1

            wave = (idx - 1) // agents
            est_wait = round(wave * avg_handle, 2)
            will_breach = (status == "BREACHED") or (est_wait >= remaining)
            if status != "BREACHED" and will_breach:
                additional_breaches += 1

            ticket_predictions[tid] = (idx, est_wait, will_breach)

        ticket_count = len(items)
        drain_minutes = round(math.ceil(ticket_count / agents) * avg_handle, 2) if ticket_count > 0 else 0.0

        if breached_count > 0 or additional_breaches > 0 or drain_minutes > 120.0:
            sat_level = "CRITICAL"
        elif at_risk_count > 0 or drain_minutes > 60.0:
            sat_level = "HIGH"
        elif ticket_count > agents:
            sat_level = "MODERATE"
        else:
            sat_level = "LOW"

        saturation_list.append(
            QueueSaturation(
                queue=queue,
                ticket_count=ticket_count,
                breached_count=breached_count,
                at_risk_count=at_risk_count,
                on_track_count=on_track_count,
                avg_handle_minutes=avg_handle,
                capacity_agents=agents,
                estimated_drain_minutes=drain_minutes,
                saturation_level=sat_level,
                predicted_additional_breaches=additional_breaches,
            )
        )

    return ticket_predictions, saturation_list
