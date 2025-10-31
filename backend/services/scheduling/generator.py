"""High level schedule generator that coordinates ingestion, policies, and reasoning."""
from __future__ import annotations

from logging import Logger
from typing import Iterable

from services.interfaces.schemas import (
    HistoricShift,
    OfficerProfile,
    PolicyRule,
    SchedulePlan,
)
from services.reasoning.ollama_reasoner import OllamaReasoner


class ScheduleGenerator:
    """Coordinates data inputs and forwards them to the reasoning layer."""

    def __init__(self, reasoner: OllamaReasoner | None = None, logger: Logger | None = None) -> None:
        self.reasoner = reasoner or OllamaReasoner()
        self.logger = logger

    def generate(
        self,
        profiles: Iterable[OfficerProfile],
        historic_shifts: Iterable[HistoricShift],
        policies: Iterable[PolicyRule],
        schedule_window: dict,
    ) -> SchedulePlan:
        if self.logger:
            self.logger.info("Starting schedule generation", extra={"window": schedule_window})
        plan = self.reasoner.propose_schedule(profiles, historic_shifts, policies, schedule_window)
        if self.logger:
            self.logger.info(
                "Schedule generation complete", extra={"assignment_count": len(plan.assignments)}
            )
        return plan
