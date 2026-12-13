extends CollisionObject3D
## Memory Sacrifice: место, которое пропускает дальше только в обмен на воспоминание.
## Игрок выбирает воспоминание в панели (GameUI.open_sacrifice). Годится любое своё доступное
## воспоминание с ценой не ниже required_cost; чужие (ложные) и дешёвые не принимаются.
## Отданное воспоминание помечается SACRIFICED и ставит флаг sacrificed_<memory_id>:
## по нему уровни меняют диалоги и сцены.

signal sacrificed(memory: MemoryData)

@export var prompt: String = "Коснуться двери"
@export var title: String = "Что ты готов забыть?"
@export_multiline var description: String = ""
@export var required_cost: int = 1
## Пока этого флага нет, место «спит»: проигрывается inactive_dialogue.
@export var required_flag: StringName = &""
@export var solved_flag: StringName = &""
## Дверь (door.gd), которая отпирается и открывается после жертвы.
@export var door: Node

@export_group("Dialogues")
@export var inactive_dialogue: DialogueData
@export var first_dialogue: DialogueData
@export var nothing_to_give_dialogue: DialogueData
@export var done_dialogue: DialogueData
@export var after_dialogue: DialogueData


func _ready() -> void:
	if is_solved() and door != null:
		door.unlock()


func get_interaction_prompt() -> String:
	return "Осмотреть" if is_solved() else prompt


func interact(_interactor: Node) -> void:
	if is_solved():
		DialogueManager.play(after_dialogue)
		return
	if required_flag != &"" and not PuzzleManager.has_flag(required_flag):
		DialogueManager.play(inactive_dialogue)
		return
	if get_offerable().is_empty():
		DialogueManager.play(nothing_to_give_dialogue)
		return
	var ui: Node = get_tree().get_first_node_in_group("game_ui")
	if ui == null or not ui.has_method("open_sacrifice"):
		push_warning("SacrificePoint: no GameUI with open_sacrifice()")
		return
	DialogueManager.play(first_dialogue)
	ui.open_sacrifice(self)


func is_solved() -> bool:
	return solved_flag != &"" and PuzzleManager.has_flag(solved_flag)


## Можно ли отдать это воспоминание здесь.
func can_accept(memory: MemoryData) -> bool:
	return memory != null and MemoryManager.is_available(memory.memory_id) \
		and not memory.tags.has("false") and memory.sacrifice_cost >= required_cost


func get_offerable() -> Array[MemoryData]:
	var result: Array[MemoryData] = []
	for memory in MemoryManager.get_available():
		if can_accept(memory):
			result.append(memory)
	return result


## Вызывается панелью после подтверждения. Возвращает true, если жертва принята.
func accept(memory: MemoryData) -> bool:
	if is_solved() or not can_accept(memory):
		return false
	MemoryManager.spend(memory.memory_id, MemoryManager.SACRIFICED)
	PuzzleManager.set_flag(StringName("sacrificed_%s" % memory.memory_id))
	PuzzleManager.set_flag(solved_flag)
	if door != null:
		door.unlock()
		door.set_open(true)
	DialogueManager.play(done_dialogue)
	sacrificed.emit(memory)
	return true
