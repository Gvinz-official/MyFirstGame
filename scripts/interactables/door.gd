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
var _target_angle: float = 0.0
var _speed: float = 1.0
var _ghost: bool = false
var _query: PhysicsShapeQueryParameters3D

@onready var _collision: CollisionShape3D = $Collision


func _ready() -> void:
	_closed_yaw = rotation.y
	set_physics_process(false)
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
	_move_to(deg_to_rad(open_angle_degrees) if value else 0.0, open_duration)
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
	_move_to(0.0, 0.35)
	if sound != null:
		var sound_position: Vector3 = global_position + Vector3(0, 1.2, 0)
		SoundManager.play_3d(sound, sound_position, 0.0)
		SoundManager.report_sound(&"door_slam", sound, sound_position, self)
	closed.emit()


func _move_to(target: float, duration: float) -> void:
	_target_angle = target
	_speed = absf(deg_to_rad(open_angle_degrees)) / maxf(duration, 0.05)
	# Пока полотно движется, оно проходит сквозь игрока и не толкает его: иначе дверь может
	# вдавить игрока в мебель и зажать (так было в ванной у унитаза).
	_set_ghost(true)
	set_physics_process(true)


func _physics_process(delta: float) -> void:
	var remaining: float = _target_angle - _open_angle
	if absf(remaining) > 0.0005:
		# Мягкое торможение у конца хода.
		var ease_factor: float = clampf(absf(remaining) / 0.35, 0.25, 1.0)
		var step: float = minf(absf(remaining), _speed * 1.25 * ease_factor * delta)
		_set_open_angle(_open_angle + signf(remaining) * step)
		return
	_set_open_angle(_target_angle)
	# Дверь остановилась: снова твёрдая, но только когда игрок из неё вышел.
	if _blocks_character(_open_angle):
		return
	_set_ghost(false)
	set_physics_process(false)


func _set_ghost(value: bool) -> void:
	_ghost = value
	for body in get_tree().get_nodes_in_group(&"player"):
		if body is PhysicsBody3D:
			if value:
				add_collision_exception_with(body)
			else:
				remove_collision_exception_with(body)


func is_moving() -> bool:
	return _ghost


func _set_open_angle(angle: float) -> void:
	_open_angle = angle
	rotation.y = _closed_yaw + angle


func _blocks_character(angle: float) -> bool:
	if not is_inside_tree() or _collision == null or _collision.shape == null:
		return false
	if _query == null:
		_query = PhysicsShapeQueryParameters3D.new()
		_query.shape = _collision.shape
		_query.collide_with_areas = false
		_query.exclude = [get_rid()]
	var local := Transform3D(Basis(Vector3.UP, _closed_yaw + angle), position)
	var parent_xform: Transform3D = (get_parent() as Node3D).global_transform if get_parent() is Node3D else Transform3D()
	_query.transform = parent_xform * local * _collision.transform
	for hit in get_world_3d().direct_space_state.intersect_shape(_query, 8):
		if hit.collider is CharacterBody3D:
			return true
	return false


func is_open() -> bool:
	return _is_open


func _has_key() -> bool:
	return required_flag != &"" and PuzzleManager.has_flag(required_flag)


func _unlocked_flag() -> StringName:
	return StringName("%s_unlocked" % door_id)
