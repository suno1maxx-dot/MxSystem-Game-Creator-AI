# 🎮 MxSystem Game Creator AI

**Une équipe d'agents IA locale qui crée des jeux 2D et 3D pour Godot, Unity et Unreal — à partir d'une simple phrase.**

Trois niveaux, une même promesse : **tout tourne en local**, et **ça produit
toujours un jeu jouable** — même 100 % hors-ligne, sans aucun modèle installé.

```bash
# Niveau 1 — une IA génère un jeu
mxsystem generate "un jeu de plateforme 2D avec des pièces"

# Niveau 2 — une équipe de 13 agents spécialisés
mxsystem team "un jeu 3D de collecte"

# Niveau 3 — Autopilot : plan → agents → build → tests → correction → rapport
mxsystem autopilot "Crée un jeu de survie coopératif"
```

---

## ✨ Points clés

- 🧠 **Local d'abord** — Ollama ou serveur compatible OpenAI (LM Studio, vLLM…)
  sur ta machine. Aucune donnée envoyée, aucune clé obligatoire.
- 🔌 **Marche toujours, même sans IA** — générateurs déterministes : un jeu
  jouable et testé, hors-ligne.
- 👥 **Niveau 2 — Équipe d'agents** : 13 rôles (Game Designer, Architecte,
  Programmeur, UI, World Builder, QA, Bug Fixer…) qui **collaborent**.
- 🚀 **Niveau 3 — Autopilot** : planifie, distribue, génère, **teste**, **corrige**
  (IA ou référence déterministe), et produit un **rapport**.
- 🧰 **Compilation réelle** si l'outil est là (`godot --headless`, Unity batch,
  Unreal `RunUAT`) — sinon validation structurelle, jamais bloquant.
- 🧩 **Multi-modèles** — Ollama, OpenAI (+ locaux), Anthropic — **un modèle par agent**.
- 🧠 **Mémoire projet** + **historique undo/redo**.
- 🟥 **Intégration Unreal** — **scripts Python éditeur** (`unreal.*`) exécutables
  dans l'éditeur (Remote Control) + **compréhension du projet** (C++, config,
  Blueprints, assets).
- 📦 **Zéro dépendance** pour le cœur (bibliothèque standard de Python).
- ✅ **53 tests** qui valident la structure des projets générés.

---

## 🚀 Installation

Il te faut **Python 3.9+**. C'est tout pour commencer.

```bash
git clone https://github.com/suno1maxx-dot/mxsystem-game-creator-ai.git
cd mxsystem-game-creator-ai
python -m mxsystem doctor      # vérifie l'environnement
pip install -e .               # (facultatif) installe la commande "mxsystem"
```

