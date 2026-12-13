extends Node3D
## Уровень «Квартира» (Vertical Slice). Сюжетный порядок событий, которые не привязаны к одной зоне:
## вступление и подсказки, шаги в коридоре после ключа, открытая входная дверь после The First Visitor,
## автосохранение на важных шагах и переход в школу с лестничной площадки.
## Остальное (головоломки, аномалии в зонах, хоррор-сцена) живёт в своих узлах уровня.

const NEXT_LEVEL_SCENE: String = "res://scenes/main/school_game.tscn"
const AUTOSAVE_FLAGS: Array[StringName] = [
	&"photo_restored", &"lina_key", &"lina_room_door_unlocked", &"first_visitor_done", &"front_door_unlocked",
]

@export var game_ui: Node
@export var front_door: Node
## Маркеры, по которым «проходят» невидимые шаги в коридоре (по порядку).
@export var corridor_steps: Node3D
@export var step_sound: AudioStream

@export_group("Dialogues")
@export var intro_dialogue: DialogueData
@export var footsteps_dialogue: DialogueData
@export var front_door_open_dialogue: DialogueData
@export var leave_dialogue: DialogueData

@export_group("Timing")
@export var footsteps_delay: float = 5.0
@export var front_door_delay: float = 5.0

var _ending: bool = false
var _left: bool = false


func _ready() -> void:
	HintManager.set_steps(_hint_steps())
	PuzzleManager.flag_changed.connect(_on_flag_changed)
	MemoryManager.memory_added.connect(_on_memory_added)
	if not PuzzleManager.has_flag(&"apt_intro_done"):
		_play_intro()
	elif PuzzleManager.has_flag(&"lina_key") and not PuzzleManager.has_flag(&"apt_footsteps_done"):
		_play_corridor_footsteps()
	if PuzzleManager.has_flag(&"first_visitor_done") and not PuzzleManager.has_flag(&"front_door_unlocked"):
		_open_front_door()


func _on_flag_changed(flag: StringName, value: bool) -> void:
	if not value:
		return
	if flag in AUTOSAVE_FLAGS:
		_autosave.call_deferred()
	match flag:
		&"lina_key":
			_play_corridor_footsteps()
		&"first_visitor_done":
			_open_front_door()


func _on_memory_added(memory: MemoryData) -> void:
	if memory.memory_id == &"memory_001" and not PuzzleManager.has_flag(&"hint_reality"):
		PuzzleManager.set_flag(&"hint_reality")
		await _wait(2.5)
		DialogueManager.show_hint("{toggle_reality} — вспомнить: увидеть квартиру такой, какой она была. Ещё раз — вернуться", 7.0)
	if memory.memory_id == &"memory_001":
		_autosave.call_deferred()


## Зона LeaveTrigger на площадке: Элиас вышел из квартиры — последняя реплика, пока он идёт к лестнице.
func _say_leave() -> void:
	if _left:
		return
	_left = true
	DialogueManager.play(leave_dialogue)


## Вызывается зоной EndTrigger на марше вниз: Элиас спускается — переход в школу идёт на ходу.
func finish_demo() -> void:
	if _ending:
		return
	_ending = true
	PuzzleManager.set_flag(&"apartment_done")
	if not _left:
		_say_leave()
		await _wait(1.5)
	var waited: float = 0.0
	while DialogueManager.is_playing() and waited < 6.0:
		await _wait(0.2)
		waited += 0.2
	SaveManager.go_to_scene(NEXT_LEVEL_SCENE)


func _on_leave_trigger_body_entered(body: Node3D) -> void:
	# На площадку можно выйти только через открытую входную дверь.
	if body.is_in_group("player"):
		_say_leave()


func _on_end_trigger_body_entered(body: Node3D) -> void:
	if body.is_in_group("player"):
		finish_demo()


func _play_intro() -> void:
	PuzzleManager.set_flag(&"apt_intro_done")
	await _wait(1.2)
	DialogueManager.play(intro_dialogue)
	DialogueManager.show_hint("Мышь — осмотреться, {move_forward}{move_left}{move_back}{move_right} — идти", 6.0)
	await _wait(7.0)
	DialogueManager.show_hint("{toggle_flashlight} — фонарик", 6.0)


## После ключа: кто-то проходит по коридору шагами Элиаса. Никого не видно.
func _play_corridor_footsteps() -> void:
	if PuzzleManager.has_flag(&"apt_footsteps_done") or corridor_steps == null:
		return
	PuzzleManager.set_flag(&"apt_footsteps_done")
	await _wait(footsteps_delay)
	for marker in corridor_steps.get_children():
		if marker is Node3D:
			SoundManager.play_3d(step_sound, (marker as Node3D).global_position, 2.0, randf_range(0.85, 0.92))
			await _wait(0.68)
	await _wait(0.8)
	DialogueManager.play(footsteps_dialogue)


## После The First Visitor входная дверь сама отпирается и открывается.
func _open_front_door() -> void:
	if front_door == null:
		return
	await _wait(front_door_delay)
	if HorrorDirector.is_event_active():
		return
	front_door.unlock()
	front_door.set_open(true)
	await _wait(1.0)
	DialogueManager.play(front_door_open_dialogue)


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
		HintStep.make([], ["memory_001"],
			"Голос по радио звучал из гостиной. Осмотрите её внимательнее.",
			"Рисунок Лины лежит на журнальном столике в гостиной. Подойдите и нажмите {interact}."),
		HintStep.make(["photo_restored"], [],
			"Семейная фотография над диваном порвана. Обрывки разбросаны по квартире — и не все в настоящем.",
			"Соберите обрывки и вставьте их в рамку над диваном.",
			{"photo_piece_c": "Первый обрывок — на полу спальни, у шкафа (настоящее).",
			 "photo_piece_a": "Обрывок на кухне — на полу у стола (настоящее).",
			 "photo_piece_b": "Последний обрывок есть только в прошлом: нажмите {toggle_reality} и осмотрите раковину в ванной.",
			 "photo_restored": "Все обрывки у вас. Вставьте их в рамку над диваном в гостиной."}),
		HintStep.make(["lina_key"], [],
			"Собранная фотография подсказывает, где искать. В прошлом некоторые вещи ещё целы.",
			"Нажмите {toggle_reality}: на кухонной полке у окна стоит целая кошка-копилка. Ключ внутри."),
		HintStep.make(["first_visitor_done"], [],
			"Ключ от комнаты, в которую я давно не заходил.",
			"Откройте ключом дверь комнаты Лины в коридоре. Если стало страшно — шкаф в её комнате можно использовать как укрытие ({interact})."),
		HintStep.make(["apartment_done"], [],
			"В квартире стало тихо. Кажется, что-то открылось.",
			"Входная дверь в конце коридора больше не заперта. Выйдите на лестничную площадку."),
	]

