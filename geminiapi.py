from google import genai
from google.genai import types
import requests


def get_resume_feedback(job_posting_text, resume_file):
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    client = genai.Client(api_key=GEMINI_API_KEY)

    resume_bytes = resume_file.read()
    resume_file.seek(0)

    # Attach the PDF as a Part object
    pdf_part = types.Part.from_bytes(data=resume_bytes, mime_type="application/pdf")

    prompt = (
        f"Here is an internship description (from the job posting):\n{job_posting_text}\n\n"
        f"Attached is a candidate's resume in PDF format.\n\n"
        "Please provide 3 specific, objective feedback points on how well the resume aligns with the internship. "
        "Be unbiased and focus on technical fit, relevant experience, and suggestions for improvement."
    )

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[pdf_part, prompt],
        config=types.GenerateContentConfig(
            system_instruction="You are an objective, unbiased resume reviewer. Given a job posting and a candidate's resume (PDF), provide 3 clear, actionable, and impartial feedback points focused on technical fit, relevant experience, and areas for improvement."
        )
    )

    return response.text


