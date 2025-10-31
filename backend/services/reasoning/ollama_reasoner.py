"""Reasoning gateway between the workflow and Ollama."""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Iterable, List

from services.interfaces.schemas import (
    HistoricShift,
    OfficerProfile,
    PolicyRule,
    ScheduleAssignment,
    SchedulePlan,
)


class OllamaReasoner:
    """Stub reasoner that demonstrates how Ollama would be invoked."""

    def propose_schedule(
        self,
        profiles: Iterable[OfficerProfile],
        historic_shifts: Iterable[HistoricShift],
        policies: Iterable[PolicyRule],
        schedule_window: dict,
    ) -> SchedulePlan:
        assignments: List[ScheduleAssignment] = []
        base_start = datetime.utcnow().replace(hour=6, minute=0, second=0, microsecond=0)
        for idx, profile in enumerate(profiles):
            start = base_start + timedelta(hours=12 * idx)
            end = start + timedelta(hours=8)
            assignments.append(
                ScheduleAssignment(
                    officer_id=profile.id,
                    start=start,
                    end=end,
                    role="Patrol",
                    reasoning=(
                        f"Scheduled {profile.name} based on availability, seniority, and policy spacing requirements."
                    ),
                    policy_references=[policy.identifier for policy in policies],
                )
            )
        return SchedulePlan(
            generated_for=schedule_window,
            assignments=assignments,
            narrative=(
                "Stub plan generated using placeholder reasoning. Replace with Ollama multi-step chain-of-thought."
            ),
            compliance_score=0.85,
            violations=[],
        )
