# Pont Unreal — agir *dans* l'éditeur

MxSystem ne fait pas que générer du texte pour Unreal : il produit de **vrais
scripts Python éditeur** (API `unreal.*`) qui **agissent dans le niveau**, et il
inclut un **client HTTP** pour les envoyer à un éditeur ouvert.

## 1. Scripts Python éditeur (toujours disponibles, hors-ligne)

Chaque projet Unreal généré contient :

```
Scripts/Python/
  mx_build_level.py   # construit le niveau : sol, PlayerStart, pièces, sauvegarde
  README.md           # comment le lancer
```

Ces scripts utilisent l'API d'édition d'Unreal (spawn d'acteurs, meshes de base,
sauvegarde de la map) et sont compatibles multi-versions (Editor Subsystems
UE5.1+ avec repli sur `EditorLevelLibrary`).

### Les lancer dans l'éditeur

1. **Edit → Plugins** : active *Python Editor Script Plugin* et *Editor Scripting
   Utilities* (une seule fois, puis redémarre).
2. *Tools → Execute Python Script…* → choisis `mx_build_level.py`.
   *(ou, dans l'Output Log en mode Python : `exec(open("Scripts/Python/mx_build_level.py").read())`)*

Le niveau se construit tout seul, et les acteurs sont **sauvegardés dans la map**.

> Complémentaire du `GameMode` C++ généré : celui-ci crée le monde **au
> lancement** (runtime), tandis que le script éditeur place des acteurs
> **persistants** dans le niveau.

## 2. Pont HTTP (quand l'éditeur est ouvert)

Avec le plugin **Remote Control API** activé, Unreal expose un serveur HTTP
(`http://localhost:30010`). MxSystem peut alors exécuter un script **à distance** :

```bash
# Éditeur Unreal ouvert + Remote Control actif :
mxsystem unreal-run output/MonJeu/Scripts/Python/mx_build_level.py
```

En Python :

```python
from mxsystem.unreal_bridge import UnrealBridge

bridge = UnrealBridge()          # http://localhost:30010 par défaut
if bridge.available():
    bridge.run_python('unreal.log("Bonjour depuis MxSystem")')
    bridge.run_script_file("output/MonJeu/Scripts/Python/mx_build_level.py")
```

Si l'éditeur n'est pas lancé, `available()` renvoie `False` (aucune erreur) : la
génération de scripts, elle, reste toujours possible.

Vérifier l'état : `mxsystem doctor` affiche `Pont Unreal (Remote Control) [actif / éditeur non ouvert]`.

## 3. Compréhension du projet

MxSystem sait **lire un projet Unreal** pour éviter les incohérences (ne pas
recréer une classe existante, respecter le GameMode…).

### Hors-ligne (disque)

```bash
mxsystem unreal-scan output/MonJeu
```

Analyse le `.uproject` (modules), les **classes C++** (UCLASS + héritage), la
**config** (GameMode par défaut), les **Blueprints** et les **assets** de
`Content/`, et les scripts Python éditeur.

```python
from mxsystem.unreal_bridge import scan_project
model = scan_project("output/MonJeu")
print(model.class_names)          # ['AMxCharacter', 'AMxCoin', 'AMxGameMode']
print(model.default_game_mode)    # /Script/MonJeu.MxGameMode
```

L'Autopilot lance ce scan automatiquement pour les projets Unreal et enregistre
les classes détectées dans la **mémoire projet**, pour que les agents en tiennent
compte.

### Live (éditeur) — classification correcte des Blueprints

Seul l'*Asset Registry* d'Unreal distingue proprement un Blueprint d'un autre
asset. Avec l'éditeur ouvert :

```python
from mxsystem.unreal_bridge import UnrealBridge
assets = UnrealBridge().scan_assets()   # [{name, class, path}, …]
```

## Ce qui est réel aujourd'hui vs à venir

| Fonction | État |
|---|---|
| Génération de scripts Python éditeur | ✅ maintenant (hors-ligne) |
| Client HTTP Remote Control (run_python / run_script_file) | ✅ prêt (Unreal ouvert) |
| Lecture du projet — code C++ + config + inventaire assets/BP | ✅ maintenant (`scan_project`) |
| Classification fine des Blueprints via l'Asset Registry | ✅ prêt (`scan_assets`, Unreal ouvert) |
| Parsing des **graphes** Blueprint (nœuds/connexions) | 🔜 roadmap |
| Historique in-editor natif (au-delà des snapshots fichiers) | 🔜 roadmap |
