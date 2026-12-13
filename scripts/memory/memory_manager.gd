extends Node
## Autoload. Хранит воспоминания, полученные игроком, и сообщает о новых.
## Воспоминание можно потратить: применить к объекту (APPLIED), отдать в жертву (SACRIFICED)
## или оно оказалось ложным и отвергнуто (REJECTED). Потраченное остаётся в журнале с пометкой.

signal memory_added(memory: MemoryData)
signal memory_spent(memory: MemoryData, how: StringName)

const APPLIED: StringName = &"applied"
const SACRIFICED: StringName = &"sacrificed"
const REJECTED: StringName = &"rejected"

var _memories: Array[MemoryData] = []
var _spent: Dictionary = {}  # memory_id -> APPLIED / SACRIFICED / REJECTED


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


func get_memory(memory_id: StringName) -> MemoryData:
	for memory in _memories:
		if memory.memory_id == memory_id:
			return memory
	return null


## Получено и ещё не потрачено.
func is_available(memory_id: StringName) -> bool:
	return has_memory(memory_id) and not _spent.has(memory_id)


func get_available() -> Array[MemoryData]:
	var result: Array[MemoryData] = []
	for memory in _memories:
		if not _spent.has(memory.memory_id):
			result.append(memory)
	return result


## Пустая строка — не потрачено.
func get_spent_state(memory_id: StringName) -> StringName:
	return _spent.get(memory_id, &"")


func spend(memory_id: StringName, how: StringName) -> bool:
	if not is_available(memory_id):
		return false
	_spent[memory_id] = how
	var memory := get_memory(memory_id)
	print("[MemoryManager] Spent '%s' (%s): %s" % [memory.title, memory_id, how])
	memory_spent.emit(memory, how)
	return true


## Воспоминания сохраняются как пути к их .tres ресурсам.
func get_save_data() -> Dictionary:
	var paths: Array[String] = []
	for memory in _memories:
		paths.append(memory.resource_path)
	var spent: Dictionary = {}
	for memory_id in _spent:
		spent[String(memory_id)] = String(_spent[memory_id])
	return {"memories": paths, "spent": spent}


## Заменяет список целиком, без сигналов memory_added (это не новые находки).
func apply_save_data(data: Dictionary) -> void:
	_memories.clear()
	_spent.clear()
	var spent: Dictionary = data.get("spent", {})
	for memory_id in spent:
		_spent[StringName(str(memory_id))] = StringName(str(spent[memory_id]))
	for path in data.get("memories", []):
		var memory := load(str(path)) as MemoryData
		if memory == null:
			push_warning("MemoryManager: cannot load memory '%s'" % path)
			continue
		_memories.append(memory)
