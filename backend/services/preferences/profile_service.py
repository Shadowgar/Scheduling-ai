"""Officer profile aggregation for scheduling intelligence."""
from __future__ import annotations

from datetime import date
from typing import List

from services.interfaces.schemas import OfficerPreference, OfficerProfile


class OfficerProfileService:
    """Provides normalized officer profile data for the reasoning engine."""

    def list_profiles(self) -> List[OfficerProfile]:
        dummy_preference = OfficerPreference(
            preferred_shifts=["days"], preferred_days=[0, 1, 2, 3, 4], days_off=[5, 6]
        )
        return [
            OfficerProfile(
                id=1,
                name="Officer Ada Lovelace",
                badge_number="A100",
                rank="Sergeant",
                qualifications=["Field Training", "Crisis Negotiator"],
                preference=dummy_preference,
                availability={date.today(): ["day", "evening"]},
                seniority=12,
                max_consecutive_shifts=4,
            ),
            OfficerProfile(
                id=2,
                name="Officer Alan Turing",
                badge_number="B221",
                rank="Patrol",
                qualifications=["Patrol", "Overnight"],
                preference=OfficerPreference(preferred_shifts=["nights"], days_off=[2, 3]),
                availability={date.today(): ["night"]},
                seniority=5,
                max_consecutive_shifts=5,
            ),
        ]
