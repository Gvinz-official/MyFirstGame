extends Node
## Autoload. Подсказка «Я застрял»: открывается, только если игрок долго не продвигается.
## Уровень передаёт список шагов (set_steps). Таймер идёт, пока игра не на паузе, и сбрасывается
## при любом прогрессе (новый флаг или воспоминание). Через NUDGE_DELAY открывается намёк,
## ещё через DIRECT_DELAY после него — прямая подсказка.

signal availability_changed(level: int)   # 0 — нет, 1 — намёк, 2 — прямая подсказка

const NUDGE_DELAY: float = 180.0
const DIRECT_DELAY: float = 120.0
const HINT_DURATION: float = 9.0

var _steps: Array[HintStep] = []
var _stuck_time: float = 0.0
var _level: int = 0
var _nudge_seen: bool = false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	PuzzleManager.flag_changed.connect(func(_f: StringName, _v: bool) -> void: _on_progress())
	MemoryManager.memory_added.connect(func(_m: MemoryData) -> void: _on_progress())
	SettingsManager.settings_changed.connect(_update_level)


func set_steps(steps: Array[HintStep]) -> void:
	_steps = steps
	_reset()


func clear() -> void:
	set_steps([] as Array[HintStep])


func _process(delta: float) -> void:
	if _steps.is_empty() or get_current_step() == null:
		return
	if HorrorDirector.is_event_active():
		return            # во время хоррор-сцены подсказки не копятся
	_stuck_time += delta
	_update_level()


## Текущий шаг: первый невыполненный.
func get_current_step() -> HintStep:
	for step in _steps:
		if not step.is_complete():
			return step
	return null


func get_level() -> int:
	return _level


func get_stuck_time() -> float:
	return _stuck_time


## Секунд до открытия следующей подсказки (0 — уже открыта или подсказок нет).
func get_time_to_next() -> float:
	if _level == 0:
		return maxf(0.0, NUDGE_DELAY - _stuck_time)
	if _level == 1 and _nudge_seen:
		return maxf(0.0, NUDGE_DELAY + DIRECT_DELAY - _stuck_time)
	return 0.0


## Возвращает текст подсказки (пустая строка, если ещё рано) и показывает его в HUD.
func request_hint(show_in_hud: bool = true) -> String:
	var step: HintStep = get_current_step()
	if step == null or _level == 0:
		return ""
	var text: String = step.nudge
	if _level >= 2 and _nudge_seen:
		text = step.get_direct()
	_nudge_seen = true
	_update_level()
	if show_in_hud:
		DialogueManager.hint_requested.emit(text, HINT_DURATION)
	return text


func _on_progress() -> void:
	_reset()


func _reset() -> void:
	_stuck_time = 0.0
	_nudge_seen = false
	_update_level()


func _update_level() -> void:
	var level: int = 0
	if SettingsManager.hints_enabled and get_current_step() != null:
		if _stuck_time >= NUDGE_DELAY:
			level = 1
		if _nudge_seen and _stuck_time >= NUDGE_DELAY + DIRECT_DELAY:
			level = 2
	if level != _level:
		_level = level
		availability_changed.emit(_level)
