extends Node
## Autoload. Общее состояние постановочных хоррор-событий:
## какое событие идёт, блокировка смены реальности, уровень напряжения (гул и сердцебиение)
## и последовательность «пойман -> затемнение -> перезапуск с чекпоинта».
## Сами сцены (кто, где, когда) описываются скриптами событий в уровнях.

signal event_started(event_id: StringName)
signal event_finished(event_id: StringName)
signal caught_sequence_started

const DRONE_STREAM: AudioStream = preload("res://assets/audio/sfx/drone_loop.wav")
const HEARTBEAT_STREAM: AudioStream = preload("res://assets/audio/sfx/heartbeat_loop.wav")
const STING_STREAM: AudioStream = preload("res://assets/audio/sfx/sting.wav")
const SILENT_DB: float = -60.0

var _active_event: StringName = &""
var _tension: float = 0.0
var _catching: bool = false
var _tension_tween: Tween

var _drone: AudioStreamPlayer
var _heartbeat: AudioStreamPlayer
var _sting: AudioStreamPlayer
var _fade: ColorRect


func _ready() -> void:
	_drone = _make_player(DRONE_STREAM)
	_heartbeat = _make_player(HEARTBEAT_STREAM)
	_sting = _make_player(STING_STREAM)
	_sting.volume_db = 0.0
	var layer := CanvasLayer.new()
	layer.layer = 100
	layer.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(layer)
	_fade = ColorRect.new()
	_fade.color = Color(0, 0, 0, 0)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	layer.add_child(_fade)


func begin_event(event_id: StringName) -> void:
	_active_event = event_id
	RealityManager.locked = true
	print("[HorrorDirector] Event started: %s" % event_id)
	event_started.emit(event_id)


func end_event(event_id: StringName) -> void:
	if _active_event != event_id:
		return
	_active_event = &""
	RealityManager.locked = false
	set_tension(0.0, 2.5)
	print("[HorrorDirector] Event finished: %s" % event_id)
	event_finished.emit(event_id)


func is_event_active() -> bool:
	return _active_event != &""


func get_tension() -> float:
	return _tension


## 0 — тишина, 1 — максимум: громкий гул и частое сердцебиение.
func set_tension(value: float, fade_time: float = 1.0) -> void:
	_tension = clampf(value, 0.0, 1.0)
	if _tension > 0.0:
		if not _drone.playing:
			_drone.play()
		if not _heartbeat.playing and _tension >= 0.5:
			_heartbeat.play()
	var drone_db: float = SILENT_DB if _tension <= 0.0 else lerpf(-24.0, -6.0, _tension)
	var heart_db: float = SILENT_DB if _tension < 0.5 else lerpf(-14.0, -2.0, (_tension - 0.5) * 2.0)
	if _tension_tween:
		_tension_tween.kill()
	_tension_tween = create_tween().set_parallel()
	_tension_tween.tween_property(_drone, "volume_db", drone_db, fade_time)
	_tension_tween.tween_property(_heartbeat, "volume_db", heart_db, fade_time)
	_tension_tween.tween_property(_heartbeat, "pitch_scale", lerpf(1.0, 1.5, _tension), fade_time)
	if _tension <= 0.0:
		_tension_tween.chain().tween_callback(_stop_tension_audio)


## Игрока поймали: затемнение и перезапуск с чекпоинта. Повторные вызовы игнорируются.
func player_caught() -> void:
	if _catching:
		return
	_catching = true
	print("[HorrorDirector] Player caught")
	caught_sequence_started.emit()
	var player: Node = get_tree().get_first_node_in_group("player")
	if player != null:
		player.controls_enabled = false
	_sting.volume_db = SettingsManager.get_sound_volume_offset(STING_STREAM)
	_sting.play()
	await _fade_to(1.0, 0.35)
	await get_tree().create_timer(1.6).timeout
	if not SaveManager.load_checkpoint():
		push_warning("HorrorDirector: no checkpoint to load")
		reset()
	else:
		await SaveManager.game_loaded
	await _fade_to(0.0, 1.0)
	_catching = false


## Сброс при загрузке сохранения: событие прервано, реальность разблокирована, тишина.
func reset() -> void:
	_active_event = &""
	RealityManager.locked = false
	set_tension(0.0, 0.0)


func _fade_to(alpha: float, duration: float) -> void:
	var tween := create_tween()
	tween.tween_property(_fade, "color:a", alpha, duration)
	await tween.finished


func _make_player(stream: AudioStream) -> AudioStreamPlayer:
	var player := AudioStreamPlayer.new()
	player.stream = stream
	player.volume_db = SILENT_DB
	player.bus = &"SFX"
	add_child(player)
	return player


func _stop_tension_audio() -> void:
	if _tension <= 0.0:
		_drone.stop()
		_heartbeat.stop()
