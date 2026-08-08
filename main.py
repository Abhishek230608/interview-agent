"""
FastAPI Main Application Entry Point
Exposes standard REST endpoints for starting sessions, answering questions, ending sessions, fetching session details, and serving static frontend assets.
"""
import os
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse

from app.models.schemas import (
    StartInterviewRequest,
    StartInterviewResponse,
    AnswerInterviewRequest,
    AnswerInterviewResponse,
    EndInterviewRequest,
    FinalFeedbackResponse,
    SessionStatusResponse
)
from app.services.interview_engine import InterviewEngine
from app.services.candidate_service import CandidateService

app = FastAPI(
    title="AI Technical Interview Agent",
    description="Adaptive multi-turn AI interview platform with real-time feedback & dynamic curriculum coverage.",
    version="1.0.0"
)

# Enable CORS for cross-origin access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Core Services
engine = InterviewEngine()
candidate_service = CandidateService()


@app.get("/api/candidates", summary="Get Available Candidate Profiles")
def get_candidates():
    """Returns candidate profiles for UI selection."""
    return candidate_service.get_all_candidates()


@app.post(
    "/api/interview/start",
    response_model=StartInterviewResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Start New Interview Session"
)
def start_interview(request: StartInterviewRequest):
    try:
        res = engine.start_interview(request.candidate_id)
        return res
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start interview: {str(e)}"
        )


@app.post(
    "/api/interview/answer",
    response_model=AnswerInterviewResponse,
    status_code=status.HTTP_200_OK,
    summary="Submit Candidate Answer"
)
def submit_answer(request: AnswerInterviewRequest):
    try:
        res = engine.process_answer(request.session_id, request.answer)
        return res
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process answer: {str(e)}"
        )


@app.post(
    "/api/interview/end",
    response_model=FinalFeedbackResponse,
    status_code=status.HTTP_200_OK,
    summary="End Session & Generate Feedback Dashboard"
)
def end_interview(request: EndInterviewRequest):
    try:
        res = engine.end_interview(request.session_id)
        return res
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to end interview: {str(e)}"
        )


@app.get(
    "/api/interview/{session_id}",
    response_model=SessionStatusResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Interview Session Transcript & Status"
)
def get_session(session_id: str):
    try:
        res = engine.get_session_status(session_id)
        return res
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(ve))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch session: {str(e)}"
        )


# Mount Static Files for Web UI
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
static_dir = os.path.join(base_dir, "static")

if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

    @app.get("/")
    def serve_frontend():
        return FileResponse(os.path.join(static_dir, "index.html"))
