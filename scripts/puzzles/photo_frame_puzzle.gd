extends StaticBody3D
## Головоломка «Broken Photograph»: порванная фотография восстанавливается,
## когда у игрока есть все обрывки (required_flags). Результат — флаг solved_flag.

signal solved

@export var required_flags: Array[StringName] = []
@export var solved_flag: StringName = &"photo_restored"
@export var incomplete_dialogue: DialogueData
@export var partial_dialogue: DialogueData
@export var solved_dialogue: DialogueData
## Что повторить при осмотре уже восстановленного фото.
@export var reread_dialogue: DialogueData

@onready var _torn: Node3D = $TornPhoto
@onready var _restored: Node3D = $RestoredPhoto


func _ready() -> void:
	PuzzleManager.flag_changed.connect(_on_flag_changed)
	_apply_visuals()


func _on_flag_changed(flag: StringName, _value: bool) -> void:
	if flag == solved_flag:
		_apply_visuals()


func get_interaction_prompt() -> String:
	if not is_solved() and PuzzleManager.has_all_flags(required_flags):
		return "Сложить фотографию"
	return "Осмотреть фотографию"


func interact(_interactor: Node) -> void:
	if is_solved():
		DialogueManager.play(reread_dialogue)
	elif PuzzleManager.has_all_flags(required_flags):
		PuzzleManager.set_flag(solved_flag)
		_apply_visuals()
		DialogueManager.play(solved_dialogue)
		solved.emit()
	elif PuzzleManager.count_flags(required_flags) > 0:
		DialogueManager.play(partial_dialogue)
	else:
		DialogueManager.play(incomplete_dialogue)


func is_solved() -> bool:
	return PuzzleManager.has_flag(solved_flag)


func _apply_visuals() -> void:
	_torn.visible = not is_solved()
	_restored.visible = is_solved()
