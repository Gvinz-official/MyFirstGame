extends Node
## Autoload. Общие звуковые события.
## play_3d() проигрывает звук в точке мира; report_sound() сообщает «миру», что звук прозвучал —
## на это реагируют слушатели (например, The Hollow запоминает услышанные звуки, чтобы копировать их).

signal sound_reported(tag: StringName, stream: AudioStream, position: Vector3, source: Node)

const REALITY_SHIFT: AudioStream = preload("res://assets/audio/sfx/reality_shift.wav")
const MEMORY_PICKUP: AudioStream = preload("res://assets/audio/sfx/memory_pickup.wav")
const MEMORY_SACRIFICE: AudioStream = preload("res://assets/audio/sfx/memory_sacrifice.wav")
const JOURNAL_OPEN: AudioStream = preload("res://assets/audio/sfx/journal_open.wav")
## После смены сцены (загрузка, переход) события восстановления состояния не озвучиваются.
const SCENE_QUIET_TIME: float = 0.6

var _quiet: bool = false
var _quiet_timer: SceneTreeTimer


func _ready() -> void:
	get_tree().scene_changed.connect(_on_scene_changed)
	RealityManager.reality_changed.connect(func(_s: RealityManager.State) -> void: play_ui(REALITY_SHIFT, -4.0))
	MemoryManager.memory_added.connect(func(_m: MemoryData) -> void: play_ui(MEMORY_PICKUP, -3.0))
	MemoryManager.memory_spent.connect(_on_memory_spent)


## Звук без позиции (интерфейс, переходы). Играет и на паузе (журнал, меню).
func play_ui(stream: AudioStream, volume_db: float = 0.0, bus: StringName = &"SFX") -> AudioStreamPlayer:
	if stream == null or _quiet:
		return null
	var player := AudioStreamPlayer.new()
	player.stream = stream
	player.volume_db = volume_db
	player.bus = bus
	player.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(player)
	player.finished.connect(player.queue_free)
	var lifetime := Timer.new()
	lifetime.one_shot = true
	lifetime.process_mode = Node.PROCESS_MODE_ALWAYS
	lifetime.timeout.connect(player.queue_free)
	player.add_child(lifetime)
	lifetime.start(stream.get_length() + 0.25)
	player.play()
	return player


func _on_scene_changed() -> void:
	_quiet = true
	# Игровое время (а не системные часы): окно одинаково и в игре, и в тестах с --fixed-fps.
	_quiet_timer = get_tree().create_timer(SCENE_QUIET_TIME, true)
	var timer := _quiet_timer
	timer.timeout.connect(func() -> void:
		if timer == _quiet_timer:
			_quiet = false)


func _on_memory_spent(_memory: MemoryData, how: StringName) -> void:
	if how == &"sacrificed":
		play_ui(MEMORY_SACRIFICE, -2.0)


## Одноразовый позиционный звук. Узел живёт в текущей сцене и удаляется после проигрывания.
func play_3d(stream: AudioStream, position: Vector3, volume_db: float = 0.0, pitch: float = 1.0, bus: StringName = &"SFX") -> AudioStreamPlayer3D:
	var scene: Node = get_tree().current_scene
	if stream == null or scene == null:
		return null
	var player := AudioStreamPlayer3D.new()
	player.stream = stream
	player.volume_db = volume_db
	player.pitch_scale = pitch
	player.bus = bus
	player.unit_size = 4.0
	player.max_distance = 30.0
	scene.add_child(player)
	player.global_position = position
	player.finished.connect(player.queue_free)
	# Страховка: удалить по длине звука, даже если finished не придёт (например, без аудиоустройства).
	var lifetime := Timer.new()
	lifetime.one_shot = true
	lifetime.timeout.connect(player.queue_free)
	player.add_child(lifetime)
	lifetime.start(stream.get_length() / maxf(pitch, 0.01) + 0.25)
	player.play()
	return player


func report_sound(tag: StringName, stream: AudioStream, position: Vector3, source: Node) -> void:
	sound_reported.emit(tag, stream, position, source)
