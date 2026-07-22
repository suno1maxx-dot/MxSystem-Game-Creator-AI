# Exemples de jeux générés

Ces projets ont été générés par MxSystem en **mode hors-ligne** (sans IA), pour
te montrer à quoi ressemble la sortie. Tu peux les ouvrir directement.

| Dossier | Moteur | Type | Comment lancer |
|---|---|---|---|
| [`GodotPlatformer2D/`](GodotPlatformer2D/) | Godot 4 | Plateforme 2D | *Importer* `project.godot` → **F5** |
| [`GodotTopDown2D/`](GodotTopDown2D/) | Godot 4 | Vue de dessus 2D | *Importer* `project.godot` → **F5** |
| [`GodotCollector3D/`](GodotCollector3D/) | Godot 4 | Collecte 3D | *Importer* `project.godot` → **F5** |
| [`UnityPlatformer2D/`](UnityPlatformer2D/) | Unity | Plateforme 2D | Ajouter le dossier dans Unity Hub → **Play** |
| [`UnrealCollector3D/`](UnrealCollector3D/) | Unreal | Collecte 3D | *Generate project files* → compiler → **Play** |

**Commandes communes :** flèches = se déplacer, Espace = sauter, Échap = quitter.
But : ramasser toutes les pièces.

## Les régénérer toi-même

```bash
python -m mxsystem generate "un jeu de plateforme 2D avec des pièces" -e godot -d 2d -o examples -t GodotPlatformer2D
python -m mxsystem generate "vue de dessus, ramasser des pièces"       -e godot -d 2d -o examples -t GodotTopDown2D
python -m mxsystem generate "un jeu 3D de collecte"                    -e godot -d 3d -o examples -t GodotCollector3D
python -m mxsystem generate "un platformer 2D"                        -e unity -d 2d -o examples -t UnityPlatformer2D
python -m mxsystem generate "un jeu 3D de collecte"                   -e unreal -d 3d -o examples -t UnrealCollector3D
```

> Note : le mode par défaut (`auto`) utiliserait ton IA locale (Ollama) si elle
> est disponible. Ici, ils ont été générés avec `--no-llm` pour être 100 %
> reproductibles.
