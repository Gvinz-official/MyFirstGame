extends CanvasLayer
## Корень интерфейса уровня. Единственный владелец паузы и режима курсора:
## нет открытого меню — игра идёт, курсор захвачен; меню открыто — пауза, курсор свободен.

enum Menu { NONE, PAUSE, JOURNAL, END, SACRIFICE }

const MAIN_MENU_SCENE: String = "res://scenes/main/main_menu.tscn"

## Игрок, чьи подсказки взаимодействия показывает HUD.
@export var player: Node

var _menu: Menu = Menu.NONE

@onready var _hud: Control = $HUD
@onready var _pause_menu: Control = $PauseMenu
@onready var _journal: Control = $MemoryJournal
@onready var _end_screen: Control = $DemoEndScreen
@onready var _sacrifice: Control = $SacrificePanel


func _ready() -> void:
	_hud.bind_player(player)
	_pause_menu.resume_requested.connect(_set_menu.bind(Menu.NONE))
	_journal.close_requested.connect(_set_menu.bind(Menu.NONE))
	_end_screen.main_menu_requested.connect(_on_end_main_menu)
	_sacrifice.close_requested.connect(_set_menu.bind(Menu.NONE))
	add_to_group("game_ui")
	_set_menu(Menu.NONE)


## _input, а не _unhandled_input: Tab иначе перехватывается GUI как переход фокуса.
func _input(event: InputEvent) -> void:
	if _menu == Menu.END:
		return  # Финальная карточка: Esc и Tab не работают, только кнопка.
	if event.is_action_pressed("pause"):
		if _menu == Menu.PAUSE and _pause_menu.handle_back():
			pass  # Esc закрыл только панель настроек.
		elif _menu == Menu.SACRIFICE:
			_set_menu(Menu.NONE)  # Esc — отказаться от жертвы.
		else:
			_set_menu(Menu.PAUSE if _menu == Menu.NONE else Menu.NONE)
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("hint"):
		if _menu == Menu.NONE:
			HintManager.request_hint()
			get_viewport().set_input_as_handled()
	elif event.is_action_pressed("open_journal"):
		if _menu == Menu.NONE:
			_set_menu(Menu.JOURNAL)
		elif _menu == Menu.JOURNAL:
			_set_menu(Menu.NONE)
		get_viewport().set_input_as_handled()
	elif event is InputEventMouseButton and event.pressed and _menu == Menu.NONE \
			and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		# Окно потеряло захват мыши без меню (например, после Alt+Tab): клик возвращает его.
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		get_viewport().set_input_as_handled()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and _menu == Menu.NONE and not _end_screen.visible:
		_set_menu(Menu.PAUSE)


## Memory Sacrifice: панель выбора воспоминания для point (sacrifice_point.gd).
func open_sacrifice(point: Node) -> void:
	_set_menu(Menu.SACRIFICE)
	_sacrifice.open(point)


## Концовка игры: та же карточка, свои тексты, затем картина «Спасибо за игру».
func show_ending(line: String, title: String, sub: String) -> void:
	_end_screen.set_texts(line, title, sub)
	show_demo_end()


## Показать финальную карточку демо (вызывает уровень в конце).
func show_demo_end() -> void:
	_set_menu(Menu.END)
	_end_screen.play()


func _on_end_main_menu() -> void:
	SaveManager.go_to_scene(MAIN_MENU_SCENE)


func is_menu_open() -> bool:
	return _menu != Menu.NONE


func _set_menu(menu: Menu) -> void:
	if _menu == Menu.PAUSE and menu != Menu.PAUSE:
		SettingsManager.save_settings()
	_menu = menu
	_pause_menu.visible = menu == Menu.PAUSE
	_journal.visible = menu == Menu.JOURNAL
	_hud.visible = menu == Menu.NONE
	_end_screen.visible = menu == Menu.END
	_sacrifice.visible = menu == Menu.SACRIFICE
	if menu == Menu.JOURNAL:
		_journal.refresh()
		SoundManager.play_ui(SoundManager.JOURNAL_OPEN, -6.0)
	get_tree().paused = menu != Menu.NONE
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if menu == Menu.NONE else Input.MOUSE_MODE_VISIBLE
