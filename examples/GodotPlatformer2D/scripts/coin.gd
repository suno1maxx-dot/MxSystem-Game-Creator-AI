extends Area2D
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
