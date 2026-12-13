extends Node3D
## Уровень «Школа». Сюжетный порядок событий, не привязанных к одной зоне:
## прибытие и автосохранение, дверь в западное крыло открывается сама, когда найдены оба следа Лины,
## искажение после ложного воспоминания, финальный голос Лины (зависит от того, чем пожертвовал игрок)
## и переход на Центральную площадь через двор.

const AUTOSAVE_FLAGS: Array[StringName] = [
	&"school_trace_name_tag", &"school_trace_drawing", &"school_wing_open", &"school_following_done",
	&"school_name_restored", &"school_archive_open",
]
const TRACE_FLAGS: Array[StringName] = [&"school_trace_name_tag", &"school_trace_drawing"]
const NEXT_LEVEL_SCENE: String = "res://scenes/main/square_game.tscn"

@export var game_ui: Node
@export var wing_door: Node
## Дверь из архива во двор: открывается, когда взята записка Анны (final_memory_id).
@export var exit_door: Node
@export var final_memory_id: StringName = &"memory_005"
## Источник звука музыкальной шкатулки: в REALITY ведёт к рисунку Лины в классе 1А.
@export var music_point: Node3D
@export var music_sound: AudioStream = preload("res://assets/audio/sfx/music_box.wav")
@export var distortion_lights: Array[Light3D] = []
@export var flicker_sound: AudioStream = preload("res://assets/audio/sfx/flicker_buzz.wav")

@export_group("Dialogues")
@export var arrival_dialogue: DialogueData
@export var traces_found_dialogue: DialogueData
@export var wing_open_dialogue: DialogueData
@export var distortion_dialogue: DialogueData
@export var name_restored_dialogue: DialogueData
@export var exit_open_dialogue: DialogueData
@export var final_default_dialogue: DialogueData
@export var final_music_box_dialogue: DialogueData
@export var final_drawing_dialogue: DialogueData

var _ending: bool = false
var _said_goodbye: bool = false
var _music_player: AudioStreamPlayer3D


func _ready() -> void:
	HintManager.set_steps(_hint_steps())
	PuzzleManager.flag_changed.connect(_on_flag_changed)
	MemoryManager.memory_added.connect(_on_memory_added)
	if not PuzzleManager.has_flag(&"school_arrived"):
		PuzzleManager.set_flag(&"school_arrived")
		_arrive()
	if PuzzleManager.has_all_flags(TRACE_FLAGS) and wing_door != null:
		wing_door.unlock()
	if MemoryManager.has_memory(final_memory_id) and exit_door != null:
		exit_door.unlock()
	_update_music()
	RealityManager.reality_changed.connect(func(_state: RealityManager.State) -> void: _update_music())


func _on_flag_changed(flag: StringName, value: bool) -> void:
	if not value:
		return
	if flag in AUTOSAVE_FLAGS:
		_autosave.call_deferred()
	if flag in TRACE_FLAGS:
		_update_music()
		if PuzzleManager.has_all_flags(TRACE_FLAGS):
			_open_wing()
	match flag:
		&"school_name_restored":
			_after_name_restored()


func _on_memory_added(memory: MemoryData) -> void:
	if memory.memory_id != final_memory_id or exit_door == null:
		return
	_autosave.call_deferred()
	await _wait(3.0)
	exit_door.unlock()
	exit_door.set_open(true)
	DialogueManager.queue(exit_open_dialogue)


## Вызывает журнал класса (memory_receptacle) при ложном воспоминании: мир на миг «переписывается».
func on_false_memory(_memory: MemoryData) -> void:
	PuzzleManager.set_flag(&"school_false_memory_seen")
	if music_point != null:
		SoundManager.play_3d(flicker_sound, music_point.global_position, -4.0)
	var energy: Dictionary = {}
	for light in distortion_lights:
		energy[light] = light.light_energy
	for i in 10:
		for light in distortion_lights:
			light.light_energy = energy[light] * randf_range(0.0, 1.4)
		await _wait(0.07)
	for light in distortion_lights:
		light.light_energy = energy[light]
	await _wait(0.6)
	DialogueManager.queue(distortion_dialogue)


## Зона YardTrigger у двери во двор: Элиас вышел — последняя реплика звучит, пока он идёт к воротам.
func _say_goodbye() -> void:
	if _said_goodbye:
		return
	_said_goodbye = true
	DialogueManager.play(_final_dialogue())


## Вызывается зоной ExitTrigger у открытых ворот двора: переход идёт на ходу, без остановки.
func finish_demo() -> void:
	if _ending:
		return
	_ending = true
	PuzzleManager.set_flag(&"school_done")
	if not _said_goodbye:
		_say_goodbye()
	# Переход сразу, на ходу: реплика доигрывает уже на площади.
	SaveManager.go_to_scene(NEXT_LEVEL_SCENE)


