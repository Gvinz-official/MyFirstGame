extends Node
## Autoload. Хранит воспоминания, полученные игроком, и сообщает о новых.

signal memory_added(memory: MemoryData)

var _memories: Array[MemoryData] = []


## Возвращает true, если воспоминание добавлено (а не было уже получено ранее).
func add_memory(memory: MemoryData) -> bool:
	if memory == null:
		push_warning("MemoryManager.add_memory: memory is null")
		return false
	if has_memory(memory.memory_id):
		return false
	_memories.append(memory)
	print("[MemoryManager] Added '%s' (%s), total: %d" % [memory.title, memory.memory_id, _memories.size()])
	memory_added.emit(memory)
	return true


func has_memory(memory_id: StringName) -> bool:
	for memory in _memories:
		if memory.memory_id == memory_id:
			return true
	return false


func get_memories() -> Array[MemoryData]:
	return _memories.duplicate()
