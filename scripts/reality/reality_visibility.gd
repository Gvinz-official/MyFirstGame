extends Node3D
## Показывает узел (и все дочерние) только в выбранной реальности.
## В другой реальности узел скрыт и отключён: коллизии дочерних тел тоже выключаются.

@export var visible_in: RealityManager.State = RealityManager.State.MEMORY


func _ready() -> void:
	RealityManager.reality_changed.connect(_apply)
	_apply(RealityManager.current_state)


func _apply(state: RealityManager.State) -> void:
	var active: bool = state == visible_in
	visible = active
	process_mode = Node.PROCESS_MODE_INHERIT if active else Node.PROCESS_MODE_DISABLED
