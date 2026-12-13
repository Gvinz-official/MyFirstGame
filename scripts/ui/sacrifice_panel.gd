extends Control
## Панель Memory Sacrifice: список доступных воспоминаний, описание выбранного и подтверждение.
## Неподходящие (чужие или слишком «дешёвые») видны, но выбрать их нельзя — с объяснением почему.

signal close_requested

var _point: Node
var _memories: Array[MemoryData] = []

@onready var _title: Label = %TitleLabel
@onready var _intro: Label = %IntroLabel
@onready var _list: ItemList = %MemoryList
@onready var _details: Label = %DetailsLabel
@onready var _give_button: Button = %GiveButton
@onready var _cancel_button: Button = %CancelButton


func _ready() -> void:
	_list.item_selected.connect(_on_item_selected)
	_give_button.pressed.connect(_on_give_pressed)
	_cancel_button.pressed.connect(close_requested.emit)


## point — узел sacrifice_point.gd, который принимает жертву.
func open(point: Node) -> void:
	_point = point
	_title.text = point.title
	_intro.text = point.description
	_memories = MemoryManager.get_available()
	_list.clear()
	for memory in _memories:
		var index := _list.add_item("%s  (цена %d)" % [memory.title, memory.sacrifice_cost])
		_list.set_item_disabled(index, not point.can_accept(memory))
	_give_button.disabled = true
	_details.text = "Выберите воспоминание."
	for i in _memories.size():
		if point.can_accept(_memories[i]):
			_list.select(i)
			_on_item_selected(i)
			break
	_list.grab_focus()


func _on_item_selected(index: int) -> void:
	if index < 0 or index >= _memories.size():
		return
	var memory := _memories[index]
	var text := "%s\n\n%s" % [memory.title, memory.description]
	if memory.tags.has("false"):
		text += "\n\nЭто не моё воспоминание. Им нельзя заплатить."
	elif not _point.can_accept(memory):
		text += "\n\nСлишком мало. Двери нужно что-то дороже."
	else:
		text += "\n\nЕсли отдать его, я больше не смогу его вспомнить."
	_details.text = text
	_give_button.disabled = not _point.can_accept(memory)


func _on_give_pressed() -> void:
	var selected := _list.get_selected_items()
	if selected.is_empty():
		return
	var memory := _memories[selected[0]]
	close_requested.emit()
	_point.accept(memory)
