


AI Technical Interview Agent — Technical Specification
Overview
The AI Technical Interview Agent is an adaptive multi-turn interviewing system built to assess candidates based on completed curriculum topics. It dynamically adapts question difficulty, asks follow-up questions when responses are incomplete or vague, maintains conversation history, and compiles a comprehensive evaluation dashboard.

Core Rules & System Requirements
Question Quantity & Coverage Constraints:

Minimum total questions: 8 questions per complete session.
Curriculum coverage: At least 4 distinct curriculum days must be assessed per interview session.
Adaptive difficulty: Increases upon strong answers (score > 75%), triggers follow-up Qs upon weak or vague answers (score < 60% or vague keywords detected).
API Endpoint Specifications:

POST /api/interview/start
Request: { "candidate_id": "cand_1" }
Response: Session ID, Initial question, metadata (day, topic, total_target_questions).
POST /api/interview/answer
Request: { "session_id": "<uuid>", "answer": "<text>" }
Response: Per-turn feedback, next question object (or follow-up), current question index, session completion status.
POST /api/interview/end
Request: { "session_id": "<uuid>" }
Response: Structured final feedback report (overall score, topic scores, strengths, weaknesses, missed concepts, hiring recommendation).
GET /api/interview/{session_id}
Response: Current interview state, session transcripts, covered topics count, remaining questions.
Data Flow & Components:

curriculum_service: Manages curriculum topics, concepts, sample questions, and expected criteria.
candidate_service: Stores candidate records, completed curriculum days, self-reported weak areas.
conversation_memory: Preserves per-session turns, evaluation stats, topic coverage map.
question_selector: Ensures balanced selection across curriculum days while targeting candidate weak areas first.
followup_generator: Analyzes candidate answers for missing key technical concepts and formulates clarifying follow-ups.
evaluation_service: Scores turn responses (0-100), detects vagueness, evaluates keyword coverage.
feedback_service: Aggregates total turn metrics into a final hiring report.