extends Node
## Autoload. Настройки игрока; сохраняются в user://settings.cfg и применяются при запуске.
##
## Масштаб 3D-рендера: в Compatibility (Godot 4.8) работает только режим Bilinear, FSR недоступен.
## Интерфейс всегда рисуется в полном разрешении окна, уменьшается только 3D-картинка.
## «Динамическое разрешение» — простой регулятор: если средний FPS ниже цели, масштаб снижается
## шагами до MIN_RENDER_SCALE; если FPS стабильно выше — возвращается к выбранному игроком максимуму.

signal settings_changed

const SETTINGS_PATH: String = "user://settings.cfg"
const MIN_MOUSE_SENSITIVITY: float = 0.2
const MAX_MOUSE_SENSITIVITY: float = 3.0
const MIN_RENDER_SCALE: float = 0.5
const MAX_RENDER_SCALE: float = 1.0
## Шины громкости, которыми управляет игрок (линейная громкость 0..1).
const VOLUME_BUSES: Array[StringName] = [&"Master", &"Music", &"SFX", &"Ambience", &"Voice"]
const TARGET_FPS_OPTIONS: Array[int] = [30, 60]
## Как часто регулятор динамического разрешения пересчитывает FPS и на сколько меняет масштаб.
const _MEASURE_SECONDS: float = 1.0
const _SCALE_STEP: float = 0.05

## Множитель чувствительности мыши (1.0 = базовая).
var mouse_sensitivity: float = 1.0
var volumes: Dictionary = {&"Master": 0.8, &"Music": 0.7, &"SFX": 1.0, &"Ambience": 0.8, &"Voice": 1.0}
var fullscreen: bool = false
var vsync: bool = true
## Максимальный масштаб 3D-рендера, выбранный игроком.
var render_scale: float = 1.0
var dynamic_resolution: bool = false
var hints_enabled: bool = true      # подсказка «Я застрял» (HintManager)
var target_fps: int = 60

## Текущий масштаб, который выставил регулятор (не сохраняется).
var _current_scale: float = 1.0
var _frame_time_sum: float = 0.0
var _frame_count: int = 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	load_settings()


func _process(delta: float) -> void:
	if not dynamic_resolution:
		return
	_frame_time_sum += delta
	_frame_count += 1
	if _frame_time_sum < _MEASURE_SECONDS:
		return
	var fps: float = _frame_count / _frame_time_sum
	_frame_time_sum = 0.0
	_frame_count = 0
	if fps < target_fps * 0.92 and _current_scale > MIN_RENDER_SCALE:
		_set_viewport_scale(_current_scale - _SCALE_STEP)
	elif fps > target_fps * 0.98 and _current_scale < render_scale:
		_set_viewport_scale(_current_scale + _SCALE_STEP)


func set_mouse_sensitivity(value: float) -> void:
	mouse_sensitivity = clampf(value, MIN_MOUSE_SENSITIVITY, MAX_MOUSE_SENSITIVITY)
	settings_changed.emit()


func get_volume(bus: StringName) -> float:
	return float(volumes.get(bus, 1.0))


func set_volume(bus: StringName, linear: float) -> void:
	volumes[bus] = clampf(linear, 0.0, 1.0)
	_apply_volume(bus)
	settings_changed.emit()


func set_fullscreen(value: bool) -> void:
	fullscreen = value
	_apply_display()
	settings_changed.emit()


func set_vsync(value: bool) -> void:
	vsync = value
	_apply_display()
	settings_changed.emit()


func set_render_scale(value: float) -> void:
	render_scale = clampf(snappedf(value, _SCALE_STEP), MIN_RENDER_SCALE, MAX_RENDER_SCALE)
	_set_viewport_scale(render_scale)
	settings_changed.emit()


func set_dynamic_resolution(value: bool) -> void:
	dynamic_resolution = value
	_frame_time_sum = 0.0
	_frame_count = 0
	if not value:
		_set_viewport_scale(render_scale)
	settings_changed.emit()


