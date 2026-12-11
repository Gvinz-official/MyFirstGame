class_name DialogueLine
extends Resource
## Одна реплика субтитров.

@export var speaker: String = "Элиас"
@export_multiline var text: String = ""
## Сколько секунд показывать реплику; 0 — рассчитать по длине текста.
@export var duration: float = 0.0


func get_duration() -> float:
	if duration > 0.0:
		return duration
	return maxf(2.0, 1.0 + text.length() * 0.055)
