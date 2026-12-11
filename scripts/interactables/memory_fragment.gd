extends Area3D
## Стеклянный фрагмент памяти, который можно подобрать клавишей E.
## В Prototype 0.2 данные переедут в ресурс MemoryData (.tres).

signal collected(memory_id: StringName)

@export var memory_id: StringName = &"memory_001"
@export var memory_title: String = "Детский рисунок"
@export_multiline var description: String = "Рисунок мелками: мужчина и девочка держатся за руки. Подпись: «Папа и Лина»."
@export var spin_speed: float = 0.8

var _collected: bool = false

@onready var _visual: Node3D = $Visual


func _process(delta: float) -> void:
	_visual.rotate_y(spin_speed * delta)


func interact(_interactor: Node) -> void:
	if _collected:
		return
	_collected = true
	print("[MemoryFragment] Collected '%s' (%s): %s" % [memory_title, memory_id, description])
	collected.emit(memory_id)
	queue_free()
