"""Unit tests for SLA budget math and queue saturation prediction."""

from datetime import datetime, timezone

from ticket_triage_sim.models import SLAContract, Ticket
from ticket_triage_sim.sla import compute_sla_metrics, predict_queue_saturation


def test_sla_statuses_exact_thresholds() -> None:
    now = datetime(2026, 12, 1, 12, 0, 0, tzinfo=timezone.utc)
    contract = SLAContract(
        client_id="C1",
        client_name="Client One",
        contract_tier="Gold",
        response_minutes={"P2": 60},
        vip_multiplier=1.0,
    )

    breached = Ticket("T1", "C1", "Client One", "Sub", "Desc", "dns", "P2", "2026-12-01T11:00:00Z")
    b_budget, b_elapsed, b_rem, b_pct, b_status = compute_sla_metrics(breached, contract, now)
    assert (b_budget, b_elapsed, b_rem, b_pct, b_status) == (60, 60.0, 0.0, 0.0, "BREACHED")

    at_risk = Ticket("T2", "C1", "Client One", "Sub", "Desc", "dns", "P2", "2026-12-01T11:14:00Z")
    _, _, r_rem, r_pct, r_status = compute_sla_metrics(at_risk, contract, now)
    assert r_rem == 14.0
    assert r_pct == 23.33
    assert r_status == "AT_RISK"

    on_track = Ticket("T3", "C1", "Client One", "Sub", "Desc", "dns", "P2", "2026-12-01T11:15:00Z")
    _, _, o_rem, o_pct, o_status = compute_sla_metrics(on_track, contract, now)
    assert o_rem == 15.0
    assert o_pct == 25.0
    assert o_status == "ON_TRACK"


def test_vip_multiplier_tightens_budget() -> None:
    now = datetime(2026, 12, 1, 12, 0, 0, tzinfo=timezone.utc)
    contract = SLAContract(
        client_id="ACME",
        client_name="Acme",
        contract_tier="Platinum",
        response_minutes={"P2": 45},
        vip_multiplier=0.75,
    )
    ticket = Ticket("T4", "ACME", "Acme", "Sub", "Desc", "dns", "P2", "2026-12-01T11:30:00Z", vip=True)
    budget, elapsed, rem, _, status = compute_sla_metrics(ticket, contract, now)
    assert budget == 34  # round(45 * 0.75) = 34
    assert elapsed == 30.0
    assert rem == 4.0
    assert status == "AT_RISK"


def test_queue_saturation_predicts_additional_breach() -> None:
    queue_items = {
        "Tier 3": [
            {"ticket_id": "T1", "sla_status": "ON_TRACK", "remaining_minutes": 20.0, "priority": "P1"},
            {"ticket_id": "T2", "sla_status": "ON_TRACK", "remaining_minutes": 30.0, "priority": "P2"},
        ]
    }
    preds, sats = predict_queue_saturation(queue_items, queue_capacity={"Tier 3": (1, 45.0)})
    assert preds["T1"] == (1, 0.0, False)
    assert preds["T2"] == (2, 45.0, True)  # 45m wait >= 30m remaining -> predicted breach

    t3_sat = next(s for s in sats if s.queue == "Tier 3")
    assert t3_sat.predicted_additional_breaches == 1
    assert t3_sat.saturation_level == "CRITICAL"
