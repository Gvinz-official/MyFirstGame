class_name HintStep
extends Resource
## Один шаг прохождения для подсказки «Я застрял».
## Шаг выполнен, когда стоят все complete_flags и собраны все complete_memories.

@export var complete_flags: Array[StringName] = []
@export var complete_memories: Array[StringName] = []
## Первая подсказка: намёк, без прямого ответа.
@export_multiline var nudge: String = ""
## Вторая подсказка: что именно сделать.
@export_multiline var direct: String = ""
## Если шаг состоит из нескольких частей в любом порядке: прямая подсказка берётся
## для первого ещё не установленного флага из detail_flags (тексты в detail_texts по порядку).
@export var detail_flags: Array[StringName] = []
@export var detail_texts: PackedStringArray = []


func is_complete() -> bool:
	if not PuzzleManager.has_all_flags(complete_flags):
		return false
	for memory_id in complete_memories:
		if not MemoryManager.has_memory(memory_id):
			return false
	return true


func get_direct() -> String:
	for i in mini(detail_flags.size(), detail_texts.size()):
		if not PuzzleManager.has_flag(detail_flags[i]):
			return detail_texts[i]
	return direct


static func make(flags: Array, memories: Array, nudge_text: String, direct_text: String,
		details: Dictionary = {}) -> HintStep:
	var step := HintStep.new()
	for f in flags:
		step.complete_flags.append(StringName(f))
	for m in memories:
		step.complete_memories.append(StringName(m))
	step.nudge = nudge_text
	step.direct = direct_text
	for key in details:
		step.detail_flags.append(StringName(key))
		step.detail_texts.append(String(details[key]))
	return step
