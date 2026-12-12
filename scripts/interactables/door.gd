extends AnimatableBody3D
## Дверь на петле. Узел стоит в точке петли; полотно — дочерние Mesh/Collision со смещением.
## Может быть заперта: отпирается, если у игрока есть required_flag (например, ключ).

signal unlocked
signal opened
signal closed

## Уникальный id; по нему сохраняется состояние «отперта» (флаг <door_id>_unlocked).
@export var door_id: StringName = &"door"
@export var locked: bool = false
## Флаг-предмет, который отпирает дверь. Пусто — дверь не отпирается взаимодействием.
@export var required_flag: StringName = &""
@export var locked_dialogue: DialogueData
@export var unlock_dialogue: DialogueData
@export var open_angle_degrees: float = 95.0
@export var open_duration: float = 0.9
@export var creak_sound: AudioStream = preload("res://assets/audio/sfx/door_creak.wav")

var _is_open: bool = false
var _closed_yaw: float = 0.0
## Текущий угол открытия от закрытого положения (радианы). Анимируется именно он, а не rotation.y:
## rotation.y хранится в [-180°, 180°], и твин от «нормализованного» угла крутил бы дверь длинным путём сквозь стену.
var _open_angle: float = 0.0
var _tween: Tween


func _ready() -> void:
	_closed_yaw = rotation.y
	if locked and PuzzleManager.has_flag(_unlocked_flag()):
		locked = false


func get_interaction_prompt() -> String:
	if locked:
		return "Отпереть дверь" if _has_key() else "Открыть дверь (заперто)"
	return "Закрыть дверь" if _is_open else "Открыть дверь"


func interact(_interactor: Node) -> void:
	if locked:
		if _has_key():
			unlock()
			DialogueManager.play(unlock_dialogue)
			set_open(true)
		else:
			DialogueManager.play(locked_dialogue)
		return
	set_open(not _is_open)


func unlock() -> void:
	if not locked:
		return
	locked = false
	PuzzleManager.set_flag(_unlocked_flag())
	unlocked.emit()


func set_open(value: bool) -> void:
	if value == _is_open or (value and locked):
		return
	_is_open = value
	var target: float = deg_to_rad(open_angle_degrees) if value else 0.0
	if _tween:
		_tween.kill()
	_tween = create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	_tween.tween_method(_set_open_angle, _open_angle, target, open_duration) \
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	if creak_sound != null:
		var sound_position: Vector3 = global_position + Vector3(0, 1.2, 0)
		SoundManager.play_3d(creak_sound, sound_position, -4.0, randf_range(0.92, 1.08))
		SoundManager.report_sound(&"door_creak", creak_sound, sound_position, self)
	if value:
		opened.emit()
	else:
		closed.emit()


## Дверь захлопывается сама (аномалия): быстро и с отдельным звуком вместо скрипа.
func slam(sound: AudioStream = null) -> void:
	if not _is_open:
		return
	_is_open = false
	if _tween:
		_tween.kill()
	_tween = create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	_tween.tween_method(_set_open_angle, _open_angle, 0.0, 0.35) \
		.set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	if sound != null:
		var sound_position: Vector3 = global_position + Vector3(0, 1.2, 0)
		SoundManager.play_3d(sound, sound_position, 0.0)
		SoundManager.report_sound(&"door_slam", sound, sound_position, self)
	closed.emit()


func _set_open_angle(angle: float) -> void:
	_open_angle = angle
	rotation.y = _closed_yaw + angle


func is_open() -> bool:
	return _is_open


func _has_key() -> bool:
	return required_flag != &"" and PuzzleManager.has_flag(required_flag)


func _unlocked_flag() -> StringName:
	return StringName("%s_unlocked" % door_id)
