extends Area3D
## Постановочная аномалия: один раз срабатывает, когда игрок входит в зону.
## Может проиграть звук в точке sound_source, захлопнуть дверь и запустить диалог.
## required_flag — аномалия «ждёт», пока не случится нужное событие (например, найден ключ).

signal triggered

@export var played_flag: StringName = &""
## Пусто — срабатывает сразу; иначе только когда флаг установлен.
@export var required_flag: StringName = &""
@export var delay: float = 0.0

@export_group("Sound")
@export var sound: AudioStream
## Откуда звучит звук. Пусто — из центра зоны.
@export var sound_source: Node3D
@export var sound_volume_db: float = 0.0
## Тег для SoundManager.report_sound (The Hollow запоминает звуки). Пусто — не сообщать.
@export var report_tag: StringName = &""

@export_group("Door")
## Дверь (door.gd), которая захлопнется сама.
@export var door_to_slam: Node
@export var slam_sound: AudioStream

@export_group("Dialogue")
@export var dialogue: DialogueData
## Пауза между звуком и диалогом.
@export var dialogue_delay: float = 0.6


func _ready() -> void:
	# Зона только следит за игроком (маска), но сама не стоит на слое 1: иначе луч взаимодействия
	# упирается в невидимую зону и не видит предметы за ней.
	collision_layer = 0
	if played_flag != &"" and PuzzleManager.has_flag(played_flag):
		queue_free()
		return
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node3D) -> void:
	if not body.is_in_group("player"):
		return
	if required_flag != &"" and not PuzzleManager.has_flag(required_flag):
		return
	set_deferred("monitoring", false)
	PuzzleManager.set_flag(played_flag)
	if delay > 0.0:
		await _wait(delay)
	_play_sound()
	if door_to_slam != null and door_to_slam.has_method("slam"):
		door_to_slam.slam(slam_sound)
	triggered.emit()
	if dialogue != null:
		if sound != null or door_to_slam != null:
			await _wait(dialogue_delay)
		DialogueManager.play(dialogue)
	queue_free()


func _play_sound() -> void:
	if sound == null:
		return
	var at: Vector3 = sound_source.global_position if sound_source != null else global_position
	SoundManager.play_3d(sound, at, sound_volume_db)
	if report_tag != &"":
		SoundManager.report_sound(report_tag, sound, at, self)


## Пауза через дочерний Timer: при перезагрузке сцены корутина не продолжится на удалённом узле.
func _wait(seconds: float) -> void:
	var timer := Timer.new()
	timer.one_shot = true
	add_child(timer)
	timer.start(seconds)
	await timer.timeout
	timer.queue_free()
