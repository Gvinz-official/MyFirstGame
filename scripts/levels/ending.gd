extends Node3D
## Финал: внутри THE RECALL. Путь по парящим островам из воспоминаний (квартира, школа, площадь):
## у каждого фрагмента Элиас вспоминает часть правды, и появляется следующий мост.
## Мосты: первый — только в воспоминании, второй — только в настоящем, дальше — когда правда вспомнена.
## На последнем острове — комната Лины (MEMORY) и капсула Элиаса с пультом ядра (REALITY).
## Выбор (с подтверждением):
##   A — LET GO: отключить ядро;
##   B — STAY: остаться с Линой;
##   C — THE LAST MEMORY: отключить ядро, сохранив «Последнее сообщение» (memory_012 не отдано).

const LAST_MESSAGE: StringName = &"memory_012"
const TRUTH_FLAGS: Array[StringName] = [&"ending_truth_home", &"ending_truth_school", &"ending_truth_clock"]
## Ниже этой высоты игрок падает в пустоту: возврат на последний остров.
const FALL_Y: float = -7.0

@export var game_ui: Node
@export var hollow: Node3D
@export var lina_choice: Node
@export var console_choice: Node
## Острова: Marker3D (точка возврата) с metadata/radius.
@export var islands: Node3D
## Свет, который гаснет при отключении ядра (A, C).
@export var core_lights: Array[Light3D] = []
## Ночник Лины: в концовке C остаётся гореть.
@export var night_light: Light3D

@export_group("Dialogues")
@export var arrival_dialogue: DialogueData
@export var fall_dialogue: DialogueData
@export var truths_dialogue: DialogueData
@export var hollow_dialogue: DialogueData
@export var ending_a_dialogue: DialogueData
@export var ending_b_dialogue: DialogueData
@export var ending_c_dialogue: DialogueData

var _last_safe: Vector3 = Vector3.ZERO
var _falling: bool = false
var _ending: bool = false
var _hollow_seen: bool = false


func _ready() -> void:
	HintManager.set_steps(_hint_steps())
	PuzzleManager.flag_changed.connect(_on_flag_changed)
	for choice_node in [lina_choice, console_choice]:
		if choice_node != null:
			choice_node.chosen.connect(_on_chosen)
	var first := _island(0)
	if first != null:
		_last_safe = first.global_position
	if not PuzzleManager.has_flag(&"ending_arrived"):
		PuzzleManager.set_flag(&"ending_arrived")
		if RealityManager.current_state != RealityManager.State.REALITY:
			RealityManager.set_state(RealityManager.State.REALITY)
		_arrive()


func _arrive() -> void:
	await _wait(1.2)
	DialogueManager.queue(arrival_dialogue)
	_autosave.call_deferred()


func _physics_process(_delta: float) -> void:
	var player := _player()
	if player == null or _ending:
		return
	if player.global_position.y < FALL_Y:
		_respawn(player)
		return
	if not player.is_on_floor():
		return
	# Последний остров, на котором игрок стоял, — точка возврата.
	for k in _island_count():
		var marker := _island(k)
		var r: float = float(marker.get_meta("radius", 4.0))
		var d := Vector2(player.global_position.x - marker.global_position.x,
			player.global_position.z - marker.global_position.z).length()
		if d < r - 0.5:
			_last_safe = marker.global_position
			if k == _island_count() - 1 and not _hollow_seen and PuzzleManager.has_all_flags(TRUTH_FLAGS):
				_hollow_seen = true
				_hollow_scene()
			break


func _respawn(player: Node3D) -> void:
	if _falling:
		return
	_falling = true
	await HorrorDirector._fade_to(1.0, 0.4)
	player.global_position = _last_safe + Vector3(0, 0.1, 0)
	player.velocity = Vector3.ZERO
	await _wait(0.3)
	await HorrorDirector._fade_to(0.0, 0.8)
	DialogueManager.play(fall_dialogue)
	_falling = false


func _on_flag_changed(flag: StringName, value: bool) -> void:
	if not value:
		return
	if flag in TRUTH_FLAGS:
		_autosave.call_deferred()
		if PuzzleManager.has_all_flags(TRUTH_FLAGS) and not PuzzleManager.has_flag(&"ending_truths_done"):
			PuzzleManager.set_flag(&"ending_truths_done")
			await _wait(1.0)
			_after_dialogue(truths_dialogue)


## Последний остров: The Hollow стоит у края — и исчезает, как только Элиас перестаёт бежать от правды.
func _hollow_scene() -> void:
	if hollow == null:
		return
	var player := _player()
	if player != null:
		hollow.face_toward(player.global_position)
	await hollow.manifest()
	hollow.mimic(&"lina_voice", null)
	await _wait(3.5)
	_after_dialogue(hollow_dialogue)
	await _wait(5.0)
	hollow.vanish()


func _on_chosen(choice: StringName) -> void:
	if _ending:
		return
	_ending = true
	for choice_node in [lina_choice, console_choice]:
		if choice_node != null:
			choice_node.lock()
	var player := _player()
	if player != null:
		player.controls_enabled = false
	DialogueManager.stop()
	match choice:
		&"stay":
			await _ending_stay()
		_:
			if MemoryManager.is_available(LAST_MESSAGE):
				await _ending_last_memory()
			else:
				await _ending_let_go()


