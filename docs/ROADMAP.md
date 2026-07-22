# Feuille de route

## ✅ v0.1 — Niveau 1 : génération directe
- Pipeline *description → jeu jouable*, local et hors-ligne.
- Godot (2D plateforme/vue de dessus, 3D collecte) — jouable immédiatement.
- Unity (C# + scène auto-construite), Unreal (squelette C++).
- Fournisseurs Ollama (local) + Anthropic (cloud).

## ✅ v0.2 — Niveaux 2 & 3 : équipe d'agents + Autopilot
- **13 agents spécialisés** qui collaborent via un tableau partagé.
- **Mode Autopilot** : planifie → découpe → distribue → build → teste → corrige →
  rapport (`AUTOPILOT_REPORT.md`).
- **Multi-modèles** : Ollama, OpenAI (+ compatibles locaux : LM Studio, vLLM…),
  Anthropic ; **un modèle par agent** via `ModelRouter`.
- **Mémoire projet** (`.mxsystem/memory.json`) pour la cohérence.
- **Historique** avec **undo/redo** (snapshots).
- **Pont Unreal** : génération de scripts Python éditeur (`unreal.*`) + client
  HTTP Remote Control pour agir dans l'éditeur.

## 🔜 Prochaines étapes
- **Google Gemini** et autres fournisseurs cloud.
- **Compilation réelle** quand l'outillage est présent : `godot --headless`
  pour importer/valider les scènes, `dotnet build` pour Unity, build UE.
- **Boucle de correction pilotée par LLM** : quand un test échoue, l'agent
  « Correcteur de bugs » propose et applique un patch, puis on re-teste.
- **Compréhension du projet Unreal** : lecture du code C++, des Blueprints
  (via l'API `unreal`) et des assets pour éviter les incohérences.
- **Nouveaux archétypes** : shooter 2D, endless runner, casse-briques, snake,
  + ennemis et niveaux multiples pour tous les moteurs.
- **Raffinement conversationnel** : `mxsystem refine <projet> "ajoute un double saut"`
  (l'équipe modifie un projet existant en s'appuyant sur la mémoire).

## 🌟 Plus tard
- **Assets générés** (sons par synthèse, tuiles, palettes).
- **Export web** (Godot HTML5) automatisé.
- **Interface graphique** (au-delà du CLI) avec bouton « Build » et validation
  des grandes décisions.
- **Modèles fine-tunés** pour le game design local.

## Philosophie
Règle d'or, à chaque ajout : **ne jamais casser la garantie « ça produit un jeu
jouable, testé, même hors-ligne »**. Les LLM enrichissent ; ils ne bloquent
jamais. Le déterminisme reste le filet de sécurité.
