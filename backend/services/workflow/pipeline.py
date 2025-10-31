"""Scheduling workflow pipeline that coordinates ingestion, reasoning, and compliance."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

from services.compliance.validator import ComplianceValidator
from services.ingestion.excel_ingestor import ExcelIngestor, IngestionReport
from services.interfaces.schemas import (
    HistoricShift,
    OfficerProfile,
    PolicyRule,
    SchedulePlan,
    ScheduleResponse,
    WorkflowSummary,
)
from services.memory.memory_store import MemoryRecord, MemoryStore
from services.policies.policy_context import PolicyContextService
from services.preferences.profile_service import OfficerProfileService
from services.scheduling.generator import ScheduleGenerator


@dataclass(slots=True)
class WorkflowArtifacts:
    shifts: Sequence[HistoricShift]
    ingestion_report: IngestionReport
    officer_profiles: Sequence[OfficerProfile]
    policies: Sequence[PolicyRule]
    schedule_plan: SchedulePlan
    violations: Sequence[str]


class SchedulingWorkflow:
    """Coordinates the end-to-end scheduling workflow."""

    def __init__(
        self,
        ingestor: ExcelIngestor | None = None,
        profile_service: OfficerProfileService | None = None,
        policy_service: PolicyContextService | None = None,
        generator: ScheduleGenerator | None = None,
        validator: ComplianceValidator | None = None,
        memory_store: MemoryStore | None = None,
    ) -> None:
        self.ingestor = ingestor or ExcelIngestor()
        self.profile_service = profile_service or OfficerProfileService()
        self.policy_service = policy_service or PolicyContextService()
        self.generator = generator or ScheduleGenerator()
        self.validator = validator or ComplianceValidator()
        self.memory_store = memory_store or MemoryStore()

    def _capture_memory(self, request_id: str, prompt: str, response: str) -> None:
        self.memory_store.remember(MemoryRecord(request_id=request_id, prompt=prompt, response=response))

    def _build_workflow_summary(
        self,
        ingestion_report: IngestionReport,
        profiles: Sequence[OfficerProfile],
        policies: Sequence[PolicyRule],
        plan: SchedulePlan,
        violations: Sequence[str],
    ) -> WorkflowSummary:
        return WorkflowSummary(
            ingestion_summary=(
                f"Processed {ingestion_report.imported_shift_count} historic shifts from {len(ingestion_report.source_files)} files."
            ),
            officer_summary=f"Prepared {len(profiles)} officer profiles for reasoning.",
            policy_summary=f"Applied {len(policies)} policy rules to the generation request.",
            reasoning_summary=f"Generated {len(plan.assignments)} assignments with narrative rationale.",
            compliance_notes=(
                "No compliance issues detected." if not violations else ", ".join(violations)
            ),
        )

    def generate_schedule(
        self,
        request_id: str,
        schedule_window: dict,
        historic_files: Iterable[str],
        policy_terms: Iterable[str],
    ) -> ScheduleResponse:
        shifts, ingestion_report = self.ingestor.ingest(historic_files)
        profiles = self.profile_service.list_profiles()
        policy_context = self.policy_service.fetch(policy_terms)
        plan = self.generator.generate(profiles, shifts, policy_context.rules, schedule_window)
        violations = self.validator.evaluate(plan, policy_context.rules)

        summary = self._build_workflow_summary(ingestion_report, profiles, policy_context.rules, plan, violations)
        response = ScheduleResponse(plan=plan, workflow=summary)

        prompt = f"Generate schedule for {schedule_window.get('start')} to {schedule_window.get('end')}"
        self._capture_memory(request_id=request_id, prompt=prompt, response=summary.reasoning_summary)
        return response

    def record_call_off(self, request_id: str, officer_name: str, date_str: str) -> ScheduleResponse:
        schedule_window = {"start": date_str, "end": date_str}
        response = self.generate_schedule(
            request_id=request_id,
            schedule_window=schedule_window,
            historic_files=["calloff_stub.xlsx"],
            policy_terms=["call-off", officer_name],
        )
        return response
