extends Node3D
## Морось вокруг игрока: облако частиц следует за камерой (на большой площади это дешевле,
## чем дождь над всей сценой). Видимость по реальности задаёт родитель (reality_visibility).

@export var height: float = 6.0

var _camera: Camera3D


func _process(_delta: float) -> void:
	if _camera == null or not is_instance_valid(_camera):
		_camera = get_viewport().get_camera_3d()
		return
	var p: Vector3 = _camera.global_position
	global_position = Vector3(p.x, p.y + height, p.z)
