# Modèles IA — local & cloud

MxSystem est **local d'abord** : il tourne sans aucune IA, ou avec un modèle sur
ta machine. Le cloud est facultatif. Plusieurs familles de modèles sont
supportées (Claude, GPT, modèles locaux…), et **chaque agent peut utiliser un
modèle différent**.

## Backends disponibles

| Backend | Type | Comment | Dépendance |
|---|---|---|---|
| `ollama` | **local** | [Ollama](https://ollama.com) sur `localhost:11434` | aucune |
| `local-openai` | **local** | serveur compatible OpenAI (LM Studio, vLLM, LocalAI, Ollama `/v1`) | aucune |
| `openai` | cloud | API OpenAI | `OPENAI_API_KEY` |
| `anthropic` | cloud | API Claude | `pip install anthropic` + `ANTHROPIC_API_KEY` |
| `offline` | — | génération 100 % déterministe | aucune |
| `auto` | — | local d'abord, puis cloud, puis hors-ligne | — |

> Le fournisseur `openai` couvre **aussi les serveurs locaux** via
> `OPENAI_BASE_URL` : un seul code pour le cloud et le local.

## Exemples

```bash
# Modèle local Ollama :
ollama pull qwen2.5-coder:7b
mxsystem autopilot "un platformer 2D" -b ollama -m qwen2.5-coder:7b

# Serveur local compatible OpenAI (LM Studio sur le port 1234) :
export OPENAI_BASE_URL="http://localhost:1234/v1"
mxsystem autopilot "un jeu 3D" -b local-openai -m mon-modele-local

# Ollama exposé en API OpenAI :
export OPENAI_BASE_URL="http://localhost:11434/v1"
mxsystem autopilot "un shooter" -b openai -m qwen2.5-coder:7b

# Cloud OpenAI :
export OPENAI_API_KEY="sk-..."
mxsystem autopilot "un rpg" -b openai -m gpt-4o-mini

# Cloud Claude :
pip install anthropic
export ANTHROPIC_API_KEY="sk-ant-..."
mxsystem autopilot "un rpg" -b anthropic
```

## Un modèle par agent

Le `ModelRouter` résout un fournisseur par rôle, via variables d'environnement
`MXSYSTEM_MODEL_<ROLE>` (valeur `"backend:model"`) :

```bash
export MXSYSTEM_MODEL_CPP_PROGRAMMER="ollama:qwen2.5-coder:7b"   # code en local
export MXSYSTEM_MODEL_GAME_DESIGNER="anthropic:claude-sonnet-5"  # design en cloud
export MXSYSTEM_MODEL_DOC_WRITER="openai:gpt-4o-mini"
mxsystem autopilot "un metroidvania 2D"
```

Rôles disponibles (clés) : `game_designer`, `architect`, `gameplay_designer`,
`world_builder`, `npc_designer`, `vehicle_designer`, `ui_designer`,
`cpp_programmer`, `blueprint_expert`, `performance_engineer`, `qa_tester`,
`bug_fixer`, `doc_writer`.

## Vérifier ce qui est détecté

```bash
mxsystem doctor     # Python, Ollama + modèles, OpenAI/local, Anthropic, pont Unreal
mxsystem models     # modèles Ollama installés
```

## À venir

Google **Gemini** est prévu (voir [`ROADMAP.md`](ROADMAP.md)) ; l'ajout d'un
fournisseur se fait en sous-classant `LLMProvider` et en l'enregistrant dans
`llm/factory.py`.
