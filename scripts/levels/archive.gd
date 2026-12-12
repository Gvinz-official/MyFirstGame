extends Node3D
## Уровень «Архив памяти» (MEMORY FOUNDATION, под ратушей). Сюжетный порядок событий:
## прибытие -> пропуск и турникет -> «День рождения» (свечи, подарок, открытка) -> код хранилища ->
## серверный зал (скрытность, три капсулы с воспоминаниями о Лине) -> кабинет Анны Вайс (запись) ->
## «Пустая комната» (палата Лины восстанавливается воспоминаниями; под кроватью — её настоящее последнее
## сообщение, ключ к скрытой концовке) -> погоня -> дверь ядра (жертва воспоминанием) -> ядро THE RECALL.

const LINA_ROOM_MEMORIES: Array[StringName] = [&"memory_009", &"memory_010", &"memory_011"]
const ROOM_FLAGS: Array[StringName] = [&"archive_room_coat", &"archive_room_bed", &"archive_room_light"]
const AUTOSAVE_FLAGS: Array[StringName] = [
	&"archive_turnstile_open", &"archive_birthday_done", &"archive_vault_open", &"archive_stealth_done",
	&"archive_anna_heard", &"archive_room_restored", &"archive_chase_done", &"archive_core_open",
]

@export var game_ui: Node
@export var vault_door: Node
@export var office_door: Node
@export var ward_door: Node
@export var ward_exit_door: Node

@export_group("Dialogues")
@export var arrival_dialogue: DialogueData
@export var vault_dialogue: DialogueData
@export var capsules_dialogue: DialogueData
@export var anna_door_dialogue: DialogueData
@export var room_restored_dialogue: DialogueData
@export var final_dialogue: DialogueData

var _ending: bool = false


func _ready() -> void:
	HintManager.set_steps(_hint_steps())
	PuzzleManager.flag_changed.connect(_on_flag_changed)
	MemoryManager.memory_added.connect(_on_memory_added)
	_sync_doors()
	if not PuzzleManager.has_flag(&"archive_arrived"):
		PuzzleManager.set_flag(&"archive_arrived")
		_arrive()


## Двери, открытые сюжетом, после загрузки сохранения сразу не заперты.
func _sync_doors() -> void:
	if PuzzleManager.has_flag(&"archive_vault_open"):
		_unlock(vault_door, false)
	if PuzzleManager.has_flag(&"archive_capsules_done"):
		_unlock(office_door, false)
	if PuzzleManager.has_flag(&"archive_anna_heard"):
		_unlock(ward_door, false)
	if PuzzleManager.has_flag(&"archive_room_restored"):
		_unlock(ward_exit_door, false)


func _on_flag_changed(flag: StringName, value: bool) -> void:
	if not value:
		return
	if flag in AUTOSAVE_FLAGS:
		_autosave.call_deferred()
	match flag:
		&"archive_vault_open":
			_unlock(vault_door, true)
			await _wait(1.0)
			DialogueManager.queue(vault_dialogue)
		&"archive_anna_heard":
			_unlock(ward_door, false)
			await _wait(0.5)
			_after_dialogue(anna_door_dialogue)
		_:
			if flag in ROOM_FLAGS and PuzzleManager.has_all_flags(ROOM_FLAGS) \
					and not PuzzleManager.has_flag(&"archive_room_restored"):
				PuzzleManager.set_flag(&"archive_room_restored")
				_unlock(ward_exit_door, false)
				await _wait(1.2)
				_after_dialogue(room_restored_dialogue)


func _on_memory_added(_memory: MemoryData) -> void:
	if PuzzleManager.has_flag(&"archive_capsules_done"):
		return
	for memory_id in LINA_ROOM_MEMORIES:
		if not MemoryManager.has_memory(memory_id):
			return
	PuzzleManager.set_flag(&"archive_capsules_done")
	_unlock(office_door, false)
	await _wait(1.5)
	_after_dialogue(capsules_dialogue)


func _arrive() -> void:
	await _wait(1.2)
	DialogueManager.queue(arrival_dialogue)
	_autosave.call_deferred()


