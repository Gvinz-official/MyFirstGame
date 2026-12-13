extends Node
## Autoload. Проигрывает диалоги как субтитры по таймеру.
## play() прерывает текущий диалог (реакция на действие игрока).
## queue() ставит диалог в очередь: он начнётся, когда закончатся текущий и уже ожидающие
## (сюжетные реплики не обрывают друг друга). Таймеры останавливаются на паузе.
## Озвучка: если есть файл assets/audio/voice/<dialogue_id>_<номер реплики>.ogg, он играет на шине
## Voice, а реплика держится на экране, пока звучит голос.

signal line_started(line: DialogueLine)
signal dialogue_finished(dialogue: DialogueData)
## Подсказка управления (обучение). Показывается отдельно от субтитров и не прерывает их.
signal hint_requested(text: String, duration: float)

var _current: DialogueData
var _run_id: int = 0
var _queue: Array[DialogueData] = []
var _voice: AudioStreamPlayer

const VOICE_DIR: String = "res://assets/audio/voice/"
## Пауза после конца озвученной реплики, прежде чем показать следующую.
const VOICE_TAIL: float = 0.35


func _ready() -> void:
	_voice = AudioStreamPlayer.new()
	_voice.name = "Voice"
	_voice.bus = &"Voice"
	_voice.process_mode = Node.PROCESS_MODE_PAUSABLE  # Голос замирает вместе с игрой на паузе.
	add_child(_voice)


## Файл озвучки реплики или null, если её нет.
func get_voice(dialogue: DialogueData, index: int) -> AudioStream:
	var path: String = "%s%s_%d.ogg" % [VOICE_DIR, dialogue.dialogue_id, index]
	if ResourceLoader.exists(path):
		return load(path)
	return null


func get_line_time(dialogue: DialogueData, index: int) -> float:
	var line: DialogueLine = dialogue.lines[index]
	var voice: AudioStream = get_voice(dialogue, index)
	if voice == null:
		return line.get_duration()
	var voiced: float = voice.get_length() + VOICE_TAIL
	return maxf(line.duration, voiced) if line.duration > 0.0 else voiced


## Реплика, которая звучит сейчас (null — тишина). HUD нового уровня показывает её при появлении.
var current_line: DialogueLine = null


func play(dialogue: DialogueData) -> void:
	if dialogue == null or dialogue.lines.is_empty():
		return
	_run_id += 1
	var run: int = _run_id
	_current = dialogue
	for i in dialogue.lines.size():
		var line: DialogueLine = dialogue.lines[i]
		if line == null:
			continue
		print("[Dialogue] %s: %s" % [line.speaker, line.text])
		_voice.stop()
		_voice.stream = get_voice(dialogue, i)
		if _voice.stream != null:
			_voice.play()
		current_line = line
		line_started.emit(line)
		await get_tree().create_timer(get_line_time(dialogue, i), false).timeout
		if run != _run_id:
			return  # Прерван другим диалогом или stop().
	_current = null
	current_line = null
	dialogue_finished.emit(dialogue)
	_play_next_queued()


func queue(dialogue: DialogueData) -> void:
	if dialogue == null or dialogue.lines.is_empty():
		return
	if _current == null and _queue.is_empty():
		play(dialogue)
	else:
		_queue.append(dialogue)


func _play_next_queued() -> void:
	if _current == null and not _queue.is_empty():
		play(_queue.pop_front())


## text может содержать имена действий в фигурных скобках, например «{toggle_flashlight} — фонарик»:
## HUD подставит клавиши из Input Map.
func show_hint(text: String, duration: float = 5.0) -> void:
	hint_requested.emit(text, duration)


## Останавливает текущий диалог и очищает очередь (загрузка, новая игра, смена сцены).
func stop() -> void:
	_queue.clear()
	_voice.stop()
	if _current == null:
		return
	var stopped: DialogueData = _current
	_run_id += 1
	_current = null
	current_line = null
	dialogue_finished.emit(stopped)


func is_playing() -> bool:
	return _current != null
