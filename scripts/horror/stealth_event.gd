extends Node3D
## «Серверный зал» (Memory Archive): скрытность. The Hollow медленно обходит зал по одному и тому же
## маршруту (route — Marker3D по порядку, петля) и идёт на звук: хруст стекла (NoiseZone), упавший поднос.
## Дойдя до места шума, стоит и «слушает», потом возвращается на маршрут.
## Правила простые и предсказуемые: он не видит, только слышит; рядом с ним (catch_distance) — поймает;
## в укрытии (под столом, в шкафу) игрок в безопасности.
## Начало — вход в зал (start_area): чекпоинт. Конец — кабинет Анны (end_area).
## Пойман — HorrorDirector перезапускает с чекпоинта, и событие начинается заново.

const EVENT_ID: StringName = &"archive_stealth"

enum State { OFF, PATROL, INVESTIGATE, LISTEN, DONE }

@export var done_flag: StringName = &"archive_stealth_done"
## Флаг, без которого событие не начинается (зал ещё заперт).
@export var required_flag: StringName = &""
@export var start_area: Area3D
@export var end_area: Area3D
@export var hollow: Node3D
@export var route: Node3D
@export var nav: NavGraph
@export var noise_tags: Array[StringName] = [&"glass", &"tray"]

@export_group("Tray")
@export var tray_area: Area3D
@export var tray_upright: Node3D
@export var tray_fallen: Node3D
@export var tray_sound: AudioStream = preload("res://assets/audio/sfx/tray_crash.wav")

@export_group("Content")
@export var start_dialogue: DialogueData
@export var tray_dialogue: DialogueData
@export var end_dialogue: DialogueData

@export_group("Tuning")
@export var patrol_speed: float = 0.85
@export var investigate_speed: float = 1.9
@export var catch_distance: float = 1.35
@export var listen_time: float = 3.5
@export var patrol_pause: float = 1.2

var _state: State = State.OFF
var _route_index: int = 0
var _noise_at: Vector3
var _tray_fallen: bool = false
var _busy_id: int = 0


func _ready() -> void:
	set_physics_process(false)
	if tray_fallen != null:
		tray_fallen.visible = false
	if PuzzleManager.has_flag(done_flag):
		_state = State.DONE
		_drop_tray_silently()
		return
	hollow.arrived.connect(_on_hollow_arrived)
	SoundManager.sound_reported.connect(_on_sound)
	if start_area != null:
		start_area.collision_layer = 0
		start_area.body_entered.connect(_on_start_entered)
	if end_area != null:
		end_area.collision_layer = 0
		end_area.body_entered.connect(_on_end_entered)
	if tray_area != null:
		tray_area.collision_layer = 0
		tray_area.body_entered.connect(_on_tray_entered)


func is_running() -> bool:
	return _state in [State.PATROL, State.INVESTIGATE, State.LISTEN]


func get_state() -> State:
	return _state


func _on_start_entered(body: Node3D) -> void:
	if not body.is_in_group("player") or _state != State.OFF:
		return
	if required_flag != &"" and not PuzzleManager.has_flag(required_flag):
		return
	_start()


func _start() -> void:
	_state = State.PATROL
	SaveManager.save_checkpoint()
	if RealityManager.current_state != RealityManager.State.REALITY:
		RealityManager.set_state(RealityManager.State.REALITY)
	HorrorDirector.begin_event(EVENT_ID)
	HorrorDirector.set_tension(0.3, 2.0)
	DialogueManager.play(start_dialogue)
	_route_index = 0
	var first: Node3D = _route_point(0)
	hollow.global_position = first.global_position
	hollow.face_toward(_route_point(1).global_position)
	await hollow.manifest()
	set_physics_process(true)
	_next_patrol_leg()


func _physics_process(_delta: float) -> void:
	if not is_running():
		return
	var player: Node3D = _player()
	if player == null:
		return
	if player.has_method("is_hidden") and player.is_hidden():
		return
	if _flat(hollow.global_position, player.global_position) < catch_distance and hollow.visible:
		_caught()


