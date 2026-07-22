"""Planification : découpage d'un projet en tâches assignées aux agents.

`build_task_graph` transforme un `GameSpec` en un ensemble de tâches (une par
rôle pertinent), ordonnées par phase. C'est le « découpage du travail » du mode
Autopilot.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

from ..agents.roles import PHASE_ORDER, team_for

_LANG = {"godot": "GDScript", "unity": "C#", "unreal": "C++"}


@dataclass
class Task:
    id: str
    role_key: str
    phase: str
    title: str
    detail: str = ""
    status: str = "todo"  # todo | doing | done | failed


@dataclass
class TaskGraph:
    tasks: List[Task] = field(default_factory=list)

    def by_role(self) -> Dict[str, Task]:
        return {t.role_key: t for t in self.tasks}

    def ordered(self) -> List[Task]:
        return sorted(self.tasks, key=lambda t: PHASE_ORDER.index(t.phase))

    def __len__(self) -> int:
        return len(self.tasks)


# Intitulés de tâche par rôle (le détail sert d'instruction à l'agent).
_TITLES = {
    "game_designer": ("Définir le concept et la boucle de gameplay",
                      "Concept clair, objectif du joueur, périmètre réaliste v1."),
    "architect": ("Concevoir l'architecture et les entités",
                  "Entités, systèmes, communication entre eux, extensibilité."),
    "gameplay_designer": ("Régler le ressenti (déplacement, saut, feedback)",
                          "Valeurs concrètes et courbe de difficulté v1."),
    "world_builder": ("Concevoir le niveau et le placement des objets",
                      "Agencement, obstacles, position des pièces, rythme."),
    "npc_designer": ("Définir les PNJ / ennemis (périmètre)",
                     "Comportements et états ; extension si hors périmètre v1."),
    "vehicle_designer": ("Évaluer le besoin de véhicules",
                         "Activer si jeu de course/conduite, sinon écarter brièvement."),
    "ui_designer": ("Concevoir le HUD et les retours visuels",
                    "Score, message de victoire, lisibilité."),
    "cpp_programmer": ("Implémenter le code de gameplay",
                       "Player, Coin, Game : déplacement, collecte, score, victoire."),
    "blueprint_expert": ("Câbler les mécaniques (Blueprint / nodal)",
                         "Répartition C++/Blueprint et points d'extension."),
    "performance_engineer": ("Auditer la performance",
                             "Risques et optimisations proportionnées."),
    "qa_tester": ("Écrire et exécuter la check-list de tests",
                  "Déplacement, saut, collecte, victoire, sortie."),
    "bug_fixer": ("Corriger les problèmes remontés",
                  "Correctifs minimaux, sans régression."),
    "doc_writer": ("Rédiger la documentation",
                   "Lancer, jouer, étendre ; rapport final."),
}


def build_task_graph(spec) -> TaskGraph:
    tasks: List[Task] = []
    for i, role in enumerate(team_for(spec.engine.value), start=1):
        title, detail = _TITLES.get(role.key, (f"Contribuer ({role.title})", ""))
        if role.key == "cpp_programmer":
            title = f"Implémenter le code de gameplay ({_LANG[spec.engine.value]})"
        tasks.append(Task(
            id=f"T{i:02d}", role_key=role.key, phase=role.phase,
            title=title, detail=detail,
        ))
    return TaskGraph(tasks=tasks)
