extends OmniLight3D
## Живой свет от огня: яркость и цвет дрожат, как у пламени.

@export var flicker: float = 0.3
@export var speed: float = 9.0

var _base_energy: float
var _t: float = 0.0


func _ready() -> void:
	_base_energy = light_energy
	_t = randf() * 100.0


func _process(delta: float) -> void:
	_t += delta * speed
	var n := sin(_t) * 0.5 + sin(_t * 2.3 + 1.7) * 0.3 + sin(_t * 5.1 + 0.4) * 0.2
	light_energy = _base_energy * (1.0 + n * flicker)
