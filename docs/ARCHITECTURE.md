# Architecture de MxSystem

MxSystem transforme une **description en langage naturel** en un **projet de jeu
jouable**. Le principe directeur : *toujours produire un résultat qui marche*,
avec ou sans IA.

## Vue d'ensemble

```
                      ┌──────────────────────────────┐
   "un platformer 2D" │           create_game        │
        ───────────►  │        (orchestrator)        │
                      └──────────────┬───────────────┘
                                     │
             ┌───────────────────────┼───────────────────────┐
             ▼                       ▼                        ▼
     parse_prompt()          get_provider()            get_generator()
   (heuristique, sans IA)   (LLM local/cloud/None)    (Godot/Unity/Unreal)
             │                       │                        │
             └────────► GameSpec ◄───┘                        │
                          │                                   │
                          └───────────────────────────────────┘
                                     │
                                     ▼
                          fichiers écrits sur le disque
```

## Les couches

### 1. `core/` — le cerveau
- **`spec.py`** : `GameSpec` (le contrat central : moteur, dimension, genre,
  titre, features…) + `parse_prompt()`, un parseur **heuristique sans IA** qui
  déduit tout à partir de mots-clés. C'est lui qui garantit le mode hors-ligne.
- **`prompts.py`** : gabarits de prompts pour le LLM (extraction de spec, design
  doc).
- **`orchestrator.py`** : `create_game()` enchaîne parsing → (LLM) → génération.
  Le LLM ne fait qu'**améliorer** le `GameSpec` ; s'il échoue, on garde le
  résultat heuristique.

### 2. `llm/` — l'IA (facultative)
- **`base.py`** : interface `LLMProvider` (méthode `complete()`).
- **`ollama.py`** : fournisseur **local** via l'API HTTP d'Ollama, en `urllib`
  pur (aucune dépendance, contourne les proxys).
- **`anthropic_provider.py`** : fournisseur **cloud** optionnel (import paresseux).
- **`factory.py`** : `get_provider()` choisit *local d'abord*, puis cloud, puis
  `None` (hors-ligne).

### 3. `engines/` — les mains
- **`base.py`** : `EngineGenerator` avec `build_files()` (pur, testable) et
  `generate()` (écrit sur disque).
- **`godot.py` / `unity.py` / `unreal.py`** : un générateur par moteur.
- **`__init__.py`** : `get_generator()` mappe un `Engine` vers son générateur.

### 4. `cli.py` — la porte d'entrée
Commandes `generate`, `demo`, `doctor`, `models`, `engines`.

## Principes de conception

1. **Dégradation gracieuse.** Chaque étape a un repli. Pas d'Ollama ? On passe au
   cloud. Pas de cloud ? Génération déterministe. Le LLM renvoie un JSON invalide ?
   On garde le `GameSpec` heuristique.
2. **Déterministe = jouable.** Les générateurs n'ont jamais *besoin* du LLM pour
   produire un jeu qui tourne.
3. **Zéro dépendance pour le cœur.** Tout le chemin local (Godot + Ollama +
   hors-ligne) tient dans la bibliothèque standard de Python.
4. **Pur puis effet de bord.** `build_files()` renvoie un dict `{chemin: contenu}`
   sans I/O → facile à tester ; `generate()` se contente de l'écrire.

## Étendre MxSystem

- **Nouvel archétype Godot** (ex : shooter 2D) : ajoute un `_main_*` + scripts
  dans `godot.py`, branche-le dans `build_files()`.
- **Nouveau moteur** : crée une sous-classe d'`EngineGenerator`, implémente
  `build_files()` et `instructions()`, enregistre-la dans `engines/__init__.py`.
- **Nouveau fournisseur LLM** : sous-classe `LLMProvider`, ajoute-la à `factory.py`.