Pour **ouvrir les jeux générés** : [Godot 4.3+](https://godotengine.org)
(recommandé), [Unity 2021+](https://unity.com) ou
[Unreal Engine 5](https://www.unrealengine.com).

---

## 🏁 Les trois niveaux

### Niveau 1 — Génération directe
```bash
mxsystem generate "un platformer 2D avec des pièces et du saut"
# → ./output/MxPlatformer2D/  →  ouvre dans Godot, F5, tu joues.
```

### Niveau 2 — Équipe d'agents IA
13 agents spécialisés échangent via un **tableau partagé**, chacun s'appuyant sur
le travail des précédents (plan → design → build → qa → docs).
```bash
mxsystem agents                        # voir l'équipe
mxsystem team "un jeu 3D de collecte"  # les faire travailler
```
Détails : [`docs/AGENTS.md`](docs/AGENTS.md).

### Niveau 3 — Autopilot
Tu écris une phrase, l'IA fait tout le reste et te rend un rapport.
```bash
mxsystem autopilot "Crée un jeu de survie coopératif"
mxsystem autopilot "un jeu de course 3D" -e unreal -d 3d
```
```
🧭 planifie → ✂️ découpe → 👥 agents → 🏗️ build → 🧪 teste → 🐞 corrige → 📚 rapport
```
Un `AUTOPILOT_REPORT.md` est écrit dans le projet ([exemple](examples/AutopilotUnreal3D/AUTOPILOT_REPORT.md)).
Détails : [`docs/AUTOPILOT.md`](docs/AUTOPILOT.md).

---

## 🧠 Modèles IA (local & cloud)

Local d'abord, cloud facultatif, **un modèle par agent** si tu veux.

```bash
# Local (Ollama) :
ollama pull qwen2.5-coder:7b
mxsystem autopilot "un rpg vue de dessus" -b ollama -m qwen2.5-coder:7b

# Serveur local compatible OpenAI (LM Studio, vLLM…) :
export OPENAI_BASE_URL="http://localhost:1234/v1"
mxsystem autopilot "un shooter" -b local-openai

# Cloud (facultatif) :
export OPENAI_API_KEY=...     # -b openai
export ANTHROPIC_API_KEY=...  # -b anthropic  (pip install anthropic)

# Un modèle différent par agent :
export MXSYSTEM_MODEL_CPP_PROGRAMMER="ollama:qwen2.5-coder:7b"
export MXSYSTEM_MODEL_GAME_DESIGNER="anthropic:claude-sonnet-5"
```
Détails : [`docs/MODELS.md`](docs/MODELS.md). *(Sans aucun modèle : `-b offline`, 100 % déterministe.)*

---

## 🕹️ Commandes du CLI

| Commande | Rôle |
|---|---|
| `mxsystem generate "<desc>"` | **N1** — génère un jeu |
| `mxsystem team "<desc>"` | **N2** — fait travailler l'équipe d'agents |
| `mxsystem agents` | liste les 13 agents |
| `mxsystem autopilot "<desc>"` | **N3** — build complet + tests + rapport |
| `mxsystem history <projet> --log\|--undo\|--redo` | historique undo/redo |
| `mxsystem unreal-run <script.py>` | exécute un script dans un Unreal ouvert |
| `mxsystem unreal-scan <projet>` | analyse un projet Unreal (C++, config, BP, assets) |
| `mxsystem doctor` | vérifie l'environnement |
| `mxsystem demo` / `models` / `engines` | démos / modèles Ollama / moteurs |

Options communes : `-e/--engine`, `-d/--dim`, `-o/--out`, `-b/--backend`,
`-m/--model`, `--no-llm`.

---

## 🎯 Ce que chaque moteur produit

| Moteur | 2D | 3D | Résultat |
|---|:--:|:--:|---|
| **Godot** | ✅ | ✅ | **Jouable immédiatement** (`project.godot`, `.tscn`, `.gd`) → F5 |
| **Unity** | ✅ | ✅ | Scripts C# + scène **auto-construite** au lancement → Play |
| **Unreal** | — | ✅ | Squelette **C++** + **scripts Python éditeur** qui bâtissent le niveau |

Commandes des jeux : flèches = bouger, Espace = sauter, Échap = quitter.
But : ramasser toutes les pièces. Détails : [`docs/ENGINES.md`](docs/ENGINES.md).

---

## 🟥 Intégration Unreal

- **Scripts Python éditeur** (`unreal.*`) générés dans chaque projet Unreal :
  exécutés dans l'éditeur, ils **construisent le niveau** (sol, PlayerStart,
  pièces) et le sauvegardent — ils *agissent*, ils ne font pas que du texte.
- **Pont HTTP** (Remote Control) pour les lancer dans un **éditeur ouvert** :
  `mxsystem unreal-run <script>`.
- **Compréhension du projet** : `mxsystem unreal-scan <projet>` lit les classes
  C++ (UCLASS + héritage), le GameMode, les Blueprints et les assets ; l'Asset
  Registry en live via `scan_assets()`.

Détails : [`docs/UNREAL_BRIDGE.md`](docs/UNREAL_BRIDGE.md).

---

## 🏗️ Architecture

```
description  →  parse (heuristique)  +  LLM (facultatif)  →  GameSpec
     │                                                          │
     ▼                                                          ▼
  Autopilot ──► plan ──► équipe d'agents (blackboard) ──► moteur ──► projet
     │                                                    │
     └── tests ◄── build-check ── mémoire + historique ◄──┘  →  RAPPORT
```

- `mxsystem/core/` — spec, parsing, orchestrateur
- `mxsystem/llm/` — fournisseurs (ollama, openai, anthropic) + `ModelRouter`
- `mxsystem/agents/` — 13 rôles, tableau partagé, équipe
- `mxsystem/autopilot/` — plan, tests, boucle de correction, rapport
- `mxsystem/memory/` — mémoire projet + historique undo/redo
- `mxsystem/unreal_bridge/` — scripts Python éditeur + client Remote Control
- `mxsystem/engines/` — générateurs Godot / Unity / Unreal
- `mxsystem/cli.py` — ligne de commande

Détails : [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

---

## 🧪 Tests

```bash
pip install pytest && python -m pytest -q     # 53 tests
```
Ils valident notamment la **structure des scènes Godot** et le déroulé complet de
l'**Autopilot**, sans avoir à installer les moteurs.

---

## ❓ FAQ

**Est-ce une IA qui code un jeu AAA tout seul ?**
Non — ça n'existe pas encore. MxSystem produit **de façon fiable** un jeu complet,
testé et jouable pour un ensemble d'archétypes (plateforme, vue de dessus,
collecte 2D/3D), orchestré par une équipe d'agents. Le LLM **enrichit** (design,
interprétation, doc) mais ne bloque jamais : le déterminisme garantit le résultat.
C'est une **base solide et extensible**, pas une promesse magique.

**Ça marche vraiment sans connexion ?** Oui, entièrement (`-b offline`).

**Quel moteur pour débuter ?** **Godot** : gratuit, léger, jouable immédiatement.

**Où en est l'intégration Unreal ?** Scripts Python éditeur + pont HTTP
disponibles ; l'analyse fine des Blueprints/assets est sur la
[roadmap](docs/ROADMAP.md).

---

## 📜 Licence

MIT — voir [`LICENSE`](LICENSE). 🎉
