extends Control
## Финальная карточка демо: затемнение, текст, возврат в главное меню.

signal main_menu_requested

@export var fade_time: float = 2.5

@onready var _content: Control = %Content
@onready var _menu_button: Button = %MainMenuButton


func _ready() -> void:
	_menu_button.pressed.connect(main_menu_requested.emit)


func play() -> void:
	visible = true
	modulate.a = 0.0
	_content.modulate.a = 0.0
	var tween := create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tween.tween_property(self, "modulate:a", 1.0, fade_time)
	tween.tween_interval(0.8)
	tween.tween_property(_content, "modulate:a", 1.0, 1.5)
	await tween.finished
	_menu_button.grab_focus()
