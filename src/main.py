import os
from dotenv import load_dotenv
from llm_client import analyze_exam_pdf
from doc_generator import create_word_doc

# Load environment variables
load_dotenv()

def main():
    # Define file paths
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_pdf_path = os.path.join(base_dir, "data", "input.pdf")
    output_docx_path = os.path.join(base_dir, "data", "output", "solved_exam.docx")

    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_docx_path), exist_ok=True)

    if not os.path.exists(input_pdf_path):
        print(f"Error: Could not find {input_pdf_path}. Please place your PDF there.")
        return

    # Step 1: Send PDF directly to Gemini and get JSON back
    qa_pairs = analyze_exam_pdf(input_pdf_path)
    if not qa_pairs:
        print("Workflow stopped: No data extracted.")
        return

    # Step 2: Generate the Word Document
    create_word_doc(qa_pairs, output_docx_path)
    print("\nWorkflow complete! Check the data/output folder for your file.")

if __name__ == "__main__":
    main()