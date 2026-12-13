extends Node3D
## Обломок, медленно плывущий в пустоте: покачивание вверх-вниз и неспешный поворот.

@export var seed: int = 0
@export var bob_height: float = 0.35
@export var spin_speed: float = 4.0  # градусов в секунду

var _base_y: float
var _phase: float


func _ready() -> void:
	_base_y = position.y
	_phase = float(seed) * 1.7
	spin_speed *= 1.0 if seed % 2 == 0 else -1.0


func _process(delta: float) -> void:
	_phase += delta * 0.5
	position.y = _base_y + sin(_phase) * bob_height
	rotate_y(deg_to_rad(spin_speed) * delta)
