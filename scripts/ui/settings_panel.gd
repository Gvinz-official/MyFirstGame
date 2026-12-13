extends Control
## Панель настроек: используется и в главном меню, и в меню паузы.
## Строки создаются кодом: каждая — подпись + элемент управления, связанный с SettingsManager.
## Изменения применяются сразу; в файл сохраняются при закрытии панели.

signal back_requested

const VOLUME_LABELS: Dictionary = {
	&"Master": "Общая громкость",
	&"SFX": "Звуки",
	&"Ambience": "Окружение",
	&"Voice": "Голоса",
	&"Music": "Музыка",
}

var _refreshers: Array[Callable] = []

@onready var _grid: GridContainer = %Grid
@onready var _back_button: Button = %BackButton
@onready var _scale_note: Label = %ScaleNote


func _ready() -> void:
	_add_slider("Чувствительность мыши", SettingsManager.MIN_MOUSE_SENSITIVITY,
		SettingsManager.MAX_MOUSE_SENSITIVITY, 0.05,
		func() -> float: return SettingsManager.mouse_sensitivity,
		SettingsManager.set_mouse_sensitivity, "%.2f")
	for bus in SettingsManager.VOLUME_BUSES:
		_add_slider(VOLUME_LABELS.get(bus, String(bus)), 0.0, 100.0, 1.0,
			func() -> float: return SettingsManager.get_volume(bus) * 100.0,
			func(value: float) -> void: SettingsManager.set_volume(bus, value / 100.0), "%d %%")
	_add_check("Полный экран", func() -> bool: return SettingsManager.fullscreen, SettingsManager.set_fullscreen)
	_add_check("Вертикальная синхронизация", func() -> bool: return SettingsManager.vsync, SettingsManager.set_vsync)
	_add_fps_limit_option()
	_add_check("Показывать FPS", func() -> bool: return SettingsManager.show_fps, SettingsManager.set_show_fps)
	_add_slider("Масштаб 3D-рендера", SettingsManager.MIN_RENDER_SCALE * 100.0,
		SettingsManager.MAX_RENDER_SCALE * 100.0, 5.0,
		func() -> float: return SettingsManager.render_scale * 100.0,
		func(value: float) -> void: SettingsManager.set_render_scale(value / 100.0), "%d %%")
	_add_check("Динамическое разрешение", func() -> bool: return SettingsManager.dynamic_resolution,
		SettingsManager.set_dynamic_resolution)
	_add_fps_option()
	_add_check("Подсказки «Я застрял»", func() -> bool: return SettingsManager.hints_enabled,
		SettingsManager.set_hints_enabled)
	_add_check("Киноэффекты (цвет, виньетка, зерно, пыль)", func() -> bool: return SettingsManager.film_effects,
		SettingsManager.set_film_effects)
	_add_check("Контур предметов под прицелом", func() -> bool: return SettingsManager.interact_outline,
		SettingsManager.set_interact_outline)
	_back_button.pressed.connect(_on_back_pressed)
	visibility_changed.connect(_on_visibility_changed)
	_scale_note.text = "Масштаб уменьшает только 3D-картинку (интерфейс остаётся чётким). " \
		+ "Динамическое разрешение снижает масштаб, когда FPS ниже цели.\n" \
		+ "С включённой синхронизацией FPS не поднимется выше частоты монитора (60 Гц — 60 кадров)."


func _on_visibility_changed() -> void:
	if visible:
		for refresh in _refreshers:
			refresh.call()
		_back_button.grab_focus()


func _on_back_pressed() -> void:
	SettingsManager.save_settings()
	back_requested.emit()


func _unhandled_input(event: InputEvent) -> void:
	if visible and event.is_action_pressed("ui_cancel"):
		_on_back_pressed()
		get_viewport().set_input_as_handled()


func _add_label(text: String) -> void:
	var label := Label.new()
	label.text = text
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_grid.add_child(label)


func _add_slider(text: String, min_value: float, max_value: float, step: float,
		getter: Callable, setter: Callable, value_format: String) -> void:
	_add_label(text)
	var row := HBoxContainer.new()
	row.custom_minimum_size = Vector2(260, 0)
	var slider := HSlider.new()
	slider.min_value = min_value
	slider.max_value = max_value
	slider.step = step
	slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var value_label := Label.new()
	value_label.custom_minimum_size = Vector2(56, 0)
	value_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	row.add_child(slider)
	row.add_child(value_label)
	_grid.add_child(row)
	var refresh := func() -> void:
		slider.set_value_no_signal(getter.call())
		value_label.text = value_format % getter.call()
	slider.value_changed.connect(func(value: float) -> void:
		setter.call(value)
		value_label.text = value_format % getter.call())
	_refreshers.append(refresh)
	refresh.call()


func _add_check(text: String, getter: Callable, setter: Callable) -> void:
	_add_label(text)
	var check := CheckButton.new()
	_grid.add_child(check)
	var refresh := func() -> void: check.set_pressed_no_signal(getter.call())
	check.toggled.connect(setter)
	_refreshers.append(refresh)
	refresh.call()


func _add_fps_option() -> void:
	_add_label("Цель FPS (для динамического разрешения)")
	var option := OptionButton.new()
	for fps in SettingsManager.TARGET_FPS_OPTIONS:
		option.add_item("%d" % fps, fps)
	_grid.add_child(option)
	var refresh := func() -> void:
		option.select(SettingsManager.TARGET_FPS_OPTIONS.find(SettingsManager.target_fps))
	option.item_selected.connect(func(index: int) -> void:
		SettingsManager.set_target_fps(option.get_item_id(index)))
	_refreshers.append(refresh)
	refresh.call()


func _add_fps_limit_option() -> void:
	_add_label("Ограничение FPS")
	var option := OptionButton.new()
	for fps in SettingsManager.FPS_LIMIT_OPTIONS:
		option.add_item("Без ограничения" if fps == 0 else "%d" % fps, fps)
	_grid.add_child(option)
	var refresh := func() -> void:
		option.select(SettingsManager.FPS_LIMIT_OPTIONS.find(SettingsManager.fps_limit))
	option.item_selected.connect(func(index: int) -> void:
		SettingsManager.set_fps_limit(option.get_item_id(index)))
	_refreshers.append(refresh)
	refresh.call()
