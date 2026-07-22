extends CharacterBody2D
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
