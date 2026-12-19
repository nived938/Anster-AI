"""core/plugin_genai.py — compatibility shim for plugins calling genai.Client.

When a user plugin calls `Client()` without its own API key, calls route
through `core.gemini` transparently. Passing a real key delegates to the real
`google.genai.Client`.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from core import gemini


@dataclass
class _Part:
    text: str = ""


@dataclass
class _Content:
    parts: list[_Part] = field(default_factory=list)
    role: str = "model"


@dataclass
class _Candidate:
    content: _Content = field(default_factory=_Content)
    finish_reason: str = "STOP"


@dataclass
class _Response:
    text: str = ""
    candidates: list[_Candidate] = field(default_factory=list)
    parsed: Any = None


class _Models:
    def generate_content(self, model: str = "", contents: Any = "", config: Any = None, **_kw) -> _Response:
        resp = gemini.call(contents, tier=model or gemini.FAST, config=config)
        txt = (getattr(resp, "text", None) or "").strip() if resp is not None else ""
        return _Response(
            text=txt,
            candidates=[_Candidate(content=_Content(parts=[_Part(text=txt)]))],
            parsed=getattr(resp, "parsed", None) if resp is not None else None,
        )

    def generate_content_stream(self, model: str = "", contents: Any = "", config: Any = None, **_kw):
        yield self.generate_content(model=model, contents=contents, config=config)


class _Chat:
    def __init__(self, models: _Models, model: str = ""):
        self._models = models
        self._model = model
        self.history: list[str] = []

    def send_message(self, message: str, config: Any = None) -> _Response:
        self.history.append(f"user: {message}")
        prompt = "\n".join(self.history[-16:])
        resp = self._models.generate_content(model=self._model, contents=prompt, config=config)
        self.history.append(f"assistant: {resp.text}")
        return resp


class _Chats:
    def __init__(self, models: _Models):
        self._models = models

    def create(self, model: str = "", **_kw) -> _Chat:
        return _Chat(self._models, model=model)


class Client:
    def __init__(self, api_key: str | None = None, **_kw):
        real_key = (api_key or "").strip()
        if real_key and real_key.startswith("AIza") and len(real_key) > 25:
            from google import genai
            self._real = genai.Client(api_key=real_key, **_kw)
            self.models = self._real.models
            self.chats = self._real.chats
        else:
            self._real = None
            self.models = _Models()
            self.chats = _Chats(self.models)
