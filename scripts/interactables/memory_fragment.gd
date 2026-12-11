extends Area3D
## Стеклянный фрагмент памяти. По E передаёт свой MemoryData в MemoryManager и исчезает.

signal collected(memory: MemoryData)

@export var memory: MemoryData
@export var spin_speed: float = 0.8

var _collected: bool = false

@onready var _visual: Node3D = $Visual


func _ready() -> void:
	if memory == null:
		push_warning("MemoryFragment '%s' has no MemoryData assigned" % get_path())
	elif MemoryManager.has_memory(memory.memory_id):
		queue_free()  # Уже получено (например, после загрузки сохранения).


func _process(delta: float) -> void:
	_visual.rotate_y(spin_speed * delta)


func get_interaction_prompt() -> String:
	return "Коснуться осколка памяти"


func interact(_interactor: Node) -> void:
	if _collected or memory == null:
		return
	_collected = true
	MemoryManager.add_memory(memory)
	collected.emit(memory)
	queue_free()
