"""
Candidate Service Component
Responsibility:
- Loads candidate profiles from data/candidate_profiles.json.
- Provides queries for candidate skills, completed curriculum days, self-assessed confidence, and known weak areas.
"""
import json
import os
from typing import Dict, List, Optional, Any


class CandidateService:
    def __init__(self, data_path: str = None):
        if data_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            data_path = os.path.join(base_dir, "data", "candidate_profiles.json")
        self.data_path = data_path
        self.candidates = self._load_candidates()

    def _load_candidates(self) -> List[Dict[str, Any]]:
        if not os.path.exists(self.data_path):
            raise FileNotFoundError(f"Candidate profiles data file not found at {self.data_path}")
        with open(self.data_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def get_all_candidates(self) -> List[Dict[str, Any]]:
        return self.candidates

    def get_candidate_by_id(self, candidate_id: str) -> Optional[Dict[str, Any]]:
        for cand in self.candidates:
            if cand.get("candidate_id") == candidate_id:
                return cand
        return None

    def get_completed_days(self, candidate_id: str) -> List[int]:
        cand = self.get_candidate_by_id(candidate_id)
        if cand:
            return cand.get("completed_days", [])
        return [1, 2, 3, 4]  # Default fallback

    def get_weak_areas(self, candidate_id: str) -> List[str]:
        cand = self.get_candidate_by_id(candidate_id)
        if cand:
            return cand.get("weak_areas", [])
        return []
