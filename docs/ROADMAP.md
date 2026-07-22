# Feuille de route

MxSystem v0.1 pose des fondations solides : un pipeline *description → jeu jouable*
qui marche toujours, en local. Voici ce qui peut suivre.

## ✅ v0.1 (actuel)
- Pipeline complet : parsing heuristique + LLM optionnel + génération.
- Fournisseur **local Ollama** (urllib pur) + cloud Anthropic (optionnel).
- **Godot** : 2D plateforme, 2D vue de dessus, 3D collecte — jouable immédiatement.
- **Unity** : scripts C# + scène auto-construite (2D & 3D).
- **Unreal** : squelette C++ (GameMode + Character + Coin).
- CLI (`generate`, `demo`, `doctor`, `models`, `engines`) + tests.

## 🔜 Prochaines étapes réalistes
- **Nouveaux archétypes Godot** : shooter 2D (space invaders), endless runner,
  casse-briques, snake.
- **Ennemis & dégâts** : composant ennemi générique, barre de vie, game over.
- **Niveaux LLM** : laisser le modèle proposer la disposition (plateformes/pièces)
  sous forme de JSON, converti en scène de façon validée.
- **Boucle de raffinement** : `mxsystem refine <projet> "ajoute un double saut"`
  pour modifier un jeu existant.
- **Sons & musique** : générer des bruitages simples (ex : synthèse) et les brancher.
- **Godot headless** : si le binaire Godot est présent, lancer
  `godot --headless --check` pour valider automatiquement les scènes.

## 🌟 Plus tard
- **Unity/Unreal plus riches** : ennemis, HUD uGUI/UMG, plusieurs niveaux.
- **Export web** (Godot HTML5) automatisé.
- **Interface graphique** légère (au-delà du CLI).
- **Bibliothèque d'assets** : formes, palettes, tuiles réutilisables.
- **Modèles fine-tunés** pour le game design local.

## Philosophie
Chaque ajout doit respecter la règle d'or : **ne jamais casser la garantie
« ça produit un jeu jouable, même hors-ligne »**. Le LLM enrichit, il ne bloque
jamais.

*Une idée ? Une envie de contribuer ? Ouvre une issue ou une pull request.*
