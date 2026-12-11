extends AudioStreamPlayer
## Шаги игрока. Звучат каждые stride метров по полу и сообщаются в SoundManager
## (The Hollow запоминает их и потом копирует).

@export var stride: float = 0.7
@export var min_speed: float = 0.6

var _distance: float = 0.0

@onready var _body: CharacterBody3D = get_parent() as CharacterBody3D


func _physics_process(delta: float) -> void:
	if _body == null or not _body.is_on_floor():
		return
	var horizontal := Vector2(_body.velocity.x, _body.velocity.z)
	if horizontal.length() < min_speed:
		return
	_distance += horizontal.length() * delta
	if _distance >= stride:
		_distance = 0.0
		_step()


func _step() -> void:
	pitch_scale = randf_range(0.9, 1.1)
	play()
	SoundManager.report_sound(&"elias_footstep", stream, _body.global_position, _body)
