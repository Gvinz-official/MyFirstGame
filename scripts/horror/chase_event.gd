extends Node3D
## «Memory Archive — The Chase»: короткая постановочная погоня по коридору к ядру системы.
## The Hollow появляется позади и идёт за игроком, повторяя его шаги (Hollow.mimic «elias_footstep»).
## Он чуть медленнее игрока: кто не останавливается — успевает. Спастись можно двумя способами:
## добежать до finish_area (дверь за спиной захлопывается) или спрятаться в шкафу в нише коридора.
## Коридор с поворотами: The Hollow идёт по точкам waypoints (по порядку), а не сквозь стены.
## Пойман — перезапуск с чекпоинта, сделанного в начале погони.

const EVENT_ID: StringName = &"archive_chase"

@export var done_flag: StringName = &"archive_chase_done"
@export var required_flag: StringName = &""
@export var trigger: Area3D
@export var finish_area: Area3D
@export var hollow: Node3D
@export var spawn: Node3D
@export var waypoints: Node3D
@export var hiding_spots: Array[Node3D] = []
@export var lights: Array[Light3D] = []
## Дверь (door.gd), которая захлопывается за игроком в конце.
@export var slam_door: Node

@export_group("Content")
@export var slam_sound: AudioStream = preload("res://assets/audio/sfx/door_slam.wav")
@export var flicker_sound: AudioStream = preload("res://assets/audio/sfx/flicker_buzz.wav")
@export var start_dialogue: DialogueData
@export var hidden_dialogue: DialogueData
@export var end_dialogue: DialogueData

@export_group("Tuning")
@export var speed: float = 2.75
@export var catch_distance: float = 1.0
@export var linger_time: float = 3.5
@export var start_delay: float = 1.6

var _running: bool = false
var _pursuing: bool = false
var _lingering: bool = false
var _next_wp: int = 0
var _energy: Dictionary = {}


func _ready() -> void:
	set_physics_process(false)
	if PuzzleManager.has_flag(done_flag):
		return
	if trigger != null:
		trigger.collision_layer = 0
		trigger.body_entered.connect(_on_trigger)
	if finish_area != null:
		finish_area.collision_layer = 0
		finish_area.body_entered.connect(_on_finish)


func is_running() -> bool:
	return _running


func is_pursuing() -> bool:
	return _pursuing


func _on_trigger(body: Node3D) -> void:
	if not body.is_in_group("player") or _running or PuzzleManager.has_flag(done_flag):
		return
	if required_flag != &"" and not PuzzleManager.has_flag(required_flag):
		return
	_start()


func _start() -> void:
	_running = true
	SaveManager.save_checkpoint()
	if RealityManager.current_state != RealityManager.State.REALITY:
		RealityManager.set_state(RealityManager.State.REALITY)
	HorrorDirector.begin_event(EVENT_ID)
	for light in lights:
		_energy[light] = light.light_energy
	HorrorDirector.set_tension(0.5, 1.0)
	hollow.global_position = spawn.global_position
	hollow.visible = false
	if slam_door != null and slam_door.has_method("set_open"):
		slam_door.set_open(true)  # дверь в шлюз распахивается сама: бежать есть куда
	# Сначала только звук: позади кто-то идёт его шагами.
	hollow.mimic(&"elias_footstep", hollow.default_footstep)
	DialogueManager.play(start_dialogue)
	await _wait(start_delay * 0.5)
	hollow.mimic(&"elias_footstep", hollow.default_footstep)
	await _wait(start_delay * 0.5)
	_flicker(1.0)
	var player := _player()
	if player != null:
		hollow.face_toward(player.global_position)
	await hollow.manifest()
	HorrorDirector.set_tension(1.0, 0.5)
	_next_wp = 0
	_pursuing = true
	set_physics_process(true)
	hollow.pursue(_goal, speed)


func _physics_process(delta: float) -> void:
	if not _pursuing:
		return
	var player := _player()
	if player == null:
		return
	# Продвижение по точкам коридора.
	if _next_wp < _wp_count() and _flat(hollow.global_position, _wp(_next_wp)) < 0.45:
		_next_wp += 1
	if player.has_method("is_hidden") and player.is_hidden():
		var spot := _player_spot()
		if spot != null and not _lingering and _flat(hollow.global_position, spot.get_front_position()) < 0.4:
			_linger(spot)
	elif _flat(hollow.global_position, player.global_position) < catch_distance:
		_caught()


