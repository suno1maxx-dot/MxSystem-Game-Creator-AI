"""Mode Autopilot (Niveau 3).

Tu écris une phrase, tu « lances le build », et l'IA :
planifie → découpe le travail → distribue aux agents → génère le code →
valide (build-check) → teste → corrige → produit un rapport.

Tout fonctionne en local et hors-ligne ; un LLM (local ou cloud) enrichit
chaque étape mais n'est jamais indispensable.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Callable, Dict, List, Optional

from ..agents.team import AgentTeam
from ..core.orchestrator import refine_spec
from ..core.spec import Dimension, Engine, parse_prompt
from ..engines import get_generator
from ..llm.router import ModelRouter
from ..memory import History, ProjectMemory
from .checks import run_checks
from .report import BuildReport
from .tasks import build_task_graph

EventHook = Optional[Callable[[str], None]]


class Autopilot:
    """Orchestrateur autonome : d'une phrase à un projet testé + rapport."""

    def __init__(self, backend: str = "auto", model: Optional[str] = None,
                 overrides: Optional[Dict[str, str]] = None) -> None:
        self.router = ModelRouter(backend=backend, model=model, overrides=overrides)

    def build(
        self,
        prompt: str,
        out_dir: str = "output",
        engine: Optional[Engine] = None,
        dimension: Optional[Dimension] = None,
        title: Optional[str] = None,
        on_event: EventHook = None,
    ) -> BuildReport:
        events: List[str] = []

        def emit(msg: str) -> None:
            events.append(msg)
            if on_event:
                on_event(msg)

        start = time.time()

        # 1) Planification -------------------------------------------------
        emit("🧭 Planification du projet…")
        provider = self.router.default_provider()
        base = parse_prompt(prompt, engine=engine, dimension=dimension, title=title)
        spec = refine_spec(provider, prompt, base)
        if engine is not None:
            spec.engine = engine
        if dimension is not None:
            spec.dimension = dimension
        if title:
            spec.title = title
        emit(f"🧩 Spéc : {spec.title} — {spec.engine.value} {spec.dimension.value} "
             f"({spec.genre})")

        # 2) Découpage -----------------------------------------------------
        graph = build_task_graph(spec)
        for t in graph.tasks:
            t.status = "doing"
        emit(f"✂️ Découpage : {len(graph)} tâches distribuées aux agents.")

        # 3) Mémoire projet ------------------------------------------------
        project_root = Path(out_dir) / spec.slug
        memory = ProjectMemory(project_root)
        memory.set_spec(spec)
        memory.record_decision("architect", "Moteur & dimension",
                               f"{spec.engine.value} / {spec.dimension.value}",
                               "déduit de la demande")
        memory.record_decision("game_designer", "Objectif",
                               "Ramasser toutes les pièces", "boucle v1 réaliste")

        # 4) Travail de l'équipe -------------------------------------------
        emit("👥 L'équipe d'agents travaille…")
        team = AgentTeam(spec, self.router, memory)
        results = team.collaborate(
            graph.by_role(),
            on_agent=lambda r: emit(f"   {r.label} — {r.summary[:64]}"),
        )
        for t in graph.tasks:
            t.status = "done"

        # 5) Build ---------------------------------------------------------
        emit("🏗️ Génération du projet (build)…")
        generator = get_generator(spec.engine, llm=provider)
        files = generator.build_files(spec)
        project = generator.write(spec, out_dir, files)
        memory.set_manifest(project.files)

        # 6) Tests automatisés --------------------------------------------
        emit("🧪 Tests automatisés…")
        checks = run_checks(files, spec)
        n_ok = sum(1 for c in checks if c.ok)
        emit(f"   {'✅' if n_ok == len(checks) else '❌'} {n_ok}/{len(checks)} vérifications")

        # 7) Boucle de correction (bornée) --------------------------------
        fixes: List[str] = []
        iterations = 0
        while not all(c.ok for c in checks) and iterations < 2:
            iterations += 1
            emit(f"🐞 Correction — itération {iterations}…")
            files = generator.build_files(spec)
            project = generator.write(spec, out_dir, files)
            rechecked = run_checks(files, spec)
            for before, after in zip(checks, rechecked):
                if (not before.ok) and after.ok:
                    fixes.append(f"Corrigé : {after.name}")
            checks = rechecked
        if not all(c.ok for c in checks):
            for t in graph.tasks:
                if t.role_key in ("qa_tester", "bug_fixer"):
                    t.status = "failed"

        # 8) Rapport -------------------------------------------------------
        emit("📚 Rédaction du rapport…")
        report = BuildReport(
            prompt=prompt, spec=spec, provider_summary=self._provider_summary(),
            tasks=graph.tasks, agent_results=results, files=project.files,
            checks=checks, fixes=fixes, duration_s=time.time() - start,
            project_root=project.root, events=events,
        )
        report.write(project.root)
        memory.save()

        # 9) Historique (undo/redo) ---------------------------------------
        History(project.root).snapshot("autopilot build")

        emit(f"✅ Terminé : {project.root}")
        return report

    def _provider_summary(self) -> str:
        provider = self.router.default_provider()
        return provider.name if provider else "hors-ligne (déterministe)"