func set_hints_enabled(value: bool) -> void:
	hints_enabled = value
	settings_changed.emit()


func set_target_fps(value: int) -> void:
	target_fps = value if value in TARGET_FPS_OPTIONS else 60
	settings_changed.emit()


## Масштаб, с которым сейчас рисуется 3D (с учётом регулятора).
func get_current_render_scale() -> float:
	return _current_scale


func apply_all() -> void:
	for bus in VOLUME_BUSES:
		_apply_volume(bus)
	_apply_display()
	_set_viewport_scale(render_scale)


func load_settings() -> void:
	var config := ConfigFile.new()
	if config.load(SETTINGS_PATH) == OK:
		mouse_sensitivity = clampf(float(config.get_value("controls", "mouse_sensitivity", mouse_sensitivity)),
			MIN_MOUSE_SENSITIVITY, MAX_MOUSE_SENSITIVITY)
		for bus in VOLUME_BUSES:
			volumes[bus] = clampf(float(config.get_value("audio", String(bus).to_lower(), get_volume(bus))), 0.0, 1.0)
		fullscreen = bool(config.get_value("display", "fullscreen", fullscreen))
		vsync = bool(config.get_value("display", "vsync", vsync))
		render_scale = clampf(float(config.get_value("display", "render_scale", render_scale)),
			MIN_RENDER_SCALE, MAX_RENDER_SCALE)
		dynamic_resolution = bool(config.get_value("display", "dynamic_resolution", dynamic_resolution))
		set_target_fps(int(config.get_value("display", "target_fps", target_fps)))
		hints_enabled = bool(config.get_value("gameplay", "hints_enabled", hints_enabled))
	# Первый запуск: файла ещё нет, применяются значения по умолчанию.
	apply_all()
	settings_changed.emit()


func save_settings() -> void:
	var config := ConfigFile.new()
	config.set_value("controls", "mouse_sensitivity", mouse_sensitivity)
	for bus in VOLUME_BUSES:
		config.set_value("audio", String(bus).to_lower(), get_volume(bus))
	config.set_value("display", "fullscreen", fullscreen)
	config.set_value("display", "vsync", vsync)
	config.set_value("display", "render_scale", render_scale)
	config.set_value("display", "dynamic_resolution", dynamic_resolution)
	config.set_value("display", "target_fps", target_fps)
	config.set_value("gameplay", "hints_enabled", hints_enabled)
	var error: Error = config.save(SETTINGS_PATH)
	if error != OK:
		push_warning("SettingsManager: failed to save settings (%s)" % error_string(error))


func _apply_volume(bus: StringName) -> void:
	var index: int = AudioServer.get_bus_index(bus)
	if index == -1:
		push_warning("SettingsManager: audio bus '%s' not found" % bus)
		return
	var linear: float = get_volume(bus)
	AudioServer.set_bus_volume_db(index, linear_to_db(maxf(linear, 0.0001)))
	AudioServer.set_bus_mute(index, linear <= 0.001)


func _apply_display() -> void:
	# В headless-режиме (тесты) окна нет: менять режим окна бессмысленно.
	if DisplayServer.get_name() == "headless":
		return
	var mode: DisplayServer.WindowMode = DisplayServer.WINDOW_MODE_FULLSCREEN if fullscreen \
		else DisplayServer.WINDOW_MODE_WINDOWED
	if DisplayServer.window_get_mode() != mode:
		DisplayServer.window_set_mode(mode)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if vsync else DisplayServer.VSYNC_DISABLED)


func _set_viewport_scale(value: float) -> void:
	_current_scale = clampf(value, MIN_RENDER_SCALE, MAX_RENDER_SCALE)
	var viewport: Viewport = get_viewport()
	viewport.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
	viewport.scaling_3d_scale = _current_scale
