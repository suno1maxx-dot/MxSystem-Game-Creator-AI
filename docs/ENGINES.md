# Guide des moteurs

Comment ouvrir et lancer les projets générés par MxSystem, moteur par moteur.

---

## 🟦 Godot 4 (2D & 3D) — *jouable immédiatement*

Godot lit des fichiers **texte** (`project.godot`, `.tscn`, `.gd`), donc MxSystem
écrit un jeu complet sans jamais ouvrir l'éditeur.

**Lancer :**
1. Ouvre Godot 4.3+.
2. *Importer* → sélectionne `project.godot` dans le dossier généré.
3. Appuie sur **F5**.

**Contenu généré :**
- `project.godot` — configuration (scène principale, résolution, rendu).
- `scenes/main.tscn` — la scène (sol, plateformes/murs, joueur, pièces, HUD).
- `scripts/game.gd` — score & victoire.
- `scripts/player.gd` — déplacement (plateforme, vue de dessus ou 3D).
- `scripts/coin.gd` — pièces à ramasser.

**Astuce :** les commandes utilisent les actions intégrées de Godot
(`ui_left`, `ui_right`, `ui_up`, `ui_down`, `ui_accept`, `ui_cancel`), donc **aucune
configuration d'entrées** n'est nécessaire — flèches + Espace + Échap fonctionnent
d'origine.

---

## 🟩 Unity (2D & 3D) — *scène auto-construite*

Les scènes Unity (`.unity`) sont un YAML complexe lié à des GUID. Plutôt que de
risquer un fichier de scène cassé, MxSystem génère des **scripts C# qui
construisent le jeu au lancement** via `[RuntimeInitializeOnLoadMethod]`.

**Lancer (option A — ouvrir le dossier) :**
1. Unity Hub → *Add* → *Add project from disk* → sélectionne le dossier généré.
2. Ouvre le projet, puis **Play**.

**Lancer (option B — projet vierge) :**
1. Crée un projet vide (modèle 2D ou 3D).
2. Copie le dossier `Assets/` du projet généré dans le tien.
3. **Play**.

**Contenu généré :**
- `Assets/Scripts/GameWorld.cs` — construit caméra, sol, joueur, pièces au démarrage.
- `Assets/Scripts/PlayerController.cs` — 2D (`Rigidbody2D`) ou 3D (`CharacterController`).
- `Assets/Scripts/Coin.cs` — pièce (trigger).
- `Assets/Scripts/GameManager.cs` — score + HUD (`OnGUI`).
- `Packages/manifest.json`, `ProjectSettings/ProjectVersion.txt`.

> Entrées : *Input Manager* classique (`Horizontal`/`Vertical`, `Espace`). Ne pas
> installer le package *Input System* pour ce projet.

---

## 🟥 Unreal Engine 5 (3D) — *squelette C++*

Unreal utilise des niveaux `.umap` binaires : impossibles à écrire de façon fiable
hors éditeur. MxSystem génère un **squelette C++ compilable** dont le `GameMode`
crée le sol, le joueur et les pièces **par code**, pour que n'importe quel niveau
vide devienne jouable.

**Lancer :**
1. Clic droit sur `*.uproject` → *Generate Visual Studio / Xcode project files*.
2. Compile le module (via l'IDE, ou l'éditeur le propose au 1er lancement).
3. Ouvre un **niveau vide** dans l'éditeur, puis **Play**.

**Contenu généré :**
- `*.uproject`, `Source/*.Target.cs`, `*.Build.cs`, module `*.cpp/.h`.
- `MxCharacter` — personnage jouable (SpringArm + caméra + mesh, saut).
- `MxCoin` — pièce (sphère de trigger + mesh rotatif).
- `MxGameMode` — crée le sol + les pièces, gère le score, l'affiche à l'écran.
- `Config/DefaultEngine.ini` (GameMode par défaut), `DefaultInput.ini` (ZQSD/WASD).

> Entrées : *axis/action mappings* classiques (compatibles UE5). Requiert un
> compilateur C++ (Visual Studio, Xcode ou équivalent).

---

## Tableau récapitulatif

| | Godot | Unity | Unreal |
|---|:--:|:--:|:--:|
| 2D | ✅ | ✅ | — |
| 3D | ✅ | ✅ | ✅ |
| Jouable sans éditeur | ✅ | ❌ (Play requis) | ❌ (compilation requise) |
| Langage | GDScript | C# | C++ |
| Idéal pour débuter | ⭐⭐⭐ | ⭐⭐ | ⭐ |
