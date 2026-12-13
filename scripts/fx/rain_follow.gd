extends Node3D
## Морось вокруг игрока: облако частиц следует за камерой (на большой площади это дешевле,
## чем дождь над всей сценой). Видимость по реальности задаёт родитель (reality_visibility).
## Под крышей (indoor_boxes — кафе, вестибюль, трамвай) дождь прячется, иначе он «идёт» внутри.

@export var height: float = 6.0
## Объёмы помещений в мировых координатах.
@export var indoor_boxes: Array[AABB] = []
## Облако не заходит севернее этой линии (центр по Z не меньше): за фасадом ратуши дождя нет.
@export var min_center_z: float = -1.0e9

var _camera: Camera3D


func _process(_delta: float) -> void:
	if _camera == null or not is_instance_valid(_camera):
		_camera = get_viewport().get_camera_3d()
		return
	var p: Vector3 = _camera.global_position
	global_position = Vector3(p.x, p.y + height, maxf(p.z, min_center_z))
	var inside: bool = false
	for box in indoor_boxes:
		if box.has_point(p):
			inside = true
			break
	# Частицы в мировых координатах: скрываем весь узел, чтобы капли не висели в комнате.
	if visible == inside:
		visible = not inside
