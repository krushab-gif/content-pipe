"""Anthropic API access for the agent stages.

Two calls cover every stage:
- research(): web search + web fetch (server tools), returns the prose the model wrote.
- structured(): no tools, output constrained to a JSON schema. Used for every hand-off.

No browser, credential or account tool is ever given to a model. Fetched web content is
untrusted; the prompts say so, and nothing here executes model output.
"""

from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass
from typing import Any, Callable, Protocol

import anthropic
import httpx

try:  # anthropic 1.x uses httpx2; a connection dropped mid-stream surfaces as its raw transport error
    import httpx2
    _TRANSPORT_ERRORS: tuple[type[BaseException], ...] = (httpx.TransportError, httpx2.TransportError)
except ImportError:  # anthropic 0.x (local tests) uses httpx
    _TRANSPORT_ERRORS = (httpx.TransportError,)

from ..config import Settings

DEFAULT_MODEL = "claude-sonnet-5-5"
MAX_PAUSE_RESUMES = 6
# A paused turn ends mid tool call: its last server_tool_use has no result yet, because the result arrives at the
# start of the resumed turn. The API accepts that only while the assistant turn is the LAST message. Putting a user
# message after it (the write-up request below) makes it a 400. Merging the paused turn and the resumed one into a
# single assistant turn re-pairs every call with its result, and drops any that is still unmatched.
_TOOL_USE_BLOCKS = {"server_tool_use", "tool_use", "mcp_tool_use"}


def _one_assistant_turn(messages: list[dict[str, Any]], response: Any) -> list[Any]:
    prior = messages[-1]["content"] if messages and messages[-1]["role"] == "assistant" else []
    blocks = list(prior) + list(response.content)
    answered = {getattr(b, "tool_use_id", None) for b in blocks}
    return [b for b in blocks
            if getattr(b, "type", "") not in _TOOL_USE_BLOCKS or getattr(b, "id", None) in answered]


RESEARCH_WRITE_UP = ("You have finished searching. Do not search or fetch again. Write the full research report now, from "
                     "what you have already found, in the format the instructions require: the chosen question, the facts "
                     "with the URL and primary/secondary status for each, and what you could not verify.")
# Transient API failures (network, overload, rate limit) are retried this many extra times, waiting these
# seconds between tries, on top of the SDK's own quick retries. A blip should not cost an article.
RETRY_DELAYS_S = (5, 20, 45, 90)

# $ per million tokens: (input, output, cache read, 5-minute cache write = 1.25x input). List prices; update if they change.
PRICES = {
    "claude-sonnet-5-5": (2.00, 10.00, 0.20, 2.50),
    "claude-opus-5-5": (4.00, 20.00, 0.20, 5.00),
    "claude-haiku-4-5": (1.00, 5.00, 0.10, 1.25),
}


def is_haiku(model: str) -> bool:
    return model.startswith("claude-haiku")


def web_tools(model: str) -> list[dict[str, Any]]:
    """The web search/fetch tools a model accepts. Haiku 4.5 rejects the 20260209 versions (they need programmatic
    tool calling) and has a 200K context, so it gets the basic versions with tighter caps."""
    if is_haiku(model):
        return [
            {"type": "web_search_20250305", "name": "web_search", "max_uses": 12},
            {"type": "web_fetch_20250910", "name": "web_fetch", "max_uses": 6, "max_content_tokens": 15000},
        ]
    return [
        {"type": "web_search_20260209", "name": "web_search", "max_uses": 25},
        {"type": "web_fetch_20260209", "name": "web_fetch", "max_uses": 12, "max_content_tokens": 60000},
    ]


WEB_TOOLS = web_tools(DEFAULT_MODEL)  # kept for callers that import it


def output_config(model: str, effort: str | None = None, fmt: dict[str, Any] | None = None) -> dict[str, Any] | None:
    """Haiku 4.5 rejects the effort parameter (verified 2026-10-16); other current models take it."""
    config: dict[str, Any] = {}
    if effort and not is_haiku(model):
        config["effort"] = effort
    if fmt:
        config["format"] = fmt
    return config or None


def usage_cost(model: str, usage: dict[str, dict[str, Any]]) -> float:
    """Dollar cost of a usage tally ({stage: {input, output, cache_read, cache_write, model?}}) at list prices.
    Each stage is priced at the model it recorded (stages can use different models), else `model`."""
    total = 0.0
    for u in usage.values():
        p_in, p_out, p_read, p_write = PRICES.get(u.get("model") or model, PRICES[DEFAULT_MODEL])
        total += (u.get("input", 0) * p_in + u.get("output", 0) * p_out + u.get("cache_read", 0) * p_read
                  + u.get("cache_write", 0) * p_write) / 1e6
    return total


class LLMError(RuntimeError):
    """A model call failed in a way the operator should see. Never contains the API key."""


@dataclass
class ResearchResult:
    text: str
    urls: list[str]  # every url the model's tools returned or cited (for anti-fabrication checks)


