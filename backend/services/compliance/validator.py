"""Compliance validator scaffold for schedule output."""
from __future__ import annotations

from typing import Iterable, List

from services.interfaces.schemas import PolicyRule, SchedulePlan


class ComplianceValidator:
    """Validates generated schedules against policy rules."""

    def evaluate(self, plan: SchedulePlan, policies: Iterable[PolicyRule]) -> List[str]:
        """Placeholder compliance logic returning stubbed violations."""

        required_policies = {policy.identifier for policy in policies}
        missing = []
        if "policy-001" not in required_policies:
            missing.append("policy-001 missing from reasoning context")
        if plan.compliance_score < 0.75:
            missing.append("Compliance score below supervisory threshold")
        return missing
