"""Deterministic PSA ticket classification and routing engine."""

from __future__ import annotations

from ticket_triage_sim.models import RoutingRule, SLAContract, Ticket

TIER_ESCALATION_MAP: dict[str, str] = {
    "Tier 1": "Tier 2",
    "Tier 2": "Tier 3",
    "Tier 3": "Tier 3",
    "Security-IR": "Security-IR",
}


def _rule_matches(rule: RoutingRule, ticket: Ticket, client_tier: str) -> bool:
    """Return True if all non-empty predicates on `rule` match `ticket`."""
    if rule.match_categories:
        allowed_cats = {c.lower() for c in rule.match_categories}
        if ticket.category.lower() not in allowed_cats:
            return False

    if rule.match_priorities:
        allowed_prios = {p.upper() for p in rule.match_priorities}
        if ticket.priority.upper() not in allowed_prios:
            return False

    if rule.match_client_tiers:
        allowed_tiers = {t.lower() for t in rule.match_client_tiers}
        if client_tier.lower() not in allowed_tiers:
            return False

    if rule.require_vip is not None and ticket.vip != rule.require_vip:
        return False

    if rule.match_keywords:
        haystack = f"{ticket.subject} {ticket.description} {' '.join(ticket.tags)}".lower()
        if not any(kw.lower() in haystack for kw in rule.match_keywords):
            return False

    return True


def route_ticket(
    ticket: Ticket,
    contract: SLAContract | None,
    rules: list[RoutingRule],
) -> tuple[str, list[str], str]:
    """Deterministically route a ticket to a support queue.

    Returns (routed_queue, matched_rule_ids, routing_reason).
    """
    client_tier = contract.contract_tier if contract is not None else "Standard"
    sorted_rules = sorted(rules, key=lambda r: (r.priority_order, r.rule_id))

    base_rules = [r for r in sorted_rules if not r.escalate_one_tier]
    escalation_rules = [r for r in sorted_rules if r.escalate_one_tier]

    routed_queue = "Tier 1"
    matched_ids: list[str] = []
    reasons: list[str] = []

    for rule in base_rules:
        if _rule_matches(rule, ticket, client_tier):
            routed_queue = rule.target_queue
            matched_ids.append(rule.rule_id)
            reasons.append(rule.reason or rule.name)
            break

    if not matched_ids:
        reasons.append("Default fallback to Tier 1")

    for esc_rule in escalation_rules:
        if _rule_matches(esc_rule, ticket, client_tier):
            next_queue = TIER_ESCALATION_MAP.get(routed_queue, routed_queue)
            if next_queue != routed_queue:
                routed_queue = next_queue
                matched_ids.append(esc_rule.rule_id)
                reasons.append(f"Escalated ({esc_rule.reason or esc_rule.name})")
            break

    return routed_queue, matched_ids, "; ".join(reasons)
