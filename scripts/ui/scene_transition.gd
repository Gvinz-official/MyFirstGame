extends CanvasLayer
## Autoload. Плавная смена сцены: управление отключается, звук затихает, экран уходит в черноту,
## на чёрном проявляется название локации, уровень тем временем грузится в фоне (без подвисания),
## затем картинка проявляется и звук возвращается.
##
## SaveManager вызывает change_scene(); before_change выполняется уже в полной темноте —
## там безопасно менять состояние менеджеров (реальность, воспоминания, флаги) без видимого мигания.

signal finished

const FADE_OUT_TIME: float = 0.9
const FADE_IN_TIME: float = 1.3
const TITLE_FADE: float = 0.7
const TITLE_HOLD: float = 1.6
const DUCK_DB: float = -32.0

## Название и подпись локации по сцене-обёртке уровня (пусто — без карточки, например меню).
const TITLES: Dictionary = {
	"res://scenes/main/game.tscn": ["Квартира", "Ночь. 03:17"],
	"res://scenes/main/school_game.tscn": ["Школа № 17", "Здесь её помнят. Пока."],
	"res://scenes/main/square_game.tscn": ["Центральная площадь", "Город, который остановился"],
	"res://scenes/main/archive_game.tscn": ["Архив памяти", "MEMORY FOUNDATION"],
	"res://scenes/main/ending_game.tscn": ["THE RECALL", "Последняя глава"],
}

var _busy: bool = false
var _black: ColorRect
var _title: Label
var _subtitle: Label
var _line: ColorRect
var _card: VBoxContainer


func _ready() -> void:
	layer = 120
	process_mode = Node.PROCESS_MODE_ALWAYS
	_black = ColorRect.new()
	_black.color = Color(0, 0, 0, 0)
	_black.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_black.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_black)

	var serif := SystemFont.new()
	serif.font_names = PackedStringArray(["Georgia", "Times New Roman", "Liberation Serif", "DejaVu Serif", "Serif"])
	var serif_italic := serif.duplicate() as SystemFont
	serif_italic.font_italic = true

	_card = VBoxContainer.new()
	_card.alignment = BoxContainer.ALIGNMENT_CENTER
	_card.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_card.add_theme_constant_override("separation", 14)
	_card.modulate.a = 0.0
	add_child(_card)
	_title = Label.new()
	_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_title.add_theme_font_override("font", serif)
	_title.add_theme_font_size_override("font_size", 46)
	_title.add_theme_color_override("font_color", Color(0.92, 0.9, 0.86))
	_card.add_child(_title)
	_line = ColorRect.new()
	_line.color = Color(0.85, 0.62, 0.5, 0.8)
	_line.custom_minimum_size = Vector2(220, 1)
	_line.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_card.add_child(_line)
	_subtitle = Label.new()
	_subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_subtitle.add_theme_font_override("font", serif_italic)
	_subtitle.add_theme_font_size_override("font_size", 20)
	_subtitle.add_theme_color_override("font_color", Color(0.7, 0.7, 0.68))
	_card.add_child(_subtitle)


## Идёт ли сейчас переход (HUD не делает своё проявление из черноты).
func is_busy() -> bool:
	return _busy


func change_scene(scene_path: String, before_change: Callable = Callable()) -> void:
	# Запрос во время другого перехода (например, ещё идёт проявление) — после него, а не теряется.
	while _busy:
		await finished
	_busy = true
	_black.mouse_filter = Control.MOUSE_FILTER_STOP
	var player: Node = get_tree().get_first_node_in_group("player")
	if player != null and "controls_enabled" in player:
		player.controls_enabled = false
	ResourceLoader.load_threaded_request(scene_path)
	# Перезагрузка того же уровня (чекпоинт после поимки): быстро и без карточки.
	var current: Node = get_tree().current_scene
	var same: bool = current != null and current.scene_file_path == scene_path
	var fade_out: float = 0.35 if same else FADE_OUT_TIME

	var master: int = AudioServer.get_bus_index(&"Master")
	var base_db: float = AudioServer.get_bus_volume_db(master)
	var tw := create_tween().set_parallel(true)
	tw.tween_property(_black, "color:a", 1.0, fade_out).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	tw.tween_method(func(v: float) -> void: AudioServer.set_bus_volume_db(master, v),
		base_db, base_db + DUCK_DB, fade_out)
	await tw.finished

	# В полной темноте старый уровень замирает (его события и реплики не доигрывают в новом),
	# меняется состояние, показывается карточка, догружается уровень.
	get_tree().paused = true
	DialogueManager.stop()
	if before_change.is_valid():
		before_change.call()
	var info: Array = [] if same else TITLES.get(scene_path, [])
	if not info.is_empty():
		# Карточка проявляется и держится (по игровому времени), уровень тем временем грузится в фоне.
		_title.text = info[0]
		_subtitle.text = info[1]
		var tc := create_tween()
		tc.tween_property(_card, "modulate:a", 1.0, TITLE_FADE)
		tc.tween_interval(TITLE_HOLD)
		await tc.finished
	# Дозагрузка (обычно уже готово): ждём на неподвижной карточке.
	var packed: PackedScene = ResourceLoader.load_threaded_get(scene_path) as PackedScene
	get_tree().paused = false
	var ok: Error = get_tree().change_scene_to_packed(packed) if packed != null \
		else get_tree().change_scene_to_file(scene_path)
	if ok != OK:
		push_warning("SceneTransition: failed to change scene to %s" % scene_path)
	await get_tree().scene_changed
	await get_tree().process_frame

	# Проявление: карточка гаснет, картинка и звук возвращаются.
	var ti := create_tween().set_parallel(true)
	if _card.modulate.a > 0.0:
		ti.tween_property(_card, "modulate:a", 0.0, TITLE_FADE * 0.8)
	ti.tween_property(_black, "color:a", 0.0, FADE_IN_TIME).set_trans(Tween.TRANS_SINE) \
		.set_ease(Tween.EASE_OUT).set_delay(TITLE_FADE * 0.4)
	ti.tween_method(func(v: float) -> void: AudioServer.set_bus_volume_db(master, v),
		base_db + DUCK_DB, base_db, FADE_IN_TIME).set_delay(TITLE_FADE * 0.4)
	await ti.finished
	AudioServer.set_bus_volume_db(master, base_db)
	_black.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_busy = false
	finished.emit()
