extends Node
## Autoload. Настройки игрока; сохраняются в user://settings.cfg.

signal settings_changed

const SETTINGS_PATH: String = "user://settings.cfg"
const MIN_MOUSE_SENSITIVITY: float = 0.2
const MAX_MOUSE_SENSITIVITY: float = 3.0

## Множитель чувствительности мыши (1.0 = базовая).
var mouse_sensitivity: float = 1.0


func _ready() -> void:
	load_settings()


func set_mouse_sensitivity(value: float) -> void:
	mouse_sensitivity = clampf(value, MIN_MOUSE_SENSITIVITY, MAX_MOUSE_SENSITIVITY)
	settings_changed.emit()


func load_settings() -> void:
	var config := ConfigFile.new()
	if config.load(SETTINGS_PATH) != OK:
		return  # Первый запуск: файла ещё нет, остаются значения по умолчанию.
	var value: float = float(config.get_value("controls", "mouse_sensitivity", mouse_sensitivity))
	mouse_sensitivity = clampf(value, MIN_MOUSE_SENSITIVITY, MAX_MOUSE_SENSITIVITY)
	settings_changed.emit()


func save_settings() -> void:
	var config := ConfigFile.new()
	config.set_value("controls", "mouse_sensitivity", mouse_sensitivity)
	var error: Error = config.save(SETTINGS_PATH)
	if error != OK:
		push_warning("SettingsManager: failed to save settings (%s)" % error_string(error))
