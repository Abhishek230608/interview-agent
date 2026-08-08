"""
Question Selector Component
Responsibility:
- Dynamically selects questions from the curriculum.
- Filters topics based on completed curriculum days.
- Prioritizes candidate's weak areas.
- Guarantees coverage across at least 4 distinct curriculum days over 8+ questions.
- Dynamically adapts difficulty based on performance history.
- Prevents topic/question duplication.
"""
import random
import uuid
from typing import Dict, List, Optional, Any
from app.services.curriculum_service import CurriculumService
from app.services.conversation_memory import InterviewSession


class QuestionSelector:
    def __init__(self, curriculum_service: CurriculumService):
        self.curriculum_service = curriculum_service

    def select_next_question(
        self,
        session: InterviewSession,
        candidate_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        completed_days = candidate_profile.get("completed_days", [1, 2, 3, 4])
        weak_areas = candidate_profile.get("weak_areas", [])
        asked_topics = session.asked_topics
        covered_days = session.covered_days
        turn_count = session.get_turn_count()
        remaining_questions = session.total_target_questions - turn_count

        # Ensure we hit at least 4 days. If days covered < 4 and remaining Qs is tight, prioritize uncovered days.
        days_needed = max(0, 4 - len(covered_days))
        
        all_available_topics = self.curriculum_service.get_topics_for_days(completed_days)
        
        # Determine candidate's adaptive difficulty level based on last turn
        current_difficulty = session.current_difficulty
        last_turn = session.get_last_turn()
        if last_turn and last_turn.get("evaluation"):
            last_score = last_turn["evaluation"].get("score", 50)
            if last_score >= 80:
                current_difficulty = "hard" if current_difficulty == "medium" else current_difficulty
            elif last_score <= 45:
                current_difficulty = "easy" if current_difficulty == "medium" else current_difficulty
            session.current_difficulty = current_difficulty

        # Candidate pool prioritizations:
        # Priority 1: Unasked topics in weak areas
        candidate_topics = [t for t in all_available_topics if t["topic_id"] not in asked_topics]
        
        selected_topic = None

        if days_needed >= remaining_questions and days_needed > 0:
            # Force selecting from an uncovered day
            uncovered_day_topics = [t for t in candidate_topics if t["day"] not in covered_days]
            if uncovered_day_topics:
                selected_topic = self._pick_best_topic(uncovered_day_topics, weak_areas, current_difficulty)

        if not selected_topic and weak_areas:
            # Try picking from weak areas
            weak_topics = [t for t in candidate_topics if t["topic_id"] in weak_areas]
            if weak_topics:
                selected_topic = self._pick_best_topic(weak_topics, weak_areas, current_difficulty)

        if not selected_topic:
            # Try picking any unasked topic preferring uncovered days
            uncovered_day_topics = [t for t in candidate_topics if t["day"] not in covered_days]
            if uncovered_day_topics:
                selected_topic = self._pick_best_topic(uncovered_day_topics, weak_areas, current_difficulty)
            elif candidate_topics:
                selected_topic = self._pick_best_topic(candidate_topics, weak_areas, current_difficulty)
            else:
                # Fallback if all topics were asked: re-select any topic
                selected_topic = random.choice(all_available_topics)

        # Pick question from topic
        sample_questions = selected_topic.get("sample_questions", [])
        question_text = random.choice(sample_questions) if sample_questions else f"Can you explain the main concepts of {selected_topic.get('name')}?"

        question_data = {
            "question_id": f"q_{uuid.uuid4().hex[:8]}",
            "question": question_text,
            "topic_id": selected_topic.get("topic_id"),
            "topic_name": selected_topic.get("name"),
            "curriculum_day": selected_topic.get("day"),
            "difficulty": current_difficulty,
            "is_followup": False,
            "expected_keywords": selected_topic.get("expected_keywords", []),
            "key_concepts": selected_topic.get("key_concepts", [])
        }
        return question_data

    def _pick_best_topic(
        self,
        topics: List[Dict[str, Any]],
        weak_areas: List[str],
        target_difficulty: str
    ) -> Dict[str, Any]:
        # Filter by difficulty matching if available, otherwise return random from list
        matching_diff = [t for t in topics if t.get("difficulty") == target_difficulty]
        if matching_diff:
            return random.choice(matching_diff)
        return random.choice(topics)
