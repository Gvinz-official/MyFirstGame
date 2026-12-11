class_name DialogueData
extends Resource
## Линейный диалог: последовательность реплик. Хранится в resources/dialogues/*.tres.

@export var dialogue_id: StringName = &""
@export var lines: Array[DialogueLine] = []
