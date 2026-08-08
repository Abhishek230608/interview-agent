"""
Curriculum Service Component
Responsibility:
- Loads curriculum configuration from data/curriculum.json.
- Provides queries for curriculum days, topics, concepts, sample questions, and expected keywords.
"""
import json
import os
from typing import Dict, List, Optional, Any


class CurriculumService:
    def __init__(self, data_path: str = None):
        if data_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            data_path = os.path.join(base_dir, "data", "curriculum.json")
        self.data_path = data_path
        self.curriculum = self._load_curriculum()

    def _load_curriculum(self) -> Dict[str, Any]:
        if not os.path.exists(self.data_path):
            raise FileNotFoundError(f"Curriculum data file not found at {self.data_path}")
        with open(self.data_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def get_all_days(self) -> List[Dict[str, Any]]:
        return self.curriculum.get("days", [])

    def get_day(self, day_num: int) -> Optional[Dict[str, Any]]:
        for day in self.get_all_days():
            if day.get("day") == day_num:
                return day
        return None

    def get_topics_for_days(self, days: List[int]) -> List[Dict[str, Any]]:
        topics = []
        for day in self.get_all_days():
            if day.get("day") in days:
                for topic in day.get("topics", []):
                    topic_copy = dict(topic)
                    topic_copy["day"] = day.get("day")
                    topic_copy["day_title"] = day.get("title")
                    topics.append(topic_copy)
        return topics

    def get_topic_by_id(self, topic_id: str) -> Optional[Dict[str, Any]]:
        for day in self.get_all_days():
            for topic in day.get("topics", []):
                if topic.get("topic_id") == topic_id:
                    topic_copy = dict(topic)
                    topic_copy["day"] = day.get("day")
                    topic_copy["day_title"] = day.get("title")
                    return topic_copy
        return None

    def get_all_topics(self) -> List[Dict[str, Any]]:
        topics = []
        for day in self.get_all_days():
            for topic in day.get("topics", []):
                topic_copy = dict(topic)
                topic_copy["day"] = day.get("day")
                topic_copy["day_title"] = day.get("title")
                topics.append(topic_copy)
        return topics
