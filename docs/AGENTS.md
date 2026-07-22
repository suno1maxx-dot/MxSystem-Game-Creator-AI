# Niveau 2 — L'équipe d'agents IA

Au lieu d'une seule IA, MxSystem fait travailler **13 agents spécialisés** qui
échangent entre eux, comme une équipe de développeurs.

```bash
mxsystem agents                       # voir l'équipe
mxsystem team "un jeu 3D de collecte" # les faire travailler
```

## L'équipe

| Agent | Rôle | Phase |
|---|---|---|
| 🧠 Game Designer | Concept, boucle de gameplay, objectif | Planification |
| 🏗️ Architecte | Structure, entités, systèmes | Planification |
| ⚔️ Gameplay Designer | Ressenti, valeurs, difficulté | Conception |
| 🌍 World Builder | Niveau, placement des objets | Réalisation |
| 👤 NPC Designer | PNJ / ennemis, comportements | Réalisation |
| 🚗 Vehicle Designer | Véhicules (si pertinent) | Réalisation |
| 🎨 UI Designer | HUD, menus, retours visuels | Réalisation |
| 💻 Programmeur C++ | Code gameplay (C++/C#/GDScript) | Réalisation |
| 🔵 Expert Blueprint | Câblage Blueprint (Unreal) | Réalisation |
| 📈 Performance Engineer | Optimisation, risques | Qualité |
| 🧪 Testeur QA | Check-list de tests | Qualité |
| 🐞 Correcteur de bugs | Correctifs ciblés | Qualité |
| 📚 Documentation | Docs, rapport | Documentation |

L'Expert Blueprint n'apparaît que pour les projets **Unreal** ; les autres agents
s'adaptent au moteur choisi.

## Comment ils collaborent

Les agents ne s'appellent pas directement : ils publient sur un **tableau
partagé** (`Blackboard`). Chaque agent travaille **dans l'ordre des phases**
(plan → design → build → qa → docs) et **lit les contributions précédentes**.
Ainsi l'architecte s'appuie sur le game designer, le testeur sur les
programmeurs, etc.

```
🧠 → 🏗️  →  ⚔️  →  🌍 👤 🚗 🎨 💻 🔵  →  📈 🧪 🐞  →  📚
 plan       design            build                qa           docs
        (chacun voit le tableau partagé mis à jour au fur et à mesure)
```

## Avec ou sans IA

- **Sans LLM** : chaque agent produit une contribution **déterministe** et
  pertinente (concept, valeurs concrètes, check-list de tests…). Reproductible,
  hors-ligne.
- **Avec LLM** : chaque agent rédige sa contribution avec son modèle, en tenant
  compte du contexte de l'équipe et de la **mémoire projet**.

## Un modèle par agent (facultatif)

Grâce au `ModelRouter`, chaque agent peut utiliser un modèle différent :

```bash
# Le programmeur sur un modèle de code local, la doc sur un modèle cloud :
export MXSYSTEM_MODEL_CPP_PROGRAMMER="ollama:qwen2.5-coder:7b"
export MXSYSTEM_MODEL_DOC_WRITER="anthropic:claude-sonnet-5"
mxsystem team "un jeu de plateforme"
```

Voir [`MODELS.md`](MODELS.md) pour la liste des backends.

## En Python

```python
from mxsystem import AgentTeam, GameSpec, Engine, Dimension
from mxsystem.llm import ModelRouter
from mxsystem.autopilot import build_task_graph

spec = GameSpec(title="Demo", engine=Engine.GODOT, dimension=Dimension.D3, genre="collector")
team = AgentTeam(spec, ModelRouter(backend="auto"))
for result in team.collaborate(build_task_graph(spec).by_role()):
    print(result.label, "→", result.summary)
```
