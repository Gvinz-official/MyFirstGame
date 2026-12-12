extends Control
## Финал демо: затемнение → цитата и «Конец демо» → картина «Спасибо за игру!» с медленным
## наездом камеры → кнопка возврата в главное меню.

signal main_menu_requested

@export var fade_time: float = 2.5
## Сколько держится текстовая карточка перед картиной.
@export var card_time: float = 4.0

@onready var _content: Control = %Content
@onready var _final: Control = %Final
@onready var _thanks: TextureRect = %Thanks
@onready var _menu_button: Button = %MainMenuButton


func _ready() -> void:
	_menu_button.pressed.connect(main_menu_requested.emit)
	_final.modulate.a = 0.0
	_menu_button.modulate.a = 0.0


## Тексты карточки (цитата, заголовок, подзаголовок) — например, для концовки игры.
func set_texts(line: String, title: String, sub: String) -> void:
	var items := _content.get_node("Items")
	(items.get_node("Line") as Label).text = line
	(items.get_node("Title") as Label).text = title
	(items.get_node("Next") as Label).text = sub


func play() -> void:
	visible = true
	modulate.a = 0.0
	_content.modulate.a = 0.0
	_final.modulate.a = 0.0
	_menu_button.modulate.a = 0.0
	_thanks.pivot_offset = size / 2.0
	_thanks.scale = Vector2.ONE
	var tween := create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tween.tween_property(self, "modulate:a", 1.0, fade_time)
	tween.tween_interval(0.8)
	tween.tween_property(_content, "modulate:a", 1.0, 1.5)
	tween.tween_interval(card_time)
	tween.tween_property(_content, "modulate:a", 0.0, 1.2)
	tween.tween_property(_final, "modulate:a", 1.0, 2.0)
	tween.tween_property(_menu_button, "modulate:a", 1.0, 1.0)
	# Медленный наезд на картину, пока игрок на неё смотрит.
	var zoom := create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	zoom.tween_interval(fade_time + 0.8 + 1.5 + card_time + 1.2)
	zoom.tween_property(_thanks, "scale", Vector2(1.06, 1.06), 20.0).set_trans(Tween.TRANS_SINE)
	_menu_button.grab_focus()
	await tween.finished
