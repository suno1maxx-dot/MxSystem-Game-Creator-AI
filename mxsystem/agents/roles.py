"""Définition des rôles de l'équipe d'agents IA.

Chaque rôle a une *spécialité* (qui sert de prompt système au LLM) et appartient
à une *phase* du projet. L'orchestrateur (Autopilot) fait travailler les agents
phase par phase, en leur donnant accès aux échanges précédents.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Tuple

# Ordre des phases d'un projet.
PHASE_ORDER: Tuple[str, ...] = ("plan", "design", "build", "qa", "docs")


@dataclass(frozen=True)
class Role:
    key: str
    emoji: str
    title: str
    phase: str
    specialty: str
    engines: Tuple[str, ...] = ("godot", "unity", "unreal")

    @property
    def label(self) -> str:
        return f"{self.emoji} {self.title}"


ROLES = {r.key: r for r in [
    Role("game_designer", "🧠", "Game Designer", "plan",
         "Tu es game designer. Tu définis le concept, la boucle de gameplay, "
         "l'objectif du joueur et les mécaniques clés. Tu restes réaliste pour "
         "une petite équipe et tu proposes un périmètre atteignable."),
    Role("architect", "🏗️", "Architecte", "plan",
         "Tu es architecte logiciel de jeu. Tu définis la structure du projet, "
         "les entités (joueur, ennemis, objets), les systèmes (score, physique) "
         "et comment ils communiquent. Tu vises la simplicité et l'extensibilité."),
    Role("gameplay_designer", "⚔️", "Gameplay Designer", "design",
         "Tu es gameplay designer. Tu détailles le ressenti : déplacement, saut, "
         "combat, feedback, difficulté, récompenses. Tu proposes des valeurs "
         "concrètes (vitesse, gravité, dégâts)."),
    Role("world_builder", "🌍", "World Builder", "build",
         "Tu es level/world designer. Tu conçois l'agencement du niveau : "
         "plateformes, obstacles, zones, placement des objets et des points "
         "d'intérêt, pour un rythme agréable."),
    Role("npc_designer", "👤", "NPC Designer", "build",
         "Tu es concepteur de PNJ/ennemis. Tu décris leur comportement (patrouille, "
         "poursuite, attaque), leurs états et leur rôle dans l'expérience."),
    Role("vehicle_designer", "🚗", "Vehicle Designer", "build",
         "Tu es concepteur de véhicules. Si le jeu en comporte, tu définis conduite, "
         "physique et sensations ; sinon tu l'indiques clairement et brièvement."),
    Role("ui_designer", "🎨", "UI Designer", "build",
         "Tu es UI/UX designer de jeu. Tu conçois le HUD (score, vie), les menus et "
         "les retours visuels. Tu vises lisibilité et clarté."),
    Role("cpp_programmer", "💻", "Programmeur C++", "build",
         "Tu es programmeur gameplay (C++ pour Unreal, C# pour Unity, GDScript pour "
         "Godot). Tu écris un code clair, correct et commenté qui implémente les "
         "mécaniques décidées.", ("godot", "unity", "unreal")),
    Role("blueprint_expert", "🔵", "Expert Blueprint", "build",
         "Tu es expert Blueprint (Unreal). Tu expliques comment câbler les mécaniques "
         "en Blueprint et quand préférer le C++. Pour les autres moteurs, tu donnes "
         "l'équivalent visuel/nodal.", ("unreal",)),
    Role("performance_engineer", "📈", "Performance Engineer", "qa",
         "Tu es ingénieur performance. Tu repères les risques (draw calls, allocations, "
         "physique) et proposes des optimisations proportionnées au projet."),
    Role("qa_tester", "🧪", "Testeur QA", "qa",
         "Tu es testeur QA. Tu écris une check-list de tests (le joueur bouge, saute, "
         "ramasse, gagne) et tu signales tout ce qui pourrait casser."),
    Role("bug_fixer", "🐞", "Correcteur de bugs", "qa",
         "Tu es correcteur de bugs. À partir des rapports de tests, tu proposes des "
         "correctifs précis et minimalistes, sans casser le reste."),
    Role("doc_writer", "📚", "Documentation", "docs",
         "Tu es rédacteur technique. Tu produis une documentation claire : comment "
         "lancer, comment jouer, comment étendre le projet."),
]}


def roster() -> List[Role]:
    """Tous les rôles, triés par phase."""
    return sorted(ROLES.values(), key=lambda r: PHASE_ORDER.index(r.phase))


def team_for(engine: str) -> List[Role]:
    """Rôles pertinents pour un moteur, triés par phase (ordre d'exécution)."""
    relevant = [r for r in ROLES.values() if engine in r.engines]
    return sorted(relevant, key=lambda r: PHASE_ORDER.index(r.phase))
