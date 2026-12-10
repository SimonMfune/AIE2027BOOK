# Listing 5.9  A provider-neutral complete() interface  (ch05/listing_05_09.py)
import os
import time
from dataclasses import dataclass
from typing import Protocol

import httpx


def setting(name: str) -> str:
    """Read a setting from the environment, with a clear message if it is missing."""
    value = os.environ.get(name, "").strip()
    if not value:
        raise SystemExit(f"{name} is not set. Copy .env.example to .env in the "
                         "repository root and fill it in.")
    return value


@dataclass
class Completion:
    text: str
    input_tokens: int
    output_tokens: int
    seconds: float


class LLM(Protocol):  # anything with this method can be used as a model
    def complete(self, system: str, user: str, json_mode: bool = False) -> Completion:
        ...


class ChatAPI:
    """Any server that accepts the common chat-completions API format."""

    def __init__(self, base_url, model, api_key="", temperature=None,
                 reasoning_effort=None, timeout=120, retries=3):
        self.url = base_url.rstrip("/") + "/chat/completions"
        self.model, self.temperature = model, temperature
        self.reasoning_effort, self.retries = reasoning_effort, retries
        headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
        self.client = httpx.Client(headers=headers, timeout=timeout)

    @classmethod
    def from_env(cls, prefix="LLM"):  # reads LLM_BASE_URL, LLM_MODEL and so on
        effort = os.environ.get(f"{prefix}_REASONING_EFFORT", "").strip() or None
        return cls(setting(f"{prefix}_BASE_URL"), setting(f"{prefix}_MODEL"),
                   os.environ.get(f"{prefix}_API_KEY", ""), reasoning_effort=effort)

    def complete(self, system, user, json_mode=False):
        body = {"model": self.model,
                "messages": [{"role": "system", "content": system},
                             {"role": "user", "content": user}]}
        if self.temperature is not None:  # some models accept only their default
            body["temperature"] = self.temperature
        if self.reasoning_effort:  # how much a reasoning model "thinks" first
            body["reasoning_effort"] = self.reasoning_effort
        if json_mode:  # ask the server for valid JSON; not every server supports it
            body["response_format"] = {"type": "json_object"}
        start = time.perf_counter()
        for attempt in range(self.retries + 1):
            try:
                response = self.client.post(self.url, json=body)
            except httpx.TimeoutException:  # no reply in time: try again
                if attempt == self.retries:
                    raise RuntimeError(f"no reply from {self.url} after "
                                       f"{attempt + 1} tries") from None
                continue
            if response.status_code not in (429, 503) or attempt == self.retries:
                break
            wait = float(response.headers.get("retry-after", 5 * 2 ** attempt))
            time.sleep(min(wait, 60))  # too many requests, or busy: wait, try again
        if response.is_error:  # the server's own message usually says what is wrong
            raise RuntimeError(f"{response.status_code} from {self.url}: "
                               f"{response.text[:300]}")
        data = response.json()
        usage = data.get("usage", {})
        text = data["choices"][0]["message"]["content"] or ""
        if "</think>" in text:  # some models leak their reasoning into the reply
            text = text.split("</think>")[-1].strip()
        return Completion(text=text,
                          input_tokens=usage.get("prompt_tokens", 0),
                          output_tokens=usage.get("completion_tokens", 0),
                          seconds=time.perf_counter() - start)


class StubLLM:
    """Returns prepared replies in order: fast, free and repeatable, for tests."""

    def __init__(self, *replies):
        self.replies, self.calls = list(replies), []

    def complete(self, system, user, json_mode=False):
        self.calls.append(user)
        text = self.replies.pop(0)
        return Completion(text, len((system + user).split()), len(text.split()), 0.0)


if __name__ == "__main__":
    model: LLM = StubLLM('{"claim_type": "motor"}')
    reply = model.complete("You extract fields.", "My car was hit.", json_mode=True)
    print(reply)
