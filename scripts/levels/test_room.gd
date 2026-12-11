extends Node3D
## Тестовая комната Prototype 0.1. Пока только логирует события уровня для ручной проверки.


func _ready() -> void:
	RealityManager.reality_changed.connect(_on_reality_changed)
	for fragment in find_children("*", "Area3D"):
		if fragment.has_signal("collected"):
			fragment.collected.connect(_on_memory_collected)


func _on_reality_changed(new_state: RealityManager.State) -> void:
	print("[TestRoom] Reality changed: %s" % RealityManager.State.keys()[new_state])


func _on_memory_collected(memory_id: StringName) -> void:
	print("[TestRoom] Memory collected: %s" % memory_id)
