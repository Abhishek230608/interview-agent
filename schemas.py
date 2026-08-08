"""
Pydantic schema definitions for API requests and responses.
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class StartInterviewRequest(BaseModel):
    candidate_id: str = Field(..., example="cand_1", description="ID of candidate profile to interview")


class AnswerInterviewRequest(BaseModel):
    session_id: str = Field(..., description="Active interview session UUID")
    answer: str = Field(..., description="Candidate's technical answer text")


class EndInterviewRequest(BaseModel):
    session_id: str = Field(..., description="Active interview session UUID")


class QuestionResponse(BaseModel):
    question_id: str
    question: str
    topic_id: str
    topic_name: str
    curriculum_day: int
    difficulty: str
    is_followup: bool = False
    question_number: int
    total_questions: int = 8


class StartInterviewResponse(BaseModel):
    session_id: str
    candidate_id: str
    candidate_name: str
    target_role: str
    total_target_questions: int = 8
    first_question: QuestionResponse


class TurnEvaluation(BaseModel):
    score: int
    feedback: str
    is_vague: bool
    is_weak: bool
    missed_keywords: List[str] = []


class AnswerInterviewResponse(BaseModel):
    session_id: str
    turn_evaluation: TurnEvaluation
    next_question: Optional[QuestionResponse] = None
    is_complete: bool = False
    question_number: int
    total_questions: int = 8
    covered_days_count: int


class TopicScore(BaseModel):
    topic_id: str
    topic_name: str
    score: int
    questions_asked: int
    status: str  # Excellent, Good, Weak, Needs Improvement


class FinalFeedbackResponse(BaseModel):
    session_id: str
    candidate_id: str
    candidate_name: str
    target_role: str
    overall_score: int
    hiring_recommendation: str  # Strong Hire, Hire, Lean Hire, No Hire
    topic_scores: List[TopicScore]
    strengths: List[str]
    weaknesses: List[str]
    missed_concepts: List[str]
    suggested_next_topics: List[str]
    covered_days: List[int]
    total_questions_asked: int


class SessionStatusResponse(BaseModel):
    session_id: str
    candidate_id: str
    candidate_name: str
    status: str  # IN_PROGRESS, COMPLETED
    current_question_index: int
    covered_days: List[int]
    covered_topics: List[str]
    history: List[Dict[str, Any]]
