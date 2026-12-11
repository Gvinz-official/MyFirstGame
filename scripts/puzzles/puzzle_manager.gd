extends Node
## Autoload. Флаги прогресса: подобранные предметы, решённые головоломки, отпертые двери,
## проигранные сюжетные события. Флаг — просто StringName, который либо установлен, либо нет.

signal flag_changed(flag: StringName, value: bool)

var _flags: Dictionary = {}  # StringName -> true


func set_flag(flag: StringName, value: bool = true) -> void:
	if flag == &"" or has_flag(flag) == value:
		return
	if value:
		_flags[flag] = true
	else:
		_flags.erase(flag)
	print("[PuzzleManager] %s = %s" % [flag, value])
	flag_changed.emit(flag, value)


func has_flag(flag: StringName) -> bool:
	return _flags.has(flag)


func has_all_flags(flags: Array[StringName]) -> bool:
	for flag in flags:
		if not has_flag(flag):
			return false
	return true


func count_flags(flags: Array[StringName]) -> int:
	var count: int = 0
	for flag in flags:
		if has_flag(flag):
			count += 1
	return count


func get_save_data() -> Dictionary:
	var names: Array[String] = []
	for flag in _flags:
		names.append(String(flag))
	return {"flags": names}


func apply_save_data(data: Dictionary) -> void:
	_flags.clear()
	for name in data.get("flags", []):
		_flags[StringName(str(name))] = true
