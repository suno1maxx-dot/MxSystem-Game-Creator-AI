extends Node2D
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
