"""Unit tests for deterministic routing rules."""

from ticket_triage_sim.fixtures import build_sample_rules, build_sample_slas
from ticket_triage_sim.models import RoutingRule, SLAContract, Ticket
from ticket_triage_sim.rules import route_ticket


def _contracts() -> dict[str, SLAContract]:
    return {d["client_id"]: SLAContract.from_dict(d) for d in build_sample_slas()}


def _rules() -> list[RoutingRule]:
    return [RoutingRule.from_dict(d) for d in build_sample_rules()]


def test_security_keyword_routes_to_security_ir() -> None:
    contracts = _contracts()
    rules = _rules()
    ticket = Ticket(
        ticket_id="T-1",
        client_id="SUMMIT-LOG",
        client_name="Summit Logistics LLC",
        subject="User clicked phishing link and entered credentials",
        description="Possible BEC compromise",
        category="general",
        priority="P2",
        created_at="2026-12-01T11:30:00Z",
    )
    queue, matched, _ = route_ticket(ticket, contracts["SUMMIT-LOG"], rules)
    assert queue == "Security-IR"
    assert matched == ["R-002"]


def test_vip_escalates_tier1_to_tier2() -> None:
    contracts = _contracts()
    rules = _rules()
    ticket = Ticket(
        ticket_id="T-2",
        client_id="PINE-LEGAL",
        client_name="Pinecrest Legal LLP",
        subject="Outlook search slow",
        description="Associate cannot search PST",
        category="endpoint",
        priority="P3",
        created_at="2026-12-01T11:00:00Z",
        vip=True,
    )
    queue, matched, _ = route_ticket(ticket, contracts["PINE-LEGAL"], rules)
    assert queue == "Tier 2"
    assert matched == ["R-007", "R-900"]


def test_vip_escalates_tier2_to_tier3() -> None:
    contracts = _contracts()
    rules = _rules()
    ticket = Ticket(
        ticket_id="T-3",
        client_id="PINE-LEGAL",
        client_name="Pinecrest Legal LLP",
        subject="VPN TLS timeout",
        description="Managing partner cannot connect",
        category="network",
        priority="P2",
        created_at="2026-12-01T11:30:00Z",
        vip=True,
    )
    queue, matched, _ = route_ticket(ticket, contracts["PINE-LEGAL"], rules)
    assert queue == "Tier 3"
    assert matched == ["R-006", "R-900"]


def test_fallback_tier1_when_no_rule_matches() -> None:
    ticket = Ticket(
        ticket_id="T-4",
        client_id="UNKNOWN",
        client_name="Unknown Co",
        subject="General question",
        description="How do I export CSV?",
        category="billing",
        priority="P4",
        created_at="2026-12-01T11:00:00Z",
    )
    queue, matched, reason = route_ticket(ticket, None, _rules())
    assert queue == "Tier 1"
    assert matched == []
    assert "Default fallback" in reason
