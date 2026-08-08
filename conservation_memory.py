"""
Conversation Memory Component
Responsibility:
- Maintains in-memory session objects for active technical interviews.
- Logs turn history (questions, candidate answers, evaluations, topics, days).
- Tracks covered curriculum days and topic frequencies.
"""
import uuid
import datetime
from typing import Dict, List, Optional, Any


class InterviewSession:
    def __init__(self, session_id: str, candidate: Dict[str, Any], total_target_questions: int = 8):
        self.session_id = session_id
        self.candidate = candidate
        self.candidate_id = candidate.get("candidate_id")
        self.candidate_name = candidate.get("name", "Candidate")
        self.target_role = candidate.get("target_role", "Software Engineer")
        self.total_target_questions = total_target_questions
        self.start_time = datetime.datetime.now().isoformat()
        self.status = "IN_PROGRESS"
        
        self.history: List[Dict[str, Any]] = []
        self.asked_topics: List[str] = []
        self.covered_days: List[int] = []
        self.current_question: Optional[Dict[str, Any]] = None
        self.current_difficulty: str = "medium"

    def add_turn(
        self,
        question_data: Dict[str, Any],
        answer: str,
        evaluation: Dict[str, Any]
    ):
        turn = {
            "turn_number": len(self.history) + 1,
            "timestamp": datetime.datetime.now().isoformat(),
            "question": question_data.get("question"),
            "question_id": question_data.get("question_id"),
            "topic_id": question_data.get("topic_id"),
            "topic_name": question_data.get("topic_name"),
            "curriculum_day": question_data.get("curriculum_day"),
            "difficulty": question_data.get("difficulty"),
            "is_followup": question_data.get("is_followup", False),
            "answer": answer,
            "evaluation": evaluation
        }
        self.history.append(turn)
        
        topic_id = question_data.get("topic_id")
        day = question_data.get("curriculum_day")
        
        if topic_id and topic_id not in self.asked_topics:
            self.asked_topics.append(topic_id)
        if day and day not in self.covered_days:
            self.covered_days.append(day)

    def get_turn_count(self) -> int:
        return len(self.history)

    def get_last_turn(self) -> Optional[Dict[str, Any]]:
        return self.history[-1] if self.history else None


class ConversationMemory:
    def __init__(self):
        self._sessions: Dict[str, InterviewSession] = {}

    def create_session(self, candidate: Dict[str, Any], total_questions: int = 8) -> InterviewSession:
        session_id = str(uuid.uuid4())
        session = InterviewSession(session_id=session_id, candidate=candidate, total_target_questions=total_questions)
        self._sessions[session_id] = session
        return session

    def get_session(self, session_id: str) -> Optional[InterviewSession]:
        return self._sessions.get(session_id)

    def delete_session(self, session_id: str) -> bool:
        if session_id in self._sessions:
            del self._sessions[session_id]
            return True
        return False
