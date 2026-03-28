import os
import time
import json
from google import genai
from google.genai import types

def analyze_exam_pdf(pdf_path):
    """Uploads PDF to Gemini, extracts questions, and returns parsed JSON."""
    print("Connecting to Gemini API...")
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set in the environment.")

    client = genai.Client(api_key=api_key)

    # Step 1: Upload the file to Gemini
    print(f"Uploading {os.path.basename(pdf_path)} to Gemini...")
    try:
        uploaded_file = client.files.upload(
            file=pdf_path, 
            config={'display_name': 'Exam Document'}
        )
    except Exception as e:
        print(f"Failed to upload file: {e}")
        return []
    
    # Step 2: Wait for the file to finish processing on Google's end
    print("Waiting for document processing", end="")
    # Check string or enum name depending on SDK return type
    while uploaded_file.state == "PROCESSING" or getattr(uploaded_file.state, "name", "") == "PROCESSING":
        print(".", end="", flush=True)
        time.sleep(2)
        # FIXED: Use the new client object to get the file status
        uploaded_file = client.files.get(name=uploaded_file.name)
    print()

    if uploaded_file.state == "FAILED" or getattr(uploaded_file.state, "name", "") == "FAILED":
        print("Error: Gemini failed to process the document.")
        return []

    # Step 3: Query the model
    print("Analyzing handwriting and generating answers...")
    
    prompt = (
        "You are an AIML expert and teacher. Read this handwritten exam document. "
        "Extract the questions and provide a highly detailed, accurate answer with examples or explanations for each. "
        "Return a JSON object with a single key 'qa_pairs' containing a list of objects. "
        "Each object must have a 'question' key and an 'answer' key. "
        "CRITICAL INSTRUCTION: If you include any math formulas, LaTeX formatting, or special symbols, "
        "you MUST double-escape all backslashes (e.g., use \\\\frac instead of \\frac) to ensure the output is valid JSON."
    )

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            # FIXED: We are now passing your actual 'prompt' variable!
            contents=[uploaded_file, prompt],
            config=types.GenerateContentConfig(
                temperature=0.2,
                response_mime_type="application/json",
            )
        )   
        
        # Step 4: Parse JSON
        raw_text = response.text.strip()
        
        # Safety net: Strip out markdown formatting if Gemini accidentally includes it
        if raw_text.startswith("```json"):
            raw_text = raw_text[7:-3].strip()
        elif raw_text.startswith("```"):
            raw_text = raw_text[3:-3].strip()

        # --- THE BULLETPROOF FIX ---
        # 1. Double up every single backslash so LaTeX (like \frac) becomes valid JSON (\\frac)
        raw_text = raw_text.replace('\\', '\\\\') 
        # 2. Fix the structural JSON quotes that we accidentally broke in step 1
        raw_text = raw_text.replace('\\\\"', '\\"') 
        # 3. Fix the JSON newlines that we accidentally broke in step 1
        raw_text = raw_text.replace('\\\\n', '\\n')
        # ---------------------------

        parsed_data = json.loads(raw_text)
        print("Successfully extracted and answered questions.")
        qa_pairs = parsed_data.get("qa_pairs", [])

    # Step 5: Clean up by deleting the file from Google's servers
    finally:
        print("Cleaning up: Deleting file from Gemini servers...")
        try:
            client.files.delete(name=uploaded_file.name)
        except Exception as e:
            pass # Failsafe if the file is already gone

    return qa_pairs