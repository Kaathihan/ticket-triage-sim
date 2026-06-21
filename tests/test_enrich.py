"""Unit tests for auto-enrichment diagnostic command generation."""

from ticket_triage_sim.enrich import enrich_ticket
from ticket_triage_sim.models import Ticket


def test_enrich_dns_ticket() -> None:
    t = Ticket(
        ticket_id="INC-200",
        client_id="ACME",
        client_name="Acme",
        subject="SPF permerror on acmefin.com",
        description="Outbound mail failing DMARC",
        category="dns",
        priority="P2",
        created_at="2026-12-01T11:30:00Z",
        domain="acmefin.com",
    )
    rec = enrich_ticket(t, "Tier 2")
    assert rec.tool == "dns-flightcheck"
    assert "dns-flightcheck audit --domain acmefin.com --ticket INC-200" == rec.command


def test_enrich_offboard_ticket() -> None:
    t = Ticket(
        ticket_id="INC-201",
        client_id="NORTH",
        client_name="Northbyte",
        subject="Urgent offboarding",
        description="Revoke access for j.doe@northbyte.org",
        category="identity",
        priority="P2",
        created_at="2026-12-01T11:30:00Z",
    )
    rec = enrich_ticket(t, "Tier 2")
    assert rec.tool == "iam-blast"
    assert "iam-blast offboard --user j.doe@northbyte.org --ticket INC-201" == rec.command


def test_enrich_cutover_ticket() -> None:
    t = Ticket(
        ticket_id="INC-202",
        client_id="SUMMIT",
        client_name="Summit",
        subject="M365 tenant cutover verify",
        description="Verify summitlogistics.io",
        category="migration",
        priority="P2",
        created_at="2026-12-01T11:30:00Z",
        domain="summitlogistics.io",
    )
    rec = enrich_ticket(t, "Tier 2")
    assert rec.tool == "cutover-ops"
    assert "cutover-ops verify --domain summitlogistics.io --ticket INC-202" == rec.command


def test_enrich_endpoint_ticket_uses_msp_snap() -> None:
    t = Ticket(
        ticket_id="INC-203",
        client_id="PINE",
        client_name="Pinecrest",
        subject="VPN TLS timeout",
        description="Slow handshake",
        category="network",
        priority="P2",
        created_at="2026-12-01T11:30:00Z",
        target_host="pine-mp-01",
    )
    rec = enrich_ticket(t, "Tier 3")
    assert rec.tool == "msp-snap"
    assert "msp-snap capture --host pine-mp-01 --ticket INC-203" == rec.command
