extends CharacterBody3D
## Игрок от первого лица: движение, прыжок, обзор мышью, фонарик и луч взаимодействия.
## Логика конкретных объектов живёт в самих объектах (методы interact() и get_interaction_prompt()).
## Курсором и паузой управляет GameUI, а не игрок.

## Текст подсказки для объекта под прицелом; пустая строка, если взаимодействовать не с чем.
signal interaction_prompt_changed(prompt: String)

@export_group("Movement")
@export var walk_speed: float = 3.5
@export var acceleration: float = 12.0
@export var jump_velocity: float = 4.2

@export_group("Look")
## Радиан на пиксель движения мыши при множителе чувствительности 1.0.
@export var base_mouse_sensitivity: float = 0.0025
@export_range(10.0, 89.0) var max_pitch_degrees: float = 85.0

var _current_prompt: String = ""

@onready var _head: Node3D = $Head
@onready var _interaction_ray: RayCast3D = $Head/Camera3D/InteractionRay
@onready var _flashlight: SpotLight3D = $Head/Camera3D/Flashlight


func _ready() -> void:
	_interaction_ray.add_exception(self)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			_look(event as InputEventMouseMotion)
	elif event.is_action_pressed("toggle_flashlight"):
		_flashlight.visible = not _flashlight.visible
	elif event.is_action_pressed("interact"):
		_try_interact()


func _physics_process(delta: float) -> void:
	if not is_on_floor():
		velocity += get_gravity() * delta
	elif Input.is_action_just_pressed("jump"):
		velocity.y = jump_velocity

	var input_dir: Vector2 = Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var direction: Vector3 = (transform.basis * Vector3(input_dir.x, 0.0, input_dir.y)).normalized()
	var target: Vector3 = direction * walk_speed
	var weight: float = clampf(acceleration * delta, 0.0, 1.0)
	velocity.x = lerpf(velocity.x, target.x, weight)
	velocity.z = lerpf(velocity.z, target.z, weight)

	move_and_slide()
	_update_interaction_prompt()


func _look(motion: InputEventMouseMotion) -> void:
	var sensitivity: float = base_mouse_sensitivity * SettingsManager.mouse_sensitivity
	rotate_y(-motion.relative.x * sensitivity)
	# Наклон считаем числом и ограничиваем до применения: резкий рывок мыши не перевернёт камеру.
	var limit: float = deg_to_rad(max_pitch_degrees)
	_head.rotation.x = clampf(_head.rotation.x - motion.relative.y * sensitivity, -limit, limit)


func _get_interaction_target() -> Object:
	if not _interaction_ray.is_colliding():
		return null
	var target: Object = _interaction_ray.get_collider()
	if target != null and target.has_method("interact"):
		return target
	return null


func _update_interaction_prompt() -> void:
	var prompt: String = ""
	var target: Object = _get_interaction_target()
	if target != null:
		prompt = target.get_interaction_prompt() if target.has_method("get_interaction_prompt") else "Взаимодействовать"
	if prompt != _current_prompt:
		_current_prompt = prompt
		interaction_prompt_changed.emit(prompt)


func get_save_data() -> Dictionary:
	return {
		"position": [global_position.x, global_position.y, global_position.z],
		"yaw": rotation.y,
		"pitch": _head.rotation.x,
		"flashlight": _flashlight.visible,
	}


func apply_save_data(data: Dictionary) -> void:
	var pos: Array = data.get("position", [])
	if pos.size() == 3:
		global_position = Vector3(float(pos[0]), float(pos[1]), float(pos[2]))
	rotation.y = float(data.get("yaw", rotation.y))
	_head.rotation.x = float(data.get("pitch", _head.rotation.x))
	_flashlight.visible = bool(data.get("flashlight", false))
	velocity = Vector3.ZERO


func _try_interact() -> void:
	var target: Object = _get_interaction_target()
	if target != null:
		target.interact(self)
