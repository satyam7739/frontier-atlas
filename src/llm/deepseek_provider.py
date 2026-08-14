import os
import json

from dotenv import load_dotenv
from openai import AsyncOpenAI

from src.llm.orchestrator import LLMRequestError
from src.utils.retry import retry_request


load_dotenv()


API_KEY = os.getenv("DEEPSEEK_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "DEEPSEEK_API_KEY is missing from .env"
    )


client = AsyncOpenAI(
    api_key=API_KEY,
    base_url="https://api.deepseek.com",
)


MODEL_NAME = "deepseek-chat"


async def generate_structured_with_deepseek(
    content: str,
):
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
        return await client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            temperature=0,
        )

    try:

        response = await retry_request(
            make_request,
            max_attempts=5,
        )

        if not response.choices:
            raise LLMRequestError(
                "DeepSeek returned no choices"
            )

        message = response.choices[0].message

        if not message.content:
            raise LLMRequestError(
                "DeepSeek returned empty response"
            )

        text = message.content.strip()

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
                f"DeepSeek returned invalid JSON: {error}"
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