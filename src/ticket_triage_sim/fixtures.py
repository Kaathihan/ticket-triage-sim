"""Realistic sample PSA ticket queue, SLA contracts, and routing rules generator."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def build_sample_slas() -> list[dict[str, Any]]:
    """Return realistic MSP client SLA contracts."""
    return [
        {
            "client_id": "ACME-FIN",
            "client_name": "Acme Financial Group",
            "contract_tier": "Platinum",
            "response_minutes": {"P1": 15, "P2": 45, "P3": 180, "P4": 360},
            "resolution_minutes": {"P1": 120, "P2": 240, "P3": 720, "P4": 1440},
            "vip_multiplier": 0.75,
        },
        {
            "client_id": "NORTH-HLTH",
            "client_name": "Northbyte Health Partners",
            "contract_tier": "Gold",
            "response_minutes": {"P1": 20, "P2": 60, "P3": 240, "P4": 480},
            "resolution_minutes": {"P1": 180, "P2": 360, "P3": 960, "P4": 1920},
            "vip_multiplier": 0.8,
        },
        {
            "client_id": "SUMMIT-LOG",
            "client_name": "Summit Logistics LLC",
            "contract_tier": "Silver",
            "response_minutes": {"P1": 30, "P2": 90, "P3": 360, "P4": 720},
            "resolution_minutes": {"P1": 240, "P2": 480, "P3": 1440, "P4": 2880},
            "vip_multiplier": 1.0,
        },
        {
            "client_id": "PINE-LEGAL",
            "client_name": "Pinecrest Legal LLP",
            "contract_tier": "Platinum",
            "response_minutes": {"P1": 15, "P2": 45, "P3": 180, "P4": 360},
            "resolution_minutes": {"P1": 120, "P2": 240, "P3": 720, "P4": 1440},
            "vip_multiplier": 0.75,
        },
    ]


def build_sample_rules() -> list[dict[str, Any]]:
    """Return deterministic PSA routing and escalation rules."""
    return [
        {
            "rule_id": "R-001",
            "name": "Security Incident & Compromise",
            "priority_order": 10,
            "target_queue": "Security-IR",
            "match_categories": ["security"],
            "match_keywords": [],
            "match_priorities": [],
            "match_client_tiers": [],
            "require_vip": None,
            "escalate_one_tier": False,
            "reason": "Category is security",
        },
        {
            "rule_id": "R-002",
            "name": "Security Keyword Detection",
            "priority_order": 15,
            "target_queue": "Security-IR",
            "match_categories": [],
            "match_keywords": ["ransomware", "phishing", "bec", "edr", "exfiltration", "impossible travel"],
            "match_priorities": [],
            "match_client_tiers": [],
            "require_vip": None,
            "escalate_one_tier": False,
            "reason": "Security threat indicator in ticket text",
        },
        {
            "rule_id": "R-003",
            "name": "Cloud & Core Infrastructure Escalation",
            "priority_order": 20,
            "target_queue": "Tier 3",
            "match_categories": ["cloud", "infrastructure"],
            "match_keywords": ["bgp", "terraform", "drift", "firewall", "hypervisor", "sql cluster"],
            "match_priorities": [],
            "match_client_tiers": [],
            "require_vip": None,
            "escalate_one_tier": False,
            "reason": "Core infrastructure or cloud drift engineering",
        },
        {
            "rule_id": "R-004",
            "name": "P1 Platinum Direct Tier 3",
            "priority_order": 25,
            "target_queue": "Tier 3",
            "match_categories": [],
            "match_keywords": [],
            "match_priorities": ["P1"],
            "match_client_tiers": ["Platinum"],
            "require_vip": None,
            "escalate_one_tier": False,
            "reason": "P1 outage for Platinum client",
        },
        {
            "rule_id": "R-005",
            "name": "DNS, Cutover, Identity & Backup",
            "priority_order": 30,
            "target_queue": "Tier 2",
            "match_categories": ["dns", "migration", "identity", "backup"],
            "match_keywords": [],
            "match_priorities": [],
            "match_client_tiers": [],
            "require_vip": None,
            "escalate_one_tier": False,
            "reason": "Specialized systems administration queue",
        },
        {
            "rule_id": "R-006",
            "name": "Network & VPN Diagnostics",
            "priority_order": 40,
            "target_queue": "Tier 2",
            "match_categories": ["network"],
            "match_keywords": ["vpn", "packet loss", "tls", "latency", "sd-wan"],
            "match_priorities": ["P1", "P2"],
            "match_client_tiers": [],
            "require_vip": None,
            "escalate_one_tier": False,
            "reason": "High-priority network troubleshooting",
        },
        {
            "rule_id": "R-007",
            "name": "Standard Endpoint & Helpdesk",
            "priority_order": 50,
            "target_queue": "Tier 1",
            "match_categories": ["endpoint", "general", "network"],
            "match_keywords": [],
            "match_priorities": [],
            "match_client_tiers": [],
            "require_vip": None,
            "escalate_one_tier": False,
            "reason": "Standard Tier 1 service desk intake",
        },
        {
            "rule_id": "R-900",
            "name": "VIP White-Glove Escalation",
            "priority_order": 90,
            "target_queue": "Tier 2",
            "match_categories": [],
            "match_keywords": [],
            "match_priorities": ["P1", "P2", "P3"],
            "match_client_tiers": [],
            "require_vip": True,
            "escalate_one_tier": True,
            "reason": "VIP caller automatic +1 tier escalation",
        },
    ]


def build_sample_tickets(now: datetime) -> list[dict[str, Any]]:
    """Return 12 realistic PSA tickets with staggered timestamps relative to `now`."""
    return [
        {
            "ticket_id": "INC-1041",
            "client_id": "ACME-FIN",
            "client_name": "Acme Financial Group",
            "subject": "Suspected BEC phishing & impossible travel alert for CFO",
            "description": "Entra ID flagged impossible travel sign-in for cfo@acmefin.com and inbox forwarding rule created.",
            "category": "security",
            "priority": "P1",
            "created_at": _iso(now - timedelta(minutes=18)),
            "vip": True,
            "tags": ["bec", "entra", "phishing"],
            "domain": "acmefin.com",
            "target_user": "cfo@acmefin.com",
            "target_host": "acme-cfo-lt01",
        },
        {
            "ticket_id": "INC-1042",
            "client_id": "NORTH-HLTH",
            "client_name": "Northbyte Health Partners",
            "subject": "EDR quarantined suspicious PowerShell payload on billing server",
            "description": "CrowdStrike alert on north-bill-02; host isolated pending forensic collection.",
            "category": "security",
            "priority": "P2",
            "created_at": _iso(now - timedelta(minutes=48)),
            "vip": False,
            "tags": ["edr", "malware"],
            "target_host": "north-bill-02",
        },
        {
            "ticket_id": "INC-1043",
            "client_id": "PINE-LEGAL",
            "client_name": "Pinecrest Legal LLP",
            "subject": "Partner laptop cannot connect to split-tunnel VPN",
            "description": "VIP managing partner at Pinecrest Legal reports TLS handshake timeout on VPN client.",
            "category": "network",
            "priority": "P2",
            "created_at": _iso(now - timedelta(minutes=28)),
            "vip": True,
            "tags": ["vpn", "tls"],
            "target_user": "j.vance@pinecrestlegal.com",
            "target_host": "pine-mp-01",
        },
        {
            "ticket_id": "INC-1044",
            "client_id": "ACME-FIN",
            "client_name": "Acme Financial Group",
            "subject": "SPF permerror and DMARC quarantine failures on outbound invoices",
            "description": "Clients rejecting mail from acmefin.com after marketing added a new ESP include.",
            "category": "dns",
            "priority": "P2",
            "created_at": _iso(now - timedelta(minutes=38)),
            "vip": False,
            "tags": ["spf", "dmarc", "mailflow"],
            "domain": "acmefin.com",
        },
        {
            "ticket_id": "INC-1045",
            "client_id": "SUMMIT-LOG",
            "client_name": "Summit Logistics LLC",
            "subject": "M365 tenant cutover post-flight verification for warehouse domain",
            "description": "MX flip completed 20 minutes ago for summitlogistics.io; verify DNS propagation and autodiscover.",
            "category": "migration",
            "priority": "P2",
            "created_at": _iso(now - timedelta(minutes=20)),
            "vip": False,
            "tags": ["cutover", "mx flip"],
            "domain": "summitlogistics.io",
        },
        {
            "ticket_id": "INC-1046",
            "client_id": "NORTH-HLTH",
            "client_name": "Northbyte Health Partners",
            "subject": "Urgent employee offboarding and token revocation",
            "description": "HR requests immediate offboarding for m.chen@northbytehealth.org and OAuth session kill.",
            "category": "identity",
            "priority": "P2",
            "created_at": _iso(now - timedelta(minutes=52)),
            "vip": False,
            "tags": ["offboard", "revoke"],
            "target_user": "m.chen@northbytehealth.org",
        },
        {
            "ticket_id": "INC-1047",
            "client_id": "ACME-FIN",
            "client_name": "Acme Financial Group",
            "subject": "AWS IAM policy drift detected on production trading VPC",
            "description": "Nightly audit flagged manual security group and IAM policy changes outside Terraform.",
            "category": "cloud",
            "priority": "P1",
            "created_at": _iso(now - timedelta(minutes=12)),
            "vip": False,
            "tags": ["terraform", "drift", "aws"],
        },
        {
            "ticket_id": "INC-1048",
            "client_id": "SUMMIT-LOG",
            "client_name": "Summit Logistics LLC",
            "subject": "Veeam nightly backup restore verification failed for WMS DB",
            "description": "Snapshot integrity check timed out on summit-wms-db01.",
            "category": "backup",
            "priority": "P3",
            "created_at": _iso(now - timedelta(minutes=90)),
            "vip": False,
            "tags": ["veeam", "restore"],
            "target_host": "summit-wms-db01",
        },
        {
            "ticket_id": "INC-1049",
            "client_id": "PINE-LEGAL",
            "client_name": "Pinecrest Legal LLP",
            "subject": "Outlook search indexing slow for senior associate",
            "description": "VIP associate reports Outlook freezing when searching PST archive.",
            "category": "endpoint",
            "priority": "P3",
            "created_at": _iso(now - timedelta(minutes=110)),
            "vip": True,
            "tags": ["outlook", "endpoint"],
            "target_host": "pine-assoc-14",
        },
        {
            "ticket_id": "INC-1050",
            "client_id": "SUMMIT-LOG",
            "client_name": "Summit Logistics LLC",
            "subject": "Warehouse label printer offline on Dock 4",
            "description": "Zebra printer not responding to print queue from summit-dock4-pc.",
            "category": "endpoint",
            "priority": "P4",
            "created_at": _iso(now - timedelta(minutes=45)),
            "vip": False,
            "tags": ["printer"],
            "target_host": "summit-dock4-pc",
        },
        {
            "ticket_id": "INC-1051",
            "client_id": "NORTH-HLTH",
            "client_name": "Northbyte Health Partners",
            "subject": "Intermittent Wi-Fi drops in Clinic Wing B",
            "description": "Nurses report packet loss and slow roaming on 5GHz SSID.",
            "category": "network",
            "priority": "P3",
            "created_at": _iso(now - timedelta(minutes=30)),
            "vip": False,
            "tags": ["wifi", "latency"],
            "target_host": "north-ap-wingb",
        },
        {
            "ticket_id": "INC-1052",
            "client_id": "ACME-FIN",
            "client_name": "Acme Financial Group",
            "subject": "New hire workstation setup request",
            "description": "Standard onboarding laptop provisioning for analyst starting next Monday.",
            "category": "general",
            "priority": "P4",
            "created_at": _iso(now - timedelta(minutes=60)),
            "vip": False,
            "tags": ["onboarding"],
            "target_host": "acme-wkst-new01",
        },
    ]


def write_sample_fixtures(out_dir: Path, now: datetime | None = None) -> tuple[Path, Path, Path]:
    """Write tickets.json, slas.json, and rules.json into `out_dir`."""
    ref_now = now or datetime.now(timezone.utc)
    out_dir.mkdir(parents=True, exist_ok=True)

    tickets_path = out_dir / "tickets.json"
    slas_path = out_dir / "slas.json"
    rules_path = out_dir / "rules.json"

    tickets_path.write_text(json.dumps(build_sample_tickets(ref_now), indent=2) + "\n", encoding="utf-8")
    slas_path.write_text(json.dumps(build_sample_slas(), indent=2) + "\n", encoding="utf-8")
    rules_path.write_text(json.dumps(build_sample_rules(), indent=2) + "\n", encoding="utf-8")

    return tickets_path, slas_path, rules_path
