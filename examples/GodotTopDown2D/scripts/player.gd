extends CharacterBody2D
## Contrôleur vue de dessus 2D — généré par MxSystem Game Creator AI.

@export var speed: float = 280.0


func _ready() -> void:
    add_to_group("player")


func _physics_process(_delta: float) -> void:
    var direction := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
    velocity = direction * speed
    move_and_slide()
