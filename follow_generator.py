"""
Followup Generator Component
Responsibility:
- Analyzes candidate evaluation output.
- Generates intelligent, context-aware follow-up questions when candidate answers are incomplete, vague, or weak.
- Probes for missing technical keywords or edge-case understanding.
"""
import uuid
import os
from typing import Dict, List, Any
import httpx


class FollowupGenerator:
    def __init__(self):
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")

    def generate_followup(
        self,
        original_question: str,
        candidate_answer: str,
        topic_info: Dict[str, Any],
        missed_keywords: List[str]
    ) -> Dict[str, Any]:
        """
        Generates a follow-up question tailored to missing concepts in the candidate's previous response.
        Uses OpenAI/Claude API if credentials exist, otherwise falls back to smart dynamic template engine.
        """
        topic_name = topic_info.get("topic_name", "Technical Topic")
        topic_id = topic_info.get("topic_id", "gen_topic")
        day = topic_info.get("curriculum_day", 1)

        # Fallback dynamic follow-up generation
        followup_text = self._build_heuristic_followup(original_question, candidate_answer, topic_name, missed_keywords)

        # Attempt OpenAI API call if key is set
        if self.openai_api_key:
            try:
                llm_response = self._call_openai_followup(original_question, candidate_answer, topic_name, missed_keywords)
                if llm_response:
                    followup_text = llm_response
            except Exception as e:
                print(f"[FollowupGenerator] OpenAI call error: {e}. Falling back to heuristic.")

        return {
            "question_id": f"q_fu_{uuid.uuid4().hex[:8]}",
            "question": followup_text,
            "topic_id": topic_id,
            "topic_name": topic_name,
            "curriculum_day": day,
            "difficulty": "medium",
            "is_followup": True,
            "expected_keywords": missed_keywords if missed_keywords else topic_info.get("expected_keywords", []),
            "key_concepts": topic_info.get("key_concepts", [])
        }

    def _build_heuristic_followup(
        self,
        original_question: str,
        candidate_answer: str,
        topic_name: str,
        missed_keywords: List[str]
    ) -> str:
        if missed_keywords:
            keywords_str = ", ".join(missed_keywords[:3])
            templates = [
                f"You mentioned some valid points, but how specifically do concepts like {keywords_str} apply in this context for {topic_name}?",
                f"Could you elaborate further on {keywords_str}? How would you design or troubleshoot this scenario in practice?",
                f"That's a starting point, but could you go deeper into {keywords_str} and explain their technical role in {topic_name}?"
            ]
            import random
            return random.choice(templates)
        else:
            return f"That response was quite high-level. Can you provide a concrete example or trade-off analysis regarding {topic_name}?"

    def _call_openai_followup(
        self,
        original_question: str,
        candidate_answer: str,
        topic_name: str,
        missed_keywords: List[str]
    ) -> str:
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.openai_api_key}",
            "Content-Type": "application/json"
        }
        prompt = (
            f"You are a Senior Technical Interviewer assessing candidate answers for {topic_name}.\n"
            f"Original Question: {original_question}\n"
            f"Candidate Answer: {candidate_answer}\n"
            f"Missed Concepts/Keywords: {', '.join(missed_keywords)}\n\n"
            f"Ask a direct, professional follow-up question (1-2 sentences) probing their understanding of the missed concepts."
        )
        payload = {
            "model": "gpt-3.5-turbo",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.5,
            "max_tokens": 100
        }
        response = httpx.post(url, json=payload, headers=headers, timeout=5.0)
        if response.status_code == 200:
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()
        return ""
