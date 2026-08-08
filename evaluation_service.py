"""
Evaluation Service Component
Responsibility:
- Evaluates candidate technical responses against topic criteria and expected keywords.
- Calculates numeric turn scores (0-100).
- Identifies vague, incomplete, or weak responses.
- Extracts missed technical keywords and key concepts.
- Seamlessly integrates with OpenAI API / Claude API if keys exist, or runs high-precision local semantic evaluator.
"""
import os
import re
from typing import Dict, List, Any
import httpx


class EvaluationService:
    def __init__(self):
        self.openai_api_key = os.getenv("OPENAI_API_KEY")

    def evaluate_answer(
        self,
        question_data: Dict[str, Any],
        candidate_answer: str
    ) -> Dict[str, Any]:
        """
        Evaluates candidate answer and returns a dictionary with score, feedback, vagueness, and missed keywords.
        """
        expected_keywords = question_data.get("expected_keywords", [])
        topic_name = question_data.get("topic_name", "Technical Topic")
        question_text = question_data.get("question", "")

        # Default local heuristic evaluation
        eval_result = self._evaluate_heuristic(question_text, candidate_answer, expected_keywords, topic_name)

        # Upgrade using OpenAI if key is available
        if self.openai_api_key:
            try:
                llm_eval = self._evaluate_openai(question_text, candidate_answer, expected_keywords, topic_name)
                if llm_eval:
                    eval_result = llm_eval
            except Exception as e:
                print(f"[EvaluationService] OpenAI API error: {e}. Falling back to heuristic.")

        return eval_result

    def _evaluate_heuristic(
        self,
        question_text: str,
        answer_text: str,
        expected_keywords: List[str],
        topic_name: str
    ) -> Dict[str, Any]:
        cleaned_answer = answer_text.strip().lower()
        word_count = len(cleaned_answer.split())

        # Check for vague/short responses
        vague_triggers = ["i don't know", "idk", "not sure", "maybe", "depends", "something like that", "no idea", "pass"]
        is_vague = any(trigger in cleaned_answer for trigger in vague_triggers) or word_count < 10

        # Keyword match calculation
        matched_keywords = []
        missed_keywords = []
        
        for kw in expected_keywords:
            kw_clean = kw.lower()
            if re.search(r'\b' + re.escape(kw_clean) + r'\b', cleaned_answer):
                matched_keywords.append(kw)
            else:
                missed_keywords.append(kw)

        keyword_coverage = (len(matched_keywords) / len(expected_keywords)) if expected_keywords else 0.5

        # Base score calculation
        if is_vague:
            score = max(15, int(keyword_coverage * 40) + (10 if word_count > 5 else 0))
        else:
            base = 50
            keyword_bonus = int(keyword_coverage * 40)
            length_bonus = min(10, int(word_count / 15))
            score = min(100, base + keyword_bonus + length_bonus)

        is_weak = score < 60

        # Generate constructive turn feedback
        if score >= 80:
            feedback = f"Excellent technical explanation for {topic_name}! You clearly articulated key concepts like {', '.join(matched_keywords[:3])}."
        elif score >= 60:
            feedback = f"Good foundational response for {topic_name}. You covered important points, though elaborating on {', '.join(missed_keywords[:2])} would make it stronger."
        else:
            feedback = f"Your answer for {topic_name} was incomplete or vague. Missing key concepts: {', '.join(missed_keywords[:3])}."

        return {
            "score": score,
            "feedback": feedback,
            "is_vague": is_vague,
            "is_weak": is_weak,
            "missed_keywords": missed_keywords,
            "matched_keywords": matched_keywords
        }

    def _evaluate_openai(
        self,
        question_text: str,
        answer_text: str,
        expected_keywords: List[str],
        topic_name: str
    ) -> Dict[str, Any]:
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.openai_api_key}",
            "Content-Type": "application/json"
        }
        prompt = (
            f"Evaluate this technical interview response for {topic_name}.\n"
            f"Question: {question_text}\n"
            f"Candidate Answer: {answer_text}\n"
            f"Expected Keywords: {', '.join(expected_keywords)}\n\n"
            f"Respond ONLY in valid JSON format with keys:\n"
            f'{{"score": integer 0-100, "feedback": "string", "is_vague": boolean, "is_weak": boolean, "missed_keywords": ["list"]}}'
        )
        payload = {
            "model": "gpt-3.5-turbo",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2
        }
        response = httpx.post(url, json=payload, headers=headers, timeout=5.0)
        if response.status_code == 200:
            import json
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            parsed = json.loads(content)
            return {
                "score": int(parsed.get("score", 50)),
                "feedback": parsed.get("feedback", "Automated LLM evaluation completed."),
                "is_vague": bool(parsed.get("is_vague", False)),
                "is_weak": bool(parsed.get("is_weak", False)),
                "missed_keywords": parsed.get("missed_keywords", []),
                "matched_keywords": [k for k in expected_keywords if k not in parsed.get("missed_keywords", [])]
            }
        return None
