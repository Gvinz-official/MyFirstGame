extends Node3D
## «Someone Is Following You»: коридор с поворотами. В конце каждого отрезка стоит фигура (The Hollow),
## и после каждого поворота она стоит ближе. Не погоня и не поимка: только постановка, звук и свет.
##
## Устройство: дочерний узел Stages содержит Area3D-триггеры по порядку прохождения; у каждого
## триггера есть Marker3D «Spot» — где встанет фигура, когда игрок войдёт в этот триггер.
## Фигура исчезает, если игрок подходит ближе vanish_distance или входит в следующий триггер.
## В последнем отрезке фигура стоит почти вплотную: свет гаснет, удар, и голос за спиной.

const EVENT_ID: StringName = &"following"

@export var done_flag: StringName = &"school_following_done"
@export var hollow: Node3D
@export var stages: Node3D
@export var lights: Array[Light3D] = []

@export_group("Content")
@export var flicker_sound: AudioStream = preload("res://assets/audio/sfx/flicker_buzz.wav")
@export var step_sound: AudioStream = preload("res://assets/audio/sfx/footstep_04.wav")
@export var start_dialogue: DialogueData
@export var final_dialogue: DialogueData
@export var after_dialogue: DialogueData

@export_group("Tuning")
@export var vanish_distance: float = 4.5
@export var final_delay: float = 1.4
@export var blackout_time: float = 1.6

var _stage: int = -1
var _running: bool = false
var _finishing: bool = false
## Фигура переставляется (исчезает и появляется): в это время её нельзя «спугнуть» повторно.
var _placing: bool = false
var _energy: Dictionary = {}  # Light3D -> исходная энергия


func _ready() -> void:
	if stages == null:
		push_warning("FollowingEvent: stages are not set")
		return
	var index: int = 0
	for trigger in stages.get_children():
		if trigger is Area3D:
			(trigger as Area3D).collision_layer = 0
			(trigger as Area3D).body_entered.connect(_on_stage_entered.bind(index))
			index += 1


func is_running() -> bool:
	return _running


func _stage_count() -> int:
	var count: int = 0
	for trigger in stages.get_children():
		if trigger is Area3D:
			count += 1
	return count


func _stage_spot(index: int) -> Vector3:
	var area_index: int = 0
	for trigger in stages.get_children():
		if trigger is Area3D:
			if area_index == index:
				return (trigger.get_node("Spot") as Node3D).global_position
			area_index += 1
	return Vector3.ZERO


func _on_stage_entered(body: Node3D, index: int) -> void:
	if not body.is_in_group("player") or PuzzleManager.has_flag(done_flag) or _finishing:
		return
	if index <= _stage:
		return
	if not _running:
		if index != 0:
			return  # Событие начинается только с первого отрезка.
		_start()
	_stage = index
	_place_figure(index)


func _start() -> void:
	_running = true
	# Сцена всегда идёт в настоящем: тёмный коридор, холодный свет. Воспоминание закрыто до конца.
	if RealityManager.current_state != RealityManager.State.REALITY:
		RealityManager.set_state(RealityManager.State.REALITY)
	for light in lights:
		_energy[light] = light.light_energy
	HorrorDirector.begin_event(EVENT_ID)
	HorrorDirector.set_tension(0.25, 2.0)
	DialogueManager.play(start_dialogue)


func _stage_light(index: int) -> Light3D:
	var area_index: int = 0
	for trigger in stages.get_children():
		if trigger is Area3D:
			if area_index == index:
				return trigger.get_node_or_null("Spot/BackLight") as Light3D
			area_index += 1
	return null


## Контровой свет за фигурой включён, только пока она стоит в этом отрезке.
func _set_back_light(index: int, on: bool) -> void:
	var light := _stage_light(index)
	if light != null:
		light.visible = on


func _place_figure(index: int) -> void:
	_placing = true
	if hollow.visible:
		await hollow.vanish()
	for i in _stage_count():
		_set_back_light(i, false)
	var player := _player()
	if player == null:
		return
	hollow.global_position = _stage_spot(index)
	hollow.face_toward(player.global_position)
	var last: bool = index == _stage_count() - 1
	HorrorDirector.set_tension(lerpf(0.3, 0.9, float(index) / maxf(1.0, _stage_count() - 1.0)), 1.5)
	_set_back_light(index, true)
	await hollow.manifest()
	_placing = false
	if index != _stage:
		return  # Игрок уже вошёл в следующий отрезок: там своя перестановка.
	if last:
		_final()
	else:
		_echo_steps(player)


## Шаги за спиной игрока: его же шаги, чуть позже, чем он сам остановился.
func _echo_steps(player: Node3D) -> void:
	await _wait(2.2)
	if not _running or _finishing:
		return
	for i in 2:
		var back: Vector3 = player.global_position + player.global_transform.basis.z * 3.0
		SoundManager.play_3d(step_sound, back, -2.0, randf_range(0.85, 0.92))
		await _wait(0.6)


func _physics_process(_delta: float) -> void:
	if not _running or _finishing or _placing or not hollow.visible:
		return
	var player := _player()
	if player == null:
		return
	if _flat_distance(player.global_position, hollow.global_position) < vanish_distance \
			and _stage < _stage_count() - 1:
		hollow.vanish()
		_set_back_light(_stage, false)
		_flicker(0.5)


func _final() -> void:
	_finishing = true
	await _wait(final_delay)
	DialogueManager.play(final_dialogue)
	SoundManager.play_3d(flicker_sound, hollow.global_position, 0.0)
	_set_lights(0.0)
	hollow.distort(0.6)
	await _wait(0.6)
	hollow.visible = false
	hollow.stop()
	_set_back_light(_stage, false)
	await _wait(blackout_time)
	var player := _player()
	if player != null:
		hollow.mimic(&"elias_footstep", step_sound)
	await _flicker(0.8)
	_restore_lights()
	PuzzleManager.set_flag(done_flag)
	HorrorDirector.end_event(EVENT_ID)
	_running = false
	await _wait(1.5)
	DialogueManager.play(after_dialogue)


func _flicker(duration: float) -> void:
	SoundManager.play_3d(flicker_sound, _player().global_position if _player() else global_position, -6.0)
	var elapsed: float = 0.0
	while elapsed < duration:
		_set_lights(randf_range(0.0, 0.6))
		await _wait(0.06)
		elapsed += 0.06
	_set_lights(1.0)


func _set_lights(factor: float) -> void:
	for light in lights:
		if is_instance_valid(light) and _energy.has(light):
			light.light_energy = _energy[light] * factor


func _restore_lights() -> void:
	_set_lights(1.0)


func _player() -> Node3D:
	return get_tree().get_first_node_in_group("player") as Node3D


func _flat_distance(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()


## Пауза через дочерний Timer: при перезагрузке сцены корутина не продолжится на удалённом узле.
func _wait(seconds: float) -> void:
	var timer := Timer.new()
	timer.one_shot = true
	add_child(timer)
	timer.start(seconds)
	await timer.timeout
	timer.queue_free()
