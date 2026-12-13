extends Area3D
## Подбираемый предмет. При подборе ставит флаг item_flag и исчезает.
## Если флаг уже стоит (например, после загрузки), предмет удаляется при старте.

signal picked_up(item_flag: StringName)

@export var item_flag: StringName = &""
@export var display_name: String = "предмет"
@export var pickup_dialogue: DialogueData


func _ready() -> void:
	if item_flag == &"":
		push_warning("PickupItem '%s' has no item_flag" % get_path())
	elif PuzzleManager.has_flag(item_flag):
		queue_free()


func get_interaction_prompt() -> String:
	return "Подобрать: %s" % display_name


func interact(_interactor: Node) -> void:
	if item_flag == &"" or PuzzleManager.has_flag(item_flag):
		return
	PuzzleManager.set_flag(item_flag)
	DialogueManager.play(pickup_dialogue)
	picked_up.emit(item_flag)
	queue_free()
