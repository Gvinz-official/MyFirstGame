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
var _waiting_action: StringName = &""     # действие, которому ждём новую клавишу
var _waiting_button: Button

@onready var _grid: GridContainer = %Grid
@onready var _back_button: Button = %BackButton
@onready var _scale_note: Label = %ScaleNote


func _ready() -> void:
	_wrap_grid_in_scroll()
	_add_slider("Чувствительность мыши", SettingsManager.MIN_MOUSE_SENSITIVITY,
		SettingsManager.MAX_MOUSE_SENSITIVITY, 0.05,
		func() -> float: return SettingsManager.mouse_sensitivity,
		SettingsManager.set_mouse_sensitivity, "%.2f")
	for bus in SettingsManager.VOLUME_BUSES:
		_add_slider(VOLUME_LABELS.get(bus, String(bus)), 0.0, 100.0, 1.0,
			func() -> float: return SettingsManager.get_volume(bus) * 100.0,
			func(value: float) -> void: SettingsManager.set_volume(bus, value / 100.0), "%d %%")
	_add_check("Без резких звуков", func() -> bool: return SettingsManager.soft_sounds, SettingsManager.set_soft_sounds)
	_add_slider("Яркость", SettingsManager.MIN_BRIGHTNESS * 100.0, SettingsManager.MAX_BRIGHTNESS * 100.0, 5.0,
		func() -> float: return SettingsManager.brightness * 100.0,
		func(value: float) -> void: SettingsManager.set_brightness(value / 100.0), "%d %%")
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
	_add_shadow_option()
	_add_subtitle_option()
	_add_section("Управление")
	for action in SettingsManager.REBINDABLE_ACTIONS:
		_add_key_row(action)
	_add_reset_keys_row()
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


## Пока ждём клавишу для действия, любое нажатие клавиатуры идёт туда (Esc — отмена).
func _input(event: InputEvent) -> void:
	if _waiting_action == &"" or not visible:
		return
	if event is InputEventKey and event.pressed and not event.echo:
		var key_event := event as InputEventKey
		var key: Key = key_event.physical_keycode if key_event.physical_keycode != KEY_NONE else key_event.keycode
		if key != KEY_ESCAPE:
			SettingsManager.set_action_key(_waiting_action, key)
		_stop_waiting()
		get_viewport().set_input_as_handled()
	elif event is InputEventMouseButton and event.pressed:
		_stop_waiting()
		get_viewport().set_input_as_handled()


func _stop_waiting() -> void:
	_waiting_action = &""
	_waiting_button = null
	for refresh in _refreshers:
		refresh.call()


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


## Строк стало много: таблица настроек прокручивается, а кнопка «Назад» всегда видна.
func _wrap_grid_in_scroll() -> void:
	var parent := _grid.get_parent()
	var index := _grid.get_index()
	var scroll := ScrollContainer.new()
	scroll.name = "Scroll"
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.custom_minimum_size = Vector2(0, 430)
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	parent.remove_child(_grid)
	scroll.add_child(_grid)
	_grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	parent.add_child(scroll)
	parent.move_child(scroll, index)
	# Перенос сбрасывает владельца: возвращаем, чтобы %Grid по-прежнему находился по уникальному имени.
	scroll.owner = self
	_grid.owner = self
	_grid.unique_name_in_owner = true


func _add_section(text: String) -> void:
	var label := Label.new()
	label.text = text.to_upper()
	label.add_theme_color_override("font_color", Color(0.85, 0.66, 0.36))
	label.custom_minimum_size = Vector2(0, 40)
	label.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	_grid.add_child(label)
	_grid.add_child(Control.new())


func _add_shadow_option() -> void:
	_add_label("Качество теней")
	var option := OptionButton.new()
	for i in SettingsManager.SHADOW_QUALITY_NAMES.size():
		option.add_item(SettingsManager.SHADOW_QUALITY_NAMES[i], i)
	_grid.add_child(option)
	var refresh := func() -> void: option.select(SettingsManager.shadow_quality)
	option.item_selected.connect(SettingsManager.set_shadow_quality)
	_refreshers.append(refresh)
	refresh.call()


func _add_subtitle_option() -> void:
	_add_label("Размер субтитров")
	var option := OptionButton.new()
	for i in SettingsManager.SUBTITLE_SIZE_NAMES.size():
		option.add_item(SettingsManager.SUBTITLE_SIZE_NAMES[i], i)
	_grid.add_child(option)
	var refresh := func() -> void: option.select(SettingsManager.subtitle_size)
	option.item_selected.connect(SettingsManager.set_subtitle_size)
	_refreshers.append(refresh)
	refresh.call()


func _add_key_row(action: StringName) -> void:
	_add_label(SettingsManager.ACTION_NAMES.get(action, String(action)))
	var button := Button.new()
	button.custom_minimum_size = Vector2(200, 0)
	_grid.add_child(button)
	var refresh := func() -> void:
		button.text = "Нажмите клавишу…" if _waiting_action == action else SettingsManager.get_action_key_text(action)
	button.pressed.connect(func() -> void:
		_waiting_action = action
		_waiting_button = button
		for r in _refreshers:
			r.call())
	_refreshers.append(refresh)
	refresh.call()


func _add_reset_keys_row() -> void:
	var note := Label.new()
	note.text = "Нажмите на клавишу и затем новую. Esc — отмена."
	note.add_theme_color_override("font_color", Color(0.6, 0.62, 0.7))
	note.add_theme_font_size_override("font_size", 14)
	_grid.add_child(note)
	var reset := Button.new()
	reset.text = "Сбросить управление"
	reset.pressed.connect(func() -> void:
		SettingsManager.reset_keys()
		for r in _refreshers:
			r.call())
	_grid.add_child(reset)
