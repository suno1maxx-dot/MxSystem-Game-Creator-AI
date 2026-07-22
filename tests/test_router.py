"""Tests du routeur de modèles (multi-modèles, un modèle par agent)."""

from mxsystem.llm.router import ModelRouter, _parse_spec


def test_parse_spec_backend_and_model():
    assert _parse_spec("ollama:qwen2.5-coder:7b") == ("ollama", "qwen2.5-coder:7b")
    assert _parse_spec("openai:gpt-4o") == ("openai", "gpt-4o")
    assert _parse_spec("offline") == ("offline", None)


def test_router_offline_returns_none():
    router = ModelRouter(backend="offline")
    assert router.for_role("cpp_programmer") is None
    assert router.default_provider() is None


def test_router_override_dict_short_circuits():
    router = ModelRouter(backend="auto", overrides={"cpp_programmer": "offline"})
    # L'override 'offline' évite toute sonde réseau et renvoie None.
    assert router.for_role("cpp_programmer") is None
    assert router._resolve_spec("cpp_programmer") == ("offline", None)


def test_router_env_override(monkeypatch):
    monkeypatch.setenv("MXSYSTEM_MODEL_QA_TESTER", "ollama:deepseek-coder")
    router = ModelRouter(backend="auto")
    assert router._resolve_spec("qa_tester") == ("ollama", "deepseek-coder")


def test_router_caches_providers():
    router = ModelRouter(backend="offline")
    a = router.for_role("architect")
    b = router.for_role("qa_tester")
    assert a is b  # même spec -> même fournisseur mis en cache (None ici)
