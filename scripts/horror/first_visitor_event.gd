extends Node3D
## Хоррор-сцена «The First Visitor» (Apartment). Запускается, когда игрок получает воспоминание trigger_memory_id.
## Стадии The Hollow: шаги за стеной -> Manifestation в проёме -> Observation -> Distortion -> Pursuit -> Disappearance.
## Спасение: спрятаться в укрытии (hiding_spot) или продержаться pursuit_duration секунд.
## Если поймал: HorrorDirector перезапускает с чекпоинта, сделанного в начале сцены, и сцена начинается заново.
## Дочерние маркеры: SpawnPoint, DoorwayOuter, DoorwayInner, MusicBoxPoint.

const EVENT_ID: StringName = &"first_visitor"

@export var trigger_memory_id: StringName = &"memory_002"
@export var done_flag: StringName = &"first_visitor_done"

@export_group("Scene nodes")
@export var hollow: Node3D
@export var hiding_spot: Node3D
@export var room_light: Light3D
@export var main_light: Light3D

@export_group("Content")
@export var music_box_sound: AudioStream = preload("res://assets/audio/sfx/music_box.wav")
@export var flicker_sound: AudioStream = preload("res://assets/audio/sfx/flicker_buzz.wav")
@export var warning_dialogue: DialogueData
@export var after_dialogue: DialogueData

@export_group("Tuning")
## Координата X стены между комнатами: по ней The Hollow понимает, что нужно идти через проём.
@export var wall_x: float = 5.0
@export var approach_speed: float = 1.3
@export var pursuit_speed: float = 2.5
@export var pursuit_duration: float = 14.0
@export var catch_distance: float = 0.9
@export var linger_time: float = 3.5

var _running: bool = false
var _pursuing: bool = false
var _lingering: bool = false
var _pursuit_left: float = 0.0
var _light_energy: Dictionary = {}  # Light3D -> float

@onready var _spawn: Marker3D = $SpawnPoint
@onready var _doorway_outer: Marker3D = $DoorwayOuter
@onready var _doorway_inner: Marker3D = $DoorwayInner
@onready var _music_box_point: Marker3D = $MusicBoxPoint


func _ready() -> void:
	set_physics_process(false)
	if PuzzleManager.has_flag(done_flag):
		return
	MemoryManager.memory_added.connect(_on_memory_added)
	if MemoryManager.has_memory(trigger_memory_id):
		_start.call_deferred()  # Перезапуск после загрузки чекпоинта.


func is_running() -> bool:
	return _running


func _on_memory_added(memory: MemoryData) -> void:
	if memory.memory_id == trigger_memory_id:
		_start()


func _start() -> void:
	if _running:
		return
	_running = true
	SaveManager.save_checkpoint()
	HorrorDirector.begin_event(EVENT_ID)
	hollow.global_position = _spawn.global_position
	hollow.visible = false

	# Шкатулка играет и обрывается на полуноте.
	var music: AudioStreamPlayer3D = SoundManager.play_3d(music_box_sound, _music_box_point.global_position, -2.0)
	await _wait(3.2)
	if music != null:
		music.queue_free()
	await _flicker_lights(1.2)
	RealityManager.set_state(RealityManager.State.REALITY)
	_store_light_energy()
	_set_lights_factor(0.15)
	HorrorDirector.set_tension(0.4, 1.5)
	DialogueManager.play(warning_dialogue)
	await _wait(2.0)

	# Шаги за стеной: The Hollow ещё невидим и копирует звуки, которые слышал раньше.
	hollow.mimic(&"door_creak")
	await _wait(1.6)
	var approach: Array[Vector3] = [_doorway_outer.global_position]
	hollow.walk_path(approach, approach_speed)
	await hollow.arrived

	# Manifestation + Observation.
	HorrorDirector.set_tension(0.7, 0.5)
	hollow.face_toward(_doorway_inner.global_position)
	await hollow.manifest()
	await _wait(1.6)

	# Distortion.
	_flicker_lights(1.0)
	await hollow.distort(1.0)

	# Pursuit.
	HorrorDirector.set_tension(1.0, 0.5)
	_pursuit_left = pursuit_duration
	_pursuing = true
	set_physics_process(true)
	hollow.pursue(_pursuit_goal, pursuit_speed)