## Куда идти сейчас: по коридору к отрезку, где цель, а в одном отрезке с ней — прямо к ней.
func _goal() -> Vector3:
	var player := _player()
	if player == null:
		return hollow.global_position
	var target: Vector3 = player.global_position
	var spot := _player_spot()
	if player.has_method("is_hidden") and player.is_hidden() and spot != null:
		target = spot.get_front_position()
	var segment: int = _segment_of(target)
	if _next_wp <= segment and _next_wp < _wp_count():
		return _wp(_next_wp)
	return target


## Номер отрезка (wp[i] -> wp[i+1]), ближайшего к точке; -1 — до первой точки.
func _segment_of(point: Vector3) -> int:
	var best: int = -1
	var best_d: float = _flat(point, _wp(0)) if _wp_count() > 0 else INF
	for i in _wp_count() - 1:
		var d: float = _dist_to_segment(point, _wp(i), _wp(i + 1))
		if d < best_d - 0.01:
			best_d = d
			best = i
	return best


func _linger(spot: Node3D) -> void:
	_lingering = true
	hollow.stop()
	hollow.face_toward(spot.global_position)
	HorrorDirector.set_tension(0.8, 0.5)
	await _wait(linger_time)
	if not _pursuing:
		return
	var player := _player()
	if player != null and player.is_hidden():
		DialogueManager.play(hidden_dialogue)
		_finish(false)
	else:
		_lingering = false
		hollow.pursue(_goal, speed)


func _on_finish(body: Node3D) -> void:
	if body.is_in_group("player") and _pursuing:
		_finish(true)


func _finish(slam: bool) -> void:
	_pursuing = false
	_lingering = false
	set_physics_process(false)
	hollow.stop()
	if slam and slam_door != null:
		if slam_door.has_method("set_open"):
			slam_door.set_open(false)
		SoundManager.play_3d(slam_sound, (slam_door as Node3D).global_position + Vector3.UP, 0.0)
	await hollow.vanish()
	PuzzleManager.set_flag(done_flag)
	HorrorDirector.end_event(EVENT_ID)
	for light in _energy:
		light.light_energy = _energy[light]
	_running = false
	await _wait(1.0)
	if slam:
		DialogueManager.play(end_dialogue)


func _caught() -> void:
	_pursuing = false
	_running = false
	set_physics_process(false)
	hollow.stop()
	HorrorDirector.player_caught()


func _flicker(duration: float) -> void:
	var elapsed: float = 0.0
	for light in lights:
		SoundManager.play_3d(flicker_sound, light.global_position, -8.0)
	while elapsed < duration:
		for light in lights:
			light.light_energy = _energy.get(light, 1.0) * (randf_range(0.0, 1.2) if randf() > 0.4 else 0.0)
		var step: float = randf_range(0.05, 0.12)
		await _wait(step)
		elapsed += step
	for light in lights:
		light.light_energy = _energy.get(light, light.light_energy)


func _player_spot() -> Node3D:
	for spot in hiding_spots:
		if spot != null and spot.has_method("is_occupied") and spot.is_occupied():
			return spot
	return null


func _wp_count() -> int:
	return waypoints.get_child_count() if waypoints != null else 0


func _wp(i: int) -> Vector3:
	return (waypoints.get_child(i) as Node3D).global_position


func _player() -> Node3D:
	return get_tree().get_first_node_in_group("player") as Node3D


static func _flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()


static func _dist_to_segment(p: Vector3, a: Vector3, b: Vector3) -> float:
	var ab := Vector2(b.x - a.x, b.z - a.z)
	var ap := Vector2(p.x - a.x, p.z - a.z)
	var t: float = clampf(ap.dot(ab) / maxf(ab.length_squared(), 1e-6), 0.0, 1.0)
	return (ap - ab * t).length()


func _wait(seconds: float) -> void:
	var timer := Timer.new()
	timer.one_shot = true
	add_child(timer)
	timer.start(seconds)
	await timer.timeout
	timer.queue_free()
