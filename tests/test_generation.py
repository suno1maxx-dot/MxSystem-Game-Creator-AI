"""Tests de génération pour les trois moteurs.

Godot n'étant pas forcément installé, on valide la *structure* des scènes
`.tscn` : toutes les références `ExtResource`/`SubResource` doivent être
définies, et tout `parent=` doit pointer vers un nœud existant.
"""

import re

import pytest

from mxsystem.core.spec import Dimension, Engine, GameSpec
from mxsystem.engines import get_generator


# --------------------------------------------------------------------------- #
# Validateur structurel de scènes Godot                                        #
# --------------------------------------------------------------------------- #

def validate_tscn(text: str) -> None:
    # Ressources définies
    ext_ids = set(re.findall(r'\[ext_resource[^\]]*id="([^"]+)"', text))
    sub_ids = set(re.findall(r'\[sub_resource[^\]]*id="([^"]+)"', text))

    # Références utilisées
    for ref in re.findall(r'ExtResource\("([^"]+)"\)', text):
        assert ref in ext_ids, f"ExtResource({ref!r}) non défini"
    for ref in re.findall(r'SubResource\("([^"]+)"\)', text):
        assert ref in sub_ids, f"SubResource({ref!r}) non défini"

    # Cohérence des parents de nœuds
    paths = set()
    for m in re.finditer(r'\[node name="([^"]+)" type="[^"]+"(?: parent="([^"]*)")?', text):
        name, parent = m.group(1), m.group(2)
        if parent is None:  # nœud racine
            paths.add(".")
            continue
        assert parent == "." or parent in paths, f"parent {parent!r} introuvable pour {name}"
        path = name if parent == "." else f"{parent}/{name}"
        paths.add(path)

    # En-tête présent
    assert text.startswith("[gd_scene"), "en-tête [gd_scene] manquant"


def validate_gdscript(text: str) -> None:
    # Pas de mélange tab/espace : on interdit les tabulations.
    assert "\t" not in text, "GDScript ne doit pas contenir de tabulation"
    assert text.startswith("extends "), "un script de nœud doit commencer par 'extends'"


# --------------------------------------------------------------------------- #
# Godot                                                                        #
# --------------------------------------------------------------------------- #

@pytest.mark.parametrize("dim,genre", [
    (Dimension.D2, "platformer"),
    (Dimension.D2, "topdown"),
    (Dimension.D3, "collector"),
])
def test_godot_scene_is_structurally_valid(dim, genre):
    spec = GameSpec(title="T", engine=Engine.GODOT, dimension=dim, genre=genre)
    files = get_generator(Engine.GODOT).build_files(spec)

    assert "project.godot" in files
    assert "scenes/main.tscn" in files
    validate_tscn(files["scenes/main.tscn"])

    for name, content in files.items():
        if name.endswith(".gd"):
            validate_gdscript(content)


def test_godot_project_godot_references_main_scene():
    spec = GameSpec(engine=Engine.GODOT)
    files = get_generator(Engine.GODOT).build_files(spec)
    assert 'run/main_scene="res://scenes/main.tscn"' in files["project.godot"]


@pytest.mark.parametrize("dim,genre", [
    (Dimension.D2, "platformer"),
    (Dimension.D2, "topdown"),
    (Dimension.D3, "collector"),
])
def test_godot_load_steps_count_is_correct(dim, genre):
    spec = GameSpec(engine=Engine.GODOT, dimension=dim, genre=genre)
    tscn = get_generator(Engine.GODOT).build_files(spec)["scenes/main.tscn"]
    declared = int(re.search(r"load_steps=(\d+)", tscn).group(1))
    n_res = len(re.findall(r"\[ext_resource", tscn)) + len(re.findall(r"\[sub_resource", tscn))
    # Godot attend load_steps == nombre de ressources + 1 (la scène elle-même).
    assert declared == n_res + 1


# --------------------------------------------------------------------------- #
# Unity                                                                        #
# --------------------------------------------------------------------------- #

@pytest.mark.parametrize("dim", [Dimension.D2, Dimension.D3])
def test_unity_generates_scripts(dim):
    spec = GameSpec(title="T", engine=Engine.UNITY, dimension=dim)
    files = get_generator(Engine.UNITY).build_files(spec)
    assert "Assets/Scripts/GameWorld.cs" in files
    assert "Assets/Scripts/PlayerController.cs" in files
    assert "Packages/manifest.json" in files
    assert "class GameManager" in files["Assets/Scripts/GameManager.cs"]
    assert "RuntimeInitializeOnLoadMethod" in files["Assets/Scripts/GameWorld.cs"]


# --------------------------------------------------------------------------- #
# Unreal                                                                       #
# --------------------------------------------------------------------------- #

def test_unreal_generates_cpp_project():
    spec = GameSpec(title="My Game", engine=Engine.UNREAL, dimension=Dimension.D3)
    files = get_generator(Engine.UNREAL).build_files(spec)
    module = spec.class_name
    assert f"{module}.uproject" in files
    assert f"Source/{module}/{module}.Build.cs" in files
    assert f"Source/{module}/MxGameMode.cpp" in files
    assert "IMPLEMENT_PRIMARY_GAME_MODULE" in files[f"Source/{module}/{module}.cpp"]
    # Le GameMode doit fixer le pawn par défaut.
    assert "DefaultPawnClass" in files[f"Source/{module}/MxGameMode.cpp"]


# --------------------------------------------------------------------------- #
# Écriture disque                                                              #
# --------------------------------------------------------------------------- #

def test_generate_writes_files(tmp_path):
    spec = GameSpec(title="DiskTest", engine=Engine.GODOT, dimension=Dimension.D2)
    project = get_generator(Engine.GODOT).generate(spec, tmp_path)
    assert (project.root / "project.godot").exists()
    assert (project.root / "scenes" / "main.tscn").exists()
    assert project.file_count >= 5
