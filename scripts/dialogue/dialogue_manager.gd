extends Node
## Autoload. Проигрывает диалоги как субтитры по таймеру.
## Новый диалог прерывает текущий. Таймеры останавливаются на паузе.

signal line_started(line: DialogueLine)
signal dialogue_finished(dialogue: DialogueData)

var _current: DialogueData
var _run_id: int = 0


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


func stop() -> void:
	if _current == null:
		return
	var stopped: DialogueData = _current
	_run_id += 1
	_current = null
	dialogue_finished.emit(stopped)


func is_playing() -> bool:
	return _current != null
