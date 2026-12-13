extends Node
## Autoload. Сохранение и загрузка одного слота в user://savegame.json.
## Каждая система сама отдаёт и принимает свои данные (get_save_data / apply_save_data).
## Загрузка перезагружает сцену уровня; объекты уровня при старте сами сверяются с менеджерами.
## load_game() возвращает результат сразу; игрок ставится на место после смены сцены.

signal game_saved
signal game_loaded

const SAVE_PATH: String = "user://savegame.json"
## Автоматический чекпоинт перед хоррор-событиями; используется при поимке игрока.
const CHECKPOINT_PATH: String = "user://checkpoint.json"
const SAVE_VERSION: int = 1
## Прогресс между прохождениями (не зависит от слота): пройдена ли игра и какие концовки открыты.
## Открывает выбор главы в главном меню.
const PROGRESS_PATH: String = "user://progress.cfg"
## Главы для выбора: название и сцена-обёртка.
const CHAPTERS: Array[Dictionary] = [
	{"title": "Глава 1. Квартира", "scene": "res://scenes/main/game.tscn"},
	{"title": "Глава 2. Школа", "scene": "res://scenes/main/school_game.tscn"},
	{"title": "Глава 3. Центральная площадь", "scene": "res://scenes/main/square_game.tscn"},
	{"title": "Глава 4. Архив памяти", "scene": "res://scenes/main/archive_game.tscn"},
	{"title": "Глава 5. Финал", "scene": "res://scenes/main/ending_game.tscn"},
]


## Новая игра: сбрасывает прогресс всех систем и загружает сцену уровня с начала.
func new_game(scene_path: String) -> bool:
	return go_to_scene(scene_path, func() -> void:
		RealityManager.locked = false
		RealityManager.set_state(RealityManager.State.REALITY)
		MemoryManager.apply_save_data({})
		PuzzleManager.apply_save_data({}))


## Переход на другую сцену (меню, уровень) без загрузки сохранения.
## Смена идёт через SceneTransition (затемнение, карточка локации, фоновая загрузка);
## before_change выполняется в полной темноте, до смены сцены.
func go_to_scene(scene_path: String, before_change: Callable = Callable()) -> bool:
	if not ResourceLoader.exists(scene_path):
		push_warning("SaveManager: scene not found: %s" % scene_path)
		return false
	if not SceneTransition.is_seamless(scene_path):
		DialogueManager.stop()
	SceneTransition.change_scene(scene_path, func() -> void:
		HorrorDirector.reset()
		if before_change.is_valid():
			before_change.call())
	return true


func has_save() -> bool:
	return FileAccess.file_exists(SAVE_PATH)


## Можно ли продолжить: слот есть и в нём не пройденная до конца игра. После финала
## «Продолжить» не возвращает в последнюю главу — для повторной игры есть «Главы».
func has_continue() -> bool:
	if not has_save():
		return false
	var file := FileAccess.open(SAVE_PATH, FileAccess.READ)
	if file == null:
		return false
	var data: Variant = JSON.parse_string(file.get_as_text())
	if not data is Dictionary:
		return true
	var puzzles: Variant = (data as Dictionary).get("puzzles", {})
	if puzzles is Dictionary and (puzzles as Dictionary).get("flags", []) is Array:
		return not ((puzzles as Dictionary)["flags"] as Array).has("game_finished")
	return true


func save_checkpoint() -> bool:
	return save_game(CHECKPOINT_PATH)


func load_checkpoint() -> bool:
	return load_game(CHECKPOINT_PATH)


func save_game(path: String = SAVE_PATH) -> bool:
	var scene: Node = get_tree().current_scene
	var player: Node = get_tree().get_first_node_in_group("player")
	if scene == null or scene.scene_file_path.is_empty() or player == null:
		push_warning("SaveManager: nothing to save (no current scene or player)")
		return false
	var data: Dictionary = {
		"version": SAVE_VERSION,
		"scene": scene.scene_file_path,
		"player": player.get_save_data(),
		"reality": RealityManager.get_save_data(),
		"memories": MemoryManager.get_save_data(),
		"puzzles": PuzzleManager.get_save_data(),
	}
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		push_warning("SaveManager: cannot write save (%s)" % error_string(FileAccess.get_open_error()))
		return false
	file.store_string(JSON.stringify(data, "\t"))
	file.close()
	print("[SaveManager] Saved to %s" % path)
	if path == SAVE_PATH:
		game_saved.emit()
	return true


func load_game(path: String = SAVE_PATH) -> bool:
	if not FileAccess.file_exists(path):
		return false
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not parsed is Dictionary:
		push_warning("SaveManager: save file is corrupted")
		return false
	var data: Dictionary = parsed
	if int(data.get("version", 0)) != SAVE_VERSION:
		push_warning("SaveManager: unsupported save version %s" % data.get("version"))
		return false
	var scene_path: String = str(data.get("scene", ""))
	if not ResourceLoader.exists(scene_path):
		push_warning("SaveManager: saved scene not found: %s" % scene_path)
		return false

	if not go_to_scene(scene_path, func() -> void:
			RealityManager.apply_save_data(data.get("reality", {}))
			MemoryManager.apply_save_data(data.get("memories", {}))
			PuzzleManager.apply_save_data(data.get("puzzles", {}))):
		return false
	_finish_load(data.get("player", {}), path)
	return true


## Вторая половина загрузки: ждёт новую сцену и ставит игрока на сохранённое место.
## Корутина живёт в Autoload, поэтому не прерывается удалением старой сцены.
func _finish_load(player_data: Dictionary, path: String) -> void:
	await get_tree().scene_changed
	var player: Node = get_tree().get_first_node_in_group("player")
	if player != null:
		player.apply_save_data(player_data)
	print("[SaveManager] Loaded %s" % path)
	game_loaded.emit()


## Отметить прохождение игры и увиденную концовку ("A", "B" или "C").
func mark_game_finished(ending: String) -> void:
	var config := ConfigFile.new()
	config.load(PROGRESS_PATH)
	config.set_value("progress", "finished", true)
	if not ending.is_empty():
		config.set_value("endings", ending, true)
	config.save(PROGRESS_PATH)


func is_game_finished() -> bool:
	var config := ConfigFile.new()
	return config.load(PROGRESS_PATH) == OK and bool(config.get_value("progress", "finished", false))


func get_seen_endings() -> Array[String]:
	var result: Array[String] = []
	var config := ConfigFile.new()
	if config.load(PROGRESS_PATH) == OK:
		for ending in ["A", "B", "C"]:
			if bool(config.get_value("endings", ending, false)):
				result.append(ending)
	return result
