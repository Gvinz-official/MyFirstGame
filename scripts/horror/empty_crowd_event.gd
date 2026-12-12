extends Node3D
## «The Empty Crowd»: в MEMORY площадь полна застывших людей, и все смотрят на часовую башню.
## Событие начинается после start_flag. Каждый раз, когда игрок возвращается в MEMORY (Q), часть толпы
## уже повёрнута к нему (поворачиваются, пока он в REALITY и их не видит), а The Hollow стоит
## среди них ближе, чем в прошлый раз. На последней стадии все смотрят на игрока, свет мигает,
## Лина шепчет — и фигура исчезает. Не погоня и не поимка: только постановка, свет и звук.

const EVENT_ID: StringName = &"empty_crowd"

@export var start_flag: StringName = &"square_caretaker_met"
@export var done_flag: StringName = &"square_crowd_done"
## Узел с фигурами толпы (у каждой — исходный поворот, «к башне»).
@export var crowd: Node3D
@export var hollow: Node3D
## Возможные точки для The Hollow (Marker3D). На каждой стадии выбирается свободная точка,
## расстояние от которой до игрока ближе всего к stage_distance[стадия]: так фигура подходит ближе,
## где бы игрок ни стоял.
@export var spots: Node3D
@export var stage_distance: PackedFloat32Array = PackedFloat32Array([24.0, 16.0, 10.0, 6.0])
@export var lights: Array[Light3D] = []
@export var turn_fraction: PackedFloat32Array = PackedFloat32Array([0.25, 0.55, 0.85, 1.0])

@export_group("Content")
@export var turn_sound: AudioStream = preload("res://assets/audio/sfx/flicker_buzz.wav")
@export var first_dialogue: DialogueData
@export var final_dialogue: DialogueData
@export var after_dialogue: DialogueData

var _stage: int = -1
var _running: bool = false
var _player: Node3D
var _base_yaw: Dictionary = {}  # фигура -> исходный поворот
var _used: Array[Node3D] = []


func _ready() -> void:
	if crowd != null:
		for f in crowd.get_children():
			if f is Node3D:
				_base_yaw[f] = (f as Node3D).rotation.y
	RealityManager.reality_changed.connect(_on_reality_changed)
	if PuzzleManager.has_flag(done_flag) and crowd != null:
		_turn_all(1.0)


func get_stage() -> int:
	return _stage


func _on_reality_changed(state: RealityManager.State) -> void:
	if PuzzleManager.has_flag(done_flag) or not PuzzleManager.has_flag(start_flag) or _running:
		return
	if state == RealityManager.State.REALITY:
		# Пока игрок не видит толпу, она поворачивается.
		if _stage >= 0 and _stage < turn_fraction.size():
			_turn_all(turn_fraction[_stage])
		return
	_stage += 1
	if _stage >= stage_distance.size():
		return
	_show_stage(_stage)


func _show_stage(stage: int) -> void:
	_running = true
	var last: bool = stage == stage_distance.size() - 1
	var spot: Node3D = _pick_spot(stage_distance[stage])
	if hollow != null and spot != null:
		hollow.global_position = spot.global_position
		hollow.face_toward(_player_pos())
		hollow.manifest()
	if stage == 0:
		DialogueManager.queue(first_dialogue)
	if last:
		HorrorDirector.begin_event(EVENT_ID)
		HorrorDirector.set_tension(0.8, 0.5)
		await _wait(1.2)
		await _flicker(1.4)
		DialogueManager.queue(final_dialogue)
		await _wait(2.5)
		if hollow != null:
			await hollow.vanish()
		HorrorDirector.set_tension(0.0, 3.0)
		HorrorDirector.end_event(EVENT_ID)
		PuzzleManager.set_flag(done_flag)
		await _wait(1.5)
		DialogueManager.queue(after_dialogue)
	else:
		await _wait(3.5)
		if hollow != null:
			await hollow.vanish()
	_running = false


func _pick_spot(distance: float) -> Node3D:
	var best: Node3D = null
	var best_err: float = INF
	var pos: Vector3 = _player_pos()
	for child in spots.get_children():
		var m := child as Node3D
		if m == null or m in _used:
			continue
		var err: float = absf(m.global_position.distance_to(pos) - distance)
		if err < best_err:
			best_err = err
			best = m
	if best != null:
		_used.append(best)
	return best


## fraction — доля толпы (ближние к игроку первыми), которая смотрит на игрока; остальные — на башню.
func _turn_all(fraction: float) -> void:
	if crowd == null:
		return
	var pos: Vector3 = _player_pos()
	var figures: Array = _base_yaw.keys()
	figures.sort_custom(func(a: Node3D, b: Node3D) -> bool:
		return a.global_position.distance_squared_to(pos) < b.global_position.distance_squared_to(pos))
	var count: int = int(round(fraction * figures.size()))
	for i in figures.size():
		var f: Node3D = figures[i]
		if i < count:
			var to: Vector3 = pos - f.global_position
			f.rotation.y = atan2(to.x, to.z)
		else:
			f.rotation.y = _base_yaw[f]


func _flicker(duration: float) -> void:
	var energy: Dictionary = {}
	for l in lights:
		energy[l] = l.light_energy
	if turn_sound != null:
		SoundManager.play_3d(turn_sound, _player_pos(), -4.0)
	var t: float = 0.0
	while t < duration:
		for l in lights:
			l.light_energy = energy[l] * randf_range(0.0, 1.2)
		await _wait(0.06)
		t += 0.06
	for l in lights:
		l.light_energy = energy[l]


func _player_pos() -> Vector3:
	if _player == null:
		_player = get_tree().get_first_node_in_group("player") as Node3D
	return _player.global_position if _player != null else global_position


func _wait(seconds: float) -> void:
	var timer := Timer.new()
	timer.one_shot = true
	add_child(timer)
	timer.start(seconds)
	await timer.timeout
	timer.queue_free()
