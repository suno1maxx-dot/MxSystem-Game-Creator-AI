"""Vérifications automatisées (les « tests » du mode Autopilot).

On valide la structure du projet généré sans avoir besoin d'installer les
moteurs :

* Godot : scène `.tscn` cohérente (références de ressources + hiérarchie de
  nœuds), scripts GDScript propres, scène principale référencée ;
* Unity : scripts C# équilibrés, classes = noms de fichiers, bootstrap présent ;
* Unreal : module implémenté, GameMode correct, C++/C# équilibrés.
"""

from __future__ import annotations

import re
from typing import Dict, List, Tuple

from .report import CheckResult


# --------------------------------------------------------------------------- #
# Godot                                                                        #
# --------------------------------------------------------------------------- #

def validate_tscn(text: str) -> Tuple[bool, str]:
    ext_ids = set(re.findall(r'\[ext_resource[^\]]*id="([^"]+)"', text))
    sub_ids = set(re.findall(r'\[sub_resource[^\]]*id="([^"]+)"', text))
    for ref in re.findall(r'ExtResource\("([^"]+)"\)', text):
        if ref not in ext_ids:
            return False, f"ExtResource({ref}) non défini"
    for ref in re.findall(r'SubResource\("([^"]+)"\)', text):
        if ref not in sub_ids:
            return False, f"SubResource({ref}) non défini"
    paths = set()
    for m in re.finditer(r'\[node name="([^"]+)" type="[^"]+"(?: parent="([^"]*)")?', text):
        name, parent = m.group(1), m.group(2)
        if parent is None:
            paths.add(".")
            continue
        if not (parent == "." or parent in paths):
            return False, f"parent '{parent}' introuvable pour '{name}'"
        paths.add(name if parent == "." else f"{parent}/{name}")
    if not text.startswith("[gd_scene"):
        return False, "en-tête [gd_scene] manquant"
    return True, "structure valide"


def _godot_checks(files: Dict[str, str]) -> List[CheckResult]:
    out: List[CheckResult] = []
    tscn = files.get("scenes/main.tscn", "")
    ok, detail = validate_tscn(tscn) if tscn else (False, "scène absente")
    out.append(CheckResult("Scène Godot cohérente", ok, detail))

    proj = files.get("project.godot", "")
    out.append(CheckResult(
        "Scène principale référencée",
        'run/main_scene="res://scenes/main.tscn"' in proj,
        "project.godot → main.tscn"))

    gd_ok = True
    bad = ""
    for name, content in files.items():
        if name.endswith(".gd"):
            if "\t" in content:
                gd_ok, bad = False, f"{name}: tabulation"
                break
            if not content.startswith("extends "):
                gd_ok, bad = False, f"{name}: pas de 'extends'"
                break
    out.append(CheckResult("Scripts GDScript propres", gd_ok, bad or "OK"))
    return out


# --------------------------------------------------------------------------- #
# Unity / Unreal (C-like)                                                      #
# --------------------------------------------------------------------------- #

def _braces_balanced(text: str) -> bool:
    return text.count("{") == text.count("}")


def _unity_checks(files: Dict[str, str]) -> List[CheckResult]:
    out: List[CheckResult] = []
    gw = files.get("Assets/Scripts/GameWorld.cs", "")
    out.append(CheckResult(
        "Bootstrap de scène présent",
        "RuntimeInitializeOnLoadMethod" in gw,
        "GameWorld auto-construit la scène"))

    balanced = all(_braces_balanced(c) for n, c in files.items() if n.endswith(".cs"))
    out.append(CheckResult("Accolades C# équilibrées", balanced, "OK" if balanced else "déséquilibre"))

    name_ok = True
    bad = ""
    for name, content in files.items():
        if name.endswith(".cs"):
            stem = name.rsplit("/", 1)[-1][:-3]
            if f"class {stem}" not in content:
                name_ok, bad = False, f"{name}: classe != fichier"
                break
    out.append(CheckResult("Classes = noms de fichiers", name_ok, bad or "OK"))
    return out


def _unreal_checks(files: Dict[str, str]) -> List[CheckResult]:
    out: List[CheckResult] = []
    module_cpp = next((c for n, c in files.items()
                       if n.endswith(".cpp") and "IMPLEMENT_PRIMARY_GAME_MODULE" in c), "")
    out.append(CheckResult("Module de jeu implémenté", bool(module_cpp),
                           "IMPLEMENT_PRIMARY_GAME_MODULE"))

    gm = next((c for n, c in files.items() if n.endswith("MxGameMode.cpp")), "")
    out.append(CheckResult("GameMode configure le pawn", "DefaultPawnClass" in gm,
                           "DefaultPawnClass défini"))

    balanced = all(_braces_balanced(c) for n, c in files.items()
                   if n.endswith((".cpp", ".h", ".cs")))
    out.append(CheckResult("Accolades C++/C# équilibrées", balanced,
                           "OK" if balanced else "déséquilibre"))
    return out


# --------------------------------------------------------------------------- #
# Entrée                                                                        #
# --------------------------------------------------------------------------- #

def run_checks(files: Dict[str, str], spec) -> List[CheckResult]:
    checks: List[CheckResult] = [
        CheckResult("Fichiers de projet présents", len(files) >= 4,
                    f"{len(files)} fichiers"),
    ]
    engine = spec.engine.value
    if engine == "godot":
        checks += _godot_checks(files)
    elif engine == "unity":
        checks += _unity_checks(files)
    elif engine == "unreal":
        checks += _unreal_checks(files)
    return checks
