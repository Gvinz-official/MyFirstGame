extends AudioStreamPlayer
## Шаги игрока. Звучат каждые stride метров по полу и сообщаются в SoundManager
## (The Hollow запоминает их и потом копирует).
## Каждый шаг — случайный звук из step_streams, без повтора одного и того же подряд.
## Поверхность пола берётся из метаданных "surface" тела под ногами (tile, school, concrete, metal, bridge, stone, grass);
## без метки — дерево (step_streams).

const SURFACE_STREAMS: Dictionary = {
	&"tile": [preload("res://assets/audio/sfx/steps/tile_01.wav"), preload("res://assets/audio/sfx/steps/tile_02.wav"),
		preload("res://assets/audio/sfx/steps/tile_03.wav"), preload("res://assets/audio/sfx/steps/tile_04.wav"),
		preload("res://assets/audio/sfx/steps/tile_05.wav"), preload("res://assets/audio/sfx/steps/tile_06.wav")],
	&"school": [preload("res://assets/audio/sfx/steps/school_01.wav"), preload("res://assets/audio/sfx/steps/school_02.wav"),
		preload("res://assets/audio/sfx/steps/school_03.wav"), preload("res://assets/audio/sfx/steps/school_04.wav"),
		preload("res://assets/audio/sfx/steps/school_05.wav"), preload("res://assets/audio/sfx/steps/school_06.wav")],
	&"concrete": [preload("res://assets/audio/sfx/steps/concrete_01.wav"),
		preload("res://assets/audio/sfx/steps/concrete_02.wav"), preload("res://assets/audio/sfx/steps/concrete_03.wav"),
		preload("res://assets/audio/sfx/steps/concrete_04.wav"), preload("res://assets/audio/sfx/steps/concrete_05.wav"),
		preload("res://assets/audio/sfx/steps/concrete_06.wav")],
	&"metal": [preload("res://assets/audio/sfx/steps/metal_01.wav"), preload("res://assets/audio/sfx/steps/metal_02.wav"),
		preload("res://assets/audio/sfx/steps/metal_03.wav"), preload("res://assets/audio/sfx/steps/metal_04.wav"),
		preload("res://assets/audio/sfx/steps/metal_05.wav"), preload("res://assets/audio/sfx/steps/metal_06.wav")],
	&"stone": [preload("res://assets/audio/sfx/steps/stone_01.wav"), preload("res://assets/audio/sfx/steps/stone_02.wav"), preload("res://assets/audio/sfx/steps/stone_03.wav"),
		preload("res://assets/audio/sfx/steps/stone_04.wav"), preload("res://assets/audio/sfx/steps/stone_05.wav"), preload("res://assets/audio/sfx/steps/stone_06.wav")],
	&"grass": [preload("res://assets/audio/sfx/steps/grass_01.wav"), preload("res://assets/audio/sfx/steps/grass_02.wav"), preload("res://assets/audio/sfx/steps/grass_03.wav"),
		preload("res://assets/audio/sfx/steps/grass_04.wav"), preload("res://assets/audio/sfx/steps/grass_05.wav"), preload("res://assets/audio/sfx/steps/grass_06.wav")],
	&"bridge": [preload("res://assets/audio/sfx/steps/bridge_01.wav"), preload("res://assets/audio/sfx/steps/bridge_02.wav"),
		preload("res://assets/audio/sfx/steps/bridge_03.wav"), preload("res://assets/audio/sfx/steps/bridge_04.wav"),
		preload("res://assets/audio/sfx/steps/bridge_05.wav"), preload("res://assets/audio/sfx/steps/bridge_06.wav")],
}

## Варианты шага. Пусто — используется stream самого плеера.
@export var step_streams: Array[AudioStream] = []
@export var stride: float = 0.75
@export var min_speed: float = 0.6
## Разброс высоты тона и громкости, чтобы шаги не звучали одинаково.
@export var pitch_variation: float = 0.05
@export var volume_variation_db: float = 2.0

var _distance: float = 0.0
var _last_index: int = -1
var _base_volume_db: float = 0.0

@onready var _body: CharacterBody3D = get_parent() as CharacterBody3D


func _ready() -> void:
	_base_volume_db = volume_db


func _physics_process(delta: float) -> void:
	if _body == null or not _body.is_on_floor():
		return
	var horizontal := Vector2(_body.velocity.x, _body.velocity.z)
	if horizontal.length() < min_speed:
		return
	_distance += horizontal.length() * delta
	if _distance >= stride:
		_distance = 0.0
		_step()


func _step() -> void:
	var streams: Array = SURFACE_STREAMS.get(get_surface(), step_streams)
	if not streams.is_empty():
		stream = streams[_pick_index(streams.size())]
	pitch_scale = randf_range(1.0 - pitch_variation, 1.0 + pitch_variation)
	volume_db = _base_volume_db + randf_range(-volume_variation_db, 0.0)
	play()
	SoundManager.report_sound(&"elias_footstep", stream, _body.global_position, _body)


## Метка поверхности пола под игроком (пустая — дерево по умолчанию).
func get_surface() -> StringName:
	for i in _body.get_slide_collision_count():
		var collision: KinematicCollision3D = _body.get_slide_collision(i)
		if collision.get_normal().y > 0.7 and collision.get_collider() != null:
			return StringName(collision.get_collider().get_meta(&"surface", &""))
	return &""


func _pick_index(count: int) -> int:
	if count == 1:
		return 0
	var index: int = randi() % count
	if index == _last_index:
		index = (index + 1) % count
	_last_index = index
	return index
