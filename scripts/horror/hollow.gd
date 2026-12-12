extends Node3D
## The Hollow — проявление повреждённых воспоминаний. Не обычный враг: не патрулирует и не атакует сам.
## Им полностью управляет скрипт события: показать, провести по точкам, преследовать цель, скрыть.
## Двигается рывками с задержками. Запоминает услышанные звуки (SoundManager) и воспроизводит их как свои.

signal arrived

enum Mode { IDLE, WALK, PURSUE }

@export var default_footstep: AudioStream = preload("res://assets/audio/sfx/footstep.wav")
@export var manifest_sound: AudioStream = preload("res://assets/audio/sfx/hollow_manifest.wav")
@export var whisper_sound: AudioStream = preload("res://assets/audio/sfx/hollow_whisper.wav")
@export var breath_loop: AudioStream = preload("res://assets/audio/sfx/hollow_breath_loop.ogg")
@export var skin_material: Material = preload("res://assets/materials/creatures/hollow_skin.tres")
@export var cloth_material: Material = preload("res://assets/materials/creatures/hollow_cloth.tres")
## Высота модели с сутулостью, м. Под низким потолком или дверным проёмом фигура плавно «сжимается»,
## чтобы пройти, и снова распрямляется (по концепту она почти 2.7 м в рост).
@export var model_height: float = 2.5
## Насколько сильно можно сжаться (доля роста).
@export var min_squash: float = 0.78
@export var stride: float = 0.75
## Множитель скорости во время «рывка»: компенсирует паузы, чтобы средняя скорость была близка к заданной.
@export var burst_multiplier: float = 1.6

var _mode: Mode = Mode.IDLE
var _path: Array[Vector3] = []
var _goal_provider: Callable
var _speed: float = 1.0
var _moving_phase: bool = true
var _phase_left: float = 0.0
var _step_distance: float = 0.0
var _heard: Dictionary = {}  # tag -> AudioStream
var _flicker_id: int = 0  # новое мерцание отменяет начатое раньше: побеждает последний вызов

@onready var _visual: Node3D = $Visual
@onready var _voice: AudioStreamPlayer3D = $Voice
var _breath: AudioStreamPlayer3D


func _ready() -> void:
	visible = false
	_apply_materials()
	SoundManager.sound_reported.connect(_on_sound_reported)
	_breath = AudioStreamPlayer3D.new()
	_breath.name = "Breath"
	_breath.stream = breath_loop
	_breath.bus = &"SFX"
	_breath.volume_db = -10.0
	_breath.unit_size = 2.5
	_breath.max_distance = 14.0
	_breath.position = Vector3(0, 1.6, 0)
	add_child(_breath)


func _physics_process(delta: float) -> void:
	if visible:
		_fit_under_ceiling(delta)
	match _mode:
		Mode.WALK:
			if _path.is_empty():
				_finish_walk()
			elif _advance_toward(_path[0], delta):
				_path.pop_front()
				if _path.is_empty():
					_finish_walk()
		Mode.PURSUE:
			if _goal_provider.is_valid():
				_advance_toward(_goal_provider.call(), delta)


## Под низким проёмом фигура «сжимается»: проверяем просвет над собой и над головой (она впереди).
func _fit_under_ceiling(delta: float) -> void:
	var space := get_world_3d().direct_space_state
	var clearance: float = model_height + 0.3
	for offset in [Vector3.ZERO, -global_transform.basis.z * 0.35]:
		var from: Vector3 = global_position + offset + Vector3.UP * 0.5
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + Vector3.UP * model_height))
		if hit:
			clearance = minf(clearance, hit.position.y - global_position.y)
	var target: float = clampf((clearance - 0.06) / model_height, min_squash, 1.0)
	var s: float = move_toward(_visual.scale.y, target, delta * 1.5)
	_visual.scale = Vector3(lerpf(1.0, s, 0.4), s, lerpf(1.0, s, 0.4))


## Пройти по точкам (можно невидимым — тогда слышны только шаги). По прибытии — сигнал arrived.
func walk_path(points: Array[Vector3], speed: float) -> void:
	_path = points.duplicate()
	_speed = speed
	_mode = Mode.WALK