@dataclass
class StepResult:
    content: Any  # the assistant content, to be appended to the history unchanged
    text: str
    tool_uses: list[dict[str, Any]]  # [{"id", "name", "input"}]
    stop_reason: str


class LLM(Protocol):
    async def step(self, *, system: str, messages: list[dict[str, Any]], tools: list[dict[str, Any]]) -> StepResult: ...

    async def research(self, *, system: str, user: str) -> ResearchResult: ...

    async def structured(
        self, *, name: str, system: str, user: str, schema: dict[str, Any], effort: str = "medium",
        model: str | None = None,
    ) -> dict[str, Any]: ...


class AnthropicLLM:
    def __init__(self, settings: Settings, emit: Callable[..., None], sleep: Callable[[float], Any] | None = None):
        self.model = settings.model or DEFAULT_MODEL
        # Per-stage overrides: e.g. a cheaper model everywhere but a stronger one for the browser agent.
        self.research_model = settings.model_research or self.model
        self.demo_model = settings.model_demo or self.model
        self.emit = emit
        self.client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key, max_retries=3)
        self.usage: dict[str, dict[str, Any]] = {}  # per stage label; one client per article, so this is the article's spend
        self._sleep = sleep or asyncio.sleep

    def _usage(self, label: str, response: Any, model: str) -> None:
        usage = getattr(response, "usage", None)
        if usage:
            tally = self.usage.setdefault(label, {"calls": 0, "input": 0, "output": 0, "cache_read": 0, "cache_write": 0, "model": model})
            tally["calls"] += 1
            tally["input"] += usage.input_tokens or 0
            tally["output"] += usage.output_tokens or 0
            tally["cache_read"] += getattr(usage, "cache_read_input_tokens", 0) or 0
            tally["cache_write"] += getattr(usage, "cache_creation_input_tokens", 0) or 0
            cached = (getattr(usage, "cache_read_input_tokens", 0) or 0) + (getattr(usage, "cache_creation_input_tokens", 0) or 0)
            self.emit(
                f"model call [{label}]: {usage.input_tokens + cached} in ({getattr(usage, 'cache_read_input_tokens', 0) or 0} cached) "
                f"/ {usage.output_tokens} out tokens"
            )

    async def _create(self, *, model: str, stream: bool = False, **kwargs: Any) -> Any:
        if kwargs.get("output_config") is None:
            kwargs.pop("output_config", None)
        for attempt in range(len(RETRY_DELAYS_S) + 1):
            try:
                if stream:  # large max_tokens must be streamed or the SDK refuses the request
                    async with self.client.messages.stream(model=model, **kwargs) as events:
                        return await events.get_final_message()
                return await self.client.messages.create(model=model, **kwargs)
            except anthropic.AuthenticationError:
                raise LLMError("The Anthropic API rejected ANTHROPIC_API_KEY.") from None
            except anthropic.PermissionDeniedError:
                raise LLMError("The Anthropic API key lacks permission for this model or tool.") from None
            except anthropic.NotFoundError:
                raise LLMError(f"Model '{model}' was not found. Check MODEL in .env.") from None
            except anthropic.BadRequestError as exc:
                raise LLMError(f"The Anthropic API rejected the request: {exc.message}") from None
            except (anthropic.RateLimitError, anthropic.InternalServerError, anthropic.APIConnectionError, *_TRANSPORT_ERRORS) as exc:
                # transient: rate limit, 5xx / 529 overloaded, network or timeout, or a stream cut off mid-body
                # ("peer closed connection without sending complete message body", seen 2026-10-16)
                if attempt == len(RETRY_DELAYS_S):
                    if isinstance(exc, anthropic.RateLimitError):
                        raise LLMError("Anthropic rate limit reached and did not clear after several minutes.") from None
                    if isinstance(exc, (anthropic.APIConnectionError, *_TRANSPORT_ERRORS)):
                        raise LLMError("Could not reach the Anthropic API after several minutes of retries. Check the network.") from None
                    raise LLMError(f"Anthropic API error {exc.status_code} persisted after several minutes of retries.") from None
                delay = RETRY_DELAYS_S[attempt]
                retry_after = getattr(getattr(exc, "response", None), "headers", {}).get("retry-after") if hasattr(exc, "response") else None
                if retry_after and str(retry_after).isdigit():
                    delay = max(delay, min(int(retry_after), 120))
                kind = ("rate limited" if isinstance(exc, anthropic.RateLimitError)
                        else "connection dropped" if isinstance(exc, _TRANSPORT_ERRORS)
                        else "unreachable" if isinstance(exc, anthropic.APIConnectionError) else f"error {exc.status_code}")
                self.emit(f"Anthropic API {kind}; retrying in {delay}s (attempt {attempt + 2} of {len(RETRY_DELAYS_S) + 1})", level="warn")
                await self._sleep(delay)
            except anthropic.APIStatusError as exc:
                raise LLMError(f"Anthropic API error {exc.status_code}. Try again shortly.") from None
        raise LLMError("Anthropic API call failed.")  # not reached

    @staticmethod
    def _check_stop(response: Any) -> None:
        if response.stop_reason == "refusal":
            raise LLMError("The model declined this request (refusal). Try a different topic.")
        if response.stop_reason == "max_tokens":
            raise LLMError("The model ran out of output space before finishing this stage.")

    async def research(self, *, system: str, user: str) -> ResearchResult:
        model = self.research_model
        messages: list[dict[str, Any]] = [{"role": "user", "content": user}]
        text_parts: list[str] = []
        urls: list[str] = []
        tool_errors: dict[str, int] = {}
        for _ in range(MAX_PAUSE_RESUMES + 1):
            response = await self._create(
                model=model,
                max_tokens=16000,
                system=system,
                tools=web_tools(model),
                output_config=output_config(model, "high"),  # research quality drives everything downstream
                messages=messages,
                extra_body={"cache_control": {"type": "ephemeral"}},  # tool results are re-read every iteration
            )
            self._usage("research", response, model)
            for block in response.content:
                kind = getattr(block, "type", "")
                if kind == "text":
                    text_parts.append(block.text)
                    for citation in getattr(block, "citations", None) or []:
                        if getattr(citation, "url", None):
                            urls.append(citation.url)
                elif kind == "web_search_tool_result":
                    if isinstance(block.content, list):  # an error is an object, not a list
                        urls.extend(item.url for item in block.content if getattr(item, "url", None))
                    else:
                        code = getattr(block.content, "error_code", "unknown")
                        tool_errors[code] = tool_errors.get(code, 0) + 1
                elif kind == "web_fetch_tool_result":
                    code = getattr(block.content, "error_code", None)
                    if code:
                        tool_errors[code] = tool_errors.get(code, 0) + 1
                    fetched = getattr(block.content, "url", None)
                    if fetched:
                        urls.append(fetched)
            if response.stop_reason == "pause_turn":
                messages = [
                    {"role": "user", "content": user},
                    {"role": "assistant", "content": response.content},
                ]
                continue
            self._check_stop(response)
            break
        else:
            raise LLMError("Research did not finish within the allowed number of continuations.")
        if not "".join(text_parts).strip():
            # Seen 2026-10-16: a research turn spent itself on searching and filtering and ended without writing
            # anything. Ask once for the write-up from what was already found, with no further tool use.
            self.emit("research ended without a written report; asking for the write-up from what was found", level="warn")
            followup = await self._create(
                model=model,
                max_tokens=16000,
                system=system,
                tools=web_tools(model),
                tool_choice={"type": "none"},
                output_config=output_config(model, "high"),
                messages=[
                    {"role": "user", "content": user},
                    {"role": "assistant", "content": _one_assistant_turn(messages, response)},
                    {"role": "user", "content": RESEARCH_WRITE_UP},
                ],
            )
            self._usage("research", followup, model)
            self._check_stop(followup)
            text_parts += [b.text for b in followup.content if getattr(b, "type", "") == "text"]
        if tool_errors:
            self.emit("web tool errors during research: " + ", ".join(f"{k} x{v}" for k, v in sorted(tool_errors.items())), level="warn")
        return ResearchResult(text="\n".join(text_parts).strip(), urls=sorted(set(urls)))

    async def step(self, *, system: str, messages: list[dict[str, Any]], tools: list[dict[str, Any]]) -> StepResult:
        """One turn of a client-tool loop. History must be append-only (thinking blocks are bound to it),
        and the growing prefix is cached so screenshots are not re-billed at full price every turn."""
        model = self.demo_model
        response = await self._create(
            model=model,
            max_tokens=8000,
            system=system,
            tools=tools,
            output_config=output_config(model, "medium"),
            messages=messages,
            extra_body={"cache_control": {"type": "ephemeral"}},
        )
        self._usage("demo-step", response, model)
        if response.stop_reason == "refusal":
            raise LLMError("The model declined this request (refusal).")
        text = "".join(b.text for b in response.content if b.type == "text")
        uses = [{"id": b.id, "name": b.name, "input": b.input} for b in response.content if b.type == "tool_use"]
        return StepResult(content=response.content, text=text, tool_uses=uses, stop_reason=response.stop_reason)

    async def structured(
        self, *, name: str, system: str, user: str, schema: dict[str, Any], effort: str = "medium",
        model: str | None = None,
    ) -> dict[str, Any]:
        model = model or self.model  # a stage may name a cheaper model than MODEL; nothing else changes
        response = await self._create(
            model=model,
            stream=True,
            max_tokens=48000,
            system=system,
            output_config=output_config(model, effort, {"type": "json_schema", "schema": schema}),
            messages=[{"role": "user", "content": user}],
        )
        self._usage(name, response, model)
        self._check_stop(response)
        text = next((b.text for b in response.content if b.type == "text"), "")
        try:
            return json.loads(text)
        except ValueError:
            raise LLMError(f"The model returned unreadable output for stage '{name}'.") from None


LLMFactory = Callable[[Settings, Callable[..., None]], LLM]


def open_llm(settings: Settings, emit: Callable[..., None]) -> LLM:
    return AnthropicLLM(settings, emit)
