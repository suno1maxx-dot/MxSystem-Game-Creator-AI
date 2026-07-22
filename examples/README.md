# Exemples générés

Projets produits par MxSystem en **mode hors-ligne** (sans IA), pour montrer la
sortie réelle. Ouvre-les directement.

## Niveau 1 — jeux par moteur

| Dossier | Moteur | Type | Lancer |
|---|---|---|---|
| [`GodotPlatformer2D/`](GodotPlatformer2D/) | Godot 4 | Plateforme 2D | *Importer* `project.godot` → **F5** |
| [`GodotTopDown2D/`](GodotTopDown2D/) | Godot 4 | Vue de dessus 2D | *Importer* `project.godot` → **F5** |
| [`GodotCollector3D/`](GodotCollector3D/) | Godot 4 | Collecte 3D | *Importer* `project.godot` → **F5** |
| [`UnityPlatformer2D/`](UnityPlatformer2D/) | Unity | Plateforme 2D | Unity Hub → **Play** |
| [`UnrealCollector3D/`](UnrealCollector3D/) | Unreal | Collecte 3D | *Generate project files* → compiler → **Play** |

Le projet Unreal contient aussi `Scripts/Python/mx_build_level.py` : un script
**éditeur** qui construit le niveau (sol, PlayerStart, pièces) via l'API `unreal.*`.

## Niveau 3 — Autopilot

| Dossier | Contenu |
|---|---|
| [`AutopilotUnreal3D/`](AutopilotUnreal3D/) | Projet Unreal + [`AUTOPILOT_REPORT.md`](AutopilotUnreal3D/AUTOPILOT_REPORT.md) (plan, contributions des 13 agents, tests) + `.mxsystem/memory.json` |

> 👉 Regarde [`AutopilotUnreal3D/AUTOPILOT_REPORT.md`](AutopilotUnreal3D/AUTOPILOT_REPORT.md)
> pour voir l'équipe d'agents au travail et les tests automatisés.

## Régénérer soi-même

```bash
# Niveau 1
mxsystem generate "un jeu de plateforme 2D avec des pièces" -e godot -d 2d -o examples -t GodotPlatformer2D
mxsystem generate "un jeu 3D de collecte" -e unreal -d 3d -o examples -t UnrealCollector3D

# Niveau 3 (Autopilot)
mxsystem autopilot "Crée un jeu 3D de survie où l'on ramasse des ressources" -e unreal -d 3d -o examples -t AutopilotUnreal3D --no-llm
```

> Générés avec `--no-llm` pour être 100 % reproductibles. En mode `auto`,
> MxSystem utiliserait ton IA locale (Ollama) si disponible.
