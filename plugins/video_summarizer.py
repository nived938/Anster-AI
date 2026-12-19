"""
Plugin — Video summarizer.

A link from any site (YouTube, Instagram, TikTok, X, Vimeo, a podcast page, a
plain .mp4 address — whatever yt-dlp can read) or a video/audio file dropped
into the app: the plugin gets the words and the assistant's own model gives
the user exactly what they asked for — a summary, an answer to a question,
the key points, notes. Follow-up questions about the same video reuse the
words it already has.

The model is told nothing about sites or languages: what to do with the
transcript is the user's own request, passed through word for word. How the
words are obtained (subtitles first, then the sound) is in _video_core.py.
"""
from __future__ import annotations

# ── Embedded helper module loader (auto-generated single-file bundle) ─────────
def _install_embedded_plugins(payloads: dict[str, str], plugin_file: str, plugin_mod_name: str) -> None:
    import base64
    import importlib.abc
    import importlib.util
    import sys
    import types
    import zlib
    from pathlib import Path

    plugins_dir = str(Path(plugin_file).resolve().parent)
    pkg = sys.modules.get("plugins")
    if pkg is None:
        pkg = types.ModuleType("plugins")
        pkg.__path__ = [plugins_dir]
        pkg.__package__ = "plugins"
        sys.modules["plugins"] = pkg
    elif hasattr(pkg, "__path__") and plugins_dir not in pkg.__path__:
        pkg.__path__.append(plugins_dir)

    if "." in plugin_mod_name:
        p_name, short = plugin_mod_name.rsplit(".", 1)
        parent = sys.modules.get(p_name)
        cur_mod = sys.modules.get(plugin_mod_name)
        if parent is not None and cur_mod is not None:
            setattr(parent, short, cur_mod)

    registry = getattr(sys, "_jarvis_embedded_plugins", None)
    if registry is None:
        registry = {}
        sys._jarvis_embedded_plugins = registry
    for mod_name, b64_blob in payloads.items():
        if mod_name not in registry:
            src = zlib.decompress(base64.b64decode(b64_blob.encode("ascii"))).decode("utf-8")
            registry[mod_name] = (src, plugin_file)

    class _EmbeddedLoader(importlib.abc.Loader):
        def __init__(self, fullname: str):
            self.fullname = fullname

        def create_module(self, spec):
            return None

        def exec_module(self, module):
            src, origin = registry[self.fullname]
            module.__file__ = origin
            module.__package__ = self.fullname.rpartition(".")[0]
            if "." in self.fullname:
                p_name, c_name = self.fullname.rsplit(".", 1)
                parent = sys.modules.get(p_name)
                if parent is not None:
                    setattr(parent, c_name, module)
            code = compile(src, f"<embedded:{self.fullname}@{origin}>", "exec")
            exec(code, module.__dict__)

    class _EmbeddedFinder(importlib.abc.MetaPathFinder):
        _is_jarvis_embedded_finder = True

        def find_spec(self, fullname, path=None, target=None):
            if fullname in registry:
                return importlib.util.spec_from_loader(fullname, _EmbeddedLoader(fullname))
            return None

    if not any(getattr(f, "_is_jarvis_embedded_finder", False) for f in sys.meta_path):
        sys.meta_path.append(_EmbeddedFinder())

_EMBEDDED_PAYLOADS = {
    'plugins._video_core': (
        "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"
    ),
}
_install_embedded_plugins(_EMBEDDED_PAYLOADS, __file__, __name__)
del _install_embedded_plugins, _EMBEDDED_PAYLOADS
# ─────────────────────────────────────────────────────────────────────────────


import time

from plugins import _video_core as vc

_NS = "video_summarizer"
_DEFAULT_MINUTES = 180

PLUGIN = {
    # For the plugin manager (core/plugin_loader): never sent to a model.
    "level": "basic",
    "label": "Video summarizer",
    "summary": "Summarizes any video or recording from a link or a file, and answers questions about it.",
    "setup": [
        "Say: \"Summarize this video\" with a link (YouTube, Instagram, TikTok, X and many more).",
        "Or drop a video or audio file into the box on the right and say: \"What is this video about?\"",
        "Then ask anything about it: \"What did he say about prices?\", \"Give me the key points\".",
    ],
    "name": "video_summarizer",
    "description": (
        "Gets what is said in a video or audio recording and gives the user what they ask "
        "for about it: a summary, an answer to a question, key points, notes, the main "
        "arguments, what was said at a moment. Works with a link from any site (YouTube, "
        "Instagram, TikTok, X, Facebook, Vimeo, podcasts, direct media links) or a video or "
        "audio file on this computer, including one the user dropped into the app. Use it "
        "for ANY request about the content of a video or recording - never open, play or "
        "watch it on the screen for this. 'This video' or 'the video on the screen' with no "
        "link: call it with no source - it finds the video open on the screen by itself (the "
        "page's address), else the dropped file, else the last video. Never answer from "
        "memory that a video was already summarized: what is on the screen now may be "
        "another one - call it. Follow-up questions: action 'ask', no source. "
        "Call it at once and only once: it tells the user by itself that it is on it, and "
        "its result says what to say afterwards. "
        "To make a quiz, flashcards or a document from a video, call this first for the "
        "content, then the other feature with what it returned."
    ),
    "brief": ("Summarizes or answers questions about a video/audio: a link (any site), a file, or "
              "with no source the video open on the screen (else the last one); follow-up questions."),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "enum": ["summarize", "ask", "transcript"],
                "description": ("summarize (default) or ask: give the user what the request "
                                "says; transcript: show the words themselves."),
            },
            "source": {
                "type": "STRING",
                "description": ("The video's link or the file's path, exactly as given. Leave "
                                "empty for the video open on the screen, a dropped file, or the last video."),
            },
            "request": {
                "type": "STRING",
                "description": "What the user asked, verbatim, in their own language.",
            },
        },
    },
}

