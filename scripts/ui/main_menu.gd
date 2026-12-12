extends Control
## Главное меню: продолжить, новая игра, настройки, авторы, выход.
## Тестовая комната доступна только в отладочных сборках (для разработки).

const GAME_SCENE: String = "res://scenes/main/game.tscn"
const TEST_ROOM_SCENE: String = "res://scenes/main/main.tscn"
## Медленное «дыхание» фона: масштаб и период одного цикла, секунды.
const BACKGROUND_ZOOM: float = 1.045
const BACKGROUND_ZOOM_TIME: float = 28.0
const MUSIC_FADE_IN: float = 2.5

var _confirm_new_game: bool = false

@onready var _menu: Control = %Menu
@onready var _background: TextureRect = %BackgroundImage
@onready var _continue_button: Button = %ContinueButton
@onready var _new_game_button: Button = %NewGameButton
@onready var _settings_button: Button = %SettingsButton
@onready var _credits_button: Button = %CreditsButton
@onready var _test_room_button: Button = %TestRoomButton
@onready var _quit_button: Button = %QuitButton
@onready var _status: Label = %StatusLabel
@onready var _settings_panel: Control = %SettingsPanel
@onready var _credits_panel: Control = %CreditsPanel
@onready var _credits_back: Button = %CreditsBackButton
@onready var _music: AudioStreamPlayer = %Music


func _ready() -> void:
	get_tree().paused = false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_continue_button.pressed.connect(_on_continue_pressed)
	_new_game_button.pressed.connect(_on_new_game_pressed)
	_settings_button.pressed.connect(_show.bind(_settings_panel))
	_credits_button.pressed.connect(_show.bind(_credits_panel))
	_test_room_button.pressed.connect(_on_test_room_pressed)
	_quit_button.pressed.connect(_on_quit_pressed)
	_settings_panel.back_requested.connect(_show.bind(_menu))
	_credits_back.pressed.connect(_show.bind(_menu))
	_continue_button.disabled = not SaveManager.has_save()
	_continue_button.visible = not _continue_button.disabled
	_test_room_button.visible = OS.is_debug_build()
	# Наведение мышью = фокус: подсвечена всегда ровно одна кнопка, и мышью, и с клавиатуры.
	for button in [_continue_button, _new_game_button, _settings_button, _credits_button,
			_quit_button, _test_room_button, _credits_back]:
		button.mouse_entered.connect(button.grab_focus)
	_background.resized.connect(_update_background_pivot)
	_update_background_pivot()
	_start_background_motion()
	_start_music()
	_show(_menu)


func _unhandled_input(event: InputEvent) -> void:
	if _credits_panel.visible and event.is_action_pressed(&"ui_cancel"):
		get_viewport().set_input_as_handled()
		_show(_menu)


func _on_continue_pressed() -> void:
	if not SaveManager.load_game():
		_status.text = "Не удалось загрузить сохранение"


func _on_new_game_pressed() -> void:
	# Если сохранение есть, первое нажатие только предупреждает: новая игра его перезапишет.
	if SaveManager.has_save() and not _confirm_new_game:
		_confirm_new_game = true
		_new_game_button.text = "Начать заново?"
		_status.text = "Сохранение будет перезаписано. Нажмите ещё раз."
		return
	SaveManager.new_game(GAME_SCENE)


func _on_test_room_pressed() -> void:
	SaveManager.new_game(TEST_ROOM_SCENE)


func _on_quit_pressed() -> void:
	SettingsManager.save_settings()
	get_tree().quit()


func _show(panel: Control) -> void:
	_menu.visible = panel == _menu
	_settings_panel.visible = panel == _settings_panel
	_credits_panel.visible = panel == _credits_panel
	if panel == _menu:
		(_continue_button if _continue_button.visible else _new_game_button).grab_focus()
	elif panel == _credits_panel:
		_credits_back.grab_focus()


## Музыка меню: бесшовная петля, плавно появляется.
func _start_music() -> void:
	if _music.stream is AudioStreamOggVorbis:
		(_music.stream as AudioStreamOggVorbis).loop = true
	_music.play()
	create_tween().tween_property(_music, "volume_db", 0.0, MUSIC_FADE_IN).set_trans(Tween.TRANS_SINE)


func _update_background_pivot() -> void:
	_background.pivot_offset = _background.size * 0.5


func _start_background_motion() -> void:
	var tween: Tween = create_tween().set_loops()
	tween.tween_property(_background, "scale", Vector2.ONE * BACKGROUND_ZOOM, BACKGROUND_ZOOM_TIME * 0.5) \
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_property(_background, "scale", Vector2.ONE, BACKGROUND_ZOOM_TIME * 0.5) \
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
