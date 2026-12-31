"""Tests for language model access. No real requests are made."""

import json

import httpx
import pytest
from pydantic import Field

from app.config import Settings
from app.schemas.common import StrictModel
from app.services.llm import GroqLLM, LLMError, LLMUnavailableError, create_llm


class Rating(StrictModel):
    score: int = Field(ge=0, le=10)


def make_llm(status=200, content='{"score": 7}', requests=None):
    """Return a GroqLLM whose server always gives the same answer."""

    def handler(request):
        if requests is not None:
            requests.append(json.loads(request.content))
        if status != 200:
            return httpx.Response(status, json={"error": {"message": "private detail"}})
        message = {"role": "assistant", "content": content}
        choice = {"index": 0, "finish_reason": "stop", "message": message}
        body = {"id": "1", "object": "chat.completion", "created": 0, "model": "test-model"}
        return httpx.Response(200, json=body | {"choices": [choice]})

    client = httpx.Client(transport=httpx.MockTransport(handler))
    return GroqLLM("test-key", "test-model", max_retries=0, http_client=client)


def test_reply_is_returned_as_the_requested_type():
    assert make_llm().complete("system", "user", Rating) == Rating(score=7)


def test_request_uses_strict_mode_without_unsupported_rules():
    requests = []
    make_llm(requests=requests).complete("Be fair", "Rate this", Rating)
    request = requests[0]
    assert request["model"] == "test-model"
    assert [message["content"] for message in request["messages"]] == ["Be fair", "Rate this"]
    schema = request["response_format"]["json_schema"]
    assert schema["strict"] is True
    assert schema["schema"]["additionalProperties"] is False
    assert schema["schema"]["properties"]["score"] == {"title": "Score", "type": "integer"}


@pytest.mark.parametrize("content", [None, "", '{"score": ', '{"score": 11}'])
def test_unusable_reply_is_an_error(content):
    with pytest.raises(LLMError, match="incomplete or invalid"):
        make_llm(content=content).complete("system", "user", Rating)


def test_missing_key_is_explained():
    with pytest.raises(LLMUnavailableError, match="GROQ_API_KEY is not set"):
        create_llm(Settings(_env_file=None, groq_api_key=""))


def test_create_llm_with_a_key():
    assert isinstance(create_llm(Settings(_env_file=None, groq_api_key="test-key")), GroqLLM)
