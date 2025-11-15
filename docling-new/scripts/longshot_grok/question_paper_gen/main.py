from fastapi import FastAPI, UploadFile, HTTPException
from supabase import create_client, Client
import tempfile
import os
from extract_questions import extract_questions
from vector_search import VectorSearch
from store_questions import store_questions

app = FastAPI()

# Initialize Supabase and VectorSearch
SUPABASE_URL = "your-supabase-url"
SUPABASE_KEY = "your-supabase-key"
OPENAI_API_KEY = "your-openai-api-key"
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
vector_search = VectorSearch(SUPABASE_URL, SUPABASE_KEY, OPENAI_API_KEY)

@app.post("/upload-question-bank/")
async def upload_question_bank(file: UploadFile):
    try:
        # Validate PDF
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Please upload a PDF file.")

        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
            pdf_content = await file.read()
            temp_file.write(pdf_content)
            temp_file_path = temp_file.name

        # Extract questions
        questions = extract_questions(temp_file_path)

        # Process questions and assign subtopics
        question_data = vector_search.process_questions(questions)

        # Store in Question_Set
        store_questions(supabase, question_data)

        # Clean up
        os.unlink(temp_file_path)

        return {
            "status": "success",
            "message": f"Processed {len(question_data)} questions",
            "questions_added": [q["question"][:50] + "..." for q in question_data]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing question bank: {str(e)}")