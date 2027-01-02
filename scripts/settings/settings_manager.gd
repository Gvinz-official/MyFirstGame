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
const TARGET_FPS_OPTIONS: Array[int] = [30, 60, 120]
## Ограничение кадров в секунду (0 — без ограничения). При включённой VSync FPS не выше частоты монитора.
const FPS_LIMIT_OPTIONS: Array[int] = [30, 60, 120, 144, 0]
## Как часто регулятор динамического разрешения пересчитывает FPS и на сколько меняет масштаб.
## Действия, которые игрок может переназначить (Esc — пауза — не переназначается).
const REBINDABLE_ACTIONS: Array[StringName] = [&"move_forward", &"move_back", &"move_left", &"move_right", &"jump",
	&"interact", &"toggle_reality", &"open_journal", &"toggle_flashlight", &"hint"]
const ACTION_NAMES: Dictionary = {
	&"move_forward": "Вперёд", &"move_back": "Назад", &"move_left": "Влево", &"move_right": "Вправо",
	&"jump": "Прыжок", &"interact": "Действие / осмотр", &"toggle_reality": "Сменить реальность",
	&"open_journal": "Журнал воспоминаний", &"toggle_flashlight": "Фонарик", &"hint": "Подсказка «Я застрял»",
}
## Размер субтитров: подпись и размер шрифта (при высоте окна 720).
const SUBTITLE_SIZES: Array[int] = [18, 22, 28, 34]
## Качество теней (RenderBudget): сколько ближайших ламп отбрасывают тени и сколько каскадов у луны.
const SHADOW_QUALITY_NAMES: Array[String] = ["Низкое", "Среднее", "Высокое"]
const SUBTITLE_SIZE_NAMES: Array[String] = ["Маленький", "Средний", "Крупный", "Очень крупный"]
const MIN_BRIGHTNESS: float = 0.7
const MAX_BRIGHTNESS: float = 1.6
## Звуки, которые в режиме «без резких звуков» звучат заметно тише (резкие стингеры и удары).
const HARSH_SOUNDS: Array[String] = ["sting", "hollow_manifest", "door_slam", "tray_crash", "tower_bell"]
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
var interact_outline: bool = true   # контур предмета под прицелом
var film_effects: bool = true       # киноэффекты: цвет реальностей, виньетка, зерно, пылинки
var shadow_quality: int = 1         # индекс в SHADOW_QUALITY_NAMES
var subtitle_size: int = 1          # индекс в SUBTITLE_SIZES
var target_fps: int = 60
var fps_limit: int = 120
var show_fps: bool = false
## Яркость (гамма): 1.0 — как задумано, больше — светлее тёмные места.
var brightness: float = 1.0
## Без резких звуков: компрессор на общей шине сглаживает громкие пики, стингеры тише.
var soft_sounds: bool = false

## Текущий масштаб, который выставил регулятор (не сохраняется).
var _current_scale: float = 1.0
var _frame_time_sum: float = 0.0
var _frame_count: int = 0
var _fps_layer: CanvasLayer
var _fps_label: Label
var _fps_timer: float = 0.0
var _bright_layer: CanvasLayer
var _bright_rect: ColorRect
var _soft_compressor: AudioEffectCompressor


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_create_fps_counter()
	_create_brightness_layer()
	load_settings()


func _process(delta: float) -> void:
	_update_fps_counter(delta)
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


func set_film_effects(value: bool) -> void:
	film_effects = value
	settings_changed.emit()


func set_shadow_quality(index: int) -> void:
	shadow_quality = clampi(index, 0, SHADOW_QUALITY_NAMES.size() - 1)
	settings_changed.emit()


func set_subtitle_size(index: int) -> void:
	subtitle_size = clampi(index, 0, SUBTITLE_SIZES.size() - 1)
	settings_changed.emit()


func get_subtitle_font_size() -> int:
	return SUBTITLE_SIZES[subtitle_size]


## Физическая клавиша действия (KEY_NONE, если не назначена).
func get_action_key(action: StringName) -> Key:
	for event in InputMap.action_get_events(action):
		if event is InputEventKey:
			var key_event := event as InputEventKey
			return key_event.physical_keycode if key_event.physical_keycode != KEY_NONE else key_event.keycode
	return KEY_NONE


