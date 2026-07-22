"""Rapport de build produit par le mode Autopilot."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import List


@dataclass
class CheckResult:
    name: str
    ok: bool
    detail: str = ""


@dataclass
class BuildReport:
    prompt: str
    spec: object
    provider_summary: str
    tasks: List[object] = field(default_factory=list)
    agent_results: List[object] = field(default_factory=list)
    files: List[str] = field(default_factory=list)
    checks: List[CheckResult] = field(default_factory=list)
    fixes: List[str] = field(default_factory=list)
    duration_s: float = 0.0
    project_root: Path = field(default_factory=Path)
    events: List[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(c.ok for c in self.checks) if self.checks else True

    @property
    def failed_checks(self) -> List[CheckResult]:
        return [c for c in self.checks if not c.ok]

    def to_markdown(self) -> str:
        s = self.spec
        ok_icon = "✅" if self.passed else "❌"
        lines = [
            f"# 🚀 Rapport Autopilot — {s.title}",
            "",
            f"> Demande : « {self.prompt} »",
            "",
            f"- **Statut** : {ok_icon} {'Réussi' if self.passed else 'Échecs détectés'}",
            f"- **Moteur** : {s.engine.value} · **Dimension** : {s.dimension.value} · "
            f"**Genre** : {s.genre}",
            f"- **Modèle(s) IA** : {self.provider_summary}",
            f"- **Fichiers produits** : {len(self.files)}",
            f"- **Durée** : {self.duration_s:.2f} s",
            f"- **Projet** : `{self.project_root}`",
            "",
            "## 🗺️ Plan & tâches",
            "",
            "| # | Phase | Agent | Tâche | Statut |",
            "|---|-------|-------|-------|--------|",
        ]
        for t in self.tasks:
            status = {"done": "✅", "failed": "❌", "todo": "⏳", "doing": "🔄"}.get(
                getattr(t, "status", "done"), "✅")
            lines.append(f"| {t.id} | {t.phase} | {t.role_key} | {t.title} | {status} |")

        lines += ["", "## 👥 Contributions de l'équipe", ""]
        for r in self.agent_results:
            lines.append(f"### {r.label}  _(via {r.provider})_")
            lines.append("")
            lines.append(r.detail if r.detail else r.summary)
            lines.append("")

        lines += ["## 🧪 Tests automatisés", "",
                  "| Vérification | Résultat | Détail |", "|---|---|---|"]
        for c in self.checks:
            lines.append(f"| {c.name} | {'✅' if c.ok else '❌'} | {c.detail} |")

        lines += ["", "## 🐞 Corrections", ""]
        if self.fixes:
            for f in self.fixes:
                lines.append(f"- {f}")
        else:
            lines.append("- Aucune correction nécessaire (vérifications passées).")

        lines += ["", "## 📂 Fichiers générés", "", "```"]
        lines += self.files
        lines += ["```", "",
                  "## ▶️ Journal", ""]
        for e in self.events:
            lines.append(f"- {e}")
        lines += ["", "---",
                  f"_Rapport généré par MxSystem Autopilot le "
                  f"{time.strftime('%Y-%m-%d %H:%M:%S')}._"]
        return "\n".join(lines)

    def write(self, root) -> Path:
        path = Path(root) / "AUTOPILOT_REPORT.md"
        path.write_text(self.to_markdown(), encoding="utf-8")
        return path
