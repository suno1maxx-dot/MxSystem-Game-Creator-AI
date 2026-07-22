"""Génération de scripts Python pour l'éditeur Unreal.

Ces scripts utilisent l'API `unreal.*` : exécutés **dans l'éditeur** (console
Python, menu *Tools → Execute Python Script*, ou via le pont HTTP), ils
*agissent réellement* dans le niveau — ils ne se contentent pas de produire du
texte. Ils construisent un niveau persistant : sol, point d'apparition, pièces,
puis sauvegarde.

C'est complémentaire du `GameMode` C++ généré (qui, lui, crée le monde au
lancement) : ici, les acteurs sont réellement placés et sauvegardés dans la map.

Compatibilité : on privilégie les *Editor Subsystems* (UE5.1+) avec repli sur
`EditorLevelLibrary` (UE plus anciens).
"""

from __future__ import annotations

from typing import Dict, List, Tuple

_HELPERS = '''import unreal

# --- Helpers compatibles multi-versions d'Unreal ---------------------------

def _actor_subsystem():
    try:
        return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    except Exception:
        return None


def spawn(cls, x, y, z):
    loc = unreal.Vector(x, y, z)
    rot = unreal.Rotator(0.0, 0.0, 0.0)
    sub = _actor_subsystem()
    if sub:
        return sub.spawn_actor_from_class(cls, loc, rot)
    return unreal.EditorLevelLibrary.spawn_actor_from_class(cls, loc, rot)


def load_mesh(path):
    return unreal.EditorAssetLibrary.load_asset(path)


def save_level():
    try:
        sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        sub.save_current_level()
    except Exception:
        try:
            unreal.EditorLevelLibrary.save_current_level()
        except Exception as exc:
            unreal.log_warning("Sauvegarde manuelle requise : %s" % exc)
'''


def _coin_points() -> List[Tuple[int, int]]:
    return [(400, 400), (-400, 400), (400, -400), (-400, -400), (0, 0)]


def build_level_script(spec) -> str:
    coins = "\n".join(
        f"    coin = spawn(unreal.StaticMeshActor, {x}, {y}, 100)\n"
        f"    coin.static_mesh_component.set_static_mesh(cyl)\n"
        f"    coin.set_actor_scale3d(unreal.Vector(0.8, 0.8, 0.1))\n"
        f"    coin.set_actor_label('Coin_{i}')"
        for i, (x, y) in enumerate(_coin_points(), start=1)
    )
    return f'''"""Construit le niveau de « {spec.title} » dans l'éditeur Unreal.

Généré par MxSystem Game Creator AI.
À lancer dans Unreal : Tools -> Execute Python Script… (ou la console Python),
ou via le pont HTTP MxSystem (Remote Control).
"""
{_HELPERS}

def build():
    unreal.log("MxSystem : construction du niveau « {spec.title} »…")

    # Sol
    cube = load_mesh("/Engine/BasicShapes/Cube.Cube")
    floor = spawn(unreal.StaticMeshActor, 0, 0, -50)
    floor.static_mesh_component.set_static_mesh(cube)
    floor.set_actor_scale3d(unreal.Vector(40.0, 40.0, 1.0))
    floor.set_actor_label("Floor")

    # Point d'apparition du joueur
    start = spawn(unreal.PlayerStart, 0, 0, 120)
    start.set_actor_label("PlayerStart")

    # Pièces à ramasser
    cyl = load_mesh("/Engine/BasicShapes/Cylinder.Cylinder")
{coins}

    save_level()
    unreal.log("MxSystem : niveau construit et sauvegardé.")


build()
'''


def editor_readme(spec) -> str:
    return f"""# Scripts Python éditeur — {spec.title}

Ces scripts *agissent directement dans l'éditeur Unreal* via l'API `unreal.*`.

## Prérequis (une seule fois)
Dans Unreal : **Edit → Plugins** → active :
- **Python Editor Script Plugin**
- **Editor Scripting Utilities**
- (facultatif, pour le pont HTTP) **Remote Control API**

Redémarre l'éditeur.

## Lancer `mx_build_level.py`
Au choix :
1. **Menu** : *Tools → Execute Python Script…* → sélectionne `mx_build_level.py`.
2. **Console Python** (fenêtre *Output Log* → onglet *Cmd* → mode *Python*) :
   ```python
   exec(open(r"Scripts/Python/mx_build_level.py").read())
   ```
3. **À distance** (éditeur ouvert, Remote Control actif) :
   ```bash
   python -m mxsystem unreal-run Scripts/Python/mx_build_level.py
   ```

Le script crée le **sol**, un **PlayerStart** et les **pièces**, puis sauvegarde
le niveau courant. Combine-le avec le `GameMode` C++ généré pour un jeu complet.
"""


def editor_scripts(spec) -> Dict[str, str]:
    """Fichiers de scripts éditeur à inclure dans un projet Unreal généré."""
    return {
        "Scripts/Python/mx_build_level.py": build_level_script(spec),
        "Scripts/Python/README.md": editor_readme(spec),
    }
