"""
Feedback Service Component
Responsibility:
- Aggregates overall session performance across all turns.
- Generates structured final feedback dashboard object.
- Computes overall score, hiring recommendations, topic breakdowns, strengths, weaknesses, missed concepts, and next steps.
"""
from typing import Dict, List, Any
from app.services.conversation_memory import InterviewSession


class FeedbackService:
    def generate_final_feedback(self, session: InterviewSession) -> Dict[str, Any]:
        history = session.history
        if not history:
            return {
                "session_id": session.session_id,
                "candidate_id": session.candidate_id,
                "candidate_name": session.candidate_name,
                "target_role": session.target_role,
                "overall_score": 0,
                "hiring_recommendation": "No Hire",
                "topic_scores": [],
                "strengths": ["No interview turns completed."],
                "weaknesses": ["Session ended before answering questions."],
                "missed_concepts": [],
                "suggested_next_topics": ["Review foundational curriculum"],
                "covered_days": session.covered_days,
                "total_questions_asked": 0
            }

        # Calculate overall score
        total_score = sum(turn["evaluation"]["score"] for turn in history)
        overall_score = round(total_score / len(history))

        # Determine Hiring Recommendation
        if overall_score >= 85:
            recommendation = "Strong Hire"
        elif overall_score >= 72:
            recommendation = "Hire"
        elif overall_score >= 58:
            recommendation = "Lean Hire"
        else:
            recommendation = "No Hire"

        # Topic breakdown aggregation
        topic_map: Dict[str, Dict[str, Any]] = {}
        all_missed_concepts = []
        strengths = []
        weaknesses = []

        for turn in history:
            t_id = turn.get("topic_id", "gen")
            t_name = turn.get("topic_name", "General Topic")
            t_score = turn["evaluation"]["score"]
            eval_data = turn["evaluation"]
            
            if t_id not in topic_map:
                topic_map[t_id] = {
                    "topic_id": t_id,
                    "topic_name": t_name,
                    "scores": [],
                    "questions_asked": 0
                }
            topic_map[t_id]["scores"].append(t_score)
            topic_map[t_id]["questions_asked"] += 1

            # Collect missed concepts
            missed = eval_data.get("missed_keywords", [])
            for m in missed:
                if m not in all_missed_concepts:
                    all_missed_concepts.append(m)

            if t_score >= 75:
                if t_name not in strengths:
                    strengths.append(t_name)
            elif t_score < 60:
                if t_name not in weaknesses:
                    weaknesses.append(t_name)

        # Build topic scores list
        topic_scores_output = []
        for t_id, t_data in topic_map.items():
            avg_score = round(sum(t_data["scores"]) / len(t_data["scores"]))
            if avg_score >= 80:
                status = "Excellent"
            elif avg_score >= 65:
                status = "Good"
            elif avg_score >= 50:
                status = "Weak"
            else:
                status = "Needs Improvement"

            topic_scores_output.append({
                "topic_id": t_id,
                "topic_name": t_data["topic_name"],
                "score": avg_score,
                "questions_asked": t_data["questions_asked"],
                "status": status
            })

        # Default fallbacks if empty
        if not strengths:
            strengths = ["Demonstrated willingness to tackle technical questions."]
        if not weaknesses:
            weaknesses = ["Minor opportunities for deeper technical detail."]

        # Generate suggested next topics based on missed concepts and weaknesses
        suggested_next_topics = []
        for w in weaknesses:
            suggested_next_topics.append(f"Deep dive into {w} architectural patterns")
        if all_missed_concepts:
            suggested_next_topics.append(f"Review core principles of {', '.join(all_missed_concepts[:3])}")
        if not suggested_next_topics:
            suggested_next_topics = ["Advanced Distributed Systems", "Performance Profiling & Micro-benchmarking"]

        session.status = "COMPLETED"

        return {
            "session_id": session.session_id,
            "candidate_id": session.candidate_id,
            "candidate_name": session.candidate_name,
            "target_role": session.target_role,
            "overall_score": overall_score,
            "hiring_recommendation": recommendation,
            "topic_scores": topic_scores_output,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "missed_concepts": all_missed_concepts[:8],
            "suggested_next_topics": suggested_next_topics,
            "covered_days": session.covered_days,
            "total_questions_asked": len(history)
        }
