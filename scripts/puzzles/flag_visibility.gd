extends Node3D
## Показывает узел (и включает дочерние коллизии) в зависимости от флага PuzzleManager.

@export var flag: StringName = &""
## true — показывать, когда флаг установлен; false — когда флага нет.
@export var visible_when_set: bool = true


func _ready() -> void:
	PuzzleManager.flag_changed.connect(_on_flag_changed)
	_apply()


func _on_flag_changed(changed: StringName, _value: bool) -> void:
	if changed == flag:
		_apply()


func _apply() -> void:
	var active: bool = PuzzleManager.has_flag(flag) == visible_when_set
	visible = active
	process_mode = Node.PROCESS_MODE_INHERIT if active else Node.PROCESS_MODE_DISABLED
