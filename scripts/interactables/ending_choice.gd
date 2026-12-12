extends CollisionObject3D
## Финальный выбор. Первое нажатие — вопрос (реплика) и переход в режим подтверждения;
## второе нажатие в течение confirm_time — выбор сделан (сигнал chosen). Случайно выбрать нельзя.

signal chosen(choice: StringName)

@export var choice: StringName = &""
@export var prompt: String = "Осмотреть"
## Подсказка, когда выбор доступен (до подтверждения).
@export var action_prompt: String = ""
## Подсказка во время подтверждения.
@export var confirm_prompt: String = "Подтвердить"
@export var required_flags: Array[StringName] = []
## -1 — в любой реальности; 0 — только REALITY; 1 — только MEMORY.
@export var required_state: int = -1
@export var confirm_time: float = 8.0

@export_group("Dialogues")
@export var wrong_state_dialogue: DialogueData
@export var locked_dialogue: DialogueData
@export var ask_dialogue: DialogueData

var _armed: bool = false
var _armed_left: float = 0.0
var _done: bool = false


func get_interaction_prompt() -> String:
	if _done:
		return ""
	if _armed:
		return confirm_prompt
	if _available() and action_prompt != "":
		return action_prompt
	return prompt


func interact(_interactor: Node) -> void:
	if _done:
		return
	if not _state_ok():
		DialogueManager.play(wrong_state_dialogue)
	elif not PuzzleManager.has_all_flags(required_flags):
		DialogueManager.play(locked_dialogue)
	elif not _armed:
		_armed = true
		_armed_left = confirm_time
		DialogueManager.play(ask_dialogue)
	else:
		_done = true
		_armed = false
		chosen.emit(choice)


func is_armed() -> bool:
	return _armed


## Снять режим подтверждения (например, когда выбран другой вариант).
func disarm() -> void:
	_armed = false


func lock() -> void:
	_done = true
	_armed = false


func _process(delta: float) -> void:
	if not _armed:
		return
	_armed_left -= delta
	if _armed_left <= 0.0 or not _state_ok():
		_armed = false


func _available() -> bool:
	return _state_ok() and PuzzleManager.has_all_flags(required_flags)


func _state_ok() -> bool:
	return required_state < 0 or int(RealityManager.current_state) == required_state