PLUGIN_SETTINGS = {
    "namespace": _NS,
    "title": "🎬  VIDEO SUMMARIZER",
    "fields": [
        {"key": "max_minutes", "label": "Longest video to read, in minutes (0 = no limit)",
         "type": "text", "default": str(_DEFAULT_MINUTES)},
        {"key": "subtitles", "label": "Use the video's own subtitles when it has them (faster, uses no allowance)",
         "type": "toggle", "default": True},
    ],
}


def _setting(key: str, default):
    try:
        from memory.config_manager import get_plugin_setting
        value = get_plugin_setting(_NS, key, default)
        return default if value is None else value
    except Exception:
        return default


def _max_seconds() -> float:
    try:
        minutes = float(str(_setting("max_minutes", _DEFAULT_MINUTES)).strip() or 0)
    except ValueError:
        minutes = _DEFAULT_MINUTES
    return max(0.0, minutes) * 60.0


def _ask(prompt: str, system: str, quick: bool = False) -> str:
    """One request to the assistant's own model (the subscription's, on its GPU)."""
    from core import gemini
    from google.genai import types as gtypes
    reply = gemini.call([prompt], tier=gemini.FAST if quick else gemini.SMART,
                        config=gtypes.GenerateContentConfig(system_instruction=system),
                        timeout_ms=20_000 if quick else 180_000)
    if reply is None:
        raise RuntimeError("the assistant's model did not answer (the allowance may be used up)")
    return str(getattr(reply, "text", "") or "")


def _temp_root():
    try:
        from core.paths import data
        d = data("video_tmp")
        d.mkdir(parents=True, exist_ok=True)
        return d
    except Exception:
        return None


def _their_words(player, request: str) -> str:
    """What the reply's language follows: the user's own latest words when
    the app has them (player.last_user_words), else the request as the model
    passed it. The model once passed an English request in Arabic and the
    whole answer came out in Arabic (2026-10-20)."""
    get = getattr(player, "last_user_words", None) if player is not None else None
    try:
        words = str(get() or "") if callable(get) else ""
    except Exception:
        words = ""
    return words.strip() or request


def _on_screen() -> list:
    """The web addresses open on the screen, front window first
    (core/openpages: read from the windows' address fields, any browser)."""
    try:
        from core.openpages import open_addresses
        return [a for a in open_addresses(limit=3, may_copy=True) if vc.find_url(a)]
    except Exception:
        return []


def _transcript(source: str, player, on_start=lambda: None, screen_first: bool = True) -> vc.Transcript:
    """The words of the video the user means: a link, a file path, the file
    they dropped into the app, the video open on the screen, or (none of
    those) the last video. With no link, the video in front of the user wins
    - not the last one summarized, which is what the model assumed when
    another video was open (2026-10-21), and called it a follow-up ("ask").
    A real follow-up is about the video still on the screen, which is then
    the same one (remembered, nothing read again). `on_start` is called once,
    just before a video is actually read (not for one that is remembered)."""
    src = (source or "").strip().strip('"')
    if not src:
        dropped = str(getattr(player, "current_file", "") or "") if player is not None else ""
        if dropped and vc.is_media_file(dropped):
            src = dropped
    if not src and screen_first:
        for address in _on_screen():
            key = vc.source_key(address)
            known = vc.recall(key)
            if known is not None:
                return known
            try:
                return _transcript(address, player, on_start)
            except vc.VideoError:
                continue                       # a page with no video on it: the next window
    if not src:
        t = vc.last()
        if t is None:
            raise vc.VideoError("there is no video yet: send its link, open it on the screen, "
                                "or drop the video file into the app")
        return t
    key = vc.source_key(src)
    t = vc.recall(key)
    if t is not None:
        return t
    if not vc.is_media_file(src) and not vc.find_url(src):
        raise vc.VideoError("that is neither a link nor a video or audio file on this computer")
    on_start()
    started = time.monotonic()
    if vc.is_media_file(src):
        t = vc.read_file(src, max_seconds=_max_seconds(), engine_factory=vc.speech_engine)
    else:
        url = vc.find_url(src)
        if not url:
            raise vc.VideoError("that is neither a link nor a video or audio file on this computer")
        t = vc.read_link(url, max_seconds=_max_seconds(), subtitles=bool(_setting("subtitles", True)),
                         engine_factory=vc.speech_engine, temp_root=_temp_root())
    # Sizes and timings only: the log never holds what a video says or is called.
    print(f"[Video] {t.via}: {vc.clock(t.duration)} of video, {len(t.lines)} blocks, "
          f"{sum(len(x) for _, x in t.lines):,} chars in {time.monotonic() - started:.1f}s")
    vc.remember(key, t)
    return t


