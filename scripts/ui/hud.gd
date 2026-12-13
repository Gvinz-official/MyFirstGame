extends Control
## HUD: прицел, подсказка взаимодействия, уведомление о новом воспоминании
## и короткая вспышка при смене реальности (прикрывает мгновенную подмену мира).

const FLASH_COLOR_MEMORY: Color = Color(1.0, 0.88, 0.7)
const FLASH_COLOR_REALITY: Color = Color(0.65, 0.75, 1.0)
## Цвет имени говорящего в субтитрах.
const SPEAKER_COLORS: Dictionary = {
	"Лина": Color(0.62, 0.8, 1.0),
	"Элиас": Color(0.95, 0.85, 0.65),
}
const DEFAULT_SPEAKER_COLOR: Color = Color(0.75, 0.75, 0.75)

@export var flash_alpha: float = 0.55
@export var flash_duration: float = 0.6
@export var toast_duration: float = 3.0

var _flash_tween: Tween
var _fade: ColorRect
const REALITY_SHIFT_SHADER: Shader = preload("res://assets/shaders/reality_shift.gdshader")
var _toast_tween: Tween
var _hint_tween: Tween
var _saved_tween: Tween

@onready var _flash: ColorRect = $RealityFlash
@onready var _prompt: Label = $PromptLabel
@onready var _toast: Label = $ToastLabel
@onready var _subtitle: RichTextLabel = $SubtitleLabel
@onready var _hint: Label = $HintLabel
@onready var _saved: Label = $SavedLabel
var _stuck: Label


func _ready() -> void:
	SettingsManager.settings_changed.connect(_apply_subtitle_size)
	_apply_subtitle_size()
	_prompt.text = ""
	_toast.modulate.a = 0.0
	RealityManager.reality_changed.connect(_on_reality_changed)
	_flash.visible = false
	_fade_in_from_black()
	MemoryManager.memory_added.connect(_on_memory_added)
	DialogueManager.line_started.connect(_on_dialogue_line_started)
	DialogueManager.dialogue_finished.connect(_on_dialogue_finished)
	_subtitle.text = ""
	_hint.modulate.a = 0.0
	_saved.modulate.a = 0.0
	DialogueManager.hint_requested.connect(_on_hint_requested)
	if DialogueManager.current_line != null:  # реплика, начатая в прошлом уровне
		_on_dialogue_line_started(DialogueManager.current_line)
	SaveManager.game_saved.connect(_on_game_saved)
	_create_stuck_label()
	HintManager.availability_changed.connect(_on_hint_availability_changed)
	_on_hint_availability_changed(HintManager.get_level())


## Надпись «[H] — подсказка» в левом нижнем углу: видна, только когда HintManager открыл подсказку.
func _create_stuck_label() -> void:
	_stuck = Label.new()
	_stuck.name = "StuckLabel"
	_stuck.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	_stuck.offset_left = 24.0
	_stuck.offset_top = -48.0
	_stuck.offset_right = 420.0
	_stuck.offset_bottom = -20.0
	_stuck.add_theme_color_override("font_color", Color(0.75, 0.78, 0.85, 0.85))
	_stuck.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9))
	_stuck.add_theme_font_size_override("font_size", 16)
	_stuck.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_stuck)


func _on_hint_availability_changed(level: int) -> void:
	var key: String = "[%s]" % _action_key_text(&"hint")
	match level:
		1:
			_stuck.text = "%s — подсказка" % key
		2:
			_stuck.text = "%s — подробная подсказка" % key
		_:
			_stuck.text = ""


func bind_player(player: Node) -> void:
	if player == null or not player.has_signal("interaction_prompt_changed"):
		push_warning("HUD: player is missing or has no 'interaction_prompt_changed' signal")
		return
	player.interaction_prompt_changed.connect(_on_interaction_prompt_changed)


func _on_interaction_prompt_changed(prompt: String) -> void:
	_prompt.text = "" if prompt.is_empty() else "[%s] %s" % [_action_key_text("interact"), prompt]


