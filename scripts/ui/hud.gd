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
var _toast_tween: Tween

@onready var _flash: ColorRect = $RealityFlash
@onready var _prompt: Label = $PromptLabel
@onready var _toast: Label = $ToastLabel
@onready var _subtitle: RichTextLabel = $SubtitleLabel


func _ready() -> void:
	_prompt.text = ""
	_toast.modulate.a = 0.0
	RealityManager.reality_changed.connect(_on_reality_changed)
	MemoryManager.memory_added.connect(_on_memory_added)
	DialogueManager.line_started.connect(_on_dialogue_line_started)
	DialogueManager.dialogue_finished.connect(_on_dialogue_finished)
	_subtitle.text = ""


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
	_subtitle.text = "[center][color=#%s]%s:[/color] %s[/center]" % [
		color.to_html(false), line.speaker, line.text.replace("[", "[lb]")]


func _on_dialogue_finished(_dialogue: DialogueData) -> void:
	_subtitle.text = ""


func _on_reality_changed(state: RealityManager.State) -> void:
	var color: Color = FLASH_COLOR_MEMORY if state == RealityManager.State.MEMORY else FLASH_COLOR_REALITY
	color.a = flash_alpha
	_flash.color = color
	if _flash_tween:
		_flash_tween.kill()
	_flash_tween = create_tween()
	_flash_tween.tween_property(_flash, "color:a", 0.0, flash_duration)


## Название клавиши первого клавиатурного события действия, например "E".
func _action_key_text(action: StringName) -> String:
	for event in InputMap.action_get_events(action):
		if event is InputEventKey:
			return (event as InputEventKey).as_text_physical_keycode()
	return "?"
