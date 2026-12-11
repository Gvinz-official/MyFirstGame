extends Node
## Фоновый звук уровня для REALITY и MEMORY с плавной сменой при переключении реальности.
## Во время хоррор-событий эмбиент приглушается, чтобы не мешать гулу и шагам The Hollow.

@export var reality_stream: AudioStream
@export var memory_stream: AudioStream
@export var volume_db: float = -8.0
@export var fade_time: float = 1.2
## На сколько приглушить во время события HorrorDirector.
@export var event_duck_db: float = -14.0
@export var bus: StringName = &"Ambience"

const SILENT_DB: float = -60.0

var _reality_player: AudioStreamPlayer
var _memory_player: AudioStreamPlayer
var _tween: Tween


func _ready() -> void:
	_reality_player = _make_player(reality_stream)
	_memory_player = _make_player(memory_stream)
	RealityManager.reality_changed.connect(_on_reality_changed)
	HorrorDirector.event_started.connect(_on_event_changed)
	HorrorDirector.event_finished.connect(_on_event_changed)
	_apply(0.0)


func _make_player(stream: AudioStream) -> AudioStreamPlayer:
	var player := AudioStreamPlayer.new()
	player.stream = stream
	player.bus = bus
	player.volume_db = SILENT_DB
	add_child(player)
	if stream != null:
		player.play()
	return player


func _on_reality_changed(_state: RealityManager.State) -> void:
	_apply(fade_time)


func _on_event_changed(_event_id: StringName) -> void:
	_apply(fade_time * 2.0)


func _apply(duration: float) -> void:
	var target_db: float = volume_db + (event_duck_db if HorrorDirector.is_event_active() else 0.0)
	var memory: bool = RealityManager.is_memory()
	var reality_db: float = SILENT_DB if memory else target_db
	var memory_db: float = target_db if memory else SILENT_DB
	if _tween:
		_tween.kill()
	if duration <= 0.0:
		_reality_player.volume_db = reality_db
		_memory_player.volume_db = memory_db
		return
	_tween = create_tween().set_parallel()
	_tween.tween_property(_reality_player, "volume_db", reality_db, duration)
	_tween.tween_property(_memory_player, "volume_db", memory_db, duration)


func _exit_tree() -> void:
	# Остановить потоки явно: иначе при выходе из игры аудиосервер держит их до самого конца.
	if _reality_player != null:
		_reality_player.stop()
	if _memory_player != null:
		_memory_player.stop()