func get_action_key_text(action: StringName) -> String:
	var key := get_action_key(action)
	return "—" if key == KEY_NONE else OS.get_keycode_string(key)


## Назначить действию клавишу. Если клавиша уже занята другим действием, действия меняются клавишами.
func set_action_key(action: StringName, key: Key) -> void:
	if key == KEY_NONE or key == KEY_ESCAPE or not InputMap.has_action(action):
		return
	var old_key := get_action_key(action)
	for other in REBINDABLE_ACTIONS:
		if other != action and get_action_key(other) == key:
			_bind_key(other, old_key)
	_bind_key(action, key)
	settings_changed.emit()


## Вернуть все клавиши как в project.godot.
func reset_keys() -> void:
	InputMap.load_from_project_settings()
	settings_changed.emit()


func _bind_key(action: StringName, key: Key) -> void:
	for event in InputMap.action_get_events(action):
		if event is InputEventKey:
			InputMap.action_erase_event(action, event)
	if key == KEY_NONE:
		return
	var new_event := InputEventKey.new()
	new_event.physical_keycode = key
	new_event.device = -1
	InputMap.action_add_event(action, new_event)


func set_interact_outline(value: bool) -> void:
	interact_outline = value
	settings_changed.emit()


func set_hints_enabled(value: bool) -> void:
	hints_enabled = value
	settings_changed.emit()


func set_target_fps(value: int) -> void:
	target_fps = value if value in TARGET_FPS_OPTIONS else 60
	settings_changed.emit()


func set_fps_limit(value: int) -> void:
	fps_limit = value if value in FPS_LIMIT_OPTIONS else 120
	_apply_fps_limit()
	settings_changed.emit()


func set_show_fps(value: bool) -> void:
	show_fps = value
	_fps_layer.visible = show_fps
	settings_changed.emit()


## Масштаб, с которым сейчас рисуется 3D (с учётом регулятора).
func get_current_render_scale() -> float:
	return _current_scale


func apply_all() -> void:
	for bus in VOLUME_BUSES:
		_apply_volume(bus)
	_apply_display()
	_apply_fps_limit()
	_fps_layer.visible = show_fps
	_set_viewport_scale(render_scale)
	_apply_brightness()
	_apply_soft_sounds()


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
		var limit: int = int(config.get_value("display", "fps_limit", fps_limit))
		fps_limit = limit if limit in FPS_LIMIT_OPTIONS else 120
		show_fps = bool(config.get_value("display", "show_fps", show_fps))
		brightness = clampf(float(config.get_value("display", "brightness", brightness)), MIN_BRIGHTNESS, MAX_BRIGHTNESS)
		soft_sounds = bool(config.get_value("audio", "soft_sounds", soft_sounds))
		hints_enabled = bool(config.get_value("gameplay", "hints_enabled", hints_enabled))
		interact_outline = bool(config.get_value("gameplay", "interact_outline", interact_outline))
		film_effects = bool(config.get_value("graphics", "film_effects", film_effects))
		shadow_quality = clampi(int(config.get_value("graphics", "shadow_quality", shadow_quality)), 0,
			SHADOW_QUALITY_NAMES.size() - 1)
		subtitle_size = clampi(int(config.get_value("gameplay", "subtitle_size", subtitle_size)), 0,
			SUBTITLE_SIZES.size() - 1)
		for action in REBINDABLE_ACTIONS:
			if config.has_section_key("keys", String(action)):
				_bind_key(action, int(config.get_value("keys", String(action))) as Key)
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
	config.set_value("display", "brightness", brightness)
	config.set_value("audio", "soft_sounds", soft_sounds)
	config.set_value("display", "render_scale", render_scale)
	config.set_value("display", "dynamic_resolution", dynamic_resolution)
	config.set_value("display", "target_fps", target_fps)
	config.set_value("display", "fps_limit", fps_limit)
	config.set_value("display", "show_fps", show_fps)
	config.set_value("gameplay", "hints_enabled", hints_enabled)
	config.set_value("gameplay", "interact_outline", interact_outline)
	config.set_value("graphics", "film_effects", film_effects)
	config.set_value("graphics", "shadow_quality", shadow_quality)
	config.set_value("gameplay", "subtitle_size", subtitle_size)
	for action in REBINDABLE_ACTIONS:
		config.set_value("keys", String(action), int(get_action_key(action)))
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


