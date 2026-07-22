"""Tableau partagé : le canal d'échange entre agents.

Les agents ne s'appellent pas directement : ils publient des messages et des
artefacts sur un « blackboard » commun, que les agents suivants peuvent lire.
C'est ce qui donne le comportement d'équipe (chacun s'appuie sur le travail des
autres) tout en restant simple et traçable.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class Post:
    author: str          # clé de rôle
    content: str
    to: str = "all"      # "all" ou une clé de rôle
    ts: float = field(default_factory=time.time)


class Blackboard:
    def __init__(self) -> None:
        self.posts: List[Post] = []
        self.artifacts: Dict[str, str] = {}   # chemin relatif -> contenu
        self.decisions: List[str] = []

    def post(self, author: str, content: str, to: str = "all") -> None:
        self.posts.append(Post(author=author, content=content, to=to))

    def add_artifact(self, path: str, content: str) -> None:
        self.artifacts[path] = content

    def decide(self, text: str) -> None:
        self.decisions.append(text)

    def context_for(self, role_key: str, limit: int = 12) -> str:
        """Fil de discussion visible par un agent (messages 'all' ou qui lui sont adressés)."""
        visible = [p for p in self.posts if p.to in ("all", role_key)]
        lines = [f"[{p.author}] {p.content}" for p in visible[-limit:]]
        return "\n".join(lines)

    def transcript(self) -> List[Post]:
        return list(self.posts)