## Двигаться к точке, которую каждый кадр возвращает goal_provider.
func pursue(goal_provider: Callable, speed: float) -> void:
	_goal_provider = goal_provider
	_speed = speed
	_mode = Mode.PURSUE


func stop() -> void:
	_mode = Mode.IDLE
	_path.clear()


## Manifestation: появиться, мерцая.
func manifest() -> void:
	SoundManager.play_3d(manifest_sound, global_position + Vector3.UP * 1.5, -4.0)
	SoundManager.play_3d(whisper_sound, global_position + Vector3.UP * 1.6, -6.0, randf_range(0.92, 1.0))
	if _breath.stream != null and not _breath.playing:
		_breath.play()
	await _flicker(true)


## Disappearance: исчезнуть, мерцая, и остановиться.
func vanish() -> void:
	stop()
	_breath.stop()
	await _flicker(false)


## Резкие смещения на месте (стадия Distortion).
func distort(duration: float) -> void:
	var elapsed: float = 0.0
	while elapsed < duration:
		_visual.position = Vector3(randf_range(-0.12, 0.12), 0, randf_range(-0.12, 0.12))
		_visual.rotation.z = randf_range(-0.15, 0.15)
		await _wait(0.07)
		elapsed += 0.07
	_visual.position = Vector3.ZERO
	_visual.rotation.z = 0.0


## Воспроизвести ранее услышанный звук по тегу; если такого не слышал — fallback.
func mimic(tag: StringName, fallback: AudioStream = null) -> void:
	var stream: AudioStream = _heard.get(tag, fallback)
	if stream == null:
		return
	_voice.stream = stream
	_voice.pitch_scale = randf_range(0.85, 0.95)  # чуть ниже оригинала — почти как настоящий
	_voice.play()


func has_heard(tag: StringName) -> bool:
	return _heard.has(tag)


func face_toward(point: Vector3) -> void:
	var to := point - global_position
	to.y = 0.0
	if to.length() > 0.01:
		rotation.y = atan2(-to.x, -to.z)


func _advance_toward(goal: Vector3, delta: float) -> bool:
	_phase_left -= delta
	if _phase_left <= 0.0:
		_moving_phase = not _moving_phase
		_phase_left = randf_range(0.3, 0.55) if _moving_phase else randf_range(0.12, 0.3)
	var to := goal - global_position
	to.y = 0.0
	var remaining: float = to.length()
	if remaining < 0.05:
		return true
	if not _moving_phase:
		return false
	face_toward(goal)
	var step: float = minf(_speed * burst_multiplier * delta, remaining)
	global_position += to / remaining * step
	_step_distance += step
	if _step_distance >= stride:
		_step_distance = 0.0
		mimic(&"elias_footstep", default_footstep)
	return remaining - step < 0.05


func _finish_walk() -> void:
	_mode = Mode.IDLE
	arrived.emit()


func _flicker(show: bool) -> void:
	_flicker_id += 1
	var id: int = _flicker_id
	for i in 6:
		visible = (i % 2 == 0) == show
		await _wait(randf_range(0.04, 0.12))
		if id != _flicker_id:
			return
	visible = show


## Материалы модели (hollow.glb): кожа с шейдером и светлые точки зрачков.
func _apply_materials() -> void:
	for mesh_instance in _visual.find_children("*", "MeshInstance3D", true, false):
		var mi := mesh_instance as MeshInstance3D
		for i in mi.mesh.get_surface_count():
			var source: Material = mi.mesh.surface_get_material(i)
			var is_cloth: bool = source != null and source.resource_name.begins_with("hollow_cloth")
			mi.set_surface_override_material(i, cloth_material if is_cloth else skin_material)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON


func _on_sound_reported(tag: StringName, stream: AudioStream, _position: Vector3, _source: Node) -> void:
	if stream != null:
		_heard[tag] = stream


## Пауза через дочерний Timer: при перезагрузке сцены корутина не продолжится на удалённом узле.
func _wait(seconds: float) -> void:
	var timer := Timer.new()
	timer.one_shot = true
	add_child(timer)
	timer.start(seconds)
	await timer.timeout
	timer.queue_free()
