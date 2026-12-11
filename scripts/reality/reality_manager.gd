extends Node
## Autoload. Хранит логическое состояние мира (REALITY / MEMORY) и сообщает о переключении.
## В Prototype 0.1 переключение только логическое: визуальная смена появится в 0.2.

signal reality_changed(new_state: State)

enum State { REALITY, MEMORY }

var current_state: State = State.REALITY
## Пока true, игрок не может переключать реальность (ставит HorrorDirector во время событий).
var locked: bool = false


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("toggle_reality"):
		toggle()
		get_viewport().set_input_as_handled()


func toggle() -> void:
	if locked:
		print("[RealityManager] Toggle ignored: reality is locked")
		return
	set_state(State.MEMORY if current_state == State.REALITY else State.REALITY)


func set_state(new_state: State) -> void:
	if new_state == current_state:
		return
	current_state = new_state
	print("[RealityManager] State -> %s" % get_state_name())
	reality_changed.emit(current_state)


func is_memory() -> bool:
	return current_state == State.MEMORY


func get_state_name() -> String:
	return State.keys()[current_state]


func get_save_data() -> Dictionary:
	return {"state": get_state_name()}


func apply_save_data(data: Dictionary) -> void:
	var index: int = State.keys().find(str(data.get("state", "REALITY")))
	set_state(State.REALITY if index < 0 else index as State)
