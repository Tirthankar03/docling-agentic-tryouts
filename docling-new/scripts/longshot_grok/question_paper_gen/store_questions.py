from supabase import Client
import logging

_log = logging.getLogger(__name__)

def store_questions(supabase: Client, questions_data: List[dict], default_difficulty: str = "Medium"):
    """Store questions in Question_Set table."""
    for item in questions_data:
        question_entry = {
            "question": item["question"],
            "expanded_syllabus_id": item["expanded_syllabus_id"],
            "difficulty": default_difficulty,  # TODO: Estimate with LLM if needed
            "is_pyq": False,  # TODO: Detect PYQ status
            "when_pyq": None,
            "src": "Question Bank Upload",
            "embedding": item["embedding"]
        }
        try:
            supabase.table("Question_Set").insert(question_entry).execute()
            _log.info(f"Stored question: {item['question'][:50]}...")
        except Exception as e:
            _log.error(f"Failed to store question: {str(e)}")