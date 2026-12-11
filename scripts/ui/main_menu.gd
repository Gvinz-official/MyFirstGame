extends Control
## Главное меню: новая игра, продолжить, настройки, тестовая комната (для разработки), выход.

const GAME_SCENE: String = "res://scenes/main/game.tscn"
const TEST_ROOM_SCENE: String = "res://scenes/main/main.tscn"

var _confirm_new_game: bool = false

@onready var _menu: Control = %Menu
@onready var _continue_button: Button = %ContinueButton
@onready var _new_game_button: Button = %NewGameButton
@onready var _settings_button: Button = %SettingsButton
@onready var _test_room_button: Button = %TestRoomButton
@onready var _quit_button: Button = %QuitButton
@onready var _status: Label = %StatusLabel
@onready var _settings_panel: Control = %SettingsPanel


func _ready() -> void:
	get_tree().paused = false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_continue_button.pressed.connect(_on_continue_pressed)
	_new_game_button.pressed.connect(_on_new_game_pressed)
	_settings_button.pressed.connect(_set_settings_open.bind(true))
	_test_room_button.pressed.connect(_on_test_room_pressed)
	_quit_button.pressed.connect(_on_quit_pressed)
	_settings_panel.back_requested.connect(_set_settings_open.bind(false))
	_continue_button.disabled = not SaveManager.has_save()
	_set_settings_open(false)


func _on_continue_pressed() -> void:
	if not SaveManager.load_game():
		_status.text = "Не удалось загрузить сохранение"


func _on_new_game_pressed() -> void:
	# Если сохранение есть, первое нажатие только предупреждает: новая игра его перезапишет.
	if SaveManager.has_save() and not _confirm_new_game:
		_confirm_new_game = true
		_new_game_button.text = "Начать заново? Сохранение будет перезаписано"
		return
	SaveManager.new_game(GAME_SCENE)


func _on_test_room_pressed() -> void:
	SaveManager.new_game(TEST_ROOM_SCENE)


func _on_quit_pressed() -> void:
	SettingsManager.save_settings()
	get_tree().quit()


func _set_settings_open(open: bool) -> void:
	_settings_panel.visible = open
	_menu.visible = not open
	if not open:
		(_continue_button if not _continue_button.disabled else _new_game_button).grab_focus()
