# Scripts Python éditeur — AutopilotUnreal3D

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
