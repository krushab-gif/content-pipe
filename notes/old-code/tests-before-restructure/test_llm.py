"""The model layer: per-model request shapes (Haiku), per-stage models, cost by model, and retries."""

import asyncio
from types import SimpleNamespace

import anthropic
import httpx
import pytest

from app.config import Settings
from app.pipeline.llm import AnthropicLLM, LLMError, output_config, usage_cost, web_tools


def test_haiku_gets_basic_web_tools_and_no_effort():
    assert [t["type"] for t in web_tools("claude-haiku-4-5")] == ["web_search_20250305", "web_fetch_20250910"]
    assert [t["type"] for t in web_tools("claude-sonnet-5-5")] == ["web_search_20260209", "web_fetch_20260209"]
    assert output_config("claude-haiku-4-5", "high") is None
    assert output_config("claude-haiku-4-5", "high", {"type": "json_schema"}) == {"format": {"type": "json_schema"}}
    assert output_config("claude-sonnet-5-5", "high") == {"effort": "high"}


def test_cost_uses_each_stages_own_model():
    usage = {"research": {"input": 1_000_000, "output": 0, "model": "claude-haiku-4-5"},
             "demo-step": {"input": 1_000_000, "output": 0, "model": "claude-sonnet-5-5"}}
    assert usage_cost("claude-haiku-4-5", usage) == pytest.approx(1.00 + 2.00)


class FakeMessages:
    def __init__(self, outcomes):
        self.outcomes, self.calls = list(outcomes), []

    async def create(self, **kwargs):
        self.calls.append(kwargs)
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def ok_response():
    return SimpleNamespace(stop_reason="end_turn", content=[], usage=SimpleNamespace(
        input_tokens=10, output_tokens=5, cache_read_input_tokens=0, cache_creation_input_tokens=0))


def llm_with(outcomes, **settings):
    sleeps, events = [], []

    async def sleep(seconds):
        sleeps.append(seconds)

    llm = AnthropicLLM(Settings(anthropic_api_key="k", **settings), lambda m, **k: events.append(m), sleep=sleep)
    llm.client = SimpleNamespace(messages=FakeMessages(outcomes))
    return llm, sleeps, events


def connection_error():
    return anthropic.APIConnectionError(request=httpx.Request("POST", "https://api.anthropic.com/v1/messages"))


def test_network_blip_is_retried_not_fatal():
    llm, sleeps, events = llm_with([connection_error(), connection_error(), ok_response()])
    step = asyncio.run(llm.step(system="s", messages=[{"role": "user", "content": "x"}], tools=[]))
    assert step.stop_reason == "end_turn" and sleeps == [5, 20]
    assert any("unreachable; retrying" in e for e in events)


def test_persistent_outage_fails_with_a_clear_message():
    llm, sleeps, _ = llm_with([connection_error()] * 5)
    with pytest.raises(LLMError, match="after several minutes of retries"):
        asyncio.run(llm.step(system="s", messages=[{"role": "user", "content": "x"}], tools=[]))
    assert sleeps == [5, 20, 45, 90]


def test_bad_request_is_not_retried():
    bad = anthropic.BadRequestError("bad", response=httpx.Response(400, request=httpx.Request("POST", "https://x")), body=None)
    llm, sleeps, _ = llm_with([bad])
    with pytest.raises(LLMError, match="rejected the request"):
        asyncio.run(llm.step(system="s", messages=[{"role": "user", "content": "x"}], tools=[]))
    assert sleeps == []


def test_per_stage_models_and_haiku_request_shape():
    llm, _, _ = llm_with([ok_response()], model="claude-haiku-4-5", model_demo="claude-sonnet-5-5")
    asyncio.run(llm.step(system="s", messages=[{"role": "user", "content": "x"}], tools=[]))
    call = llm.client.messages.calls[0]
    assert call["model"] == "claude-sonnet-5-5" and call["output_config"] == {"effort": "medium"}
    assert llm.research_model == "claude-haiku-4-5" and llm.usage["demo-step"]["model"] == "claude-sonnet-5-5"

    llm, _, _ = llm_with([ok_response()], model="claude-haiku-4-5")
    asyncio.run(llm.step(system="s", messages=[{"role": "user", "content": "x"}], tools=[]))
    assert "output_config" not in llm.client.messages.calls[0]  # Haiku rejects effort



def test_research_that_ends_without_text_is_asked_for_the_write_up():
    def response(blocks, stop="end_turn"):
        return SimpleNamespace(stop_reason=stop, content=blocks, usage=SimpleNamespace(
            input_tokens=10, output_tokens=5, cache_read_input_tokens=0, cache_creation_input_tokens=0))

    tool_only = response([SimpleNamespace(type="server_tool_use", name="web_search")])
    write_up = response([SimpleNamespace(type="text", text="## Question\nReport with https://gov.example/rule", citations=None)])
    llm, _, events = llm_with([tool_only, write_up])
    result = asyncio.run(llm.research(system="s", user="u"))
    assert "Report with" in result.text
    second = llm.client.messages.calls[1]
    assert second["tool_choice"] == {"type": "none"} and second["messages"][-1]["content"].startswith("You have finished searching")
    assert any("without a written report" in e for e in events)



def test_stream_cut_off_mid_body_is_retried():
    """Seen 2026-10-16: RemoteProtocolError 'peer closed connection without sending complete message body'."""
    dropped = httpx.RemoteProtocolError("peer closed connection without sending complete message body (incomplete chunked read)")
    llm, sleeps, events = llm_with([dropped, ok_response()])
    asyncio.run(llm.step(system="s", messages=[{"role": "user", "content": "x"}], tools=[]))
    assert sleeps == [5] and any("connection dropped; retrying" in e for e in events)
