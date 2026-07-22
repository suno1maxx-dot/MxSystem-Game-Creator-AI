extends Area3D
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
