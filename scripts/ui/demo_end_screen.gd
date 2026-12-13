extends Control
## Финал: затемнение → цитата и название концовки → титры (прокрутка, можно пропустить)
## → картина «Спасибо за игру!» с медленным наездом камеры → кнопка возврата в главное меню.
## Текст титров — resources/credits.txt: строка «## …» — крупный заголовок, «# …» — раздел,
## остальные строки — имена; пустая строка — отступ.

signal main_menu_requested

const CREDITS_PATH := "res://resources/credits.txt"
const MUSIC_PATH := "res://assets/audio/music/ending_theme.ogg"
const SERIF := ["Georgia", "Times New Roman", "Liberation Serif", "DejaVu Serif", "Serif"]

@export var fade_time: float = 2.5
## Сколько держится текстовая карточка перед титрами.
@export var card_time: float = 4.0
## Скорость прокрутки титров, пикселей в секунду (при высоте окна 720).
@export var roll_speed: float = 55.0

@onready var _content: Control = %Content
@onready var _final: Control = %Final
@onready var _thanks: TextureRect = %Thanks
@onready var _menu_button: Button = %MainMenuButton

var _roll: Control
var _roll_box: VBoxContainer
var _skip_hint: Label
var _rolling := false
var _skip := false
var _music: AudioStreamPlayer


func _ready() -> void:
	_menu_button.pressed.connect(main_menu_requested.emit)
	_final.modulate.a = 0.0
	_menu_button.modulate.a = 0.0
	_build_roll()
	_music = AudioStreamPlayer.new()
	_music.bus = &"Music"
	_music.process_mode = Node.PROCESS_MODE_ALWAYS
	_music.stream = load(MUSIC_PATH)
	add_child(_music)


## Тексты карточки (цитата, заголовок, подзаголовок) — например, для концовки игры.
func set_texts(line: String, title: String, sub: String) -> void:
	var items := _content.get_node("Items")
	(items.get_node("Line") as Label).text = line
	(items.get_node("Title") as Label).text = title
	(items.get_node("Next") as Label).text = sub


func play() -> void:
	visible = true
	modulate.a = 0.0
	_content.modulate.a = 0.0
	_final.modulate.a = 0.0
	_menu_button.modulate.a = 0.0
	_roll.visible = false
	_thanks.pivot_offset = size / 2.0
	_thanks.scale = Vector2.ONE
	_start_music()
	await _tween_prop(self, "modulate:a", 1.0, fade_time)
	await get_tree().create_timer(0.8, true, false, true).timeout
	await _tween_prop(_content, "modulate:a", 1.0, 1.5)
	await get_tree().create_timer(card_time, true, false, true).timeout
	await _tween_prop(_content, "modulate:a", 0.0, 1.2)
	await _play_roll()
	await _tween_prop(_final, "modulate:a", 1.0, 2.0)
	# Медленный наезд на картину, пока игрок на неё смотрит.
	var zoom := create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	zoom.tween_property(_thanks, "scale", Vector2(1.06, 1.06), 20.0).set_trans(Tween.TRANS_SINE)
	await _tween_prop(_menu_button, "modulate:a", 1.0, 1.0)
	_menu_button.grab_focus()


## Музыка финала: мягко нарастает вместе с затемнением и звучит до конца титров.
func _start_music() -> void:
	if _music.stream == null or _music.playing:
		return
	_music.volume_db = -30.0
	_music.play()
	_tween_prop(_music, "volume_db", 0.0, 4.0)


func is_rolling() -> bool:
	return _rolling


## Пропустить прокрутку титров (Esc, E, Enter, пробел или клик).
func skip_roll() -> void:
	if _rolling:
		_skip = true


func _input(event: InputEvent) -> void:
	if not _rolling or not visible:
		return
	var pressed: bool = (event is InputEventKey and event.pressed and not event.echo) \
		or (event is InputEventMouseButton and event.pressed)
	if pressed:
		skip_roll()
		get_viewport().set_input_as_handled()


func _tween_prop(obj: Object, prop: String, value: Variant, time: float) -> void:
	var t := create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	t.tween_property(obj, prop, value, time)
	await t.finished


func _play_roll() -> void:
	_roll.visible = true
	_roll.modulate.a = 1.0
	_skip = false
	_rolling = true
	await get_tree().process_frame                      # размеры текста готовы
	var scale_y := size.y / 720.0
	var start := size.y
	var finish := -_roll_box.size.y
	_roll_box.position = Vector2((size.x - _roll_box.size.x) / 2.0, start)
	var speed := roll_speed * scale_y
	while _roll_box.position.y > finish and not _skip:
		var dt := get_process_delta_time()
		_roll_box.position.y -= speed * dt
		_roll_box.position.x = (size.x - _roll_box.size.x) / 2.0
		await get_tree().process_frame
	_rolling = false
	await _tween_prop(_roll, "modulate:a", 0.0, 0.8)
	_roll.visible = false


func _build_roll() -> void:
	_roll = Control.new()
	_roll.name = "Roll"
	_roll.set_anchors_preset(Control.PRESET_FULL_RECT)
	_roll.clip_contents = true
	_roll.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_roll.visible = false
	add_child(_roll)
	move_child(_roll, _final.get_index())
	_roll_box = VBoxContainer.new()
	_roll_box.name = "Lines"
	_roll_box.custom_minimum_size.x = 900
	_roll_box.add_theme_constant_override("separation", 6)
	_roll.add_child(_roll_box)
	var serif := SystemFont.new()
	serif.font_names = PackedStringArray(SERIF)
	var serif_italic := SystemFont.new()
	serif_italic.font_names = PackedStringArray(SERIF)
	serif_italic.font_italic = true
	var text := FileAccess.get_file_as_string(CREDITS_PATH)
	for raw in text.split("\n"):
		var line := raw.strip_edges()
		if line.is_empty():
			_add_spacer(18)
		elif line.begins_with("## "):
			_add_spacer(30)
			_add_label(line.substr(3), serif, 44, Color(0.93, 0.88, 0.78))
			_add_spacer(10)
		elif line.begins_with("# "):
			_add_spacer(26)
			_add_label(line.substr(2).to_upper(), serif, 17, Color(0.85, 0.66, 0.36))
		else:
			_add_label(line, serif_italic, 24, Color(0.86, 0.87, 0.9))
	_skip_hint = Label.new()
	_skip_hint.text = "Любая клавиша — пропустить титры"
	_skip_hint.add_theme_font_size_override("font_size", 14)
	_skip_hint.add_theme_color_override("font_color", Color(0.6, 0.62, 0.7, 0.55))
	_skip_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_roll.add_child(_skip_hint)
	_skip_hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT, Control.PRESET_MODE_MINSIZE, 24)


func _add_label(text: String, font: Font, size_px: int, col: Color) -> void:
	var l := Label.new()
	l.text = text
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.add_theme_font_override("font", font)
	l.add_theme_font_size_override("font_size", size_px)
	l.add_theme_color_override("font_color", col)
	_roll_box.add_child(l)


func _add_spacer(h: float) -> void:
	var c := Control.new()
	c.custom_minimum_size.y = h
	_roll_box.add_child(c)
