"""Générateur de projets Godot 4 (2D et 3D).

Godot est le moteur « phare » de MxSystem : ses fichiers de projet sont du texte
(`project.godot`, `.tscn`, `.gd`), donc MxSystem génère un projet **jouable
immédiatement**, de façon 100 % déterministe et hors-ligne. Il suffit d'ouvrir
le dossier dans Godot 4 et d'appuyer sur F5.

Archétypes gérés dans cette version :

* 2D  : `platformer` (plateforme + saut) et `topdown` (vue de dessus).
* 3D  : collecteur à la 3e personne (déplacement + saut + pièces).

Commandes : flèches (ou WASD via `ui_*`) pour se déplacer, Espace pour sauter,
Échap pour quitter. Le but est de ramasser toutes les pièces.
"""

from __future__ import annotations

import re
from typing import Dict

from ..core.spec import Dimension, Engine, GameSpec
from .base import EngineGenerator


class GodotGenerator(EngineGenerator):
    engine = Engine.GODOT
    supported_dimensions = (Dimension.D2, Dimension.D3)

    # ------------------------------------------------------------------ #
    # Assemblage                                                          #
    # ------------------------------------------------------------------ #

    def build_files(self, spec: GameSpec) -> Dict[str, str]:
        files: Dict[str, str] = {}
        is_3d = spec.dimension == Dimension.D3
        topdown = (not is_3d) and spec.genre in ("topdown", "shooter", "collector")

        files["project.godot"] = self._project_godot(spec, is_3d)
        files["icon.svg"] = self._icon_svg()
        files["README.md"] = self._game_readme(spec)

        if is_3d:
            files["scenes/main.tscn"] = self._main_3d(spec)
            files["scripts/game.gd"] = self._game_3d_gd(spec)
            files["scripts/player.gd"] = self._player_3d_gd()
            files["scripts/coin.gd"] = self._coin_3d_gd()
        else:
            files["scenes/main.tscn"] = (
                self._main_2d_topdown(spec) if topdown
                else self._main_2d_platformer(spec)
            )
            files["scripts/game.gd"] = self._game_2d_gd(spec)
            files["scripts/player.gd"] = (
                self._player_2d_topdown_gd() if topdown
                else self._player_2d_platformer_gd()
            )
            files["scripts/coin.gd"] = self._coin_2d_gd()

        # Corrige le compteur load_steps de la scène (= nb de ressources + 1),
        # quel que soit le gabarit, pour éviter tout avertissement dans Godot.
        files["scenes/main.tscn"] = self._fix_load_steps(files["scenes/main.tscn"])

        # Enrichissement facultatif par le LLM (jamais indispensable au jeu).
        if self.llm is not None:
            doc = self._llm_design_doc(spec)
            if doc:
                files["DESIGN.md"] = doc

        return files

    def instructions(self, spec: GameSpec) -> str:
        return (
            f"Ouvre Godot {spec.godot_version}+, clique sur « Importer », choisis "
            f"le fichier project.godot du dossier généré, puis appuie sur F5.\n"
            f"Commandes : flèches = déplacement, Espace = saut, Échap = quitter."
        )

    # ------------------------------------------------------------------ #
    # Fichiers communs                                                    #
    # ------------------------------------------------------------------ #

    @staticmethod
    def _fix_load_steps(tscn: str) -> str:
        n = tscn.count("[ext_resource") + tscn.count("[sub_resource")
        return re.sub(r"load_steps=\d+", f"load_steps={n + 1}", tscn, count=1)

    def _project_godot(self, spec: GameSpec, is_3d: bool) -> str:
        clear = "Color(0.4, 0.6, 0.85, 1)" if not is_3d else "Color(0.1, 0.11, 0.13, 1)"
        return f"""; Projet Godot généré par MxSystem Game Creator AI.
config_version=5

[application]

config/name="{spec.title}"
config/description="Généré par MxSystem Game Creator AI."
run/main_scene="res://scenes/main.tscn"
config/features=PackedStringArray("{spec.godot_version}", "GL Compatibility")
config/icon="res://icon.svg"

[display]

window/size/viewport_width=1152
window/size/viewport_height=648
window/stretch/mode="canvas_items"

[rendering]

renderer/rendering_method="gl_compatibility"
renderer/rendering_method.mobile="gl_compatibility"
environment/defaults/default_clear_color={clear}
"""

    def _icon_svg(self) -> str:
        return (
            '<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" '
            'viewBox="0 0 128 128">\n'
            '  <rect width="128" height="128" rx="24" fill="#1f2430"/>\n'
            '  <circle cx="64" cy="64" r="34" fill="none" stroke="#4aa3ff" '
            'stroke-width="8"/>\n'
            '  <path d="M46 44 L46 84 L58 84 L58 68 L70 84 L84 84 L68 62 '
            'L84 44 L70 44 L58 60 L58 44 Z" fill="#ffd24a"/>\n'
            '</svg>\n'
        )

    def _game_readme(self, spec: GameSpec) -> str:
        return f"""# {spec.title}

Jeu **{spec.dimension.value.upper()} — {spec.genre}** généré par
**MxSystem Game Creator AI** pour **Godot {spec.godot_version}**.

## Lancer le jeu
1. Ouvre Godot {spec.godot_version} (ou plus récent).
2. « Importer » → sélectionne `project.godot` dans ce dossier.
3. Appuie sur **F5**.

## Commandes
- **Flèches** : se déplacer
- **Espace / Entrée** : sauter
- **Échap** : quitter

## But
Ramasse toutes les pièces pour gagner.

## Description d'origine
> {spec.description or "(aucune)"}
"""

    # ------------------------------------------------------------------ #
    # 2D — Plateforme                                                     #
    # ------------------------------------------------------------------ #

    def _main_2d_platformer(self, spec: GameSpec) -> str:
        coins = [(360, 430), (720, 340), (980, 260), (576, 540)]
        coin_nodes = self._coins_2d(coins)
        return f"""[gd_scene load_steps=8 format=3]

[ext_resource type="Script" path="res://scripts/game.gd" id="1_game"]
[ext_resource type="Script" path="res://scripts/player.gd" id="2_player"]
[ext_resource type="Script" path="res://scripts/coin.gd" id="3_coin"]

[sub_resource type="RectangleShape2D" id="shape_player"]
size = Vector2(40, 56)

[sub_resource type="RectangleShape2D" id="shape_ground"]
size = Vector2(2000, 80)

[sub_resource type="RectangleShape2D" id="shape_platform"]
size = Vector2(220, 32)

[sub_resource type="CircleShape2D" id="shape_coin"]
radius = 16.0

[node name="Main" type="Node2D"]
script = ExtResource("1_game")

[node name="Ground" type="StaticBody2D" parent="."]
position = Vector2(576, 620)

[node name="GroundShape" type="CollisionShape2D" parent="Ground"]
shape = SubResource("shape_ground")

[node name="GroundVisual" type="Polygon2D" parent="Ground"]
color = Color(0.18, 0.4, 0.24, 1)
polygon = PackedVector2Array(-1000, -40, 1000, -40, 1000, 40, -1000, 40)

{self._platform_2d("Platform1", 360, 470)}

{self._platform_2d("Platform2", 720, 380)}

{self._platform_2d("Platform3", 980, 300)}

[node name="Player" type="CharacterBody2D" parent="."]
position = Vector2(150, 500)
script = ExtResource("2_player")

[node name="PlayerShape" type="CollisionShape2D" parent="Player"]
shape = SubResource("shape_player")

[node name="PlayerVisual" type="Polygon2D" parent="Player"]
color = Color(0.29, 0.56, 0.89, 1)
polygon = PackedVector2Array(-20, -28, 20, -28, 20, 28, -20, 28)

[node name="Camera2D" type="Camera2D" parent="Player"]
position_smoothing_enabled = true

[node name="Coins" type="Node2D" parent="."]

{coin_nodes}

{self._ui_2d(spec)}
"""

    def _platform_2d(self, name: str, x: int, y: int) -> str:
        return f"""[node name="{name}" type="StaticBody2D" parent="."]
position = Vector2({x}, {y})

[node name="{name}Shape" type="CollisionShape2D" parent="{name}"]
shape = SubResource("shape_platform")

[node name="{name}Visual" type="Polygon2D" parent="{name}"]
color = Color(0.35, 0.28, 0.2, 1)
polygon = PackedVector2Array(-110, -16, 110, -16, 110, 16, -110, 16)"""

    def _coins_2d(self, positions) -> str:
        blocks = []
        for i, (x, y) in enumerate(positions, start=1):
            blocks.append(
                f"""[node name="Coin{i}" type="Area2D" parent="Coins"]
position = Vector2({x}, {y})
script = ExtResource("3_coin")

[node name="Coin{i}Shape" type="CollisionShape2D" parent="Coins/Coin{i}"]
shape = SubResource("shape_coin")

[node name="Coin{i}Visual" type="Polygon2D" parent="Coins/Coin{i}"]
color = Color(1, 0.84, 0.1, 1)
polygon = PackedVector2Array(0, -14, 14, 0, 0, 14, -14, 0)"""
            )
        return "\n\n".join(blocks)

    def _ui_2d(self, spec: GameSpec) -> str:
        return """[node name="UI" type="CanvasLayer" parent="."]

[node name="ScoreLabel" type="Label" parent="UI"]
offset_left = 24.0
offset_top = 16.0
offset_right = 420.0
offset_bottom = 56.0
theme_override_colors/font_color = Color(1, 1, 1, 1)
theme_override_colors/font_outline_color = Color(0, 0, 0, 1)
theme_override_constants/outline_size = 6
theme_override_font_sizes/font_size = 26
text = "Pièces : 0 / 0"

[node name="MessageLabel" type="Label" parent="UI"]
visible = false
anchor_left = 0.5
anchor_top = 0.5
anchor_right = 0.5
anchor_bottom = 0.5
offset_left = -260.0
offset_top = -30.0
offset_right = 260.0
offset_bottom = 30.0
theme_override_colors/font_color = Color(1, 0.95, 0.4, 1)
theme_override_colors/font_outline_color = Color(0, 0, 0, 1)
theme_override_constants/outline_size = 8
theme_override_font_sizes/font_size = 44
horizontal_alignment = 1
vertical_alignment = 1
text = "Gagné !"
"""

    # ------------------------------------------------------------------ #
    # 2D — Vue de dessus                                                  #
    # ------------------------------------------------------------------ #

    def _main_2d_topdown(self, spec: GameSpec) -> str:
        coins = [(220, 180), (900, 180), (220, 470), (900, 470), (576, 324)]
        coin_nodes = self._coins_2d(coins)
        return f"""[gd_scene load_steps=6 format=3]

[ext_resource type="Script" path="res://scripts/game.gd" id="1_game"]
[ext_resource type="Script" path="res://scripts/player.gd" id="2_player"]
[ext_resource type="Script" path="res://scripts/coin.gd" id="3_coin"]

[sub_resource type="RectangleShape2D" id="shape_player"]
size = Vector2(40, 40)

[sub_resource type="RectangleShape2D" id="shape_wall_h"]
size = Vector2(1080, 24)

[sub_resource type="RectangleShape2D" id="shape_wall_v"]
size = Vector2(24, 560)

[sub_resource type="CircleShape2D" id="shape_coin"]
radius = 16.0

[node name="Main" type="Node2D"]
script = ExtResource("1_game")

[node name="Floor" type="Polygon2D" parent="."]
color = Color(0.16, 0.17, 0.22, 1)
polygon = PackedVector2Array(40, 40, 1112, 40, 1112, 608, 40, 608)

[node name="Walls" type="StaticBody2D" parent="."]

{self._wall_2d("WTop", 576, 52, 1080, 24, "shape_wall_h")}

{self._wall_2d("WBottom", 576, 596, 1080, 24, "shape_wall_h")}

{self._wall_2d("WLeft", 52, 324, 24, 560, "shape_wall_v")}

{self._wall_2d("WRight", 1100, 324, 24, 560, "shape_wall_v")}

[node name="Player" type="CharacterBody2D" parent="."]
position = Vector2(576, 324)
script = ExtResource("2_player")

[node name="PlayerShape" type="CollisionShape2D" parent="Player"]
shape = SubResource("shape_player")

[node name="PlayerVisual" type="Polygon2D" parent="Player"]
color = Color(0.29, 0.56, 0.89, 1)
polygon = PackedVector2Array(-20, -20, 20, -20, 20, 20, -20, 20)

[node name="Camera2D" type="Camera2D" parent="Player"]
position_smoothing_enabled = true

[node name="Coins" type="Node2D" parent="."]

{coin_nodes}

{self._ui_2d(spec)}
"""

    def _wall_2d(self, name: str, x: int, y: int, w: int, h: int, shape_id: str) -> str:
        hw, hh = w // 2, h // 2
        return f"""[node name="{name}" type="StaticBody2D" parent="Walls"]
position = Vector2({x}, {y})

[node name="{name}Col" type="CollisionShape2D" parent="Walls/{name}"]
shape = SubResource("{shape_id}")

[node name="{name}Vis" type="Polygon2D" parent="Walls/{name}"]
color = Color(0.4, 0.42, 0.5, 1)
polygon = PackedVector2Array({-hw}, {-hh}, {hw}, {-hh}, {hw}, {hh}, {-hw}, {hh})"""

    # ------------------------------------------------------------------ #
    # 3D — Collecteur                                                     #
    # ------------------------------------------------------------------ #

    def _main_3d(self, spec: GameSpec) -> str:
        coins = [(-8, -8), (8, -8), (-8, 8), (8, 8), (0, 0)]
        coin_nodes = self._coins_3d(coins)
        return f"""[gd_scene load_steps=13 format=3]

[ext_resource type="Script" path="res://scripts/game.gd" id="1_game"]
[ext_resource type="Script" path="res://scripts/player.gd" id="2_player"]
[ext_resource type="Script" path="res://scripts/coin.gd" id="3_coin"]

[sub_resource type="Environment" id="env"]
background_mode = 1
background_color = Color(0.1, 0.11, 0.14, 1)
ambient_light_source = 2
ambient_light_color = Color(0.8, 0.82, 0.9, 1)
ambient_light_energy = 0.7

[sub_resource type="StandardMaterial3D" id="mat_ground"]
albedo_color = Color(0.2, 0.42, 0.28, 1)

[sub_resource type="PlaneMesh" id="mesh_ground"]
size = Vector2(40, 40)
material = SubResource("mat_ground")

[sub_resource type="BoxShape3D" id="col_ground"]
size = Vector3(40, 1, 40)

[sub_resource type="StandardMaterial3D" id="mat_player"]
albedo_color = Color(0.29, 0.56, 0.89, 1)

[sub_resource type="CapsuleMesh" id="mesh_player"]
material = SubResource("mat_player")

[sub_resource type="CapsuleShape3D" id="col_player"]

[sub_resource type="StandardMaterial3D" id="mat_coin"]
albedo_color = Color(1, 0.84, 0.1, 1)
emission_enabled = true
emission = Color(0.5, 0.4, 0.0, 1)

[sub_resource type="CylinderMesh" id="mesh_coin"]
top_radius = 0.45
bottom_radius = 0.45
height = 0.12
material = SubResource("mat_coin")

[sub_resource type="CylinderShape3D" id="col_coin"]
height = 0.12
radius = 0.45

[node name="Main" type="Node3D"]
script = ExtResource("1_game")

[node name="WorldEnvironment" type="WorldEnvironment" parent="."]
environment = SubResource("env")

[node name="Sun" type="DirectionalLight3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 0.5, 0.866025, 0, -0.866025, 0.5, 0, 12, 0)
shadow_enabled = true

[node name="Ground" type="StaticBody3D" parent="."]

[node name="GroundMesh" type="MeshInstance3D" parent="Ground"]
mesh = SubResource("mesh_ground")

[node name="GroundCol" type="CollisionShape3D" parent="Ground"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, -0.5, 0)
shape = SubResource("col_ground")

[node name="Player" type="CharacterBody3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 2, 0)
script = ExtResource("2_player")

[node name="PlayerMesh" type="MeshInstance3D" parent="Player"]
mesh = SubResource("mesh_player")

[node name="PlayerCol" type="CollisionShape3D" parent="Player"]
shape = SubResource("col_player")

[node name="Camera3D" type="Camera3D" parent="Player"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 5, 9)

[node name="Coins" type="Node3D" parent="."]

{coin_nodes}

{self._ui_3d(spec)}
"""

    def _coins_3d(self, positions) -> str:
        blocks = []
        for i, (x, z) in enumerate(positions, start=1):
            blocks.append(
                f"""[node name="Coin{i}" type="Area3D" parent="Coins"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, {x}, 1, {z})
script = ExtResource("3_coin")

[node name="Coin{i}Mesh" type="MeshInstance3D" parent="Coins/Coin{i}"]
mesh = SubResource("mesh_coin")

[node name="Coin{i}Col" type="CollisionShape3D" parent="Coins/Coin{i}"]
shape = SubResource("col_coin")"""
            )
        return "\n\n".join(blocks)

    def _ui_3d(self, spec: GameSpec) -> str:
        # Même UI que la 2D (CanvasLayer fonctionne aussi en 3D).
        return self._ui_2d(spec)

    # ------------------------------------------------------------------ #
    # Scripts GDScript                                                    #
    # ------------------------------------------------------------------ #

    def _game_2d_gd(self, spec: GameSpec) -> str:
        return self._game_gd("Node2D")

    def _game_3d_gd(self, spec: GameSpec) -> str:
        return self._game_gd("Node3D")

    def _game_gd(self, base: str) -> str:
        return f"""extends {base}
## Gestion du score et de la victoire — généré par MxSystem Game Creator AI.

var total: int = 0
var collected: int = 0

@onready var score_label: Label = $UI/ScoreLabel
@onready var message_label: Label = $UI/MessageLabel


func _ready() -> void:
    add_to_group("game")
    total = get_tree().get_nodes_in_group("coins").size()
    _refresh()


func collect_coin() -> void:
    collected += 1
    _refresh()
    if total > 0 and collected >= total:
        message_label.text = "Gagné !  (Échap pour quitter)"
        message_label.visible = true


func _refresh() -> void:
    score_label.text = "Pieces : %d / %d" % [collected, total]


func _unhandled_input(event: InputEvent) -> void:
    if event.is_action_pressed("ui_cancel"):
        get_tree().quit()
"""

    def _player_2d_platformer_gd(self) -> str:
        return """extends CharacterBody2D
## Contrôleur de plateforme 2D — généré par MxSystem Game Creator AI.

@export var speed: float = 320.0
@export var jump_velocity: float = -680.0
@export var gravity: float = 1500.0

var _start: Vector2


func _ready() -> void:
    add_to_group("player")
    _start = global_position


func _physics_process(delta: float) -> void:
    if not is_on_floor():
        velocity.y += gravity * delta
    if Input.is_action_just_pressed("ui_accept") and is_on_floor():
        velocity.y = jump_velocity
    var direction := Input.get_axis("ui_left", "ui_right")
    if direction != 0.0:
        velocity.x = direction * speed
    else:
        velocity.x = move_toward(velocity.x, 0.0, speed)
    move_and_slide()
    # Réapparition si on tombe dans le vide.
    if global_position.y > 1400.0:
        global_position = _start
        velocity = Vector2.ZERO
"""

    def _player_2d_topdown_gd(self) -> str:
        return """extends CharacterBody2D
## Contrôleur vue de dessus 2D — généré par MxSystem Game Creator AI.

@export var speed: float = 280.0


func _ready() -> void:
    add_to_group("player")


func _physics_process(_delta: float) -> void:
    var direction := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
    velocity = direction * speed
    move_and_slide()
"""

    def _coin_2d_gd(self) -> str:
        return """extends Area2D
## Pièce à ramasser — généré par MxSystem Game Creator AI.


func _ready() -> void:
    add_to_group("coins")
    body_entered.connect(_on_body_entered)


func _process(delta: float) -> void:
    rotation += delta * 2.0


func _on_body_entered(body: Node2D) -> void:
    if body.is_in_group("player"):
        get_tree().call_group("game", "collect_coin")
        queue_free()
"""

    def _player_3d_gd(self) -> str:
        return """extends CharacterBody3D
## Contrôleur 3D à la 3e personne — généré par MxSystem Game Creator AI.

@export var speed: float = 6.0
@export var jump_velocity: float = 6.0
@export var gravity: float = 16.0

var _start: Vector3


func _ready() -> void:
    add_to_group("player")
    _start = global_position
    var cam := get_node_or_null("Camera3D")
    if cam:
        cam.look_at(global_position + Vector3(0.0, 1.0, 0.0))


func _physics_process(delta: float) -> void:
    if not is_on_floor():
        velocity.y -= gravity * delta
    if Input.is_action_just_pressed("ui_accept") and is_on_floor():
        velocity.y = jump_velocity
    var input_dir := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
    var direction := Vector3(input_dir.x, 0.0, input_dir.y)
    if direction.length() > 0.01:
        velocity.x = direction.x * speed
        velocity.z = direction.z * speed
    else:
        velocity.x = move_toward(velocity.x, 0.0, speed)
        velocity.z = move_toward(velocity.z, 0.0, speed)
    move_and_slide()
    if global_position.y < -8.0:
        global_position = _start
        velocity = Vector3.ZERO
"""

    def _coin_3d_gd(self) -> str:
        return """extends Area3D
## Pièce 3D à ramasser — généré par MxSystem Game Creator AI.


func _ready() -> void:
    add_to_group("coins")
    body_entered.connect(_on_body_entered)


func _process(delta: float) -> void:
    rotate_y(delta * 2.0)


func _on_body_entered(body: Node3D) -> void:
    if body.is_in_group("player"):
        get_tree().call_group("game", "collect_coin")
        queue_free()
"""

    # ------------------------------------------------------------------ #
    # Enrichissement LLM (facultatif)                                     #
    # ------------------------------------------------------------------ #

    def _llm_design_doc(self, spec: GameSpec) -> str:
        from ..core.prompts import DESIGN_DOC_SYSTEM, design_doc_prompt

        try:
            return self.llm.complete(  # type: ignore[union-attr]
                design_doc_prompt(spec),
                system=DESIGN_DOC_SYSTEM,
                temperature=0.5,
                max_tokens=1500,
            )
        except Exception:
            return ""
