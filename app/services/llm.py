"""Language model access. Only this module knows which provider is used."""

from typing import Any, Protocol, TypeVar

import groq
import httpx
from pydantic import BaseModel, ValidationError

from app.config import Settings

TIMEOUT_SECONDS = 60
MAX_RETRIES = 4  # the Groq library waits as long as the server asks, up to a minute
MAX_REPLY_TOKENS = 2500  # includes the model's hidden reasoning

# Groq does not list these JSON Schema rules as supported, so they are left out of
# the request. The reply is still checked against them afterwards.
UNSUPPORTED_RULES = {"minLength", "maxLength", "minimum", "maximum"}

ModelT = TypeVar("ModelT", bound=BaseModel)


class LLMError(Exception):
    """One request failed. Other requests may still work."""


class LLMUnavailableError(LLMError):
    """No request will work for now, such as after reaching the daily limit."""


class LLM(Protocol):
    """What the app needs from a language model provider."""

    def complete(self, system: str, user: str, reply_type: type[ModelT]) -> ModelT:
        """Return the model's reply as a validated reply_type."""


class GroqLLM:
    """Language model hosted by Groq."""

    def __init__(
        self,
        api_key: str,
        model: str,
        max_retries: int = MAX_RETRIES,
        http_client: httpx.Client | None = None,
    ) -> None:
        self._model = model
        self._client = groq.Groq(
            api_key=api_key,
            timeout=TIMEOUT_SECONDS,
            max_retries=max_retries,
            http_client=http_client,
        )

    def complete(self, system: str, user: str, reply_type: type[ModelT]) -> ModelT:
        """Return the model's reply as a validated reply_type."""
        reply = self._request(system, user, reply_type)
        try:
            return reply_type.model_validate_json(reply)
        except ValidationError as error:
            raise LLMError("The model's reply was incomplete or invalid") from error

    def _request(self, system: str, user: str, reply_type: type[BaseModel]) -> str:
        try:
            completion = self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": reply_type.__name__,
                        "strict": True,
                        "schema": _strict_schema(reply_type.model_json_schema()),
                    },
                },
                reasoning_effort="low",
                temperature=0,
                max_completion_tokens=MAX_REPLY_TOKENS,
            )
        except groq.RateLimitError as error:
            raise LLMUnavailableError("Groq's rate limit was reached, try again later") from error
        except (groq.AuthenticationError, groq.PermissionDeniedError) as error:
            raise LLMUnavailableError("Groq rejected the request, check GROQ_API_KEY") from error
        except groq.NotFoundError as error:
            raise LLMUnavailableError(
                f"Groq has no model named {self._model}, check GROQ_MODEL"
            ) from error
        except groq.APIConnectionError as error:
            raise LLMUnavailableError("Could not connect to Groq") from error
        except groq.APIStatusError as error:
            raise LLMError(f"Groq returned HTTP {error.status_code}") from error
        return completion.choices[0].message.content or ""


def create_llm(settings: Settings) -> LLM:
    """Return the configured language model."""
    api_key = settings.groq_api_key.get_secret_value()
    if not api_key:
        raise LLMUnavailableError("GROQ_API_KEY is not set, add it to .env")
    return GroqLLM(api_key, settings.groq_model)


def _strict_schema(node: Any) -> Any:
    """Return a copy of a JSON Schema without the rules strict mode may reject."""
    if isinstance(node, dict):
        return {
            key: _strict_schema(value)
            for key, value in node.items()
            if key not in UNSUPPORTED_RULES
        }
    if isinstance(node, list):
        return [_strict_schema(item) for item in node]
    return node
