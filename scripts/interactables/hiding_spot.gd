extends StaticBody3D
## Укрытие (шкаф, под столом...). Правило простое и предсказуемое: игрок в укрытии в безопасности.
## Дочерние маркеры: ViewPoint — где стоит камера (смотрит по своей -Z), ExitPoint — куда выйти.

signal player_entered
signal player_exited

@export var prompt: String = "Спрятаться"
@export var enter_sound: AudioStream = preload("res://assets/audio/sfx/door_creak.wav")

var _occupied: bool = false

@onready var _view_point: Marker3D = $ViewPoint
@onready var _exit_point: Marker3D = $ExitPoint


func get_interaction_prompt() -> String:
	return prompt


func interact(interactor: Node) -> void:
	if not _occupied and interactor.has_method("enter_hiding"):
		interactor.enter_hiding(self)


func get_view_point() -> Node3D:
	return _view_point


func get_exit_position() -> Vector3:
	return _exit_point.global_position


## Точка перед укрытием (туда подходит The Hollow).
func get_front_position() -> Vector3:
	return _exit_point.global_position


func is_occupied() -> bool:
	return _occupied


func on_player_entered(_player: Node) -> void:
	_occupied = true
	_play_sound()
	player_entered.emit()


func on_player_exited(_player: Node) -> void:
	_occupied = false
	_play_sound()
	player_exited.emit()


func _play_sound() -> void:
	if enter_sound != null:
		SoundManager.play_3d(enter_sound, global_position + Vector3(0, 1.0, 0), -10.0, 1.3)
