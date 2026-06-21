"""Data models for PSA tickets, SLA contracts, routing rules, and simulation outputs."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

QUEUE_ORDER: tuple[str, ...] = ("Security-IR", "Tier 3", "Tier 2", "Tier 1")
PRIORITY_RANK: dict[str, int] = {"P1": 1, "P2": 2, "P3": 3, "P4": 4}
STATUS_RANK: dict[str, int] = {"BREACHED": 0, "AT_RISK": 1, "ON_TRACK": 2}


@dataclass(frozen=True)
class Ticket:
    """Incoming PSA support ticket."""

    ticket_id: str
    client_id: str
    client_name: str
    subject: str
    description: str
    category: str
    priority: str
    created_at: str
    vip: bool = False
    tags: list[str] = field(default_factory=list)
    domain: str | None = None
    target_user: str | None = None
    target_host: str | None = None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Ticket:
        return cls(
            ticket_id=str(data["ticket_id"]),
            client_id=str(data["client_id"]),
            client_name=str(data.get("client_name", data["client_id"])),
            subject=str(data["subject"]),
            description=str(data.get("description", "")),
            category=str(data.get("category", "general")),
            priority=str(data.get("priority", "P3")).upper(),
            created_at=str(data["created_at"]),
            vip=bool(data.get("vip", False)),
            tags=[str(t) for t in data.get("tags", [])],
            domain=data.get("domain"),
            target_user=data.get("target_user"),
            target_host=data.get("target_host"),
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class SLAContract:
    """Client SLA contract defining response budgets in minutes."""

    client_id: str
    client_name: str
    contract_tier: str
    response_minutes: dict[str, int]
    resolution_minutes: dict[str, int] = field(default_factory=dict)
    vip_multiplier: float = 1.0

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SLAContract:
        return cls(
            client_id=str(data["client_id"]),
            client_name=str(data.get("client_name", data["client_id"])),
            contract_tier=str(data.get("contract_tier", "Standard")),
            response_minutes={str(k).upper(): int(v) for k, v in data["response_minutes"].items()},
            resolution_minutes={str(k).upper(): int(v) for k, v in data.get("resolution_minutes", {}).items()},
            vip_multiplier=float(data.get("vip_multiplier", 1.0)),
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class RoutingRule:
    """Deterministic routing/escalation rule evaluated in priority_order."""

    rule_id: str
    name: str
    priority_order: int
    target_queue: str
    match_categories: list[str] = field(default_factory=list)
    match_keywords: list[str] = field(default_factory=list)
    match_priorities: list[str] = field(default_factory=list)
    match_client_tiers: list[str] = field(default_factory=list)
    require_vip: bool | None = None
    escalate_one_tier: bool = False
    reason: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RoutingRule:
        require_vip = data.get("require_vip")
        return cls(
            rule_id=str(data["rule_id"]),
            name=str(data["name"]),
            priority_order=int(data["priority_order"]),
            target_queue=str(data["target_queue"]),
            match_categories=[str(c) for c in data.get("match_categories", [])],
            match_keywords=[str(k) for k in data.get("match_keywords", [])],
            match_priorities=[str(p).upper() for p in data.get("match_priorities", [])],
            match_client_tiers=[str(t) for t in data.get("match_client_tiers", [])],
            require_vip=bool(require_vip) if require_vip is not None else None,
            escalate_one_tier=bool(data.get("escalate_one_tier", False)),
            reason=str(data.get("reason", data["name"])),
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class EnrichmentRecommendation:
    """Auto-enriched diagnostic CLI command for a triaged ticket."""

    tool: str
    command: str
    rationale: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class TriagedTicket:
    """Fully routed, SLA-evaluated, and enriched ticket."""

    ticket_id: str
    client_id: str
    client_name: str
    client_tier: str
    subject: str
    category: str
    priority: str
    vip: bool
    routed_queue: str
    matched_rules: list[str]
    routing_reason: str
    sla_budget_minutes: int
    elapsed_minutes: float
    remaining_minutes: float
    remaining_pct: float
    sla_status: str
    predicted_breach_in_queue: bool
    queue_position: int
    estimated_wait_minutes: float
    enrichment: EnrichmentRecommendation

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        return data


@dataclass(frozen=True)
class QueueSaturation:
    """Queue capacity and breach-risk forecast for a single support tier."""

    queue: str
    ticket_count: int
    breached_count: int
    at_risk_count: int
    on_track_count: int
    avg_handle_minutes: float
    capacity_agents: int
    estimated_drain_minutes: float
    saturation_level: str
    predicted_additional_breaches: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class SimulationReport:
    """Complete deterministic triage simulation output."""

    simulated_at: str
    total_tickets: int
    summary_counts: dict[str, int]
    queue_saturation: list[QueueSaturation]
    tickets: list[TriagedTicket]

    def to_dict(self) -> dict[str, Any]:
        return {
            "simulated_at": self.simulated_at,
            "total_tickets": self.total_tickets,
            "summary_counts": dict(self.summary_counts),
            "queue_saturation": [q.to_dict() for q in self.queue_saturation],
            "tickets": [t.to_dict() for t in self.tickets],
        }
