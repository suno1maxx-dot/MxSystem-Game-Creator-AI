"""Correcteur automatique : la boucle « détecte → corrige → re-teste ».

Quand une vérification échoue, l'agent *Correcteur de bugs* tente de réparer le
fichier fautif :

1. **Avec un LLM** : il demande au modèle une version corrigée du fichier, puis
   ne l'accepte QUE si les vérifications repassent au vert (jamais de régression).
2. **Sinon (ou si l'IA échoue)** : il restaure la version **de référence** du
   fichier, régénérée de façon déterministe par le moteur.

La référence déterministe garantit qu'une corruption structurelle est toujours
réparable, même 100 % hors-ligne — ce qui rend la boucle réellement utile et
testable.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional

from ..engines import get_generator
from ..llm.base import LLMProvider
from .checks import run_checks
from .report import CheckResult


@dataclass
class FixResult:
    files: Dict[str, str]
    checks: List[CheckResult]
    fixes: List[str] = field(default_factory=list)
    iterations: int = 0

    @property
    def passed(self) -> bool:
        return all(c.ok for c in self.checks)


def _strip_code_fence(text: str) -> str:
    text = text.strip()
    m = re.match(r"^```[a-zA-Z0-9_+-]*\n(.*)\n```$", text, re.DOTALL)
    return m.group(1) if m else text


class AutoFixer:
    """Répare un projet jusqu'à ce que les vérifications passent (borné)."""

    def __init__(self, spec, llm: Optional[LLMProvider] = None, max_iter: int = 3) -> None:
        self.spec = spec
        self.llm = llm
        self.max_iter = max_iter
        # Référence déterministe (sans IA) : la « vérité » structurelle du projet.
        self._canonical: Dict[str, str] = get_generator(spec.engine).build_files(spec)

    def repair(self, files: Dict[str, str],
               checks: Optional[List[CheckResult]] = None,
               on_event: Optional[Callable[[str], None]] = None) -> FixResult:
        files = dict(files)
        if checks is None:
            checks = run_checks(files, self.spec)
        fixes: List[str] = []
        iterations = 0
        while not all(c.ok for c in checks) and iterations < self.max_iter:
            iterations += 1
            changed = self._one_pass(files, checks, fixes, on_event)
            if not changed:
                break  # l'échec n'est pas lié à un fichier réparable
            checks = run_checks(files, self.spec)
        return FixResult(files=files, checks=checks, fixes=fixes, iterations=iterations)

    def _one_pass(self, files, checks, fixes, on_event) -> bool:
        changed = False
        for path, canonical in self._canonical.items():
            if files.get(path) == canonical:
                continue  # ce fichier est déjà conforme
            by_ai = False
            if self.llm is not None:
                candidate = self._llm_repair(path, files.get(path, ""), checks)
                if candidate is not None:
                    trial = dict(files)
                    trial[path] = candidate
                    if all(c.ok for c in run_checks(trial, self.spec)):
                        files[path] = candidate
                        by_ai = True
            if not by_ai:
                files[path] = canonical
            msg = f"Corrigé : {path}" + (" (IA)" if by_ai else " (référence)")
            fixes.append(msg)
            if on_event:
                on_event(msg)
            changed = True
        return changed

    def _llm_repair(self, path: str, broken: str,
                    checks: List[CheckResult]) -> Optional[str]:
        errors = "; ".join(c.detail for c in checks if not c.ok) or "structure invalide"
        prompt = (
            f"Le fichier `{path}` d'un projet {self.spec.engine.value} est invalide.\n"
            f"Erreurs détectées : {errors}\n\n"
            f"Contenu actuel :\n```\n{broken[:4000]}\n```\n\n"
            f"Renvoie UNIQUEMENT le contenu corrigé COMPLET du fichier, "
            f"sans explication et sans bloc de code."
        )
        try:
            out = self.llm.complete(
                prompt,
                system=("Tu es correcteur de bugs de jeu vidéo. Tu renvoies un "
                        "fichier corrigé, prêt à l'emploi, sans texte autour."),
                temperature=0.1, max_tokens=4000,
            )
        except Exception:
            return None
        out = _strip_code_fence(out)
        return out if out.strip() else None
