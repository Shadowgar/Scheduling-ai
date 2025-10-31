"""Excel ingestion scaffolding for the scheduling intelligence workflow."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path as SysPath
from typing import Iterable, List, Sequence

from services.interfaces.schemas import HistoricShift


@dataclass(slots=True)
class IngestionReport:
    """Summarizes the output of a historic Excel ingestion run."""

    source_files: Sequence[str]
    imported_shift_count: int
    notes: str


class ExcelIngestor:
    """Stub implementation that demonstrates the ingestion API."""

    def __init__(self, data_directory: SysPath | str | None = None) -> None:
        self.data_directory = SysPath(data_directory) if data_directory else None

    def ingest(self, file_paths: Iterable[str]) -> tuple[List[HistoricShift], IngestionReport]:
        """Pretend to ingest Excel files and return synthetic data."""

        now = datetime.utcnow()
        shifts = [
            HistoricShift(
                officer_id=None,
                start=now,
                end=now.replace(hour=(now.hour + 8) % 24),
                shift_code="PATROL-A",
                overtime=False,
                source_document=path,
            )
            for path in file_paths
        ]
        report = IngestionReport(
            source_files=list(file_paths),
            imported_shift_count=len(shifts),
            notes="Excel ingestion stub executed in planning mode.",
        )
        return shifts, report
