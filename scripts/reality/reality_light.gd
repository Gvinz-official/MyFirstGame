extends Light3D
## Цвет и яркость источника света для REALITY и MEMORY.

@export var reality_color: Color = Color(0.75, 0.8, 1.0)
@export var reality_energy: float = 0.5
@export var memory_color: Color = Color(1.0, 0.85, 0.65)
@export var memory_energy: float = 1.0


func _ready() -> void:
	RealityManager.reality_changed.connect(_apply)
	_apply(RealityManager.current_state)


func _apply(state: RealityManager.State) -> void:
	var is_memory: bool = state == RealityManager.State.MEMORY
	light_color = memory_color if is_memory else reality_color
	light_energy = memory_energy if is_memory else reality_energy
