extends Area3D
## Зона, которая один раз проигрывает диалог, когда в неё входит игрок.
## Флаг played_flag запоминает, что событие уже было (переживает сохранение).

@export var dialogue: DialogueData
@export var played_flag: StringName = &""
@export var delay: float = 0.0


func _ready() -> void:
	if played_flag != &"" and PuzzleManager.has_flag(played_flag):
		queue_free()
		return
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node3D) -> void:
	if not body.is_in_group("player"):
		return
	set_deferred("monitoring", false)
	PuzzleManager.set_flag(played_flag)
	if delay > 0.0:
		await get_tree().create_timer(delay, false).timeout
	DialogueManager.play(dialogue)
	queue_free()
