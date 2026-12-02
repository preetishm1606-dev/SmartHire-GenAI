import os
import time
import streamlit as st

from dotenv import load_dotenv
from google import genai

load_dotenv()


def get_gemini_client():

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        try:
            api_key = st.secrets.get("GEMINI_API_KEY")
        except Exception:
            api_key = None

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing. "
            "Please configure it in Streamlit Secrets."
        )

    return genai.Client(api_key=api_key)


def analyze_resume(resume_text):

    if not resume_text or not resume_text.strip():
        raise ValueError("Resume text is empty.")

    client = get_gemini_client()

    prompt = f"""
You are an expert AI Resume Analyzer for SmartHire GenAI.

Analyze the following resume carefully.

Extract ONLY information actually present in the resume.
Never invent qualifications, skills or experience.

Use these headings:

## 1. Skills
## 2. Education
## 3. Work Experience
## 4. Projects
## 5. Certifications
## 6. Overall Resume Summary
## 7. Strengths
## 8. Areas for Improvement

Give clear, structured and professional answers.

RESUME:
{resume_text}
"""

    # Primary model followed by fallback model
    models = [
        "gemini-3.8-flash",
        "gemini-3.6-flash"
    ]

    last_error = None

    for model in models:

        for attempt in range(2):

            try:

                response = client.models.generate_content(
                    model=model,
                    contents=prompt
                )

                if response and response.text:
                    return response.text

                raise RuntimeError(
                    "Gemini returned an empty response."
                )

            except Exception as e:

                last_error = e

                error_code = getattr(e, "code", None)

                temporary_error = (
                    error_code in [429, 500, 502, 503, 504]
                    or any(
                        str(code) in str(e)
                        for code in [429, 500, 502, 503, 504]
                    )
                )

                if not temporary_error:
                    raise

                # Wait before retrying
                if attempt == 0:
                    time.sleep(3)

    raise RuntimeError(
        "Gemini models are temporarily unavailable. "
        "Please try again in a few minutes. "
        f"Last error: {last_error}"
    )