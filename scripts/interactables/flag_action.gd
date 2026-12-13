extends CollisionObject3D
## Действие с предметом, которое ставит флаг (набрать воды, потушить огонь...).
## Порядок: не та реальность — wrong_state_dialogue; не хватает флагов — missing_dialogue;
## иначе ставится set_flag, звучит sound и done_dialogue. Повторно — after_dialogue.

signal done

@export var prompt: String = "Осмотреть"
## Подсказка, когда действие доступно (например, «Набрать воды»). Пусто — как prompt.
@export var action_prompt: String = ""
@export var required_flags: Array[StringName] = []
## -1 — в любой реальности; 0 — только REALITY; 1 — только MEMORY.
@export var required_state: int = -1
@export var set_flag: StringName = &""
@export var sound: AudioStream
@export var sound_volume_db: float = -2.0

@export_group("Dialogues")
@export var wrong_state_dialogue: DialogueData
@export var missing_dialogue: DialogueData
@export var done_dialogue: DialogueData
@export var after_dialogue: DialogueData


func get_interaction_prompt() -> String:
	if _can_act() and action_prompt != "":
		return action_prompt
	return prompt


func interact(_interactor: Node) -> void:
	if set_flag != &"" and PuzzleManager.has_flag(set_flag):
		DialogueManager.play(after_dialogue)
	elif not _state_ok():
		DialogueManager.play(wrong_state_dialogue)
	elif not PuzzleManager.has_all_flags(required_flags):
		DialogueManager.play(missing_dialogue)
	else:
		if sound != null:
			SoundManager.play_3d(sound, global_position, sound_volume_db)
		PuzzleManager.set_flag(set_flag)
		DialogueManager.play(done_dialogue)
		done.emit()


func _state_ok() -> bool:
	return required_state < 0 or int(RealityManager.current_state) == required_state


func _can_act() -> bool:
	return not PuzzleManager.has_flag(set_flag) and _state_ok() and PuzzleManager.has_all_flags(required_flags)