func _on_sound(tag: StringName, _stream: AudioStream, at: Vector3, _source: Node) -> void:
	if not is_running() or not noise_tags.has(tag):
		return
	_noise_at = at
	_state = State.INVESTIGATE
	_busy_id += 1
	HorrorDirector.set_tension(0.6, 0.6)
	hollow.stop()
	hollow.walk_path(_nav_path(hollow.global_position, at), investigate_speed)


func _on_hollow_arrived() -> void:
	match _state:
		State.PATROL:
			_busy_id += 1
			var id: int = _busy_id
			await _wait(patrol_pause)
			if id == _busy_id and _state == State.PATROL:
				_next_patrol_leg()
		State.INVESTIGATE:
			_listen()


func _listen() -> void:
	_state = State.LISTEN
	_busy_id += 1
	var id: int = _busy_id
	# Поворачивается на месте: «прислушивается».
	for k in 3:
		hollow.rotation.y += randf_range(-1.6, 1.6)
		await _wait(listen_time / 3.0)
		if id != _busy_id or _state != State.LISTEN:
			return
	HorrorDirector.set_tension(0.3, 2.0)
	_state = State.PATROL
	# Обратно на маршрут — к ближайшей точке.
	var best: int = 0
	var best_d: float = INF
	for i in _route_count():
		var d: float = _flat(_route_point(i).global_position, hollow.global_position)
		if d < best_d:
			best_d = d
			best = i
	_route_index = best
	hollow.walk_path(_nav_path(hollow.global_position, _route_point(best).global_position), patrol_speed)


func _next_patrol_leg() -> void:
	_route_index = (_route_index + 1) % _route_count()
	var target: Vector3 = _route_point(_route_index).global_position
	hollow.walk_path(_nav_path(hollow.global_position, target), patrol_speed)


func _on_tray_entered(body: Node3D) -> void:
	if not body.is_in_group("player") or _tray_fallen or not is_running():
		return
	_tray_fallen = true
	if tray_upright != null:
		tray_upright.visible = false
	if tray_fallen != null:
		tray_fallen.visible = true
	var at: Vector3 = tray_fallen.global_position if tray_fallen != null else body.global_position
	SoundManager.play_3d(tray_sound, at + Vector3.UP * 0.3, 2.0)
	SoundManager.report_sound(&"tray", tray_sound, at, self)
	DialogueManager.play(tray_dialogue)


func _drop_tray_silently() -> void:
	_tray_fallen = true
	if tray_upright != null:
		tray_upright.visible = false
	if tray_fallen != null:
		tray_fallen.visible = true


func _on_end_entered(body: Node3D) -> void:
	if not body.is_in_group("player") or not is_running():
		return
	_finish()


func _finish() -> void:
	_state = State.DONE
	_busy_id += 1
	set_physics_process(false)
	hollow.stop()
	await hollow.vanish()
	PuzzleManager.set_flag(done_flag)
	HorrorDirector.end_event(EVENT_ID)
	await _wait(0.8)
	DialogueManager.play(end_dialogue)


func _caught() -> void:
	_state = State.OFF
	_busy_id += 1
	set_physics_process(false)
	hollow.stop()
	HorrorDirector.player_caught()


func _nav_path(from: Vector3, to: Vector3) -> Array[Vector3]:
	if nav == null:
		var direct: Array[Vector3] = [to]
		return direct
	return nav.path(from, to)


func _route_count() -> int:
	return route.get_child_count()


func _route_point(i: int) -> Node3D:
	return route.get_child(i % route.get_child_count()) as Node3D


func _player() -> Node3D:
	return get_tree().get_first_node_in_group("player") as Node3D


static func _flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()


func _wait(seconds: float) -> void:
	var timer := Timer.new()
	timer.one_shot = true
	add_child(timer)
	timer.start(seconds)
	await timer.timeout
	timer.queue_free()