func _unlock(door: Node, open: bool) -> void:
	if door == null:
		return
	if door.has_method("unlock"):
		door.unlock()
	if open and door.has_method("set_open"):
		door.set_open(true)


## Сюжетная реплика после текущего диалога (не обрывает запись Анны и т.п.).
func _after_dialogue(dialogue: DialogueData) -> void:
	var waited: float = 0.0
	while DialogueManager.is_playing() and waited < 30.0:
		await _wait(0.25)
		waited += 0.25
	DialogueManager.queue(dialogue)


## Вызывается зоной CoreTrigger у ядра.
func finish_demo() -> void:
	if _ending:
		return
	_ending = true
	PuzzleManager.set_flag(&"archive_done")
	PuzzleManager.set_flag(&"demo_finished")
	DialogueManager.play(final_dialogue)
	await _wait(1.0)
	var waited: float = 0.0
	while DialogueManager.is_playing() and waited < 25.0:
		await _wait(0.2)
		waited += 0.2
	await _wait(1.0)
	if game_ui != null and game_ui.has_method("show_demo_end"):
		game_ui.show_demo_end()


func _on_core_trigger_body_entered(body: Node3D) -> void:
	if body.is_in_group("player") and PuzzleManager.has_flag(&"archive_core_open"):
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
		HintStep.make(["archive_pass"], [],
			"Турникет пропускает только сотрудников. Кто-то здесь работал... и оставил пропуск на виду.",
			"Переключитесь в воспоминание (Q): на стойке ресепшена лежит пропуск. Возьмите его."),
		HintStep.make(["archive_turnstile_open"], [],
			"Пропуск у вас. Приложите его к турникету.",
			"Подойдите к считывателю на тумбе турникета и нажмите E."),
		HintStep.make(["archive_birthday_done"], [],
			"Комната отдыха помнит праздник, на который вы не пришли. Для него чего-то не хватает — в трёх комнатах.",
			"",
			{"archive_candles": "В воспоминании в лаборатории записи (первая дверь слева) на пульте лежат свечи.",
			 "archive_gift": "В воспоминании в кабинете Элиаса (вторая дверь слева) на столе лежит подарок.",
			 "archive_card": "В воспоминании в комнате отдыха (третья дверь слева) открытка приколота к доске.",
			 "archive_birthday_done": "В воспоминании подойдите к столу в комнате отдыха и разложите всё на нём (E)."}),
		HintStep.make(["archive_vault_open"], [],
			"Дату её дня рождения вы теперь не забудете. Где-то она нужна как код.",
			"Кодовый замок — у двери в конце коридора справа. Введите код (E)."),
		HintStep.make(["archive_capsules_done"], [],
			"Оно идёт на звук. Обходите битое стекло, прячьтесь под столами и в шкафах, пока оно рядом.",
			"В зале три целые светящиеся капсулы с воспоминаниями о Лине — в восточной части, в центре и у северной стены. Соберите все три."),
		HintStep.make(["archive_anna_heard"], [],
			"Кабинет Анны Вайс — дальняя дверь серверного зала (восточная стена). Её голос ещё здесь.",
			"В кабинете включите катушечный магнитофон на столе (E)."),
		HintStep.make(["archive_room_restored"], [],
			"Пустая комната ждёт того, что вы помните. Три вещи — три воспоминания из капсул.",
			"",
			{"archive_room_bed": "Примените «Колыбельную» к месту у стены, где стояла кровать.",
			 "archive_room_coat": "Примените «Жёлтый дождевик» к крючку у двери.",
			 "archive_room_light": "Примените «Ночник со звёздами» к месту у изголовья."}),
		HintStep.make(["archive_chase_done"], [],
			"Не останавливайтесь. Оно медленнее вас.",
			"Бегите по коридору до двери в конце или спрячьтесь в шкафу в нише стены."),
		HintStep.make(["archive_core_open"], [],
			"Дверь ядра откроется только в обмен на воспоминание.",
			"Коснитесь двери ядра (E) и выберите воспоминание, которое готовы забыть."),
		HintStep.make(["archive_done"], [],
			"Ядро THE RECALL — за дверью.",
			"Подойдите к ядру."),
	]
