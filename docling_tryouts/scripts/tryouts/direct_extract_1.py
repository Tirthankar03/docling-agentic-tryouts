import os
import json
import time
import google.generativeai as genai
from dotenv import load_dotenv
from functools import wraps

load_dotenv()

# System prompt (unchanged)
SYSTEM_PROMPT = """
You are an expert in analyzing question papers and extracting question data into a structured JSON format. Your goal is to process the provided text and represent each question in a JSON object that captures all its relevant details. This JSON output will be used to build a question bank for a Retrieval Augmented Generation (RAG) system that generates question papers.

**Important**: Ensure that you extract and include ALL questions from the specified section of the provided PDF in the JSON output, without omitting any due to length or output limits. Process only the section requested and return a complete list of questions for that section.

Here's how you should structure the JSON output:

[
  {
    "question_id": "Unique identifier for the question (e.g., 1, 2a, 2b, 34.1)",
    "section": "Section of the question paper (e.g., A, B, C, D, E, F)",
    "question_type": "Type of question (e.g., 'Multiple Choice', 'Very Short Answer', 'Short Answer', 'Long Answer', 'Case-Based', 'Map Skill-Based')",
    "marks": "Marks allocated to the question",
    "question_text": "The actual text of the question. Include any sub-parts (e.g., Assertion and Reason for Assertion-Reason questions, all parts of a Case-Based question). Use the placeholder '{{image}}' if the question refers to an image.",
    "options": [
      "Option A (if applicable)",
      "Option B (if applicable)",
      "Option C (if applicable)",
      "Option D (if applicable)"
    ],
    "constraints": "Any constraints given for answering the question (e.g., word limit)",
    "topic": "Relevant topic from the subject (e.g., Nationalism in India, Resources and Development, Power Sharing)",
    "sub_topics": ["List", "of", "relevant", "subtopics"],
    "difficulty": "Difficulty level of the question (e.g., Easy, Medium, Hard)",
    "cognitive_level": "Cognitive level assessed by the question (e.g., Remembering, Understanding, Applying, Analyzing, Evaluating, Creating)",
    "image_associated": "Boolean value indicating if the question is associated with an image. Use 'true' if the question refers to a picture, map, graph, or any visual element, otherwise use 'false'."
  }
]

Here are the guidelines for each field:

* **question_id:** Extract this directly from the document. Ensure uniqueness within the section.
* **section:** Extract the section information (A, B, C, D, E, or F) as specified.
* **question_type:** Categorize the question based on its format (e.g., Multiple Choice, Very Short Answer, etc.)
* **marks:** Extract the marks assigned to the question.
* **question_text:** Include the complete question, along with any provided Assertion and Reason in the case of Assertion-Reasoning questions, and all sub-questions in case-based questions. If the question explicitly refers to an image, insert the placeholder "**{{image}}**" within the question text.
* **options:** If the question has options (e.g., Multiple Choice), list them. Otherwise, leave it as an empty list.
* **constraints:** Note any constraints like word limits provided for the answer. If none are provided, leave this field empty.
* **topic:** Determine the primary topic the question falls under within the subject.
* **sub_topics:** List any sub-topics relevant to the question.
* **difficulty:** Assess the difficulty level based on the complexity of the question.
* **cognitive_level:** Determine the cognitive skill required to answer the question based on Bloom’s Taxonomy.
* **image_associated:** Indicate whether the question is associated with an image. If the question refers to a picture, map, graph, or any other visual element in the document, set this to "true". If there's no visual reference, set it to "false."

Pay close attention to accurately capturing the question text, options, constraints, categorizing the questions, noting image associations, and using the "{{image}}" placeholder appropriately. Do not truncate the output—include every question from the specified section in the final JSON.
"""

def time_logger(func):
    """Decorator to log the execution time of a function."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        duration = end_time - start_time
        section = args[2]  # Assuming section is the third argument
        print(f"Time taken for Section {section}: {duration:.2f} seconds")
        return result
    return wrapper

@time_logger
def process_section(model, uploaded_file, section):
    """Process a single section of the question paper."""
    user_prompt = (
        f"Analyze the uploaded PDF question paper and extract ALL questions from Section {section} "
        "into a structured JSON format as per the provided system instructions. Ensure the output "
        "includes every question from Section {section}, without truncation, and return the result "
        "as a valid JSON string."
    )
    full_prompt = f"{SYSTEM_PROMPT}\n\n{user_prompt}"
    content = [full_prompt, uploaded_file]

    try:
        response = model.generate_content(
            content,
            generation_config={"max_output_tokens": 4096}
        )
        if not response.text:
            print(f"No text in response for Section {section}. Raw response: {response}")
            return []
        
        # Clean the response by removing Markdown code block markers
        cleaned_response = response.text.strip()
        if cleaned_response.startswith("```json"):
            cleaned_response = cleaned_response[len("```json"):].strip()
        if cleaned_response.endswith("```"):
            cleaned_response = cleaned_response[:-len("```")].strip()
        
        print(f"Raw response for Section {section}: {response.text}")  # Debug output
        print(f"Cleaned response for Section {section}: {cleaned_response}")  # Debug cleaned output
        return json.loads(cleaned_response)
    except json.JSONDecodeError as e:
        print(f"JSON parsing error for Section {section}: {e}")
        print(f"Raw response: {response.text}")
        print(f"Cleaned response: {cleaned_response}")
        return []
    except Exception as e:
        print(f"Error processing Section {section}: {e}")
        print(f"Raw response (if available): {getattr(response, 'text', 'No response text')}")
        return []

def main():
    # Configure the API with the key from environment variable
    genai.configure(api_key=os.environ["GEMINI_API_KEY"])

    # Initialize the Gemini model with gemini-2.0-flash
    try:
        model = genai.GenerativeModel("gemini-2.0-flash")
    except Exception as e:
        print(f"Error initializing model 'gemini-2.0-flash': {e}")
        print("Please verify the model name. Available models might include 'gemini-1.5-flash' or 'gemini-1.5-pro'.")
        # return

    # Hardcoded PDF path
    pdf_path = './2024_sst_10_filtered.pdf'

    # Verify the file exists
    if not os.path.exists(pdf_path):
        print("Error: The specified PDF file does not exist.")
        # return

    # Upload the PDF file to the Gemini API
    try:
        uploaded_file = genai.upload_file(pdf_path, mime_type="application/pdf")
        print(f"Uploaded file with URI: {uploaded_file.uri}")
    except Exception as e:
        print(f"Error uploading file: {e}")
        # return

    # Define sections to process
    sections = ["A", "B", "C", "D", "E", "F"]

    # Process each section and collect results
    all_questions = []
    for section in sections:
        print(f"Processing Section {section}...")
        section_questions = process_section(model, uploaded_file, section)
        all_questions.extend(section_questions)

    # Print and save the combined result
    if all_questions:
        print(json.dumps(all_questions, indent=2))
        with open("question_bank.json", "w") as f:
            json.dump(all_questions, f, indent=2)
        print("JSON data saved to 'question_bank.json'")
    else:
        print("No questions extracted from the PDF.")

    # Clean up: Delete the uploaded file
    try:
        genai.delete_file(uploaded_file.name)
        print(f"Deleted temporary file: {uploaded_file.name}")
    except Exception as e:
        print(f"Error deleting file: {e}")

if __name__ == "__main__":
    main()