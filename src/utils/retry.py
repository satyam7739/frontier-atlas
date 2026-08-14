from __future__ import annotations

import asyncio
import logging
import random
from typing import Awaitable, Callable, TypeVar


T = TypeVar("T")

logger = logging.getLogger(__name__)


# ============================================================
# RETRY POLICY
# ============================================================

RETRYABLE_STATUS_CODES = {
    429,  # Rate limited
    502,  # Bad gateway
    503,  # Service unavailable
    504,  # Gateway timeout
}

# These errors should NOT be retried.
#
# 413 is especially important:
# Payload Too Large / context limit.
#
# The orchestration layer must handle 413 by
# reducing/chunking the request rather than repeatedly
# sending the same oversized payload.


# ============================================================
# EXCEPTIONS
# ============================================================

class RetryExhaustedError(Exception):
    """
    Raised when all retry attempts are exhausted.
    """

    def __init__(
        self,
        last_error: Exception,
        attempts: int,
    ):

        self.last_error = last_error
        self.attempts = attempts

        super().__init__(
            f"Request failed after "
            f"{attempts} attempts: "
            f"{last_error}"
        )


# ============================================================
# STATUS CODE EXTRACTION
# ============================================================

def get_status_code(
    error: Exception,
) -> int | None:

    # ----------------------------------------
    # Direct status_code
    # ----------------------------------------

    status_code = getattr(
        error,
        "status_code",
        None,
    )

    if isinstance(
        status_code,
        int,
    ):

        return status_code

    # ----------------------------------------
    # HTTP response object
    # ----------------------------------------

    response = getattr(
        error,
        "response",
        None,
    )

    if response is not None:

        response_status = getattr(
            response,
            "status_code",
            None,
        )

        if isinstance(
            response_status,
            int,
        ):

            return response_status

    return None


# ============================================================
# RETRY CLASSIFICATION
# ============================================================

def is_retryable_error(
    error: Exception,
) -> bool:

    status_code = get_status_code(
        error
    )

    # ----------------------------------------
    # HTTP errors
    # ----------------------------------------

    if status_code is not None:

        return (
            status_code
            in RETRYABLE_STATUS_CODES
        )

    # ----------------------------------------
    # Network / timeout errors
    # ----------------------------------------

    return isinstance(
        error,
        (
            TimeoutError,
            asyncio.TimeoutError,
            ConnectionError,
        ),
    )


# ============================================================
# RETRY-AFTER
# ============================================================

def get_retry_after(
    error: Exception,
) -> float | None:

    response = getattr(
        error,
        "response",
        None,
    )

    if response is None:
        return None

    headers = getattr(
        response,
        "headers",
        None,
    )

    if not headers:
        return None

    value = headers.get(
        "Retry-After"
    )

    if value is None:
        return None

    try:

        delay = float(
            value
        )

    except (
        TypeError,
        ValueError,
    ):

        return None

    if delay < 0:
        return None

    return delay


# ============================================================
# EXPONENTIAL BACKOFF + JITTER
# ============================================================

def calculate_delay(
    attempt: int,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
) -> float:

    if attempt < 1:
        attempt = 1

    exponential_delay = min(
        base_delay
        * (
            2
            ** (
                attempt - 1
            )
        ),
        max_delay,
    )

    # Full jitter.
    #
    # Example:
    #
    # attempt 1 -> random 0-1s
    # attempt 2 -> random 0-2s
    # attempt 3 -> random 0-4s
    # attempt 4 -> random 0-8s
    #

    return random.uniform(
        0,
        exponential_delay,
    )


# ============================================================
# RETRY REQUEST
# ============================================================

async def retry_request(
    request: Callable[
        [],
        Awaitable[T],
    ],
    max_attempts: int = 5,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
) -> T:

    if max_attempts < 1:

        raise ValueError(
            "max_attempts must be >= 1"
        )

    last_error: Exception | None = None

    for attempt in range(
        1,
        max_attempts + 1,
    ):

        try:

            return await request()

        except Exception as error:

            last_error = error

            status_code = (
                get_status_code(
                    error
                )
            )

            # =================================================
            # 413 MUST NOT BE RETRIED
            #
            # The caller should chunk/reduce the payload.
            # =================================================

            if status_code == 413:

                logger.warning(
                    "HTTP 413 received. "
                    "Payload/context too large. "
                    "Skipping retry."
                )

                raise

            # =================================================
            # Permanent error
            # =================================================

            if not is_retryable_error(
                error
            ):

                logger.warning(
                    "Non-retryable error: "
                    "%s | status=%s",
                    type(error).__name__,
                    status_code,
                )

                raise

            # =================================================
            # Attempts exhausted
            # =================================================

            if attempt >= max_attempts:

                logger.error(
                    "Retry attempts exhausted: "
                    "attempts=%s | status=%s | error=%s",
                    max_attempts,
                    status_code,
                    error,
                )

                break

            # =================================================
            # Respect Retry-After when available
            # =================================================

            retry_after = (
                get_retry_after(
                    error
                )
            )

            if retry_after is not None:

                delay = min(
                    retry_after,
                    max_delay,
                )

            else:

                delay = calculate_delay(
                    attempt=attempt,
                    base_delay=base_delay,
                    max_delay=max_delay,
                )

            # =================================================
            # Logging
            # =================================================

            logger.warning(
                "Retrying request | "
                "attempt=%s/%s | "
                "status=%s | "
                "delay=%.2fs | "
                "error=%s",
                attempt,
                max_attempts,
                status_code,
                delay,
                error,
            )

            await asyncio.sleep(
                delay
            )

    # ========================================================
    # Final failure
    # ========================================================

    if last_error is None:

        raise RuntimeError(
            "Retry failed without an error"
        )

    raise RetryExhaustedError(
        last_error=last_error,
        attempts=max_attempts,
    )