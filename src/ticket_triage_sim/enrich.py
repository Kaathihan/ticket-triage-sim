"""Auto-enrichment engine mapping ticket signals to MSP diagnostic commands."""

from __future__ import annotations

import re

from ticket_triage_sim.models import EnrichmentRecommendation, Ticket

_EMAIL_RE = re.compile(r"\b([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})\b")
_DOMAIN_RE = re.compile(r"\b([a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9-]{2,})+)\b", re.IGNORECASE)
_HOST_RE = re.compile(r"\b([a-z]{2,10}-[a-z0-9-]+(?:-\d+)?)\b", re.IGNORECASE)


def _extract_context(ticket: Ticket) -> tuple[str, str, str]:
    """Extract (domain, target_user, target_host) deterministically from ticket."""
    text = f"{ticket.subject} {ticket.description}"

    user = ticket.target_user
    if not user:
        email_match = _EMAIL_RE.search(text)
        user = email_match.group(1) if email_match else f"user@{ticket.client_id.lower()}.example"

    domain = ticket.domain
    if not domain:
        if "@" in user:
            domain = user.split("@", 1)[1]
        else:
            domain_match = _DOMAIN_RE.search(text)
            domain = domain_match.group(1).lower() if domain_match else f"{ticket.client_id.lower()}.example"

    host = ticket.target_host
    if not host:
        host_match = _HOST_RE.search(text)
        host = host_match.group(1).lower() if host_match else f"{ticket.client_id.lower()}-wkst-01"

    return domain, user, host


def enrich_ticket(ticket: Ticket, routed_queue: str) -> EnrichmentRecommendation:
    """Generate a deterministic diagnostic CLI recommendation for a ticket."""
    text = f"{ticket.category} {ticket.subject} {ticket.description} {' '.join(ticket.tags)}".lower()
    domain, user, host = _extract_context(ticket)

    if any(kw in text for kw in ("ransomware", "malware", "edr", "phishing", "compromise", "exfiltration", "breach")):
        if "phish" in text or "bec" in text or "suspicious sign" in text or "impossible travel" in text:
            return EnrichmentRecommendation(
                tool="iam-blast",
                command=f"iam-blast offboard --user {user} --revoke-sessions --ticket {ticket.ticket_id}",
                rationale="Identity compromise / BEC indicator detected; revoke active tokens and audit sign-in blast radius.",
            )
        return EnrichmentRecommendation(
            tool="msp-evidence",
            command=f"msp-evidence collect --host {host} --ticket {ticket.ticket_id}",
            rationale="Endpoint security incident detected; capture tamper-evident forensic evidence bundle before remediation.",
        )

    if any(kw in text for kw in ("offboard", "terminate", "leaver", "revoke", "mfa", "entra", "okta", "lockout", "identity")):
        return EnrichmentRecommendation(
            tool="iam-blast",
            command=f"iam-blast offboard --user {user} --ticket {ticket.ticket_id}",
            rationale="Identity lifecycle / access event; verify session revocation, MFA state, and SaaS app grants.",
        )

    if any(kw in text for kw in ("cutover", "migration", "tenant move", "mx flip", "go-live")):
        return EnrichmentRecommendation(
            tool="cutover-ops",
            command=f"cutover-ops verify --domain {domain} --ticket {ticket.ticket_id}",
            rationale="Cutover / migration event; validate pre/post-flight DNS, TLS, and endpoint reachability.",
        )

    if any(kw in text for kw in ("dns", "spf", "dkim", "dmarc", "mx", "nameserver", "nxdomain", "mailflow")):
        return EnrichmentRecommendation(
            tool="dns-flightcheck",
            command=f"dns-flightcheck audit --domain {domain} --ticket {ticket.ticket_id}",
            rationale="DNS or email authentication issue; audit MX, SPF, DKIM, DMARC, and resolver propagation.",
        )

    if any(kw in text for kw in ("backup", "restore", "veeam", "snapshot", "recovery", "vss")):
        return EnrichmentRecommendation(
            tool="restore-prove",
            command=f"restore-prove verify --host {host} --ticket {ticket.ticket_id}",
            rationale="Backup / recovery request; run automated restore integrity and RPO verification.",
        )

    if any(kw in text for kw in ("drift", "terraform", "aws", "azure", "gcp", "iam policy", "cloud")):
        return EnrichmentRecommendation(
            tool="cloud-drift-diff",
            command=f"cloud-drift-diff scan --client {ticket.client_id} --ticket {ticket.ticket_id}",
            rationale="Cloud infrastructure or policy issue; diff live cloud state against baseline IaC.",
        )

    if any(
        kw in text
        for kw in ("vpn", "wifi", "wi-fi", "latency", "packet", "tls", "ssl", "slow", "network", "endpoint", "printer", "outlook")
    ) or routed_queue in ("Tier 1", "Tier 2"):
        return EnrichmentRecommendation(
            tool="msp-snap",
            command=f"msp-snap capture --host {host} --ticket {ticket.ticket_id}",
            rationale="Endpoint or network symptom; capture local DNS, TLS, route, and interface flight-recorder snapshot.",
        )

    return EnrichmentRecommendation(
        tool="runbook-ops",
        command=f"runbook-ops suggest --category {ticket.category} --ticket {ticket.ticket_id}",
        rationale="General escalation; pull standardized SOP and pre-flight checklist.",
    )
