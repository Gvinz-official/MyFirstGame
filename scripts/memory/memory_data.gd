class_name MemoryData
extends Resource
## Данные одного воспоминания. Каждый экземпляр хранится в resources/memories/*.tres
## и редактируется в Inspector.

enum Emotion { NEUTRAL, LOVE, JOY, GRIEF, GUILT, FEAR, ANGER, CONFUSION }

const EMOTION_NAMES: Dictionary = {
	Emotion.NEUTRAL: "Нейтральное",
	Emotion.LOVE: "Любовь",
	Emotion.JOY: "Радость",
	Emotion.GRIEF: "Скорбь",
	Emotion.GUILT: "Вина",
	Emotion.FEAR: "Страх",
	Emotion.ANGER: "Гнев",
	Emotion.CONFUSION: "Смятение",
}

## Уникальный идентификатор, по нему проверяются сюжетные условия.
@export var memory_id: StringName = &""
@export var title: String = ""
@export_multiline var description: String = ""
@export var emotion: Emotion = Emotion.NEUTRAL
## Чьё это воспоминание (Elias Vane, Lina Vane, Daniel Cross...).
@export var owner_name: String = "Elias Vane"
@export var tags: PackedStringArray = PackedStringArray()
## Цена воспоминания для механики Memory Sacrifice.
@export_range(0, 10) var sacrifice_cost: int = 1
## Идентификаторы сюжетных событий/эффектов, связанных с воспоминанием.
@export var linked_events: Array[StringName] = []


func get_emotion_name() -> String:
	return EMOTION_NAMES.get(emotion, "?")