func _on_yard_trigger_body_entered(body: Node3D) -> void:
	if body.is_in_group("player"):
		_say_goodbye()


func _on_exit_trigger_body_entered(body: Node3D) -> void:
	if body.is_in_group("player"):
		finish_demo()


func _final_dialogue() -> DialogueData:
	if PuzzleManager.has_flag(&"sacrificed_memory_002"):
		return final_music_box_dialogue
	if PuzzleManager.has_flag(&"sacrificed_memory_001"):
		return final_drawing_dialogue
	return final_default_dialogue


func _arrive() -> void:
	await _wait(1.0)
	SoundManager.play_ui(preload("res://assets/audio/sfx/school_bell.wav"), -10.0, &"Ambience")
	DialogueManager.queue(arrival_dialogue)
	_autosave.call_deferred()


func _open_wing() -> void:
	if wing_door == null or PuzzleManager.has_flag(&"school_wing_open"):
		return
	DialogueManager.queue(traces_found_dialogue)
	await _wait(4.0)
	wing_door.unlock()
	wing_door.set_open(true)
	PuzzleManager.set_flag(&"school_wing_open")
	await _wait(1.2)
	DialogueManager.queue(wing_open_dialogue)


func _after_name_restored() -> void:
	await _wait(1.5)
	DialogueManager.queue(name_restored_dialogue)


## Шкатулка играет только в REALITY и пока рисунок не найден: звук ведёт игрока к нему.
func _update_music() -> void:
	if music_point == null:
		return
	var should_play: bool = not RealityManager.is_memory() and not PuzzleManager.has_flag(&"school_trace_drawing")
	if should_play and _music_player == null:
		_music_player = AudioStreamPlayer3D.new()
		_music_player.stream = music_sound
		_music_player.bus = &"SFX"
		_music_player.unit_size = 3.0
		_music_player.max_distance = 22.0
		_music_player.volume_db = -4.0
		music_point.add_child(_music_player)
		_music_player.finished.connect(_on_music_finished)
		_music_player.play()
	elif not should_play and _music_player != null:
		_music_player.queue_free()
		_music_player = null


func _on_music_finished() -> void:
	if _music_player == null:
		return
	await _wait(2.5)
	if _music_player != null:
		_music_player.play()


## Дождаться, пока договорят (не дольше max_wait секунд).
func _wait_dialogue_end(max_wait: float = 15.0) -> void:
	var waited: float = 0.0
	while DialogueManager.is_playing() and waited < max_wait:
		await _wait(0.2)
		waited += 0.2


func _autosave() -> void:
	if HorrorDirector.is_event_active() or _ending:
		return
	SaveManager.save_game()


## Пауза через дочерний Timer: при перезагрузке сцены корутина не продолжится на удалённом узле.
func _wait(seconds: float) -> void:
	var timer := Timer.new()
	timer.one_shot = true
	add_child(timer)
	timer.start(seconds)
	await timer.timeout
	timer.queue_free()


func _exit_tree() -> void:
	HintManager.clear()


## Шаги для подсказки «Я застрял» (HintManager): намёк, затем прямая подсказка.
func _hint_steps() -> Array[HintStep]:
	return [
		HintStep.make(["school_trace_name_tag", "school_trace_drawing"], [],
			"Школа забыла Лину. Ищите её следы: там, где дети оставляли вещи, и там, где играет музыка.",
			"",
			{"school_trace_name_tag": "Бирка с именем Лины лежит на полу в гардеробе холла (в настоящем).",
			 "school_trace_drawing": "В настоящем слышна музыкальная шкатулка — идите на звук в класс 1А. Рисунок Лины у шкафа."}),
		HintStep.make([], ["memory_003"],
			"Дверь старого крыла открыта. В классе 2 «Б» не все воспоминания — её.",
			"Нажмите {toggle_reality}: в прошлом в классе 2 «Б» у окна стоит парта Лины. Воспоминание лежит на ней."),
		HintStep.make(["school_following_done"], [],
			"Учительская — в конце старого крыла.",
			"Идите по коридору старого крыла до конца, к учительской. Не возвращайтесь назад."),
		HintStep.make(["school_name_restored"], [],
			"Классный журнал помнит не всех. Может, ему нужно ваше воспоминание.",
			"Откройте классный журнал на столе в учительской и выберите «Парта у окна». Чужое воспоминание не подойдёт."),
		HintStep.make(["school_archive_open"], [],
			"Стекло у двери архива чего-то ждёт.",
			"Коснитесь светящегося стекла у двери архива ({interact}) и отдайте одно из своих настоящих воспоминаний."),
		HintStep.make([], [String(final_memory_id)],
			"В архиве кто-то оставил записку.",
			"Возьмите записку на столе в архиве."),
		HintStep.make(["school_done"], [],
			"Пора уходить отсюда.",
			"Дверь во двор в архиве теперь открыта. Выйдите через неё."),
	]

