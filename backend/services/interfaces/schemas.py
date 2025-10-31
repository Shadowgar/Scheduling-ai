"""Common dataclasses shared across the scheduling intelligence workflow."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Dict, List, Optional, Sequence


@dataclass(slots=True)
class OfficerPreference:
    """Represents stored preference metadata for an officer."""

    preferred_shifts: Sequence[str] = field(default_factory=list)
    preferred_days: Sequence[int] = field(default_factory=list)
    days_off: Sequence[int] = field(default_factory=list)
    max_hours_per_week: Optional[int] = None
    notes: Optional[str] = None


@dataclass(slots=True)
class OfficerProfile:
    """Normalized officer record consumed by the reasoning layer."""

    id: int
    name: str
    badge_number: Optional[str]
    rank: str
    qualifications: Sequence[str] = field(default_factory=list)
    preference: OfficerPreference = field(default_factory=OfficerPreference)
    availability: Dict[date, Sequence[str]] = field(default_factory=dict)
    seniority: Optional[int] = None
    max_consecutive_shifts: Optional[int] = None


@dataclass(slots=True)
class HistoricShift:
    """Represents a single shift recovered from historic Excel data."""

    officer_id: Optional[int]
    start: datetime
    end: datetime
    shift_code: Optional[str] = None
    overtime: bool = False
    source_document: Optional[str] = None


@dataclass(slots=True)
class PolicyRule:
    """Simple policy statement returned by the policy retrieval layer."""

    identifier: str
    summary: str
    citation: Optional[str] = None


@dataclass(slots=True)
class ScheduleDirective:
    """Instruction issued by the conversation interface to the scheduling pipeline."""

    request_id: str
    supervisor_id: int
    schedule_range: Dict[str, str]
    notes: Optional[str] = None
    overrides: Dict[str, str] = field(default_factory=dict)


@dataclass(slots=True)
class ScheduleAssignment:
    """Single generated assignment with reasoning metadata."""

    officer_id: int
    start: datetime
    end: datetime
    role: str
    reasoning: str
    policy_references: Sequence[str] = field(default_factory=list)


@dataclass(slots=True)
class SchedulePlan:
    """The completed schedule along with metadata required by the frontend."""

    generated_for: Dict[str, str]
    assignments: List[ScheduleAssignment]
    narrative: str
    compliance_score: float
    violations: Sequence[str] = field(default_factory=list)


@dataclass(slots=True)
class WorkflowSummary:
    """High level trace of the workflow execution for logging and audit."""

    ingestion_summary: str
    officer_summary: str
    policy_summary: str
    reasoning_summary: str
    compliance_notes: str


@dataclass(slots=True)
class ScheduleResponse:
    """Structured response returned by the schedule endpoints."""

    plan: SchedulePlan
    workflow: WorkflowSummary

    def to_dict(self) -> Dict[str, object]:
        return {
            "plan": {
                "generated_for": self.plan.generated_for,
                "assignments": [
                    {
                        "officer_id": assignment.officer_id,
                        "start": assignment.start.isoformat(),
                        "end": assignment.end.isoformat(),
                        "role": assignment.role,
                        "reasoning": assignment.reasoning,
                        "policy_references": list(assignment.policy_references),
                    }
                    for assignment in self.plan.assignments
                ],
                "narrative": self.plan.narrative,
                "compliance_score": self.plan.compliance_score,
                "violations": list(self.plan.violations),
            },
            "workflow": {
                "ingestion_summary": self.workflow.ingestion_summary,
                "officer_summary": self.workflow.officer_summary,
                "policy_summary": self.workflow.policy_summary,
                "reasoning_summary": self.workflow.reasoning_summary,
                "compliance_notes": self.workflow.compliance_notes,
            },
        }
