import os
import json

from dotenv import load_dotenv
from google import genai

from src.llm.orchestrator import LLMRequestError
from src.utils.retry import retry_request


load_dotenv()


API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is missing from .env"
    )


client = genai.Client(
    api_key=API_KEY
)


MODEL_NAME = "gemini-3.6-flash"


async def generate_with_gemini(
    prompt: str,
):
    """
    Generate a normal text response from Gemini.
    """

    async def make_request():
        return await client.aio.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )

    try:

        response = await retry_request(
            make_request,
            max_attempts=5,
        )

        if not response.text:
            raise LLMRequestError(
                "Gemini returned an empty response"
            )

        return response.text.strip()

    except LLMRequestError:
        raise

    except Exception as error:

        status_code = getattr(
            error,
            "status_code",
            None,
        )

        response_object = getattr(
            error,
            "response",
            None,
        )

        if status_code is None:
            status_code = getattr(
                response_object,
                "status_code",
                None,
            )

        raise LLMRequestError(
            str(error),
            status_code=status_code,
        ) from error


async def generate_structured_with_gemini(
    content: str,
):
    """
    Generate structured JSON from Gemini.
    """

    prompt = f"""
You are a data extraction system.

Extract information ONLY from the supplied content.

Do not invent, guess, or add information that
is not present in the source.

Return ONLY valid JSON.

Required JSON format:

{{
    "title": "string",
    "description": "string",
    "sourceUrl": "string"
}}

If a field cannot be found in the source,
use null.

SOURCE CONTENT:
{content}
"""

    async def make_request():
        return await client.aio.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )

    try:

        response = await retry_request(
            make_request,
            max_attempts=5,
        )

        if not response.text:
            raise LLMRequestError(
                "Gemini returned an empty response"
            )

        text = response.text.strip()

        # Remove markdown code fences.
        if text.startswith("```json"):
            text = text[7:]

        elif text.startswith("```"):
            text = text[3:]

        if text.endswith("```"):
            text = text[:-3]

        text = text.strip()

        try:

            return json.loads(text)

        except json.JSONDecodeError as error:

            raise LLMRequestError(
                f"Gemini returned invalid JSON: {error}"
            ) from error

    except LLMRequestError:
        raise

    except Exception as error:

        status_code = getattr(
            error,
            "status_code",
            None,
        )

        response_object = getattr(
            error,
            "response",
            None,
        )

        if status_code is None:
            status_code = getattr(
                response_object,
                "status_code",
                None,
            )

        raise LLMRequestError(
            str(error),
            status_code=status_code,
        ) from error