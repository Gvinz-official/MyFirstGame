extends Node
## Autoload. Проигрывает диалоги как субтитры по таймеру.
## play() прерывает текущий диалог (реакция на действие игрока).
## queue() ставит диалог в очередь: он начнётся, когда закончатся текущий и уже ожидающие
## (сюжетные реплики не обрывают друг друга). Таймеры останавливаются на паузе.

signal line_started(line: DialogueLine)
signal dialogue_finished(dialogue: DialogueData)
## Подсказка управления (обучение). Показывается отдельно от субтитров и не прерывает их.
signal hint_requested(text: String, duration: float)

var _current: DialogueData
var _run_id: int = 0
var _queue: Array[DialogueData] = []


func play(dialogue: DialogueData) -> void:
	if dialogue == null or dialogue.lines.is_empty():
		return
	_run_id += 1
	var run: int = _run_id
	_current = dialogue
	for line in dialogue.lines:
		if line == null:
			continue
		print("[Dialogue] %s: %s" % [line.speaker, line.text])
		line_started.emit(line)
		await get_tree().create_timer(line.get_duration(), false).timeout
		if run != _run_id:
			return  # Прерван другим диалогом или stop().
	_current = null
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
	if _current == null:
		return
	var stopped: DialogueData = _current
	_run_id += 1
	_current = null
	dialogue_finished.emit(stopped)


func is_playing() -> bool:
	return _current != null
