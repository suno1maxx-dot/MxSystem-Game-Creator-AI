"""Interface en ligne de commande de MxSystem Game Creator AI.

Niveau 1 — génération directe :
    mxsystem generate "un platformer 2D avec des pièces"

Niveau 2 — équipe d'agents :
    mxsystem team "un jeu 3D de collecte" -e godot -d 3d
    mxsystem agents

Niveau 3 — Autopilot (planifie, distribue, build, teste, corrige, rapporte) :
    mxsystem autopilot "Crée un jeu de survie coopératif"
    mxsystem autopilot "un jeu de course 3D" -e unreal -d 3d

Utilitaires :
    mxsystem doctor          # environnement (Python, Ollama, OpenAI, Unreal…)
    mxsystem history <proj> --log | --undo | --redo
    mxsystem unreal-run <script.py>   # exécute un script dans un Unreal ouvert
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from . import __version__
from .core.orchestrator import create_game
from .core.spec import Dimension, Engine

_USE_COLOR = sys.stdout.isatty()


def _c(t: str, code: str) -> str:
    return f"\033[{code}m{t}\033[0m" if _USE_COLOR else t


def _bold(t): return _c(t, "1")
def _green(t): return _c(t, "32")
def _cyan(t): return _c(t, "36")
def _yellow(t): return _c(t, "33")
def _dim(t): return _c(t, "2")


def _banner() -> str:
    return _cyan(
        "╔══════════════════════════════════════════════╗\n"
        "║   MxSystem Game Creator AI                     ║\n"
        "║   Équipe d'agents · Autopilot · local d'abord  ║\n"
        "╚══════════════════════════════════════════════╝"
    )


# --------------------------------------------------------------------------- #
# Niveau 1 — generate / demo                                                  #
# --------------------------------------------------------------------------- #

def _print_result(result) -> None:
    p = result.project
    print()
    print(_green("✓ Jeu généré avec succès !"))
    print(f"  {_bold('Titre')}     : {result.spec.title}")
    print(f"  {_bold('Moteur')}    : {result.spec.engine.value} "
          f"({result.spec.dimension.value}, {result.spec.genre})")
    print(f"  {_bold('Moteur IA')} : {result.provider_name}")
    print(f"  {_bold('Dossier')}   : {p.root}  ({p.file_count} fichiers)")
    print()
    print(_yellow("Comment lancer :"))
    for line in p.instructions.splitlines():
        print(f"  {line}")
    print()


def cmd_generate(args) -> int:
    engine = Engine(args.engine) if args.engine else None
    dimension = Dimension(args.dim) if args.dim else None
    backend = "offline" if args.no_llm else args.backend
    print(_banner())
    print(f"\nDescription : « {args.description} »\nGénération en cours…")
    result = create_game(
        description=args.description, out_dir=args.out, engine=engine,
        dimension=dimension, title=args.title, backend=backend,
        model=args.model, use_llm=not args.no_llm,
    )
    _print_result(result)
    return 0


def cmd_demo(args) -> int:
    print(_banner())
    print("\nGénération des jeux de démonstration (hors-ligne)…\n")
    demos = [
        ("Un jeu de plateforme 2D avec des pièces", Engine.GODOT, Dimension.D2, "MxPlatformer"),
        ("Un jeu vue de dessus où l'on ramasse des pièces", Engine.GODOT, Dimension.D2, "MxTopDown"),
        ("Un jeu 3D où l'on ramasse des pièces", Engine.GODOT, Dimension.D3, "MxCollect3D"),
    ]
    for desc, eng, dim, title in demos:
        result = create_game(desc, out_dir=args.out, engine=eng, dimension=dim,
                             title=title, use_llm=False)
        print(f"  {_green('✓')} {title:<14} → {result.project.root}")
    print(f"\n{_yellow('Ouvre les projets Godot et appuie sur F5.')}")
    return 0


# --------------------------------------------------------------------------- #
# Niveau 2 — team / agents                                                    #
# --------------------------------------------------------------------------- #

def cmd_agents(args) -> int:
    from .agents import roster
    print(_bold("👥 L'équipe d'agents IA :\n"))
    phases = {"plan": "Planification", "design": "Conception",
              "build": "Réalisation", "qa": "Qualité", "docs": "Documentation"}
    current = None
    for role in roster():
        if role.phase != current:
            current = role.phase
            print(_cyan(f"\n▸ {phases.get(current, current)}"))
        engines = "" if len(role.engines) == 3 else _dim(f"  [{', '.join(role.engines)}]")
        print(f"  {role.emoji}  {role.title}{engines}")
    print()
    return 0


def cmd_team(args) -> int:
    from .agents import AgentTeam
    from .autopilot.tasks import build_task_graph
    from .core.orchestrator import refine_spec
    from .core.spec import parse_prompt
    from .llm.router import ModelRouter

    engine = Engine(args.engine) if args.engine else None
    dimension = Dimension(args.dim) if args.dim else None
    backend = "offline" if args.no_llm else args.backend
    router = ModelRouter(backend=backend, model=args.model)

    print(_banner())
    print(f"\nDescription : « {args.description} »")
    provider = router.default_provider()
    spec = refine_spec(provider, args.description,
                       parse_prompt(args.description, engine=engine, dimension=dimension))
    if engine:
        spec.engine = engine
    if dimension:
        spec.dimension = dimension
    print(f"Projet : {_bold(spec.title)} — {spec.engine.value} {spec.dimension.value} "
          f"({spec.genre})\n")
    print(_cyan("L'équipe travaille…\n"))

    team = AgentTeam(spec, router)
    tasks = build_task_graph(spec).by_role()

    def show(r):
        print(f"  {r.label}  {_dim('via ' + r.provider)}")
        for line in r.detail.splitlines():
            print(f"      {line}")
        print()

    team.collaborate(tasks, on_agent=show)
    print(_green(f"✓ {len(team.roles)} agents ont contribué."))
    return 0


# --------------------------------------------------------------------------- #
# Niveau 3 — autopilot                                                        #
# --------------------------------------------------------------------------- #

def cmd_autopilot(args) -> int:
    from .autopilot import Autopilot

    engine = Engine(args.engine) if args.engine else None
    dimension = Dimension(args.dim) if args.dim else None
    backend = "offline" if args.no_llm else args.backend

    print(_banner())
    print(f"\n🚀 {_bold('Autopilot')} — « {args.description} »\n")

    autopilot = Autopilot(backend=backend, model=args.model)
    report = autopilot.build(
        args.description, out_dir=args.out, engine=engine,
        dimension=dimension, title=args.title,
        on_event=lambda e: print(f"  {e}"),
    )

    print()
    ok = report.passed
    print(_green("✅ BUILD RÉUSSI") if ok else _yellow("⚠️ BUILD AVEC ÉCHECS"))
    print(f"  Projet   : {report.project_root}")
    print(f"  Fichiers : {len(report.files)}  ·  Agents : {len(report.agent_results)}  "
          f"·  Durée : {report.duration_s:.2f}s")
    print(f"  Tests    : {sum(c.ok for c in report.checks)}/{len(report.checks)} OK")
    for c in report.checks:
        print(f"    {_green('✓') if c.ok else _yellow('✗')} {c.name} {_dim('— ' + c.detail)}")
    print(f"  {_bold('Rapport')}  : {report.project_root / 'AUTOPILOT_REPORT.md'}")
    print()
    return 0 if ok else 1


# --------------------------------------------------------------------------- #
# Historique (undo/redo)                                                       #
# --------------------------------------------------------------------------- #

def cmd_history(args) -> int:
    from .memory import History

    root = Path(args.project)
    if not root.exists():
        print(_yellow(f"Dossier introuvable : {root}"))
        return 1
    hist = History(root)

    if args.undo:
        idx = hist.undo()
        print(_green(f"↶ Annulé → snapshot {idx}") if idx is not None
              else _yellow("Rien à annuler."))
    elif args.redo:
        idx = hist.redo()
        print(_green(f"↷ Rétabli → snapshot {idx}") if idx is not None
              else _yellow("Rien à rétablir."))
    else:  # --log par défaut
        snaps = hist.log()
        if not snaps:
            print(_yellow("Aucun historique. (Un projet Autopilot en crée un.)"))
            return 0
        head = hist.head()
        print(_bold(f"Historique de {root} :"))
        for s in snaps:
            mark = _green(" ← actuel") if s.index == head else ""
            print(f"  [{s.index}] {s.label}  ({s.files} fichiers){mark}")
    return 0


# --------------------------------------------------------------------------- #
# Pont Unreal                                                                  #
# --------------------------------------------------------------------------- #

def cmd_unreal_run(args) -> int:
    from .unreal_bridge import BridgeError, UnrealBridge

    bridge = UnrealBridge()
    if not bridge.available():
        print(_yellow("Éditeur Unreal injoignable (Remote Control non actif)."))
        print("Ouvre Unreal, active le plugin « Remote Control API », puis réessaie.")
        return 1
    try:
        bridge.run_script_file(args.script)
        print(_green(f"✓ Script exécuté dans l'éditeur Unreal : {args.script}"))
        return 0
    except BridgeError as exc:
        print(_yellow(f"Échec : {exc}"))
        return 1


def cmd_unreal_scan(args) -> int:
    from .unreal_bridge import scan_project

    root = Path(args.project)
    if not root.exists():
        print(_yellow(f"Dossier introuvable : {root}"))
        return 1
    model = scan_project(root)
    print(_bold(f"🔎 Compréhension du projet Unreal — {root.name}\n"))
    print(model.summary())
    return 0


# --------------------------------------------------------------------------- #
# Diagnostic                                                                   #
# --------------------------------------------------------------------------- #

def cmd_doctor(args) -> int:
    import os
    print(_banner())
    print()
    py = sys.version_info
    print(f"  Python {py.major}.{py.minor}.{py.micro}  "
          f"[{_green('OK') if py >= (3, 9) else _yellow('3.9+ requis')}]")

    from .llm.ollama import DEFAULT_HOST, OllamaProvider
    ollama = OllamaProvider()
    if ollama.available():
        models = ollama.list_models()
        print(f"  Ollama (local) {DEFAULT_HOST}  [{_green('OK')}]")
        if models:
            print(f"    {_dim('Modèles : ' + ', '.join(models))}")
    else:
        print(f"  Ollama (local)  [{_yellow('non détecté')}]  "
              f"{_dim('→ ollama pull qwen2.5-coder:7b')}")

    base = os.environ.get("OPENAI_BASE_URL")
    if base:
        from .llm.openai_provider import OpenAIProvider
        prov = OpenAIProvider(base_url=base)
        state = _green("OK") if prov.available() else _yellow("injoignable")
        print(f"  Serveur local OpenAI {base}  [{state}]")
    if os.environ.get("OPENAI_API_KEY"):
        print(f"  API OpenAI  [{_green('clé présente')}]")
    if os.environ.get("ANTHROPIC_API_KEY"):
        print(f"  API Anthropic  [{_green('clé présente')}]")
    if not any(os.environ.get(k) for k in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "OPENAI_BASE_URL")):
        print(f"  Modèles cloud/locaux OpenAI/Anthropic  [{_yellow('non configurés (facultatif)')}]")

    from .unreal_bridge import UnrealBridge
    ub = UnrealBridge()
    print(f"  Pont Unreal (Remote Control)  "
          f"[{_green('actif') if ub.available() else _yellow('éditeur non ouvert')}]")

    # Toolchains de compilation réelle (facultatives).
    from .autopilot.toolchains import GodotToolchain, UnityToolchain, UnrealToolchain
    for tc, label in [(GodotToolchain(), "Godot (godot --headless)"),
                      (UnityToolchain(), "Unity (-batchmode)"),
                      (UnrealToolchain(), "Unreal (RunUAT)")]:
        state = _green("détectée") if tc.available() else _yellow("non détectée")
        print(f"  Compilation {label}  [{state}]")

    print()
    print(_green("MxSystem est prêt : génération, équipe d'agents et Autopilot "
                 "fonctionnent, même 100 % hors-ligne."))
    return 0


def cmd_models(args) -> int:
    from .llm.ollama import OllamaProvider
    ollama = OllamaProvider()
    if not ollama.available():
        print(_yellow("Ollama non détecté. https://ollama.com puis "
                      "ollama pull qwen2.5-coder:7b"))
        return 1
    models = ollama.list_models()
    print(_bold("Modèles Ollama :"))
    for m in models or []:
        print(f"  • {m}")
    if not models:
        print(_yellow("  (aucun — ollama pull qwen2.5-coder:7b)"))
    return 0


def cmd_engines(args) -> int:
    print(_bold("Moteurs supportés :"))
    print(f"  • {_cyan('godot')}   — 2D & 3D — {_green('jouable immédiatement')}")
    print(f"  • {_cyan('unity')}   — 2D & 3D — C# + scène auto-construite")
    print(f"  • {_cyan('unreal')}  — 3D — squelette C++ + scripts Python éditeur")
    return 0


# --------------------------------------------------------------------------- #
# Parseur                                                                      #
# --------------------------------------------------------------------------- #

def _add_gen_opts(p, with_title=True):
    p.add_argument("-e", "--engine", choices=[e.value for e in Engine])
    p.add_argument("-d", "--dim", choices=[d.value for d in Dimension])
    p.add_argument("-b", "--backend", default="auto",
                   choices=["auto", "local", "ollama", "openai", "local-openai",
                            "anthropic", "offline"])
    p.add_argument("-m", "--model")
    p.add_argument("--no-llm", action="store_true")
    if with_title:
        p.add_argument("-t", "--title")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mxsystem",
        description="IA locale de création de jeux 2D/3D (équipe d'agents + Autopilot).")
    parser.add_argument("--version", action="version", version=f"MxSystem {__version__}")
    sub = parser.add_subparsers(dest="command")

    g = sub.add_parser("generate", aliases=["create", "gen"],
                       help="Niveau 1 : génère un jeu depuis une description.")
    g.add_argument("description")
    g.add_argument("-o", "--out", default="output")
    _add_gen_opts(g)
    g.set_defaults(func=cmd_generate)

    d = sub.add_parser("demo", help="Génère des jeux de démonstration (hors-ligne).")
    d.add_argument("-o", "--out", default="output")
    d.set_defaults(func=cmd_demo)

    ap = sub.add_parser("autopilot", aliases=["build"],
                        help="Niveau 3 : planifie, distribue, build, teste, rapporte.")
    ap.add_argument("description")
    ap.add_argument("-o", "--out", default="output")
    _add_gen_opts(ap)
    ap.set_defaults(func=cmd_autopilot)

    t = sub.add_parser("team", help="Niveau 2 : fait travailler l'équipe d'agents.")
    t.add_argument("description")
    _add_gen_opts(t, with_title=False)
    t.set_defaults(func=cmd_team)

    ag = sub.add_parser("agents", help="Liste l'équipe d'agents IA.")
    ag.set_defaults(func=cmd_agents)

    h = sub.add_parser("history", help="Historique d'un projet (undo/redo).")
    h.add_argument("project")
    h.add_argument("--log", action="store_true")
    h.add_argument("--undo", action="store_true")
    h.add_argument("--redo", action="store_true")
    h.set_defaults(func=cmd_history)

    ur = sub.add_parser("unreal-run",
                        help="Exécute un script Python dans un éditeur Unreal ouvert.")
    ur.add_argument("script")
    ur.set_defaults(func=cmd_unreal_run)

    us = sub.add_parser("unreal-scan",
                        help="Analyse un projet Unreal (C++, config, Blueprints, assets).")
    us.add_argument("project")
    us.set_defaults(func=cmd_unreal_scan)

    for name, fn, help_ in [
        ("doctor", cmd_doctor, "Vérifie l'environnement."),
        ("models", cmd_models, "Liste les modèles Ollama locaux."),
        ("engines", cmd_engines, "Liste les moteurs supportés."),
    ]:
        sp = sub.add_parser(name, help=help_)
        sp.set_defaults(func=fn)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "command", None):
        print(_banner())
        print()
        parser.print_help()
        return 0
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
