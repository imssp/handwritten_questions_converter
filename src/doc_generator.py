from docx import Document

def create_word_doc(qa_pairs, output_path):
    """Generates a formatted Word document from the Q&A pairs."""
    if not qa_pairs:
        print("No data to write to document.")
        return

    print(f"Generating Word document at {output_path}...")
    doc = Document()
    doc.add_heading('Exam Solutions', 0)

    for i, pair in enumerate(qa_pairs):
        question = pair.get('question', 'Unknown Question')
        answer = pair.get('answer', 'No answer generated.')

        # Add Question as Heading 1
        doc.add_heading(f"Q{i + 1}: {question}", level=1)
        
        # Add Answer as standard paragraph
        doc.add_paragraph(answer)

    doc.save(output_path)
    print("Document successfully created!")