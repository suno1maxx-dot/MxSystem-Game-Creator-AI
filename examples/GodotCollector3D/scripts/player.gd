extends CharacterBody3D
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
