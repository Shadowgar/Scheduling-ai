"""Policy context retrieval for the scheduling intelligence workflow."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List

from services.interfaces.schemas import PolicyRule


@dataclass(slots=True)
class PolicyContext:
    """Wrapper around the policy rules discovered for a request."""

    query_terms: List[str]
    rules: List[PolicyRule]


class PolicyContextService:
    """Stub implementation that returns placeholder policy citations."""

    def fetch(self, terms: Iterable[str]) -> PolicyContext:
        normalized_terms = [term.lower() for term in terms]
        rules = [
            PolicyRule(
                identifier="policy-001",
                summary="Officers must receive 12 hours between shifts.",
                citation="Union Contract §4.2",
            ),
            PolicyRule(
                identifier="policy-014",
                summary="At least one supervisor per shift is required.",
                citation="Operations Manual Chapter 3",
            ),
        ]
        return PolicyContext(query_terms=normalized_terms, rules=rules)
