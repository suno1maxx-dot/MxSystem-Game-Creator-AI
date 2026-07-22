"""Équipe d'agents : orchestration de la collaboration.

Les agents travaillent dans l'ordre des phases (plan → design → build → qa →
docs). Chacun lit les échanges déjà publiés sur le tableau partagé, ce qui crée
un vrai effet d'équipe : l'architecte s'appuie sur le game designer, le testeur
sur les programmeurs, etc.

Le tout fonctionne avec ou sans LLM : le `ModelRouter` fournit à chaque agent son
modèle (potentiellement différent), et à défaut, les agents produisent des
contributions déterministes.
"""

from __future__ import annotations

from typing import Dict, List, Optional

from ..llm.router import ModelRouter
from .base import Agent, AgentResult
from .blackboard import Blackboard
from .roles import Role, team_for


class AgentTeam:
    def __init__(self, spec, router: Optional[ModelRouter] = None, memory=None) -> None:
        self.spec = spec
        self.router = router or ModelRouter(backend="offline")
        self.memory = memory
        self.roles: List[Role] = team_for(spec.engine.value)
        self.blackboard = Blackboard()

    def collaborate(self, tasks_by_role: Dict[str, object],
                    on_agent=None) -> List[AgentResult]:
        """Fait travailler chaque agent (dans l'ordre des phases)."""
        results: List[AgentResult] = []
        for role in self.roles:
            task = tasks_by_role.get(role.key)
            if task is None:
                continue
            agent = Agent(role, self.router.for_role(role.key))
            result = agent.run(self.spec, task, self.blackboard, self.memory)
            results.append(result)
            if self.memory is not None:
                self.memory.record_message(role.key, "all", result.summary)
            if on_agent is not None:
                on_agent(result)
        return results
