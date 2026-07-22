# 🎮 MxSystem Game Creator AI

**Ton IA locale qui crée des jeux 2D et 3D pour Godot, Unity et Unreal — à partir d'une simple phrase.**

Décris ton jeu en français (ou en anglais), MxSystem génère un **projet complet et
jouable**. Tout fonctionne **en local** : soit avec un modèle IA sur ta machine
(Ollama), soit **100 % hors-ligne** grâce à des générateurs déterministes intégrés.

```bash
python -m mxsystem generate "un jeu de plateforme 2D avec des pièces à ramasser"
# → un projet Godot prêt à ouvrir : F5 et tu joues.
```

---

## ✨ Points clés

- 🧠 **Local d'abord** — aucun cloud obligatoire, aucune clé d'API, aucune donnée
  envoyée. Utilise **Ollama** pour un modèle IA sur ta machine.
- 🔌 **Marche toujours, même sans IA** — un moteur déterministe garantit un jeu
  jouable, hors-ligne, sans le moindre modèle installé.
- 📦 **Zéro dépendance** pour le cœur — que la bibliothèque standard de Python.
- 🕹️ **3 moteurs** — Godot (2D & 3D, jouable immédiatement), Unity (C# + scène
  auto-construite), Unreal (squelette C++).
- 🧩 **2D & 3D** — plateforme, vue de dessus, collecte…
- ✅ **Testé** — suite de tests qui valide la structure des projets générés.

---

## 🚀 Installation

Il te faut **Python 3.9+**. C'est tout pour commencer.

```bash
git clone https://github.com/suno1maxx-dot/mxsystem-game-creator-ai.git
cd mxsystem-game-creator-ai

# Aucune dépendance à installer pour le cœur + Godot + Ollama :
python -m mxsystem doctor      # vérifie ton environnement

# (facultatif) installation en tant que commande "mxsystem" :
pip install -e .
```

Pour **ouvrir les jeux générés**, installe le moteur voulu :
- **Godot 4.3+** : https://godotengine.org (gratuit, léger, recommandé pour débuter)
- **Unity 2021+** : https://unity.com
- **Unreal Engine 5** : https://www.unrealengine.com

---

## 🏁 Démarrage rapide

```bash
# 1) Génère un jeu (mode auto : IA locale si dispo, sinon déterministe)
python -m mxsystem generate "un platformer 2D avec des pièces et du saut"

# 2) Un dossier ./output/MxPlatformer2D/ est créé.
#    Ouvre-le dans Godot (« Importer » → project.godot) et appuie sur F5.
```

Génère une **série de démos** d'un coup :

```bash
python -m mxsystem demo        # crée plusieurs jeux Godot dans ./output/
```

---

## 🧠 Utiliser ton IA en local (Ollama)

