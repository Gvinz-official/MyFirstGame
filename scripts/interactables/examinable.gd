extends CollisionObject3D
## Объект, который можно осмотреть: проигрывает короткий диалог-мысль Элиаса.

@export var prompt: String = "Осмотреть"
@export var dialogue: DialogueData


func get_interaction_prompt() -> String:
	return prompt


func interact(_interactor: Node) -> void:
	DialogueManager.play(dialogue)
