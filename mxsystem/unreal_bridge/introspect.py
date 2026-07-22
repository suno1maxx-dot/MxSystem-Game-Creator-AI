"""Compréhension d'un projet Unreal : code C++ + config + Blueprints + assets.

Deux niveaux :

* **Hors-ligne (disque)** : `scan_project()` lit le `.uproject`, les classes C++
  (UCLASS + héritage), la config (GameMode par défaut), et catalogue les assets
  `Content/` (`.uasset`, `.umap`, Blueprints par convention `BP_`).
* **Live (éditeur)** : `asset_registry_script()` produit un script Python `unreal`
  qui interroge l'*Asset Registry* — la seule façon de classer correctement les
  Blueprints — et écrit le résultat en JSON, que le pont peut relire.

Objectif : donner aux agents une image fidèle du projet pour **éviter les
incohérences** (ne pas recréer une classe existante, respecter le GameMode…).
"""

from __future__ import annotations

import json
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

# class <MODULE>_API AName : public ABase
_CLASS_RE = re.compile(
    r"class\s+\w*_API\s+([AUFS]\w+)\s*:\s*public\s+([AUFS]\w+)")
_UPROJECT_MODULE_RE = re.compile(r'"Name"\s*:\s*"([^"]+)"')
_GAMEMODE_RE = re.compile(r"GlobalDefaultGameMode\s*=\s*(\S+)")

_SKIP = {"Binaries", "Intermediate", "Saved", "DerivedDataCache", ".git", ".mxsystem"}


@dataclass
class CppClass:
    name: str
    base: str
    file: str


@dataclass
class UnrealProjectModel:
    root: Path
    modules: List[str] = field(default_factory=list)
    cpp_classes: List[CppClass] = field(default_factory=list)
    default_game_mode: Optional[str] = None
    blueprints: List[str] = field(default_factory=list)
    maps: List[str] = field(default_factory=list)
    assets: Dict[str, int] = field(default_factory=dict)
    python_scripts: List[str] = field(default_factory=list)

    @property
    def class_names(self) -> List[str]:
        return [c.name for c in self.cpp_classes]

    def summary(self) -> str:
        lines = [f"Projet Unreal : {self.root.name}"]
        if self.modules:
            lines.append(f"  Modules : {', '.join(self.modules)}")
        if self.cpp_classes:
            lines.append("  Classes C++ :")
            for c in self.cpp_classes:
                lines.append(f"    - {c.name} : {c.base}  ({c.file})")
        if self.default_game_mode:
            lines.append(f"  GameMode par défaut : {self.default_game_mode}")
        if self.blueprints:
            lines.append(f"  Blueprints : {', '.join(self.blueprints)}")
        if self.maps:
            lines.append(f"  Niveaux (.umap) : {', '.join(self.maps)}")
        if self.assets:
            inv = ", ".join(f"{ext}×{n}" for ext, n in sorted(self.assets.items()))
            lines.append(f"  Assets : {inv}")
        if self.python_scripts:
            lines.append(f"  Scripts Python éditeur : {', '.join(self.python_scripts)}")
        return "\n".join(lines)

    def to_dict(self) -> dict:
        return {
            "root": str(self.root),
            "modules": self.modules,
            "cpp_classes": [c.__dict__ for c in self.cpp_classes],
            "default_game_mode": self.default_game_mode,
            "blueprints": self.blueprints,
            "maps": self.maps,
            "assets": self.assets,
            "python_scripts": self.python_scripts,
        }


def _iter_files(root: Path):
    for p in root.rglob("*"):
        if p.is_file() and not any(part in _SKIP for part in p.relative_to(root).parts):
            yield p


def scan_project(root) -> UnrealProjectModel:
    """Analyse un projet Unreal sur le disque (hors éditeur)."""
    root = Path(root)
    model = UnrealProjectModel(root=root)
    assets: Counter = Counter()

    for path in _iter_files(root):
        rel = path.relative_to(root)
        suffix = path.suffix.lower()

        if suffix == ".uproject":
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                model.modules = [m.get("Name", "?") for m in data.get("Modules", [])]
            except Exception:
                pass

        elif suffix in (".h", ".cpp"):
            try:
                text = path.read_text(encoding="utf-8")
            except Exception:
                continue
            for name, base in _CLASS_RE.findall(text):
                if name not in model.class_names:
                    model.cpp_classes.append(CppClass(name, base, str(rel)))

        elif path.name == "DefaultEngine.ini":
            m = _GAMEMODE_RE.search(path.read_text(encoding="utf-8", errors="ignore"))
            if m:
                model.default_game_mode = m.group(1).strip()

        elif suffix == ".uasset":
            assets[".uasset"] += 1
            stem = path.stem
            if stem.startswith("BP_") or "Blueprint" in str(rel):
                model.blueprints.append(stem)

        elif suffix == ".umap":
            assets[".umap"] += 1
            model.maps.append(path.stem)

        elif suffix in (".png", ".fbx", ".wav", ".mp3", ".tga"):
            assets[suffix] += 1

        elif suffix == ".py" and "Scripts" in str(rel):
            model.python_scripts.append(str(rel))

    model.assets = dict(assets)
    model.cpp_classes.sort(key=lambda c: c.name)
    model.blueprints.sort()
    return model


def asset_registry_script(output_json: str = "mx_assets.json") -> str:
    """Script Python `unreal` qui dumpe l'Asset Registry (classe les Blueprints)."""
    return f'''"""Dumpe l'Asset Registry Unreal en JSON — généré par MxSystem."""
import json
import unreal

reg = unreal.AssetRegistryHelpers.get_asset_registry()
assets = reg.get_all_assets()
out = []
for a in assets:
    try:
        out.append({{
            "name": str(a.asset_name),
            "class": str(a.asset_class_path.asset_name) if hasattr(a, "asset_class_path") else str(a.asset_class),
            "path": str(a.package_name),
        }})
    except Exception:
        pass

with open(r"{output_json}", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)

unreal.log("MxSystem : %d assets exportés vers {output_json}" % len(out))
'''
