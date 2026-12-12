extends CollisionObject3D
## «The Clock»: механизм башенных часов. Все часы города стоят на 03:17.
## 1) Нужны обе стрелки (hour_flag, minute_flag) — их ставят в механизм, и часы снова показывают 03:17.
## 2) Каждое нажатие E отводит часовую стрелку на час назад (минутная — на 12): время идёт вспять.
## 3) Если стрелку оставить в покое на settle_time секунд, колокол бьёт столько раз, сколько показывают часы.
##    На target_hour (16:00 — «Папа приедет в 4») головоломка решена: ставится solved_flag.

signal hour_settled(hour: int)
signal solved

@export var prompt: String = "Часовой механизм"
@export var hour_flag: StringName = &"square_hour_hand"
@export var minute_flag: StringName = &"square_minute_hand"
@export var installed_flag: StringName = &"square_hands_installed"
@export var solved_flag: StringName = &"square_clock_solved"
@export var target_hour: int = 4
@export var settle_time: float = 2.0
## Стрелки на циферблате башни (ось вращения — их локальная Z, «12» — локальная +Y).
@export var hour_hand: Node3D
@export var minute_hand: Node3D
## Откуда звучит колокол.
@export var bell_point: Node3D
@export var bell_sound: AudioStream
@export var turn_sound: AudioStream
## Шестерни механизма (вращаются вокруг локальной Z). Метаданные "speed" — во сколько раз и в какую
## сторону шестерня крутится относительно большой (знак — направление, по модулю — отношение радиусов).
@export var gears: Array[Node3D] = []
## Маятник (качается вокруг локальной Z): идёт, пока часы снова ходят.
@export var pendulum: Node3D

@export_group("Dialogues")
@export var no_hands_dialogue: DialogueData
@export var one_hand_dialogue: DialogueData
@export var installed_dialogue: DialogueData
@export var wrong_hour_dialogue: DialogueData
@export var solved_dialogue: DialogueData
@export var after_dialogue: DialogueData

## Время на циферблате в часах, без переноса через 12: так стрелки всегда крутятся назад, а не «коротким путём».
var _t: float = 3.0 + 17.0 / 60.0
var _idle: float = -1.0
var _tolling: bool = false
var _wrong_said: bool = false
var _swing_t: float = 0.0
var _tick_acc: float = 0.0


func _ready() -> void:
	if PuzzleManager.has_flag(solved_flag):
		_t = float(target_hour)
	_apply_hands(true)


func get_interaction_prompt() -> String:
	if PuzzleManager.has_flag(solved_flag):
		return prompt
	if not PuzzleManager.has_flag(installed_flag) and _has_both():
		return "Установить стрелки"
	if PuzzleManager.has_flag(installed_flag):
		return "Отвести стрелку на час назад"
	return prompt


func interact(_interactor: Node) -> void:
	if PuzzleManager.has_flag(solved_flag):
		DialogueManager.play(after_dialogue)
		return
	if not PuzzleManager.has_flag(installed_flag):
		if _has_both():
			PuzzleManager.set_flag(installed_flag)
			_apply_hands(true)
			_turn_gears(TAU / 10.0, 0.9)
			_play(turn_sound)
			DialogueManager.play(installed_dialogue)
		elif PuzzleManager.has_flag(hour_flag) or PuzzleManager.has_flag(minute_flag):
			DialogueManager.play(one_hand_dialogue)
		else:
			DialogueManager.play(no_hands_dialogue)
		return
	if _tolling:
		return
	# Час назад; минутная стрелка встаёт на 12 (с 03:17 — сразу на 02:00).
	_t = floor(_t) - 1.0 if _t - floor(_t) > 0.001 else _t - 1.0
	_play(turn_sound)
	_turn_gears(-TAU / 6.0, 0.6)
	_apply_hands(false)
	_idle = 0.0


func current_hour() -> int:
	return posmod(int(round(_t)) - 1, 12) + 1


func _process(delta: float) -> void:
	_animate_running(delta)
	if _idle < 0.0 or _tolling:
		return
	_idle += delta
	if _idle >= settle_time:
		_idle = -1.0
		_toll(current_hour())


func _toll(hour: int) -> void:
	_tolling = true
	hour_settled.emit(hour)
	for i in hour:
		if bell_sound != null and bell_point != null:
			SoundManager.play_3d(bell_sound, bell_point.global_position, 4.0, 1.0, &"Ambience")
		await _wait(1.1 if hour <= 6 else 0.7)
	_tolling = false
	if hour == target_hour:
		PuzzleManager.set_flag(solved_flag)
		DialogueManager.queue(solved_dialogue)
		solved.emit()
	elif not _wrong_said:
		_wrong_said = true
		DialogueManager.queue(wrong_hour_dialogue)


func _has_both() -> bool:
	return PuzzleManager.has_flag(hour_flag) and PuzzleManager.has_flag(minute_flag)


func _apply_hands(instant: bool) -> void:
	var shown: bool = PuzzleManager.has_flag(installed_flag) or PuzzleManager.has_flag(solved_flag)
	for hand in [hour_hand, minute_hand]:
		if hand != null:
			hand.visible = shown
	if not shown:
		return
	var hour_angle: float = -_t / 12.0 * TAU
	var minute_angle: float = -_t * TAU
	if instant:
		hour_hand.rotation.z = hour_angle
		minute_hand.rotation.z = minute_angle
	else:
		var tw := create_tween().set_parallel(true).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		tw.tween_property(hour_hand, "rotation:z", hour_angle, 0.6)
		tw.tween_property(minute_hand, "rotation:z", minute_angle, 0.6)


func _play(stream: AudioStream) -> void:
	if stream != null:
		SoundManager.play_3d(stream, global_position, -2.0)


func _wait(seconds: float) -> void:
	var timer := Timer.new()
	timer.one_shot = true
	add_child(timer)
	timer.start(seconds)
	await timer.timeout
	timer.queue_free()


## Поворот всех шестерён «в зацеплении»: большая — на angle, остальные — по своему отношению.
func _turn_gears(angle: float, duration: float) -> void:
	if gears.is_empty():
		return
	var tw := create_tween().set_parallel(true).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	for gear in gears:
		if gear != null:
			var speed: float = float(gear.get_meta("speed", 1.0))
			tw.tween_property(gear, "rotation:z", gear.rotation.z + angle * speed, duration)


## Когда часы снова идут: маятник качается, шестерни делают шаг на каждый «тик».
func _animate_running(delta: float) -> void:
	if not PuzzleManager.has_flag(solved_flag):
		return
	_swing_t += delta
	if pendulum != null:
		pendulum.rotation.z = sin(_swing_t * TAU / 1.6) * 0.22
	_tick_acc += delta
	if _tick_acc >= 0.8:
		_tick_acc = 0.0
		_turn_gears(-TAU / 60.0, 0.12)
