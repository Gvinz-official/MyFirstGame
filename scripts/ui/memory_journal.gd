extends Control
## Журнал воспоминаний: список полученных воспоминаний и подробности выбранного.

signal close_requested

const SPENT_NAMES: Dictionary = {
	&"applied": "применено",
	&"sacrificed": "отдано",
	&"rejected": "чужое",
}

## Цвет черты под заголовком — по эмоции воспоминания.
const EMOTION_COLORS: Dictionary = {
	MemoryData.Emotion.NEUTRAL: Color(0.7, 0.68, 0.62),
	MemoryData.Emotion.LOVE: Color(0.86, 0.42, 0.42),
	MemoryData.Emotion.JOY: Color(0.95, 0.78, 0.38),
	MemoryData.Emotion.GRIEF: Color(0.45, 0.55, 0.75),
	MemoryData.Emotion.GUILT: Color(0.6, 0.45, 0.65),
	MemoryData.Emotion.FEAR: Color(0.55, 0.62, 0.6),
	MemoryData.Emotion.ANGER: Color(0.82, 0.3, 0.2),
	MemoryData.Emotion.CONFUSION: Color(0.6, 0.7, 0.55),
}
## Имена владельцев и метки в ресурсах — служебные (латиница); в журнале показываем по-русски.
const OWNER_NAMES: Dictionary = {
	"Elias Vane": "Элиас Вейн", "Lina Vane": "Лина Вейн", "Daniel Cross": "Даниил Кросс",
	"Anna Weiss": "Анна Вайс",
}
const TAG_NAMES: Dictionary = {
	"lina": "Лина", "apartment": "квартира", "childhood": "детство", "lullaby": "колыбельная",
	"school": "школа", "archive": "архив", "anna": "Анна", "false": "ложное", "square": "площадь",
	"borrowed": "чужое",
}
const STAMP_TEXT: Dictionary = {&"applied": "ПРИМЕНЕНО", &"sacrificed": "ОТДАНО", &"rejected": "ЧУЖОЕ"}

var _memories: Array[MemoryData] = []

@onready var _list: ItemList = %MemoryList
@onready var _title: Label = %TitleLabel
@onready var _meta: Label = %MetaLabel
@onready var _description: Label = %DescriptionLabel
@onready var _empty: Label = %EmptyLabel
@onready var _close_button: Button = %CloseButton
@onready var _count: Label = %CountLabel
@onready var _emotion_bar: ColorRect = %EmotionBar
@onready var _stamp: Label = %StampLabel


func _ready() -> void:
	_list.item_selected.connect(_on_item_selected)
	_close_button.pressed.connect(close_requested.emit)


## Перечитывает воспоминания из MemoryManager. Вызывается при открытии журнала.
func refresh() -> void:
	_memories = MemoryManager.get_memories()
	_list.clear()
	for memory in _memories:
		var state := MemoryManager.get_spent_state(memory.memory_id)
		var index: int = _list.add_item(memory.title + (" — " + SPENT_NAMES[state] if SPENT_NAMES.has(state) else ""))
		if SPENT_NAMES.has(state):
			_list.set_item_custom_fg_color(index, Color(0.6, 0.53, 0.44))
	_count.text = "записей: %d" % _memories.size()
	_empty.visible = _memories.is_empty()
	if _memories.is_empty():
		_show_memory(null)
		_close_button.grab_focus()
	else:
		_list.select(0)
		_show_memory(_memories[0])
		_list.grab_focus()


func _on_item_selected(index: int) -> void:
	if index >= 0 and index < _memories.size():
		_show_memory(_memories[index])


func _show_memory(memory: MemoryData) -> void:
	if memory == null:
		_title.text = ""
		_meta.text = ""
		_description.text = ""
		_emotion_bar.visible = false
		_stamp.visible = false
		return
	_title.text = memory.title
	var tags: PackedStringArray = []
	for tag in memory.tags:
		tags.append(TAG_NAMES.get(tag, tag))
	_meta.text = "%s  ·  %s\n%s" % [memory.get_emotion_name(), OWNER_NAMES.get(memory.owner_name, memory.owner_name),
		", ".join(tags)]
	_emotion_bar.visible = true
	_emotion_bar.color = EMOTION_COLORS.get(memory.emotion, Color(0.7, 0.68, 0.62))
	var spent: StringName = MemoryManager.get_spent_state(memory.memory_id)
	_stamp.visible = STAMP_TEXT.has(spent)
	_stamp.text = STAMP_TEXT.get(spent, "")
	_description.text = memory.description
	match MemoryManager.get_spent_state(memory.memory_id):
		&"applied":
			_description.text += "\n\nЭто воспоминание уже вернуло что-то на место."
		&"sacrificed":
			_description.text += "\n\nЯ отдал это воспоминание. Помню только, что оно было."
		&"rejected":
			_description.text += "\n\nЭто не моё воспоминание. Чьё-то чужое, вшитое в этот мир."
