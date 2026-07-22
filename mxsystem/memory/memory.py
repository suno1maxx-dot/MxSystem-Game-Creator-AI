"""Mémoire de projet : cohérence et traçabilité entre agents et sessions.

Chaque projet généré possède un dossier `.mxsystem/` qui conserve :

* la fiche technique (`GameSpec`) ;
* les décisions prises (par qui, pourquoi) ;
* le journal des messages entre agents ;
* le manifeste des fichiers produits.

Objectif : éviter les incohérences (un agent qui contredit un autre) et
permettre de reprendre un projet sans « oublier » ce qui a déjà été décidé.
"""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class Decision:
    author: str
    topic: str
    choice: str
    rationale: str = ""
    ts: float = field(default_factory=time.time)


@dataclass
class MemoryMessage:
    frm: str
    to: str
    content: str
    ts: float = field(default_factory=time.time)


class ProjectMemory:
    """Mémoire persistante d'un projet, stockée dans `<root>/.mxsystem/memory.json`."""

    def __init__(self, root) -> None:
        self.root = Path(root)
        self.dir = self.root / ".mxsystem"
        self.spec: Dict[str, Any] = {}
        self.decisions: List[Decision] = []
        self.messages: List[MemoryMessage] = []
        self.manifest: List[str] = []
        self.created_at: float = time.time()
        self.updated_at: float = time.time()

    # -- API ----------------------------------------------------------- #

    def set_spec(self, spec) -> None:
        self.spec = spec.to_dict() if hasattr(spec, "to_dict") else dict(spec)

    def record_decision(self, author: str, topic: str, choice: str, rationale: str = "") -> None:
        self.decisions.append(Decision(author, topic, choice, rationale))

    def record_message(self, frm: str, to: str, content: str) -> None:
        self.messages.append(MemoryMessage(frm, to, content))

    def set_manifest(self, files: List[str]) -> None:
        self.manifest = list(files)

    def summary(self) -> str:
        """Résumé compact réutilisable dans un prompt d'agent (anti-incohérence)."""
        lines = []
        if self.spec:
            lines.append(
                f"Projet : {self.spec.get('title')} — {self.spec.get('engine')} "
                f"{self.spec.get('dimension')} ({self.spec.get('genre')})."
            )
        if self.decisions:
            lines.append("Décisions déjà prises :")
            for d in self.decisions[-8:]:
                lines.append(f"  - [{d.author}] {d.topic} → {d.choice}")
        return "\n".join(lines)

    # -- Persistance --------------------------------------------------- #

    def to_dict(self) -> dict:
        return {
            "spec": self.spec,
            "decisions": [asdict(d) for d in self.decisions],
            "messages": [asdict(m) for m in self.messages],
            "manifest": self.manifest,
            "created_at": self.created_at,
            "updated_at": time.time(),
        }

    def save(self) -> Path:
        self.dir.mkdir(parents=True, exist_ok=True)
        path = self.dir / "memory.json"
        path.write_text(json.dumps(self.to_dict(), indent=2, ensure_ascii=False),
                        encoding="utf-8")
        return path

    @classmethod
    def load(cls, root) -> "ProjectMemory":
        mem = cls(root)
        path = mem.dir / "memory.json"
        if not path.exists():
            return mem
        data = json.loads(path.read_text(encoding="utf-8"))
        mem.spec = data.get("spec", {})
        mem.decisions = [Decision(**d) for d in data.get("decisions", [])]
        mem.messages = [MemoryMessage(**m) for m in data.get("messages", [])]
        mem.manifest = data.get("manifest", [])
        mem.created_at = data.get("created_at", time.time())
        mem.updated_at = data.get("updated_at", time.time())
        return mem
