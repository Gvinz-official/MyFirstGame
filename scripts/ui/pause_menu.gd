extends Control
## Меню паузы: продолжить, сохранить/загрузить, настройки, выход в главное меню или из игры.

signal resume_requested

const MAIN_MENU_SCENE: String = "res://scenes/main/main_menu.tscn"

@onready var _resume_button: Button = %ResumeButton
@onready var _quit_button: Button = %QuitButton
@onready var _save_button: Button = %SaveButton
@onready var _load_button: Button = %LoadButton
@onready var _settings_button: Button = %SettingsButton
@onready var _main_menu_button: Button = %MainMenuButton
@onready var _status: Label = %StatusLabel
@onready var _settings_panel: Control = %SettingsPanel
var _hint_button: Button


func _ready() -> void:
	_resume_button.pressed.connect(resume_requested.emit)
	_quit_button.pressed.connect(_on_quit_pressed)
	_save_button.pressed.connect(_on_save_pressed)
	_load_button.pressed.connect(_on_load_pressed)
	_settings_button.pressed.connect(_open_settings)
	_main_menu_button.pressed.connect(_on_main_menu_pressed)
	_settings_panel.back_requested.connect(_close_settings)
	visibility_changed.connect(_on_visibility_changed)
	_hint_button = Button.new()
	_hint_button.name = "HintButton"
	_hint_button.text = "Я застрял"
	_load_button.add_sibling(_hint_button)
	_hint_button.pressed.connect(_on_hint_pressed)
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_status.custom_minimum_size.x = 360.0


func _on_visibility_changed() -> void:
	if visible:
		_settings_panel.visible = false
		_status.text = ""
		_load_button.disabled = not SaveManager.has_save()
		_save_button.disabled = HorrorDirector.is_event_active()
		_save_button.tooltip_text = "Сейчас нельзя сохраниться" if _save_button.disabled else ""
		_update_hint_button()
		_resume_button.grab_focus()


func _update_hint_button() -> void:
	var level: int = HintManager.get_level()
	_hint_button.disabled = level == 0
	if not SettingsManager.hints_enabled:
		_hint_button.tooltip_text = "Подсказки выключены в настройках"
	elif level == 0:
		var minutes: int = ceili(HintManager.get_time_to_next() / 60.0)
		_hint_button.tooltip_text = "Подсказка откроется, если вы застрянете (примерно через %d мин)" % maxi(minutes, 1)
	else:
		_hint_button.tooltip_text = ""


func _on_hint_pressed() -> void:
	var text: String = HintManager.request_hint(false)
	for action in InputMap.get_actions():
		var placeholder: String = "{%s}" % action
		if text.contains(placeholder):
			text = text.replace(placeholder, "[%s]" % _action_key_text(action))
	_status.text = text
	_update_hint_button()


## Esc при открытых настройках закрывает только их. Возвращает true, если нажатие обработано.
func handle_back() -> bool:
	if _settings_panel.visible:
		_close_settings()
		return true
	return false


func is_settings_open() -> bool:
	return _settings_panel.visible


func _open_settings() -> void:
	_settings_panel.visible = true


func _close_settings() -> void:
	SettingsManager.save_settings()
	_settings_panel.visible = false
	_settings_button.grab_focus()


func _on_save_pressed() -> void:
	var ok: bool = SaveManager.save_game()
	_status.text = "Игра сохранена" if ok else "Не удалось сохранить"
	_load_button.disabled = not SaveManager.has_save()


func _on_load_pressed() -> void:
	SettingsManager.save_settings()
	if not SaveManager.load_game():
		_status.text = "Не удалось загрузить"


func _on_main_menu_pressed() -> void:
	SettingsManager.save_settings()
	SaveManager.go_to_scene(MAIN_MENU_SCENE)


func _on_quit_pressed() -> void:
	SettingsManager.save_settings()
	get_tree().quit()


func _action_key_text(action: StringName) -> String:
	for event in InputMap.action_get_events(action):
		if event is InputEventKey:
			return (event as InputEventKey).as_text_physical_keycode()
	return "?"