func _physics_process(delta: float) -> void:
	if not _pursuing:
		return
	var player: Node3D = _player()
	if player == null:
		return
	if player.is_hidden():
		if not _lingering and _flat_distance(hollow.global_position, hiding_spot.get_front_position()) < 0.3:
			_linger()
	elif _flat_distance(hollow.global_position, player.global_position) < catch_distance:
		_caught()
		return
	if not _lingering:
		_pursuit_left -= delta
		if _pursuit_left <= 0.0:
			_finish()


## Куда идти: к игроку (или к его укрытию), а если он в другой комнате — сначала через проём.
func _pursuit_goal() -> Vector3:
	var player: Node3D = _player()
	if player == null:
		return hollow.global_position
	var target: Vector3 = hiding_spot.get_front_position() if player.is_hidden() else player.global_position
	var here: Vector3 = hollow.global_position
	var here_inside: bool = here.x > wall_x
	if here_inside == (target.x > wall_x):
		return target
	var near: Vector3 = (_doorway_inner if here_inside else _doorway_outer).global_position
	var far: Vector3 = (_doorway_outer if here_inside else _doorway_inner).global_position
	if absf(here.z - near.z) < 0.3 and absf(here.x - wall_x) <= absf(near.x - wall_x) + 0.05:
		return far
	return near


## The Hollow стоит перед укрытием. Если игрок не выйдет — исчезает.
func _linger() -> void:
	_lingering = true
	hollow.stop()
	hollow.face_toward(hiding_spot.global_position)
	await _wait(linger_time)
	if not _pursuing:
		return
	var player: Node3D = _player()
	if player != null and player.is_hidden():
		_finish()
	else:
		_lingering = false
		hollow.pursue(_pursuit_goal, pursuit_speed)


func _caught() -> void:
	_pursuing = false
	set_physics_process(false)
	hollow.stop()
	HorrorDirector.player_caught()


func _finish() -> void:
	_pursuing = false
	_lingering = false
	set_physics_process(false)
	await hollow.vanish()
	PuzzleManager.set_flag(done_flag)
	HorrorDirector.end_event(EVENT_ID)
	_restore_lights(2.5)
	await _wait(1.2)
	DialogueManager.play(after_dialogue)
	_running = false


func _flicker_lights(duration: float) -> void:
	var lights: Array[Light3D] = _lights()
	var base: Dictionary = {}
	for light in lights:
		base[light] = light.light_energy
		SoundManager.play_3d(flicker_sound, light.global_position, -6.0)
	var elapsed: float = 0.0
	while elapsed < duration:
		for light in lights:
			light.light_energy = base[light] * (randf_range(0.0, 1.2) if randf() > 0.35 else 0.0)
		var step: float = randf_range(0.04, 0.12)
		await _wait(step)
		elapsed += step
	for light in lights:
		light.light_energy = base[light]


func _store_light_energy() -> void:
	for light in _lights():
		_light_energy[light] = light.light_energy


func _set_lights_factor(factor: float) -> void:
	for light in _lights():
		light.light_energy = _light_energy.get(light, light.light_energy) * factor


func _restore_lights(duration: float) -> void:
	var tween := create_tween().set_parallel()
	for light in _lights():
		tween.tween_property(light, "light_energy", _light_energy.get(light, light.light_energy), duration)


func _lights() -> Array[Light3D]:
	var result: Array[Light3D] = []
	for light in [room_light, main_light]:
		if light != null:
			result.append(light)
	return result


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
