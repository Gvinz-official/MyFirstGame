extends GeometryInstance3D
## Подменяет материал меша (или CSG-формы) в зависимости от реальности.
## Пустой материал означает «использовать материал самого меша».

@export var reality_material: Material
@export var memory_material: Material


func _ready() -> void:
	RealityManager.reality_changed.connect(_apply)
	_apply(RealityManager.current_state)


func _apply(state: RealityManager.State) -> void:
	material_override = memory_material if state == RealityManager.State.MEMORY else reality_material
