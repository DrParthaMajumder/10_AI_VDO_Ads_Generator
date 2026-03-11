import pytest

from app.services.generate_video_script import (
    Script,
    Scripts,
    generate_video_scripts,
)


class _FakeService:
    def __init__(self, _llm):
        pass

    def generate(self, _topic: str) -> Scripts:
        raise NotImplementedError


class _DummyChain:
    def __init__(self, *, result=None, exc: Exception | None = None):
        self._result = result
        self._exc = exc

    def invoke(self, _input):
        if self._exc is not None:
            raise self._exc
        return self._result

def _service_with_chain(chain: _DummyChain):
    # Create an instance without calling __init__ (avoids LangChain runnable composition).
    import app.services.generate_video_script as mod

    svc = mod.VideoAdScriptService.__new__(mod.VideoAdScriptService)
    svc.chain = chain
    return svc


def test_video_ad_script_service_generate_empty_topic_raises() -> None:
    svc = _service_with_chain(_DummyChain(result=None))
    with pytest.raises(ValueError, match="Topic must be a non-empty string"):
        svc.generate("  ")


def test_video_ad_script_service_generate_wraps_exceptions() -> None:
    svc = _service_with_chain(_DummyChain(exc=Exception("boom")))
    with pytest.raises(RuntimeError, match=r"Script generation failed: boom"):
        svc.generate("deep learning")


def test_generate_video_scripts_requires_openrouter_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    import app.services.generate_video_script as mod

    # Prevent .env from re-populating OPENROUTER_API_KEY during this test.
    monkeypatch.setattr(mod, "load_dotenv", lambda: None)
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    with pytest.raises(EnvironmentError, match="OPENROUTER_API_KEY not found"):
        generate_video_scripts("topic")


def test_generate_video_scripts_happy_path(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "dummy")

    # Avoid any real network / OpenRouter usage.
    import app.services.generate_video_script as mod

    monkeypatch.setattr(mod, "load_dotenv", lambda: None)
    monkeypatch.setattr(mod, "create_llm", lambda _api_key: object())

    # Replace the real service class to avoid LangChain Runnable composition.
    monkeypatch.setattr(mod, "VideoAdScriptService", _FakeService)

    monkeypatch.setattr(mod, "create_llm", lambda _api_key: object())

    scripts = Scripts(
        scripts=[
            Script(id=1, content="This is a test script content 1"),
            Script(id=2, content="This is a test script content 2"),
            Script(id=3, content="This is a test script content 3"),
        ]
    )

    def _fake_generate(self, topic: str):
        return scripts

    monkeypatch.setattr(_FakeService, "generate", _fake_generate)

    out = generate_video_scripts("deep learning")
    assert out == [
        {"id": 1, "content": "This is a test script content 1"},
        {"id": 2, "content": "This is a test script content 2"},
        {"id": 3, "content": "This is a test script content 3"},
    ]
