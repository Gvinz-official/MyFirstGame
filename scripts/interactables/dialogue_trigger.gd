extends Area3D
## Зона, которая один раз проигрывает диалог, когда в неё входит игрок.
## Флаг played_flag запоминает, что событие уже было (переживает сохранение).

@export var dialogue: DialogueData
@export var played_flag: StringName = &""
@export var delay: float = 0.0


func _ready() -> void:
	# Зона только следит за игроком (маска), но сама не стоит на слое 1: иначе луч взаимодействия
	# упирается в невидимую зону и не видит предметы за ней.
	collision_layer = 0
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
		# Таймер — дочерний узел: если сцену перезагрузят во время задержки, он удалится вместе с триггером.
		var timer := Timer.new()
		timer.one_shot = true
		add_child(timer)
		timer.start(delay)
		await timer.timeout
	DialogueManager.play(dialogue)
	queue_free()
