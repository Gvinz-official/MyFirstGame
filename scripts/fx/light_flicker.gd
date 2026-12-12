extends Light3D
## Неисправный фонарь: время от времени мигает сериями и снова горит ровно.

@export var min_gap: float = 2.0
@export var max_gap: float = 7.0
@export var buzz: AudioStream

var _base: float
var _left: float = 0.0


func _ready() -> void:
	_base = light_energy
	_left = randf_range(min_gap, max_gap)


func _process(delta: float) -> void:
	_left -= delta
	if _left > 0.0:
		return
	_left = randf_range(min_gap, max_gap)
	_burst()


func _burst() -> void:
	if buzz != null and is_visible_in_tree():
		SoundManager.play_3d(buzz, global_position, -16.0)
	for i in randi_range(3, 7):
		if not is_inside_tree():
			return  # уровень выгрузили посреди мигания
		light_energy = _base * randf_range(0.0, 0.5)
		await get_tree().create_timer(randf_range(0.03, 0.09)).timeout
		if not is_inside_tree():
			return
		light_energy = _base
		await get_tree().create_timer(randf_range(0.03, 0.12)).timeout
	light_energy = _base
