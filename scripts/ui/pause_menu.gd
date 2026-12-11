extends Control
## Меню паузы: продолжить, чувствительность мыши, выход из игры.

signal resume_requested

@onready var _resume_button: Button = %ResumeButton
@onready var _quit_button: Button = %QuitButton
@onready var _save_button: Button = %SaveButton
@onready var _load_button: Button = %LoadButton
@onready var _status: Label = %StatusLabel
@onready var _sensitivity_slider: HSlider = %SensitivitySlider
@onready var _sensitivity_value: Label = %SensitivityValue


func _ready() -> void:
	_sensitivity_slider.min_value = SettingsManager.MIN_MOUSE_SENSITIVITY
	_sensitivity_slider.max_value = SettingsManager.MAX_MOUSE_SENSITIVITY
	_sensitivity_slider.step = 0.05
	_sensitivity_slider.set_value_no_signal(SettingsManager.mouse_sensitivity)
	_update_sensitivity_label()
	_sensitivity_slider.value_changed.connect(_on_sensitivity_changed)
	_resume_button.pressed.connect(resume_requested.emit)
	_quit_button.pressed.connect(_on_quit_pressed)
	_save_button.pressed.connect(_on_save_pressed)
	_load_button.pressed.connect(_on_load_pressed)
	visibility_changed.connect(_on_visibility_changed)


func _on_visibility_changed() -> void:
	if visible:
		_sensitivity_slider.set_value_no_signal(SettingsManager.mouse_sensitivity)
		_update_sensitivity_label()
		_status.text = ""
		_load_button.disabled = not SaveManager.has_save()
		_save_button.disabled = HorrorDirector.is_event_active()
		_save_button.tooltip_text = "Сейчас нельзя сохраниться" if _save_button.disabled else ""
		_resume_button.grab_focus()


func _on_sensitivity_changed(value: float) -> void:
	SettingsManager.set_mouse_sensitivity(value)
	_update_sensitivity_label()


func _update_sensitivity_label() -> void:
	_sensitivity_value.text = "%.2f" % SettingsManager.mouse_sensitivity


func _on_save_pressed() -> void:
	var ok: bool = SaveManager.save_game()
	_status.text = "Игра сохранена" if ok else "Не удалось сохранить"
	_load_button.disabled = not SaveManager.has_save()


func _on_load_pressed() -> void:
	SettingsManager.save_settings()
	if not SaveManager.load_game():
		_status.text = "Не удалось загрузить"


func _on_quit_pressed() -> void:
	SettingsManager.save_settings()
	get_tree().quit()
