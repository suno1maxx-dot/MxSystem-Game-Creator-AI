"""Interface en ligne de commande de MxSystem Game Creator AI.

Exemples :

    # Génère un platformer 2D Godot (marche même sans IA) :
    mxsystem generate "un petit jeu de plateforme 2D avec des pièces"

    # Force le moteur, la dimension et le dossier de sortie :
    mxsystem generate "jeu 3D où on ramasse des pièces" -e godot -d 3d -o output

    # Utilise explicitement un modèle local Ollama :
    mxsystem generate "shooter vue de dessus" -b ollama -m qwen2.5-coder:7b

    # Vérifie l'environnement (Python, Ollama, modèles) :
    mxsystem doctor

    # Génère une série de jeux de démonstration :
    mxsystem demo
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from . import __version__
from .core.orchestrator import create_game
from .core.spec import Dimension, Engine

# --------------------------------------------------------------------------- #
# Petits utilitaires d'affichage (sans dépendance)                            #
# --------------------------------------------------------------------------- #

_USE_COLOR = sys.stdout.isatty()


def _c(text: str, code: str) -> str:
    return f"\033[{code}m{text}\033[0m" if _USE_COLOR else text


def _bold(t: str) -> str:
    return _c(t, "1")


def _green(t: str) -> str:
    return _c(t, "32")


def _cyan(t: str) -> str:
    return _c(t, "36")


def _yellow(t: str) -> str:
    return _c(t, "33")


def _banner() -> str:
    return _cyan(
        "╔══════════════════════════════════════════════╗\n"
        "║   MxSystem Game Creator AI                     ║\n"
        "║   Godot · Unity · Unreal — 2D & 3D en local    ║\n"
        "╚══════════════════════════════════════════════╝"
    )


# --------------------------------------------------------------------------- #
# Commandes                                                                    #
# --------------------------------------------------------------------------- #

def _print_result(result, out_dir: str) -> None:
    p = result.project
    print()
    print(_green("✓ Jeu généré avec succès !"))
    print(f"  {_bold('Titre')}      : {result.spec.title}")
    print(f"  {_bold('Moteur')}     : {result.spec.engine.value}")
    print(f"  {_bold('Dimension')}  : {result.spec.dimension.value}")
    print(f"  {_bold('Genre')}      : {result.spec.genre}")
    print(f"  {_bold('Moteur IA')}  : {result.provider_name}")
    print(f"  {_bold('Dossier')}    : {p.root}")
    print(f"  {_bold('Fichiers')}   : {p.file_count}")
    print()
    print(_yellow("Comment lancer :"))
    for line in p.instructions.splitlines():
        print(f"  {line}")
    print()


def cmd_generate(args: argparse.Namespace) -> int:
    engine = Engine(args.engine) if args.engine else None
    dimension = Dimension(args.dim) if args.dim else None
    backend = "offline" if args.no_llm else args.backend

    print(_banner())
    print(f"\nDescription : « {args.description} »")
    print("Génération en cours…")

    result = create_game(
        description=args.description,
        out_dir=args.out,
        engine=engine,
        dimension=dimension,
        title=args.title,
        backend=backend,
        model=args.model,
        use_llm=not args.no_llm,
    )
    _print_result(result, args.out)
    return 0


def cmd_demo(args: argparse.Namespace) -> int:
    print(_banner())
    print("\nGénération des jeux de démonstration (mode hors-ligne)…\n")
    demos = [
        ("Un jeu de plateforme 2D avec des pièces à ramasser", Engine.GODOT, Dimension.D2, "MxPlatformer"),
        ("Un jeu vue de dessus où l'on ramasse des pièces", Engine.GODOT, Dimension.D2, "MxTopDown"),
        ("Un jeu 3D où l'on ramasse des pièces", Engine.GODOT, Dimension.D3, "MxCollect3D"),
    ]
    for desc, eng, dim, title in demos:
        result = create_game(
            description=desc, out_dir=args.out, engine=eng,
            dimension=dim, title=title, use_llm=False,
        )
        # Force le genre topdown pour le 2e démo.
        print(f"  {_green('✓')} {title:<14} → {result.project.root}")
    print()
    print(_yellow(f"Ouvre les projets Godot depuis « {args.out}/ » et appuie sur F5."))
    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    print(_banner())
    print()
    ok = True

    # Python
    py = sys.version_info
    py_ok = py >= (3, 9)
    ok = ok and py_ok
    mark = _green("OK") if py_ok else _yellow("!! 3.9+ requis")
    print(f"  Python {py.major}.{py.minor}.{py.micro:<3}  [{mark}]")

    # Ollama (local)
    from .llm.ollama import DEFAULT_HOST, OllamaProvider

    ollama = OllamaProvider()
    if ollama.available():
        models = ollama.list_models()
        print(f"  Ollama (local) sur {DEFAULT_HOST}  [{_green('OK')}]")
        if models:
            print(f"    Modèles : {', '.join(models)}")
        else:
            print(f"    {_yellow('Aucun modèle. Ex : ollama pull qwen2.5-coder:7b')}")
    else:
        print(f"  Ollama (local)  [{_yellow('non détecté')}]")
        print(f"    → Installe Ollama puis : ollama pull qwen2.5-coder:7b")
        print(f"    (Non bloquant : MxSystem fonctionne aussi 100 % hors-ligne.)")

    # Anthropic (cloud, facultatif)
    import os

    if os.environ.get("ANTHROPIC_API_KEY"):
        try:
            import anthropic  # noqa: F401
            print(f"  API Anthropic  [{_green('clé + paquet OK')}]")
        except Exception:
            print(f"  API Anthropic  [{_yellow('clé présente, paquet manquant (pip install anthropic)')}]")
    else:
        print(f"  API Anthropic  [{_yellow('non configurée (facultatif)')}]")

    print()
    print(_green("MxSystem est prêt : la génération Godot fonctionne toujours, "
                 "même sans IA."))
    return 0 if ok else 1


def cmd_models(args: argparse.Namespace) -> int:
    from .llm.ollama import OllamaProvider

    ollama = OllamaProvider()
    if not ollama.available():
        print(_yellow("Ollama n'est pas détecté en local."))
        print("Installe-le depuis https://ollama.com puis : ollama pull qwen2.5-coder:7b")
        return 1
    models = ollama.list_models()
    if not models:
        print(_yellow("Aucun modèle installé. Ex : ollama pull qwen2.5-coder:7b"))
        return 0
    print(_bold("Modèles Ollama disponibles :"))
    for m in models:
        print(f"  • {m}")
    return 0


def cmd_engines(args: argparse.Namespace) -> int:
    print(_bold("Moteurs supportés :"))
    print(f"  • {_cyan('godot')}   — 2D (platformer, topdown) & 3D — "
          f"{_green('jeu jouable immédiatement (déterministe)')}")
    print(f"  • {_cyan('unity')}   — 2D & 3D — scripts C# + auto-construction de la scène")
    print(f"  • {_cyan('unreal')}  — squelette C++ (GameMode + Character + Coin)")
    return 0


# --------------------------------------------------------------------------- #
# Parseur                                                                      #
# --------------------------------------------------------------------------- #

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mxsystem",
        description="IA locale de création de jeux 2D/3D pour Godot, Unity et Unreal.",
    )
    parser.add_argument("--version", action="version", version=f"MxSystem {__version__}")
    sub = parser.add_subparsers(dest="command")

    g = sub.add_parser("generate", aliases=["create", "gen"],
                       help="Génère un jeu à partir d'une description.")
    g.add_argument("description", help="Description du jeu en langage naturel.")
    g.add_argument("-e", "--engine", choices=[e.value for e in Engine],
                   help="Moteur cible (défaut : détecté / godot).")
    g.add_argument("-d", "--dim", choices=[d.value for d in Dimension],
                   help="Dimension (défaut : détectée / 2d).")
    g.add_argument("-o", "--out", default="output", help="Dossier de sortie.")
    g.add_argument("-t", "--title", help="Titre du jeu (sinon déduit).")
    g.add_argument("-b", "--backend", default="auto",
                   choices=["auto", "local", "ollama", "anthropic", "offline"],
                   help="Fournisseur IA (défaut : auto = local d'abord).")
    g.add_argument("-m", "--model", help="Nom du modèle (ex : qwen2.5-coder:7b).")
    g.add_argument("--no-llm", action="store_true",
                   help="Désactive toute IA (génération 100 %% déterministe).")
    g.set_defaults(func=cmd_generate)

    d = sub.add_parser("demo", help="Génère des jeux de démonstration (hors-ligne).")
    d.add_argument("-o", "--out", default="output", help="Dossier de sortie.")
    d.set_defaults(func=cmd_demo)

    doc = sub.add_parser("doctor", help="Vérifie l'environnement (Python, Ollama…).")
    doc.set_defaults(func=cmd_doctor)

    m = sub.add_parser("models", help="Liste les modèles Ollama locaux.")
    m.set_defaults(func=cmd_models)

    e = sub.add_parser("engines", help="Liste les moteurs supportés.")
    e.set_defaults(func=cmd_engines)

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
