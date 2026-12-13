extends WorldEnvironment
## Подменяет Environment (фон, ambient, туман) в зависимости от реальности.

@export var reality_environment: Environment
@export var memory_environment: Environment


func _ready() -> void:
	RealityManager.reality_changed.connect(_apply)
	_apply(RealityManager.current_state)


func _apply(state: RealityManager.State) -> void:
	var target: Environment = memory_environment if state == RealityManager.State.MEMORY else reality_environment
	if target != null:
		environment = target
