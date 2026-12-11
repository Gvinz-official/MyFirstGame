extends Control
## Журнал воспоминаний: список полученных воспоминаний и подробности выбранного.

signal close_requested

const SPENT_NAMES: Dictionary = {
	&"applied": "применено",
	&"sacrificed": "отдано",
	&"rejected": "чужое",
}

var _memories: Array[MemoryData] = []

@onready var _list: ItemList = %MemoryList
@onready var _title: Label = %TitleLabel
@onready var _meta: Label = %MetaLabel
@onready var _description: Label = %DescriptionLabel
@onready var _empty: Label = %EmptyLabel
@onready var _close_button: Button = %CloseButton


func _ready() -> void:
	_list.item_selected.connect(_on_item_selected)
	_close_button.pressed.connect(close_requested.emit)


## Перечитывает воспоминания из MemoryManager. Вызывается при открытии журнала.
func refresh() -> void:
	_memories = MemoryManager.get_memories()
	_list.clear()
	for memory in _memories:
		var state := MemoryManager.get_spent_state(memory.memory_id)
		_list.add_item(memory.title + (" — " + SPENT_NAMES[state] if SPENT_NAMES.has(state) else ""))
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
		return
	_title.text = memory.title
	_meta.text = "Владелец: %s    Эмоция: %s\nТеги: %s" % [
		memory.owner_name, memory.get_emotion_name(), ", ".join(memory.tags)]
	_description.text = memory.description
	match MemoryManager.get_spent_state(memory.memory_id):
		&"applied":
			_description.text += "\n\nЭто воспоминание уже вернуло что-то на место."
		&"sacrificed":
			_description.text += "\n\nЯ отдал это воспоминание. Помню только, что оно было."
		&"rejected":
			_description.text += "\n\nЭто не моё воспоминание. Чьё-то чужое, вшитое в этот мир."
