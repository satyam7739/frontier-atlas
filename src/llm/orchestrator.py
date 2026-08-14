from __future__ import annotations

import logging
from typing import Any, Awaitable, Callable


logger = logging.getLogger(__name__)

ProviderFunction = Callable[
    [str],
    Awaitable[Any],
]
class LLMRequestError(Exception):
    """
    Raised when an LLM provider request fails.
    """

    def __init__(
        self,
        message: str,
        status_code: int | None = None,
    ):
        super().__init__(message)
        self.status_code = status_code

async def run_with_fallback(
    prompt: str,
    providers: list[
        tuple[str, ProviderFunction]
    ],
) -> dict:
    """
    Try LLM providers in the supplied order.

    Expected order:
        Gemini -> Groq -> DeepSeek

    Provider-specific retry/backoff should be
    handled by the provider/retry layer.

    If a provider ultimately fails, continue
    to the next provider.
    """

    if not prompt or not prompt.strip():
        return {
            "success": False,
            "provider": None,
            "data": None,
            "errors": [
                {
                    "provider": None,
                    "status_code": None,
                    "error": "Prompt is empty",
                }
            ],
        }

    if not providers:
        return {
            "success": False,
            "provider": None,
            "data": None,
            "errors": [
                {
                    "provider": None,
                    "status_code": None,
                    "error": "No LLM providers configured",
                }
            ],
        }

    errors: list[dict] = []

    for provider_name, provider_function in providers:

        logger.info(
            "Trying LLM provider: %s",
            provider_name,
        )

        try:

            result = await provider_function(
                prompt
            )

            if result is None:
                raise RuntimeError(
                    f"{provider_name} returned no data"
                )

            logger.info(
                "LLM provider succeeded: %s",
                provider_name,
            )

            return {
                "success": True,
                "provider": provider_name,
                "data": result,
                "errors": errors,
            }

        except Exception as error:

            status_code = getattr(
                error,
                "status_code",
                None,
            )

            if status_code is None:
                status_code = getattr(
                    error,
                    "status",
                    None,
                )

            error_message = str(error).strip()

            if not error_message:
                error_message = (
                    error.__class__.__name__
                )

            logger.warning(
                "LLM provider failed: "
                "%s | status=%s | error=%s",
                provider_name,
                status_code,
                error_message,
            )

            errors.append(
                {
                    "provider": provider_name,
                    "status_code": status_code,
                    "error": error_message,
                }
            )

    logger.error(
        "All LLM providers failed"
    )

    return {
        "success": False,
        "provider": None,
        "data": None,
        "errors": errors,
    }