Pour que MxSystem *comprenne* mieux tes descriptions et rédige des documents de
game design, branche un modèle local via [Ollama](https://ollama.com) :

```bash
# 1) Installe Ollama (https://ollama.com), puis télécharge un modèle de code :
ollama pull qwen2.5-coder:7b       # bon compromis
# ou plus léger :  ollama pull qwen2.5-coder:1.5b
# ou :             ollama pull deepseek-coder:6.7b

# 2) Génère en utilisant explicitement le modèle local :
python -m mxsystem generate "un jeu 3D de collecte de pièces" -b ollama -m qwen2.5-coder:7b
```

MxSystem détecte Ollama automatiquement (mode `auto`). Rien de tout ça n'est
obligatoire : **sans Ollama, la génération reste complète et jouable**.

> ☁️ *Option cloud (facultative)* : `pip install anthropic` puis
> `export ANTHROPIC_API_KEY=...` pour utiliser l'API Claude via `-b anthropic`.

---

## 🕹️ Commandes du CLI

| Commande | Rôle |
|---|---|
| `mxsystem generate "<description>"` | Génère un jeu |
| `mxsystem demo` | Génère des jeux de démonstration |
| `mxsystem doctor` | Vérifie l'environnement (Python, Ollama…) |
| `mxsystem models` | Liste les modèles Ollama locaux |
| `mxsystem engines` | Liste les moteurs supportés |

Options de `generate` :

```
-e, --engine   godot | unity | unreal      (défaut : détecté, sinon godot)
-d, --dim      2d | 3d                      (défaut : détecté, sinon 2d)
-o, --out      dossier de sortie            (défaut : output)
-t, --title    titre du jeu                 (défaut : déduit)
-b, --backend  auto | local | ollama | anthropic | offline
-m, --model    nom du modèle (ex : qwen2.5-coder:7b)
    --no-llm   désactive toute IA (100 % déterministe)
```

Exemples :

```bash
python -m mxsystem generate "zelda-like en vue de dessus" -e godot -d 2d
python -m mxsystem generate "un jeu 3D de plateforme" -e unity -d 3d -o mes_jeux
python -m mxsystem generate "space shooter" --no-llm
```

---

## 🎯 Ce que chaque moteur produit

| Moteur | 2D | 3D | Résultat |
|---|:--:|:--:|---|
| **Godot** | ✅ | ✅ | **Projet jouable immédiatement** (`project.godot`, `.tscn`, `.gd`). Ouvre et appuie sur F5. |
| **Unity** | ✅ | ✅ | Scripts C# + scène qui se **construit toute seule** au lancement (`RuntimeInitializeOnLoadMethod`). Ouvre le dossier ou copie `Assets/`, puis Play. |
| **Unreal** | — | ✅ | **Squelette C++** (GameMode + Character + Coin). Génère les fichiers projet, compile, ouvre un niveau vide, Play. |

> **Pourquoi Godot est le moteur « phare » ?** Ses fichiers de projet sont du
> texte, donc MxSystem peut écrire un jeu **entièrement jouable sans ouvrir
> l'éditeur**. Unity et Unreal utilisent des scènes/niveaux binaires : MxSystem
> génère alors du **code qui construit la scène au lancement**, ce qui demande
> une compilation/ouverture de l'éditeur (inévitable pour ces moteurs).

Toutes les commandes des jeux générés : **flèches** = se déplacer, **Espace** =
sauter, **Échap** = quitter. But : ramasser toutes les pièces.

---

## 📂 Exemples fournis

Le dossier [`examples/`](examples/) contient des projets déjà générés, prêts à
ouvrir :

- `GodotPlatformer2D/` — plateforme 2D
- `GodotTopDown2D/` — vue de dessus 2D
- `GodotCollector3D/` — collecte 3D
- `UnityPlatformer2D/` — scripts Unity
- `UnrealCollector3D/` — squelette Unreal C++

---

## 🏗️ Architecture (en bref)

```
description texte
   │
   ├─ parsing heuristique (toujours, sans IA)  ─┐
   │                                            ├─ GameSpec  (moteur, 2D/3D, genre…)
   └─ LLM local/cloud (si dispo) → JSON  ───────┘
   │
   ▼
générateur du moteur (Godot / Unity / Unreal) → projet jouable sur le disque
```

- `mxsystem/core/` — `GameSpec`, parsing, orchestrateur
- `mxsystem/llm/` — fournisseurs LLM : `ollama` (local), `anthropic` (cloud), sélection auto
- `mxsystem/engines/` — générateurs `godot`, `unity`, `unreal`
- `mxsystem/cli.py` — interface en ligne de commande

Détails : [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) ·
Moteurs : [`docs/ENGINES.md`](docs/ENGINES.md) ·
Suite : [`docs/ROADMAP.md`](docs/ROADMAP.md)

---

## 🧪 Développement & tests

```bash
pip install pytest
python -m pytest -q
```

Les tests valident notamment la **structure des scènes Godot** (toutes les
références de ressources sont résolues, tous les parents de nœuds existent) sans
nécessiter l'installation de Godot.

---

## ❓ FAQ

**Est-ce une IA qui « code un jeu entier tout seul » ?**
MxSystem génère un jeu **complet et jouable** de façon fiable pour un ensemble
d'archétypes (plateforme, vue de dessus, collecte 2D/3D). Le LLM local sert à
mieux interpréter ta demande et à enrichir (design doc, variations). L'objectif
est un résultat **qui marche à tous les coups**, pas une promesse magique : c'est
une base solide que tu fais ensuite évoluer.

**Ça marche vraiment sans connexion ?**
Oui. Sans Ollama ni clé d'API, la génération est 100 % déterministe et locale.

**Quel moteur choisir pour débuter ?**
**Godot** : gratuit, léger, et le jeu s'ouvre et se joue immédiatement.

---

## 📜 Licence

MIT — voir [`LICENSE`](LICENSE). Fais-en ce que tu veux. 🎉
