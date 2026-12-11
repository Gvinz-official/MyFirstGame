extends Area3D
## Зона обучения: один раз показывает подсказку управления, когда в неё входит игрок.
## В тексте можно писать имена действий в фигурных скобках: «{interact} — осмотреть».

@export_multiline var hint_text: String = ""
@export var duration: float = 5.0
## Флаг «подсказка уже показана» (переживает сохранение). Пусто — показывать при каждом входе.
@export var shown_flag: StringName = &""


func _ready() -> void:
	# Зона только следит за игроком (маска), но сама не стоит на слое 1: иначе луч взаимодействия
	# упирается в невидимую зону и не видит предметы за ней.
	collision_layer = 0
	if shown_flag != &"" and PuzzleManager.has_flag(shown_flag):
		queue_free()
		return
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node3D) -> void:
	if not body.is_in_group("player"):
		return
	DialogueManager.show_hint(hint_text, duration)
	if shown_flag != &"":
		PuzzleManager.set_flag(shown_flag)
		set_deferred("monitoring", false)
		queue_free()
