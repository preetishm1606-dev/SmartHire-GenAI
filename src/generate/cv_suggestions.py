from src.generation.gemini_client import get_gemini_client

from src.generate.prompts import CV_IMPROVEMENT_PROMPT


def generate_cv_suggestions(resume_text, job):

    if not resume_text or not resume_text.strip():
        raise ValueError("Resume text is empty.")

    prompt = CV_IMPROVEMENT_PROMPT.format(
        job_title=job["job_title"],
        job_skills=job["skills"],
        job_description=job["description"],
        resume_text=resume_text
    )

    client = get_gemini_client()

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

            errors.append(f"{model}: Empty response")

        except Exception as e:
            errors.append(f"{model}: {str(e)}")

            error_code = getattr(e, "code", None)
            error_text = str(e).lower()

            temporary_error = (
                error_code in [429, 500, 502, 503, 504]
                or any(
                    code in error_text
                    for code in ["429", "500", "502", "503", "504"]
                )
            )

            if not temporary_error:
                raise

    raise RuntimeError(
        "CV suggestions could not be generated. "
        + "\n".join(errors)
    )