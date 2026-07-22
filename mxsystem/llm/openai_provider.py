"""Fournisseur OpenAI **et compatible OpenAI** (dont serveurs locaux).

Un seul fournisseur couvre plusieurs usages grâce à `OPENAI_BASE_URL` :

* OpenAI cloud          : base par défaut `https://api.openai.com/v1` + `OPENAI_API_KEY`
* Serveur local (local) : `OPENAI_BASE_URL=http://localhost:1234/v1` (LM Studio),
  `http://localhost:11434/v1` (Ollama), vLLM, LocalAI, etc. — souvent sans clé.

Implémenté en `urllib` pur (aucune dépendance). Les URL locales
(localhost / 127.0.0.1) contournent automatiquement le proxy HTTP.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import List

from .base import LLMError, LLMProvider

DEFAULT_MODEL = os.environ.get("MXSYSTEM_OPENAI_MODEL", "gpt-4o-mini")
DEFAULT_BASE = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")

_NO_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class OpenAIProvider(LLMProvider):
    name = "openai"

    def __init__(self, model: str = DEFAULT_MODEL, api_key: str = "",
                 base_url: str = DEFAULT_BASE, timeout: float = 180.0) -> None:
        super().__init__(model)
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    @property
    def _is_local(self) -> bool:
        return "localhost" in self.base_url or "127.0.0.1" in self.base_url

    @property
    def _opener(self):
        # Les serveurs locaux ne doivent pas passer par un proxy.
        return _NO_PROXY if self._is_local else urllib.request

    def available(self) -> bool:
        # Le cloud OpenAI exige une clé ; un serveur local peut s'en passer.
        if not self._is_local and "api.openai.com" in self.base_url and not self.api_key:
            return False
        if self._is_local:
            # Vérifie que le serveur local répond.
            try:
                req = urllib.request.Request(f"{self.base_url}/models", method="GET")
                if self.api_key:
                    req.add_header("Authorization", f"Bearer {self.api_key}")
                with self._opener.open(req, timeout=5) as resp:
                    return resp.status == 200
            except Exception:
                return False
        return True

    def list_models(self) -> List[str]:
        try:
            req = urllib.request.Request(f"{self.base_url}/models", method="GET")
            if self.api_key:
                req.add_header("Authorization", f"Bearer {self.api_key}")
            with self._opener.open(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return [m.get("id", "?") for m in data.get("data", [])]
        except Exception:
            return [self.model]

    def complete(self, prompt: str, system: str = "", temperature: float = 0.3,
                 max_tokens: int = 4096) -> str:
        payload = {
            "model": self.model,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "messages": (
                ([{"role": "system", "content": system}] if system else [])
                + [{"role": "user", "content": prompt}]
            ),
        }
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers=headers, method="POST",
        )
        try:
            with self._opener.open(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.URLError as exc:  # pragma: no cover - réseau
            raise LLMError(f"Appel OpenAI échoué sur {self.base_url} : {exc}") from exc
        try:
            return data["choices"][0]["message"]["content"].strip()
        except (KeyError, IndexError) as exc:  # pragma: no cover
            raise LLMError(f"Réponse OpenAI inattendue : {data}") from exc