func _on_memory_added(memory: MemoryData) -> void:
	_toast.text = "Новое воспоминание: %s   [%s] журнал" % [memory.title, _action_key_text("open_journal")]
	if _toast_tween:
		_toast_tween.kill()
	_toast.modulate.a = 1.0
	_toast_tween = create_tween()
	_toast_tween.tween_interval(toast_duration)
	_toast_tween.tween_property(_toast, "modulate:a", 0.0, 0.6)


func _on_dialogue_line_started(line: DialogueLine) -> void:
	var color: Color = SPEAKER_COLORS.get(line.speaker, DEFAULT_SPEAKER_COLOR)
	var text: String = line.text.replace("[", "[lb]")
	if line.speaker.is_empty():
		# Реплика без говорящего — звук, надпись или голос «ниоткуда».
		_subtitle.text = "[center][i][color=#b8bcc8]%s[/color][/i][/center]" % text
	else:
		_subtitle.text = "[center][color=#%s]%s:[/color] %s[/center]" % [color.to_html(false), line.speaker, text]


func _on_dialogue_finished(_dialogue: DialogueData) -> void:
	_subtitle.text = ""


func _on_reality_changed(state: RealityManager.State) -> void:
	# Плавный переход: волна и расслоение цвета, которые затухают (шейдер reality_shift).
	var color: Color = FLASH_COLOR_MEMORY if state == RealityManager.State.MEMORY else FLASH_COLOR_REALITY
	var mat := _flash.material as ShaderMaterial
	if mat == null:
		mat = ShaderMaterial.new()
		mat.shader = REALITY_SHIFT_SHADER
		_flash.material = mat
	color.a = 1.0
	mat.set_shader_parameter("tint", color)
	_flash.color = Color.WHITE
	_flash.visible = true
	if _flash_tween:
		_flash_tween.kill()
	_flash_tween = create_tween()
	_flash_tween.tween_method(func(v: float) -> void: mat.set_shader_parameter("strength", v),
		flash_alpha * 1.6, 0.0, flash_duration * 1.4).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	_flash_tween.tween_callback(func() -> void: _flash.visible = false)


func _on_hint_requested(text: String, duration: float) -> void:
	for action in InputMap.get_actions():
		var placeholder: String = "{%s}" % action
		if text.contains(placeholder):
			text = text.replace(placeholder, "[%s]" % _action_key_text(action))
	_hint.text = text
	if _hint_tween:
		_hint_tween.kill()
	_hint.modulate.a = 1.0
	_hint_tween = create_tween()
	_hint_tween.tween_interval(duration)
	_hint_tween.tween_property(_hint, "modulate:a", 0.0, 0.8)


func _on_game_saved() -> void:
	if _saved_tween:
		_saved_tween.kill()
	_saved.modulate.a = 1.0
	_saved_tween = create_tween()
	_saved_tween.tween_interval(1.5)
	_saved_tween.tween_property(_saved, "modulate:a", 0.0, 0.8)


## Размер субтитров из настроек; поле растёт вверх, чтобы крупный текст в две строки помещался.
func _apply_subtitle_size() -> void:
	var px: int = SettingsManager.get_subtitle_font_size()
	for key in ["normal_font_size", "italics_font_size", "bold_font_size", "bold_italics_font_size"]:
		_subtitle.add_theme_font_size_override(key, px)
	_subtitle.offset_top = -110.0 - px * 3.7


## Название клавиши первого клавиатурного события действия, например "E".
func _action_key_text(action: StringName) -> String:
	for event in InputMap.action_get_events(action):
		if event is InputEventKey:
			return (event as InputEventKey).as_text_physical_keycode()
	return "?"


## Начало уровня: картинка проявляется из черноты, а не появляется резко.
func _fade_in_from_black() -> void:
	if SceneTransition.is_busy():
		return    # проявление уже делает SceneTransition
	_fade = ColorRect.new()
	_fade.color = Color.BLACK
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(_fade)
	var tw := create_tween()
	tw.tween_interval(0.15)
	tw.tween_property(_fade, "color:a", 0.0, 1.1).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.tween_callback(_fade.queue_free)
