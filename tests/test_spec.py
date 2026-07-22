"""Tests du parsing heuristique (sans IA)."""

from mxsystem.core.spec import Dimension, Engine, GameSpec, parse_prompt


def test_default_is_godot_2d_platformer():
    spec = parse_prompt("un petit jeu de plateforme avec des pièces")
    assert spec.engine == Engine.GODOT
    assert spec.dimension == Dimension.D2
    assert spec.genre == "platformer"


def test_detects_3d():
    spec = parse_prompt("un jeu 3D où l'on ramasse des objets")
    assert spec.dimension == Dimension.D3


def test_detects_engine_unity():
    spec = parse_prompt("un platformer sous Unity")
    assert spec.engine == Engine.UNITY


def test_detects_engine_unreal():
    spec = parse_prompt("un jeu de tir sur Unreal Engine")
    assert spec.engine == Engine.UNREAL
    assert spec.genre == "shooter"


def test_detects_topdown():
    spec = parse_prompt("un rpg en vue de dessus facon zelda")
    assert spec.genre == "topdown"


def test_explicit_overrides_win():
    spec = parse_prompt("un jeu de plateforme", engine=Engine.UNITY,
                        dimension=Dimension.D3, title="Mon Jeu")
    assert spec.engine == Engine.UNITY
    assert spec.dimension == Dimension.D3
    assert spec.title == "Mon Jeu"


def test_title_extraction_from_quotes():
    spec = parse_prompt('un platformer appelé "Super Cube"')
    assert spec.title == "Super Cube"


def test_slug_and_class_name():
    spec = GameSpec(title="Mon Super Jeu !")
    assert spec.slug == "Mon_Super_Jeu"
    assert spec.class_name == "MonSuperJeu"


def test_spec_roundtrip_dict():
    spec = GameSpec(title="X", engine=Engine.UNREAL, dimension=Dimension.D3)
    again = GameSpec.from_dict(spec.to_dict())
    assert again.engine == Engine.UNREAL
    assert again.dimension == Dimension.D3


def test_string_engine_coercion():
    spec = GameSpec(engine="unity", dimension="3d")
    assert spec.engine == Engine.UNITY
    assert spec.dimension == Dimension.D3