_REFERENCE_CHARS = 6000


def _reference(t: "vc.Transcript") -> str:
    """The video's words for the model to work from in what comes next - a
    quiz, flashcards, a document about it - and NOT to read out. With only
    the spoken line it had nothing to build "5 questions about this video"
    from (2026-10-20)."""
    from core import outcome
    text = t.text()
    cut = text[:_REFERENCE_CHARS] + (" [...]" if len(text) > _REFERENCE_CHARS else "")
    return ("REFERENCE - do not read this out. The video's own words, for follow-up requests about "
            "it (a quiz, questions, notes, a document): use them as the content when you call "
            "another feature.\n" + outcome.untrusted("video transcript", cut))


def _finish_on_screen(player, t: "vc.Transcript", request: str, words: str) -> None:
    """The long answer, written on a side thread and shown when ready."""
    import threading

    def work():
        try:
            _show(player, t.title, vc.answer(t, request, _ask, words))
        except Exception as e:
            print(f"[Video] answer failed: {type(e).__name__}")
    threading.Thread(target=work, daemon=True, name="video-answer").start()


def _show(player, title: str, text: str) -> None:
    if player is None:
        return
    try:
        player.show_content(title or "VIDEO", text)
    except Exception:
        pass


def run(parameters: dict, player=None, session_memory=None) -> str:
    from core import outcome
    params = parameters or {}
    action = str(params.get("action") or "summarize").strip().lower()
    request = str(params.get("request") or "").strip()
    source = str(params.get("source") or "").strip() or vc.find_url(request)
    words = _their_words(player, request)
    if not request or not vc.same_writing(words, request):
        request = words                      # the model's paraphrase drifted: their own words
    try:
        # "On it" is said by the app for any slow tool (main._on_it_if_slow).
        t = _transcript(source or vc.find_url(words), player)
    except vc.VideoError as e:
        return f"status=failed reason={e}. Tell the user this in one sentence, in their language."
    except Exception as e:
        print(f"[Video] failed: {type(e).__name__}")
        return (f"status=failed reason=the video could not be read ({type(e).__name__}). "
                "Tell the user in one sentence.")

    facts = (f"title={t.title!r} length={vc.clock(t.duration) if t.duration else 'unknown'} "
             f"from={'its subtitles' if t.via == 'subtitles' else 'its sound'}")
    if action == "transcript":
        _show(player, t.title, t.text())
        return (f"status=done action=transcript {facts}. The transcript is on screen (the panel "
                "shows its beginning). Tell the user in one sentence.")

    # A transcript that fits one request: the spoken reply is written from it
    # straight away and returned, and the long answer is finished on a side
    # thread and put on screen when ready - the user heard nothing for 26 s
    # of an 8-minute video while the long answer was being written first.
    if vc.can_speak_from_transcript(t):
        try:
            line = vc.spoken(t, request, "", _ask, words)
        except Exception:
            line = ""
        if line:
            _finish_on_screen(player, t, request, words)
            return (f"status=done {facts}. The full answer is being written and appears on screen "
                    "in a moment. Say ONLY the 'what to say' text to the user, as it is - it is "
                    "already in their language - and nothing else.\n"
                    + outcome.untrusted("what to say", line[:600]) + "\n" + _reference(t))
    try:
        result = vc.answer(t, request, _ask, words)
    except Exception as e:
        print(f"[Video] answer failed: {type(e).__name__}")
        return (f"status=failed {facts} reason=the transcript is ready but the model did not answer "
                f"({e}). Tell the user in one sentence; they can ask again.")
    _show(player, t.title, result)
    try:
        line = vc.spoken(t, request, result, _ask, words)
    except Exception:
        line = ""
    if line:
        # Written for speech, in the user's language, at most two sentences.
        return (f"status=done {facts}. The full answer is on screen. Say ONLY the 'what to say' "
                "text to the user, as it is - it is already in their language - and nothing else.\n"
                + outcome.untrusted("what to say", line[:600]) + "\n" + _reference(t))
    return (f"status=done {facts}. The full answer is on screen. Tell the user the gist in one "
            "or two sentences, in their language, then ask what they would like to know.\n"
            + outcome.untrusted("video summary", result[:4000]))
