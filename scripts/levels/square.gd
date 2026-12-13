extends Node3D
## Уровень «Центральная площадь». Сюжетный порядок событий, не привязанных к одной зоне:
## прибытие, автосохранения, ответ города на решённые часы (колокол, ратуша открывается, Смотритель),
## вход в ратушу у её дверей — переход в Архив памяти (scenes/main/archive_game.tscn).

const NEXT_LEVEL_SCENE: String = "res://scenes/main/archive_game.tscn"

const AUTOSAVE_FLAGS: Array[StringName] = [
	&"square_caretaker_met", &"square_minute_hand", &"square_hour_hand", &"square_hands_installed",
	&"square_crowd_done", &"square_clock_solved",
]

@export var game_ui: Node
@export var bell_point: Node3D
@export var door_sound: AudioStream = preload("res://assets/audio/sfx/door_creak.wav")
@export var door_point: Node3D

@export_group("Dialogues")
@export var arrival_dialogue: DialogueData
@export var clock_solved_dialogue: DialogueData
@export var tram_open_dialogue: DialogueData
@export var final_dialogue: DialogueData

var _ending: bool = false
var _said_final: bool = false


func _ready() -> void:
	HintManager.set_steps(_hint_steps())
	PuzzleManager.flag_changed.connect(_on_flag_changed)
	if not PuzzleManager.has_flag(&"square_arrived"):
		PuzzleManager.set_flag(&"square_arrived")
		_arrive()


func _on_flag_changed(flag: StringName, value: bool) -> void:
	if not value:
		return
	if flag in AUTOSAVE_FLAGS:
		_autosave.call_deferred()
	match flag:
		&"square_clock_solved":
			_on_clock_solved()
		&"square_tram_open":
			_after_tram()


func _arrive() -> void:
	await _wait(1.2)
	DialogueManager.queue(arrival_dialogue)
	_autosave.call_deferred()


func _after_tram() -> void:
	await _wait(2.5)
	DialogueManager.queue(tram_open_dialogue)


func _on_clock_solved() -> void:
	await _wait(1.5)
	if door_point != null:
		SoundManager.play_3d(door_sound, door_point.global_position, 2.0, 0.7)
	PuzzleManager.set_flag(&"square_townhall_open")
	await _wait(0.8)
	DialogueManager.queue(clock_solved_dialogue)


## Зона HallTrigger в дверях ратуши: финальная реплика площади, пока Элиас идёт через вестибюль.
func _say_final() -> void:
	if _said_final:
		return
	_said_final = true
	DialogueManager.play(final_dialogue)


## Вызывается зоной ExitTrigger на лестнице вниз: переход в архив идёт на ходу.
func finish_demo() -> void:
	if _ending:
		return
	_ending = true
	PuzzleManager.set_flag(&"square_done")
	if not _said_final:
		_say_final()
		await _wait(1.0)
	var waited: float = 0.0
	while DialogueManager.is_playing() and waited < 15.0:
		await _wait(0.2)
		waited += 0.2
	SaveManager.go_to_scene(NEXT_LEVEL_SCENE)


func _on_hall_trigger_body_entered(body: Node3D) -> void:
	if body.is_in_group("player") and PuzzleManager.has_flag(&"square_townhall_open"):
		_say_final()


func _on_exit_trigger_body_entered(body: Node3D) -> void:
	if body.is_in_group("player") and PuzzleManager.has_flag(&"square_townhall_open"):
		finish_demo()


func _autosave() -> void:
	if HorrorDirector.is_event_active() or _ending:
		return
	SaveManager.save_game()


func _wait(seconds: float) -> void:
	var timer := Timer.new()
	timer.one_shot = true
	add_child(timer)
	timer.start(seconds)
	await timer.timeout
	timer.queue_free()


func _exit_tree() -> void:
	HintManager.clear()


func _hint_steps() -> Array[HintStep]:
	return [
		HintStep.make(["square_caretaker_met"], [],
			"Под фонарём у фонтана кто-то стоит. Он смотрит на вас.",
			"Подойдите к человеку в тёмном пальто у фонтана и поговорите с ним (E)."),
		HintStep.make(["square_minute_hand"], [],
			"Минутная стрелка там, где огонь застыл и не гаснет. Огню нужна вода, а вода в этом городе замёрзла... не везде.",
			"",
			{"square_bucket": "В кафе «Ласточка» (восточная сторона площади) у стойки стоит ведро — оно есть в настоящем.",
			 "square_bucket_full": "Переключитесь в воспоминание (Q): там фонтан не замёрз. Наберите в нём воды.",
			 "square_fire_out": "В воспоминании киоск у западной стены горит застывшим огнём. Залейте его водой.",
			 "square_minute_hand": "Минутная стрелка лежит на прилавке киоска (в воспоминании)."}),
		HintStep.make([], ["memory_006"],
			"Трамвай не открыть своими воспоминаниями. Кто-то другой ехал на нём... Посмотрите на скамейки в воспоминании.",
			"В воспоминании на скамейке у остановки сидит мальчик с зелёным рюкзаком. Возьмите воспоминание рядом с ним."),
		HintStep.make(["square_hour_hand"], [],
			"Чужое воспоминание тоже может открыть дверь.",
			"",
			{"square_tram_open": "Подойдите к дверям трамвая и примените воспоминание мальчика (E у пульта).",
			 "square_hour_hand": "Часовая стрелка лежит в салоне трамвая."}),
		HintStep.make(["square_hands_installed"], [],
			"Обе стрелки у вас. Им место на башне.",
			"Механизм часов — в нише у подножия башни ратуши (северная сторона). Установите стрелки (E)."),
		HintStep.make(["square_clock_solved"], [],
			"Во сколько вы должны были прийти? Это время повторяется по всему городу.",
			"Отводите часовую стрелку назад, пока часы не покажут 4 (16:00 — последний трамвай, «Папа приедет в 4»), и подождите."),
		HintStep.make(["square_done"], [],
			"Ратуша открылась.",
			"Войдите в двери ратуши."),
	]
