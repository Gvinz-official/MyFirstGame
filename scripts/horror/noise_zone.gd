extends Area3D
## Шумная зона на полу (битое стекло). Пока игрок идёт по ней, под ногами хрустит:
## звук слышен игроку и «миру» — SoundManager.report_sound(tag), на него реагирует The Hollow
## (StealthEvent идёт к месту шума). Стоять в зоне можно тихо: шумят только шаги.

@export var tag: StringName = &"glass"
@export var sounds: Array[AudioStream] = [
	preload("res://assets/audio/sfx/glass_crunch_01.wav"), preload("res://assets/audio/sfx/glass_crunch_02.wav"),
	preload("res://assets/audio/sfx/glass_crunch_03.wav"), preload("res://assets/audio/sfx/glass_crunch_04.wav"),
]
@export var stride: float = 0.7
@export var volume_db: float = -2.0

var _player: Node3D
var _last: Vector3
var _distance: float = 0.0


func _ready() -> void:
	collision_layer = 0
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)
	set_physics_process(false)


func _on_body_entered(body: Node3D) -> void:
	if body.is_in_group("player"):
		_player = body
		_last = body.global_position
		_distance = stride  # первый же шаг на стекло слышен
		set_physics_process(true)


func _on_body_exited(body: Node3D) -> void:
	if body == _player:
		_player = null
		set_physics_process(false)


func _physics_process(_delta: float) -> void:
	if _player == null:
		return
	if _player.has_method("is_hidden") and _player.is_hidden():
		return
	var moved := Vector2(_player.global_position.x - _last.x, _player.global_position.z - _last.z).length()
	_last = _player.global_position
	_distance += moved
	if _distance >= stride and moved > 0.0:
		_distance = 0.0
		crunch(_player.global_position)


func crunch(at: Vector3) -> void:
	var stream: AudioStream = sounds[randi() % sounds.size()]
	SoundManager.play_3d(stream, at + Vector3.UP * 0.1, volume_db, randf_range(0.92, 1.08))
	SoundManager.report_sound(tag, stream, at, self)
