import os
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
            "Configure it in Streamlit Secrets."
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

Give clear and professional answers.

RESUME:
{resume_text}
"""

    # Primary model and backup model
    models = [
        "gemini-3.8-flash",
        "gemini-3.5-flash-lite"
    ]

    errors = []

    for model in models:

        try:

            response = client.models.generate_content(
                model=model,
                contents=prompt
            )

            if response and response.text:
                return response.text

            errors.append(
                f"{model}: Empty response"
            )

        except Exception as e:

            errors.append(
                f"{model}: {str(e)}"
            )

            error_code = getattr(e, "code", None)

            error_text = str(e).lower()

            # Try backup model for quota or temporary server errors
            if (
                error_code in [429, 500, 502, 503, 504]
                or any(
                    code in error_text
                    for code in [
                        "429",
                        "500",
                        "502",
                        "503",
                        "504"
                    ]
                )
            ):
                continue

            raise RuntimeError(
                f"Gemini API error: {str(e)}"
            ) from e

    raise RuntimeError(
        "Both Gemini models failed. "
        "Please check your API quota and try again.\n"
        + "\n".join(errors)
    )

    # Backward compatibility for other project modules
client = get_gemini_client()