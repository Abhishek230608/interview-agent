"""
Interview Engine Component
Responsibility:
- Central orchestrator binding all sub-services together.
- Manages state transitions, question selection, answer evaluations, follow-up generation, and final report generation.
"""
from typing import Dict, Any, Optional
from app.services.curriculum_service import CurriculumService
from app.services.candidate_service import CandidateService
from app.services.conversation_memory import ConversationMemory, InterviewSession
from app.services.question_selector import QuestionSelector
from app.services.followup_generator import FollowupGenerator
from app.services.evaluation_service import EvaluationService
from app.services.feedback_service import FeedbackService


class InterviewEngine:
    def __init__(self):
        self.curriculum_service = CurriculumService()
        self.candidate_service = CandidateService()
        self.memory = ConversationMemory()
        self.question_selector = QuestionSelector(self.curriculum_service)
        self.followup_generator = FollowupGenerator()
        self.evaluation_service = EvaluationService()
        self.feedback_service = FeedbackService()

    def start_interview(self, candidate_id: str) -> Dict[str, Any]:
        candidate = self.candidate_service.get_candidate_by_id(candidate_id)
        if not candidate:
            # Fallback candidate if ID invalid
            candidate = {
                "candidate_id": candidate_id,
                "name": f"Candidate {candidate_id}",
                "target_role": "Software Engineer",
                "completed_days": [1, 2, 3, 4],
                "weak_areas": ["py_async"]
            }

        session = self.memory.create_session(candidate, total_questions=8)
        
        # Select initial question
        first_q = self.question_selector.select_next_question(session, candidate)
        first_q["question_number"] = 1
        first_q["total_questions"] = session.total_target_questions
        session.current_question = first_q

        return {
            "session_id": session.session_id,
            "candidate_id": session.candidate_id,
            "candidate_name": session.candidate_name,
            "target_role": session.target_role,
            "total_target_questions": session.total_target_questions,
            "first_question": first_q
        }

    def process_answer(self, session_id: str, answer_text: str) -> Dict[str, Any]:
        session = self.memory.get_session(session_id)
        if not session:
            raise ValueError(f"Interview session {session_id} not found.")

        if session.status == "COMPLETED":
            raise ValueError(f"Interview session {session_id} has already ended.")

        current_q = session.current_question
        if not current_q:
            raise ValueError("No active question to answer.")

        # 1. Evaluate current answer
        evaluation = self.evaluation_service.evaluate_answer(current_q, answer_text)

        # 2. Record turn in memory
        session.add_turn(current_q, answer_text, evaluation)
        turn_count = session.get_turn_count()

        # 3. Decide next step: follow-up vs next question vs interview complete
        next_q = None
        is_complete = False

        # If answer is weak/vague and not already a follow-up, trigger a follow-up Q
        if (evaluation["is_vague"] or evaluation["is_weak"]) and not current_q.get("is_followup", False):
            missed = evaluation.get("missed_keywords", [])
            fu_question = self.followup_generator.generate_followup(
                original_question=current_q["question"],
                candidate_answer=answer_text,
                topic_info=current_q,
                missed_keywords=missed
            )
            fu_question["question_number"] = turn_count + 1
            fu_question["total_questions"] = session.total_target_questions
            session.current_question = fu_question
            next_q = fu_question
        elif turn_count >= session.total_target_questions:
            is_complete = True
            session.status = "COMPLETED"
            session.current_question = None
        else:
            # Select next topic question from curriculum
            candidate = session.candidate
            next_topic_q = self.question_selector.select_next_question(session, candidate)
            next_topic_q["question_number"] = turn_count + 1
            next_topic_q["total_questions"] = session.total_target_questions
            session.current_question = next_topic_q
            next_q = next_topic_q

        return {
            "session_id": session.session_id,
            "turn_evaluation": {
                "score": evaluation["score"],
                "feedback": evaluation["feedback"],
                "is_vague": evaluation["is_vague"],
                "is_weak": evaluation["is_weak"],
                "missed_keywords": evaluation["missed_keywords"]
            },
            "next_question": next_q,
            "is_complete": is_complete,
            "question_number": turn_count,
            "total_questions": session.total_target_questions,
            "covered_days_count": len(session.covered_days)
        }

    def end_interview(self, session_id: str) -> Dict[str, Any]:
        session = self.memory.get_session(session_id)
        if not session:
            raise ValueError(f"Interview session {session_id} not found.")

        return self.feedback_service.generate_final_feedback(session)

    def get_session_status(self, session_id: str) -> Dict[str, Any]:
        session = self.memory.get_session(session_id)
        if not session:
            raise ValueError(f"Interview session {session_id} not found.")

        return {
            "session_id": session.session_id,
            "candidate_id": session.candidate_id,
            "candidate_name": session.candidate_name,
            "status": session.status,
            "current_question_index": session.get_turn_count(),
            "covered_days": session.covered_days,
            "covered_topics": session.asked_topics,
            "history": session.history
        }