## A — LET GO: ядро гаснет, мир THE RECALL рассыпается, Элиас просыпается в настоящем.
func _ending_let_go() -> void:
	PuzzleManager.set_flag(&"ending_a")
	RealityManager.locked = false
	RealityManager.set_state(RealityManager.State.REALITY)
	RealityManager.locked = true
	await _dim_core(false)
	await _play_and_wait(ending_a_dialogue)
	_finish("«Прощай, Лина. Я помню тебя. Этого достаточно».", "Концовка A — Отпустить",
		"Элиас отключил THE RECALL и вернулся в мир, где её больше нет.")


## B — STAY: Элиас остаётся в воспоминании; свет теплеет, а его собственные воспоминания гаснут.
func _ending_stay() -> void:
	PuzzleManager.set_flag(&"ending_b")
	RealityManager.locked = false
	RealityManager.set_state(RealityManager.State.MEMORY)
	RealityManager.locked = true
	for memory in MemoryManager.get_available():
		if memory.memory_id != LAST_MESSAGE:
			MemoryManager.spend(memory.memory_id, &"forgotten")
	await _play_and_wait(ending_b_dialogue)
	_finish("«Пап, а как тебя зовут?»", "Концовка B — Остаться",
		"Он остался с ней. С каждым днём он помнил о себе всё меньше.")


## C — THE LAST MEMORY: ядро гаснет, но её настоящий голос остаётся с ним.
func _ending_last_memory() -> void:
	PuzzleManager.set_flag(&"ending_c")
	RealityManager.locked = false
	RealityManager.set_state(RealityManager.State.REALITY)
	RealityManager.locked = true
	await _dim_core(true)
	await _play_and_wait(ending_c_dialogue)
	_finish("«Пап, не грусти. Ты всё равно живи. И включай мне звёзды».", "Концовка C — Последнее воспоминание",
		"Элиас отключил THE RECALL. Одно настоящее воспоминание он оставил себе.")


func _dim_core(keep_night_light: bool) -> void:
	SoundManager.play_ui(SoundManager.MEMORY_SACRIFICE, -2.0)
	for light in core_lights:
		if light == null:
			continue
		light.set_script(null)  # мерцание и смена реальности больше не управляют светом
		var tween := create_tween()
		tween.tween_property(light, "light_energy", 0.0, 2.5)
		await _wait(0.25)
	if night_light != null:
		night_light.set_script(null)
		var t := create_tween()
		t.tween_property(night_light, "light_energy", 1.6 if keep_night_light else 0.0, 2.0)
	await _wait(2.5)


func _finish(line: String, title: String, sub: String) -> void:
	PuzzleManager.set_flag(&"game_finished")
	PuzzleManager.set_flag(&"demo_finished")
	var found := RegEx.create_from_string("Концовка ([ABC])").search(title)
	SaveManager.mark_game_finished(found.get_string(1) if found else "")
	if game_ui != null and game_ui.has_method("show_ending"):
		game_ui.show_ending(line, title, sub)
	elif game_ui != null and game_ui.has_method("show_demo_end"):
		game_ui.show_demo_end()


func _play_and_wait(dialogue: DialogueData) -> void:
	DialogueManager.play(dialogue)
	await _wait(0.5)
	var waited: float = 0.0
	while DialogueManager.is_playing() and waited < 60.0:
		await _wait(0.2)
		waited += 0.2
	await _wait(1.0)


func _after_dialogue(dialogue: DialogueData) -> void:
	var waited: float = 0.0
	while DialogueManager.is_playing() and waited < 30.0:
		await _wait(0.25)
		waited += 0.25
	DialogueManager.queue(dialogue)


func _island_count() -> int:
	return islands.get_child_count() if islands != null else 0


func _island(k: int) -> Node3D:
	if islands == null or k >= islands.get_child_count():
		return null
	return islands.get_child(k) as Node3D


func _player() -> CharacterBody3D:
	return get_tree().get_first_node_in_group("player") as CharacterBody3D


func _autosave() -> void:
	if _ending or _falling:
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
		HintStep.make(["ending_truth_home"], [],
			"Мост к первому острову есть только в одном из миров.",
			"Переключитесь в воспоминание (Q), перейдите мост и осмотрите обрывок фотографии на острове."),
		HintStep.make(["ending_truth_school"], [],
			"Следующий мост помнит настоящее, а не прошлое.",
			"Вернитесь в настоящее (Q), перейдите мост ко второму острову и осмотрите фото класса."),
		HintStep.make(["ending_truth_clock"], [],
			"Третий мост появился. Часы на последнем фрагменте показывают время, которое вы не хотите помнить.",
			"Перейдите на остров с часами и осмотрите циферблат (E)."),
		HintStep.make(["game_finished"], [],
			"Последний остров. Комната Лины — в воспоминании, капсула и пульт ядра — в настоящем. Решать вам.",
			"Остаться: в воспоминании подойдите к Лине и дважды нажмите E. Отпустить: в настоящем дважды нажмите E у пульта ядра."),
	]