func _apply_fps_limit() -> void:
	# В headless-режиме (тесты) кадры не ограничиваем, иначе тесты идут медленнее.
	if DisplayServer.get_name() == "headless":
		return
	Engine.max_fps = fps_limit


## Счётчик FPS в правом верхнем углу (поверх всего, работает и в меню, и на паузе).
func set_brightness(value: float) -> void:
	brightness = clampf(value, MIN_BRIGHTNESS, MAX_BRIGHTNESS)
	_apply_brightness()
	settings_changed.emit()


func set_soft_sounds(value: bool) -> void:
	soft_sounds = value
	_apply_soft_sounds()
	settings_changed.emit()


## Множитель громкости для звука: в режиме «без резких звуков» стингеры и удары тише на 9 дБ.
func get_sound_volume_offset(stream: AudioStream) -> float:
	if not soft_sounds or stream == null:
		return 0.0
	var file := stream.resource_path.get_file().get_basename()
	return -9.0 if file in HARSH_SOUNDS else 0.0


func _create_brightness_layer() -> void:
	_bright_layer = CanvasLayer.new()
	_bright_layer.layer = 110
	_bright_layer.visible = false
	add_child(_bright_layer)
	_bright_rect = ColorRect.new()
	_bright_rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_bright_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var mat := ShaderMaterial.new()
	mat.shader = load("res://assets/materials/fx/brightness.gdshader")
	_bright_rect.material = mat
	_bright_layer.add_child(_bright_rect)


func _apply_brightness() -> void:
	if _bright_rect == null:
		return
	# При 1.0 слой выключен: лишнего прохода по кадру нет.
	_bright_layer.visible = not is_equal_approx(brightness, 1.0)
	(_bright_rect.material as ShaderMaterial).set_shader_parameter("gamma", brightness)


func _apply_soft_sounds() -> void:
	var bus := AudioServer.get_bus_index(&"Master")
	if bus < 0:
		return
	if _soft_compressor == null:
		_soft_compressor = AudioEffectCompressor.new()
		_soft_compressor.threshold = -20.0
		_soft_compressor.ratio = 6.0
		_soft_compressor.attack_us = 200.0
		_soft_compressor.release_ms = 250.0
		_soft_compressor.gain = 2.0
	var index := -1
	for i in AudioServer.get_bus_effect_count(bus):
		if AudioServer.get_bus_effect(bus, i) == _soft_compressor:
			index = i
	if soft_sounds and index < 0:
		AudioServer.add_bus_effect(bus, _soft_compressor)
	elif not soft_sounds and index >= 0:
		AudioServer.remove_bus_effect(bus, index)


func _create_fps_counter() -> void:
	_fps_layer = CanvasLayer.new()
	_fps_layer.layer = 120
	_fps_layer.visible = false
	add_child(_fps_layer)
	_fps_label = Label.new()
	_fps_label.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_fps_label.offset_left = -150.0
	_fps_label.offset_right = -12.0
	_fps_label.offset_top = 8.0
	_fps_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_fps_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fps_label.add_theme_font_size_override("font_size", 20)
	_fps_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.85))
	_fps_label.add_theme_constant_override("outline_size", 6)
	_fps_layer.add_child(_fps_label)


func _update_fps_counter(delta: float) -> void:
	if not show_fps:
		return
	_fps_timer -= delta
	if _fps_timer > 0.0:
		return
	_fps_timer = 0.25
	var fps: float = Engine.get_frames_per_second()
	_fps_label.text = "FPS %d" % fps
	_fps_label.modulate = Color(0.6, 1.0, 0.6) if fps >= 55.0 else (Color(1.0, 0.85, 0.4) if fps >= 30.0 \
		else Color(1.0, 0.45, 0.4))
