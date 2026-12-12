extends StaticBody3D
## Смотритель — мужчина в тёмном пальто, часть сознания Элиаса, которая помнит правду.
## Стоит в одной из «станций» (дочерние Marker3D узла stations) и говорит загадками.
## Станция выбирается по флагам прогресса: последняя, у которой стоит required_flag (метаданные маркера).
## Переходит на новую станцию, только когда игрок на него не смотрит.
## При первом приближении к станции заговаривает сам (greet), потом — по E (talk).

@export var stations: Node3D
@export var greet_distance: float = 4.0
@export var met_flag: StringName = &"square_caretaker_met"
@export var appear_sound: AudioStream

var _station: Marker3D
var _greeted: Dictionary = {}  # имя станции -> true
var _player: Node3D

@onready var _notifier: VisibleOnScreenNotifier3D = $OnScreen


func _ready() -> void:
	PuzzleManager.flag_changed.connect(func(_f: StringName, _v: bool) -> void: _relocate(false))
	_relocate(true)


func get_interaction_prompt() -> String:
	return "Говорить со Смотрителем"


func interact(_interactor: Node) -> void:
	if _station == null:
		return
	# Не перебивать уже звучащую реплику (иначе приветствие обрывается).
	if DialogueManager.is_playing():
		return
	PuzzleManager.set_flag(met_flag)
	# Если игрок заговорил раньше, чем Смотритель успел поздороваться, —
	# сначала приветствие, иначе оно потеряется навсегда.
	var key: String = "talk" if _greeted.has(_station.name) else "greet"
	_greeted[_station.name] = true
	DialogueManager.play(_station.get_meta(key) as DialogueData)


func _physics_process(delta: float) -> void:
	if _player == null:
		_player = get_tree().get_first_node_in_group("player") as Node3D
		return
	if not visible:
		return
	# Поворачивается к игроку медленно, всем телом.
	var to := _player.global_position - global_position
	to.y = 0.0
	if to.length() > 0.1:
		var target: float = atan2(to.x, to.z)
		rotation.y = rotate_toward(rotation.y, target, delta * 1.2)
	if _station != null and not _greeted.has(_station.name) and to.length() < greet_distance \
			and not DialogueManager.is_playing():
		_greeted[_station.name] = true
		PuzzleManager.set_flag(met_flag)
		DialogueManager.play(_station.get_meta("greet") as DialogueData)


func _relocate(force: bool) -> void:
	var best: Marker3D = _pick_station()
	if best == _station:
		return
	if best == null:
		visible = false
		process_mode = Node.PROCESS_MODE_DISABLED
		return
	if not force and _notifier.is_on_screen():
		# Не исчезать на глазах: попробовать снова чуть позже.
		get_tree().create_timer(1.0).timeout.connect(_relocate.bind(false))
		return
	_station = best
	global_position = best.global_position
	rotation.y = best.rotation.y
	visible = true
	process_mode = Node.PROCESS_MODE_INHERIT
	if not force and appear_sound != null:
		SoundManager.play_3d(appear_sound, global_position + Vector3.UP, -12.0)


func _pick_station() -> Marker3D:
	## Последняя по порядку станция, у которой есть required_flag и ещё нет until_flag.
	var best: Marker3D = null
	if stations == null:
		return null
	for child in stations.get_children():
		var marker := child as Marker3D
		if marker == null:
			continue
		var need: StringName = marker.get_meta("required_flag", &"")
		var gone: StringName = marker.get_meta("until_flag", &"")
		if (need == &"" or PuzzleManager.has_flag(need)) and (gone == &"" or not PuzzleManager.has_flag(gone)):
			best = marker
	return best
