import logging
from typing import List, Tuple
from openai import OpenAI
from supabase import create_client, Client
import numpy as np

_log = logging.getLogger(__name__)

class VectorSearch:
    def __init__(self, supabase_url: str, supabase_key: str, openai_api_key: str):
        self.supabase: Client = create_client(supabase_url, supabase_key)
        self.openai_client = OpenAI(api_key=openai_api_key)
        self.embedding_model = "text-embedding-3-small"

    def generate_embedding(self, text: str) -> List[float]:
        """Generate a 768-dimensional embedding for the text."""
        response = self.openai_client.embeddings.create(
            input=text.strip(),
            model=self.embedding_model,
            dimensions=768
        )
        return response.data[0].embedding

    def find_closest_subtopic(self, question_embedding: List[float]) -> Tuple[str, str]:
        """Perform vector search to find the closest subtopic."""
        # Convert embedding to a format pgvector understands
        embedding_str = str(question_embedding)

        # Query Textbooks table for nearest neighbor
        query = """
        SELECT subtopic_id, content
        FROM Textbooks
        ORDER BY embedding <-> %s::vector
        LIMIT 1
        """
        result = self.supabase.rpc("raw_sql", {"query": query, "params": [embedding_str]}).execute()

        if result.data:
            return result.data[0]["subtopic_id"], result.data[0]["content"]
        else:
            _log.warning("No matching subtopic found")
            return None, None

    def process_questions(self, questions: List[str]) -> List[dict]:
        """Process questions and assign subtopics."""
        results = []
        for question in questions:
            embedding = self.generate_embedding(question)
            subtopic_id, matched_content = self.find_closest_subtopic(embedding)
            if subtopic_id:
                results.append({
                    "question": question,
                    "expanded_syllabus_id": subtopic_id,
                    "embedding": embedding,
                    "matched_content": matched_content
                })
        return results

if __name__ == "__main__":
    # Example usage
    supabase_url = "your-supabase-url"
    supabase_key = "your-supabase-key"
    openai_api_key = "your-openai-api-key"
    vector_search = VectorSearch(supabase_url, supabase_key, openai_api_key)
    questions = ["What is photosynthesis?", "Define osmosis."]
    results = vector_search.process_questions(questions)
    for r in results:
        print(f"Question: {r['question'][:50]}... -> Subtopic ID: {r['expanded_syllabus_id']}")