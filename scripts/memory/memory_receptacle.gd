extends CollisionObject3D
## Объект, к которому применяется воспоминание (журнал класса, рамка, механизм...).
## Порядок проверок при взаимодействии:
## 1) не хватает следов (required_flags) — missing_dialogue;
## 2) есть подходящее воспоминание (accepted_memory_ids) — оно тратится (APPLIED), ставится solved_flag;
## 3) есть только ложное (false_memory_ids) — оно отвергается (REJECTED), сигнал false_memory_applied:
##    уровень показывает искажение;
## 4) ничего подходящего — need_memory_dialogue.
## Выбор автоматический и предсказуемый: настоящее воспоминание всегда важнее ложного.

signal solved
signal false_memory_applied(memory: MemoryData)

@export var prompt: String = "Осмотреть"
@export var apply_prompt: String = "Применить воспоминание"
@export var required_flags: Array[StringName] = []
@export var accepted_memory_ids: Array[StringName] = []
@export var false_memory_ids: Array[StringName] = []
@export var solved_flag: StringName = &""

@export_group("Dialogues")
@export var missing_dialogue: DialogueData
@export var need_memory_dialogue: DialogueData
@export var false_dialogue: DialogueData
@export var solved_dialogue: DialogueData
@export var reread_dialogue: DialogueData


func get_interaction_prompt() -> String:
	if is_solved() or not PuzzleManager.has_all_flags(required_flags):
		return prompt
	return apply_prompt if _pick_memory() != &"" else prompt


func interact(_interactor: Node) -> void:
	if is_solved():
		DialogueManager.play(reread_dialogue)
		return
	if not PuzzleManager.has_all_flags(required_flags):
		DialogueManager.play(missing_dialogue)
		return
	var memory_id := _pick_memory()
	if memory_id == &"":
		DialogueManager.play(need_memory_dialogue)
	elif memory_id in accepted_memory_ids:
		MemoryManager.spend(memory_id, MemoryManager.APPLIED)
		PuzzleManager.set_flag(solved_flag)
		DialogueManager.play(solved_dialogue)
		solved.emit()
	else:
		var memory := MemoryManager.get_memory(memory_id)
		MemoryManager.spend(memory_id, MemoryManager.REJECTED)
		DialogueManager.play(false_dialogue)
		false_memory_applied.emit(memory)


func is_solved() -> bool:
	return solved_flag != &"" and PuzzleManager.has_flag(solved_flag)


func _pick_memory() -> StringName:
	for memory_id in accepted_memory_ids:
		if MemoryManager.is_available(memory_id):
			return memory_id
	for memory_id in false_memory_ids:
		if MemoryManager.is_available(memory_id):
			return memory_id
	return &""
