"""Compilation / validation RÉELLE via les outils des moteurs (si présents).

Contrairement aux vérifications structurelles (toujours disponibles), ces
« toolchains » lancent le vrai binaire du moteur pour valider le projet :

* Godot  : `godot --headless --check-only --script <fichier.gd>` (analyse de
  chaque script) + import du projet ;
* Unity  : `Unity -batchmode -quit -projectPath …` (compilation) ;
* Unreal : build de l'éditeur via `RunUAT` / UnrealBuildTool.

Détection des binaires (dans l'ordre) :
* variables d'environnement `MXSYSTEM_GODOT_BIN`, `MXSYSTEM_UNITY_BIN`,
  `MXSYSTEM_UE_ROOT` ;
* sinon, recherche dans le PATH (`godot`, `godot4`).

Si l'outil est absent, `available()` renvoie `False` et l'Autopilot se contente
de la validation structurelle — sans jamais échouer à cause d'un outil manquant.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path
from typing import List, Optional, Tuple

from ..core.spec import Engine
from .report import CheckResult


def _run(argv: List[str], timeout: float = 180.0) -> Tuple[int, str]:
    try:
        proc = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
        return proc.returncode, (proc.stdout or "") + (proc.stderr or "")
    except FileNotFoundError:
        return 127, "binaire introuvable"
    except subprocess.TimeoutExpired:
        return 124, "délai dépassé"
    except Exception as exc:  # pragma: no cover - robustesse
        return 1, str(exc)


class Toolchain:
    name = "base"

    def available(self) -> bool:
        raise NotImplementedError

    def check(self, project_root, spec) -> List[CheckResult]:
        raise NotImplementedError


class GodotToolchain(Toolchain):
    name = "godot"

    def __init__(self) -> None:
        self.bin = (os.environ.get("MXSYSTEM_GODOT_BIN")
                    or shutil.which("godot")
                    or shutil.which("godot4"))

    def available(self) -> bool:
        return bool(self.bin)

    def check(self, project_root, spec) -> List[CheckResult]:
        root = Path(project_root)
        results: List[CheckResult] = []

        # 1) Analyse syntaxique de chaque script GDScript.
        for gd in sorted(root.rglob("*.gd")):
            code, out = _run([self.bin, "--headless", "--check-only",
                              "--script", str(gd)], timeout=60)
            ok = code == 0
            detail = "OK" if ok else (out.strip().splitlines()[-1][:120]
                                      if out.strip() else f"code {code}")
            results.append(CheckResult(f"godot --check-only {gd.name}", ok, detail))

        # 2) Import / ouverture du projet (surface les erreurs de scène).
        code, out = _run([self.bin, "--headless", "--path", str(root),
                          "--quit-after", "2"], timeout=120)
        has_err = "SCRIPT ERROR" in out or "ERROR:" in out
        results.append(CheckResult(
            "godot import du projet",
            code in (0, None) and not has_err,
            "OK" if not has_err else "erreurs à l'import"))
        return results


class UnityToolchain(Toolchain):
    name = "unity"

    def __init__(self) -> None:
        self.bin = os.environ.get("MXSYSTEM_UNITY_BIN")

    def available(self) -> bool:
        return bool(self.bin)

    def argv(self, project_root) -> List[str]:
        return [self.bin, "-batchmode", "-quit", "-nographics",
                "-projectPath", str(project_root), "-logFile", "-"]

    def check(self, project_root, spec) -> List[CheckResult]:
        code, out = _run(self.argv(project_root), timeout=600)
        ok = code == 0 and "Compilation failed" not in out
        return [CheckResult("unity -batchmode (compilation)", ok,
                            "OK" if ok else "échec de compilation")]


class UnrealToolchain(Toolchain):
    name = "unreal"

    def __init__(self) -> None:
        self.root = os.environ.get("MXSYSTEM_UE_ROOT")

    def _runuat(self) -> Optional[str]:
        if not self.root:
            return None
        for rel in ("Engine/Build/BatchFiles/RunUAT.sh",
                    "Engine/Build/BatchFiles/RunUAT.bat"):
            p = Path(self.root) / rel
            if p.exists():
                return str(p)
        return None

    def available(self) -> bool:
        return self._runuat() is not None

    def check(self, project_root, spec) -> List[CheckResult]:
        uat = self._runuat()
        uproject = next(Path(project_root).glob("*.uproject"), None)
        if not uat or not uproject:
            return [CheckResult("unreal build", False, "RunUAT ou .uproject introuvable")]
        code, out = _run([uat, "BuildEditor", f"-project={uproject}"], timeout=600)
        ok = code == 0
        return [CheckResult("unreal BuildEditor", ok, "OK" if ok else f"code {code}")]


_TOOLCHAINS = {
    Engine.GODOT: GodotToolchain,
    Engine.UNITY: UnityToolchain,
    Engine.UNREAL: UnrealToolchain,
}


def detect_toolchain(engine: Engine) -> Optional[Toolchain]:
    """Renvoie la toolchain du moteur si son binaire est disponible, sinon None."""
    cls = _TOOLCHAINS.get(engine)
    if cls is None:
        return None
    tc = cls()
    return tc if tc.available() else None
