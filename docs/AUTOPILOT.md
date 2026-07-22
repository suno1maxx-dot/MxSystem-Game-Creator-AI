# Niveau 3 — Mode Autopilot

Tu écris une phrase, tu lances le build, et l'IA fait le reste.

```bash
mxsystem autopilot "Crée un jeu de survie coopératif"
mxsystem autopilot "un jeu de course 3D" -e unreal -d 3d
```

## Ce que fait l'Autopilot

```
🧭 Planifie le projet           (Game Designer + Architecte + spec)
✂️  Découpe le travail           (une tâche par agent)
👥 Distribue aux agents          (l'équipe travaille, phase par phase)
🏗️  Génère le code / les assets   (moteur Godot / Unity / Unreal)
🧪 Teste automatiquement         (vérifications structurelles = build-check)
🐞 Détecte et corrige            (boucle de correction bornée)
📚 Produit un rapport            (AUTOPILOT_REPORT.md)
```

Tu n'interviens que pour valider les grandes décisions (le choix du moteur/genre,
que tu peux forcer avec `-e` / `-d`).

## Le rapport

Chaque build écrit un `AUTOPILOT_REPORT.md` dans le projet, avec :

- le **plan** et l'état de chaque tâche ;
- les **contributions de chaque agent** (et le modèle utilisé) ;
- les **résultats des tests** automatisés ;
- les **corrections** appliquées ;
- la **liste des fichiers** et le **journal** d'exécution.

Voir un exemple : [`../examples/AutopilotUnreal3D/AUTOPILOT_REPORT.md`](../examples/AutopilotUnreal3D/AUTOPILOT_REPORT.md).

## Les tests automatisés

**1. Validation structurelle** (toujours, sans installer les moteurs) :

- **Godot** : scène `.tscn` cohérente (toutes les références de ressources et la
  hiérarchie des nœuds sont valides), scripts GDScript propres, scène principale
  référencée ;
- **Unity** : scripts C# équilibrés, classes = noms de fichiers, bootstrap présent ;
- **Unreal** : module implémenté, GameMode correct, C++/C# équilibrés.

**2. Compilation RÉELLE** (si le binaire du moteur est présent) :

- **Godot** : `godot --headless --check-only --script …` sur chaque script +
  import du projet ;
- **Unity** : `Unity -batchmode -quit -projectPath …` ;
- **Unreal** : build de l'éditeur via `RunUAT`.

Détection : `MXSYSTEM_GODOT_BIN`, `MXSYSTEM_UNITY_BIN`, `MXSYSTEM_UE_ROOT`, ou le
PATH (`godot`). **Si l'outil est absent, l'Autopilot n'échoue pas** : il se
contente de la validation structurelle. Statut visible via `mxsystem doctor`.

## La correction automatique

Quand une vérification échoue, l'agent **🐞 Correcteur de bugs** répare le
fichier fautif, puis on **re-teste** (boucle bornée) :

1. **Avec un LLM** : il demande une version corrigée du fichier et ne l'accepte
   que si les tests repassent au vert (jamais de régression) ;
2. **Sinon** : il restaure la version **de référence** du fichier, régénérée de
   façon déterministe.

La référence déterministe garantit qu'une corruption structurelle est **toujours
réparable**, même hors-ligne. Chaque correctif apparaît dans le rapport.

## Mémoire & historique

Chaque projet Autopilot obtient un dossier `.mxsystem/` :

- `memory.json` — spec, décisions, messages entre agents (cohérence entre sessions) ;
- `history/` — snapshots pour **annuler / rétablir** les modifications.

```bash
mxsystem history output/MonJeu --log
mxsystem history output/MonJeu --undo
mxsystem history output/MonJeu --redo
```

## Choisir le modèle

```bash
mxsystem autopilot "un rpg vue de dessus" -b ollama -m qwen2.5-coder:7b   # local
mxsystem autopilot "un platformer" -b offline                            # 100 % déterministe
mxsystem autopilot "un shooter" -b anthropic                             # cloud (clé requise)
```

## En Python

```python
from mxsystem import Autopilot

report = Autopilot(backend="auto").build(
    "Crée un jeu de survie coopératif",
    engine=None, dimension=None, out_dir="output",
    on_event=print,
)
print("Réussi :", report.passed, "→", report.project_root)
```
