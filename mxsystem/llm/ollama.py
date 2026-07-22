"""Fournisseur LLM **local** via Ollama (https://ollama.com).

C'est le mode « en local » recommandé : aucune donnée ne quitte votre machine,
aucune clé d'API, aucun coût. Il suffit d'installer Ollama et de télécharger un
modèle de code, par exemple :

    ollama pull qwen2.5-coder:7b
    # ou, plus léger :
    ollama pull qwen2.5-coder:1.5b
    # ou :
    ollama pull deepseek-coder:6.7b

Ce fournisseur utilise uniquement la bibliothèque standard de Python (`urllib`),
donc **aucune dépendance à installer**. Il contourne volontairement tout proxy
HTTP configuré dans l'environnement, car Ollama tourne en local.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import List

from .base import LLMError, LLMProvider

DEFAULT_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
DEFAULT_MODEL = os.environ.get("MXSYSTEM_OLLAMA_MODEL", "qwen2.5-coder:7b")

# Opener dédié qui ignore les proxys : Ollama est un service local.
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class OllamaProvider(LLMProvider):
    """Client minimal pour l'API HTTP d'Ollama."""

    name = "ollama"

    def __init__(self, model: str = DEFAULT_MODEL, host: str = DEFAULT_HOST,
                 timeout: float = 300.0) -> None:
        super().__init__(model)
        self.host = host.rstrip("/")
        self.timeout = timeout

    # -- Introspection ----------------------------------------------------- #

    def available(self) -> bool:
        try:
            req = urllib.request.Request(f"{self.host}/api/tags", method="GET")
            with _OPENER.open(req, timeout=5) as resp:
                return resp.status == 200
        except Exception:
            return False

    def list_models(self) -> List[str]:
        try:
            req = urllib.request.Request(f"{self.host}/api/tags", method="GET")
            with _OPENER.open(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return [m["name"] for m in data.get("models", [])]
        except Exception:
            return []

    # -- Complétion -------------------------------------------------------- #

    def complete(
        self,
        prompt: str,
        system: str = "",
        temperature: float = 0.3,
        max_tokens: int = 4096,
    ) -> str:
        payload = {
            "model": self.model,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
            "messages": (
                ([{"role": "system", "content": system}] if system else [])
                + [{"role": "user", "content": prompt}]
            ),
        }
        body = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            f"{self.host}/api/chat",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with _OPENER.open(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.URLError as exc:  # pragma: no cover - réseau
            raise LLMError(
                f"Impossible de joindre Ollama sur {self.host}. "
                f"Ollama est-il lancé ? Détail : {exc}"
            ) from exc
        return (data.get("message") or {}).get("content", "").strip()
