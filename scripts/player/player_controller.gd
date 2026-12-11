extends CharacterBody3D
## Игрок от первого лица: движение, прыжок, обзор мышью, фонарик и луч взаимодействия.
## Логика конкретных объектов живёт в самих объектах (метод interact()).

@export_group("Movement")
@export var walk_speed: float = 3.5
@export var acceleration: float = 12.0
@export var jump_velocity: float = 4.2

@export_group("Look")
## Радиан на пиксель движения мыши.
@export var mouse_sensitivity: float = 0.0025
@export_range(10.0, 89.0) var max_pitch_degrees: float = 85.0

@onready var _head: Node3D = $Head
@onready var _interaction_ray: RayCast3D = $Head/Camera3D/InteractionRay
@onready var _flashlight: SpotLight3D = $Head/Camera3D/Flashlight


func _ready() -> void:
	_interaction_ray.add_exception(self)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _unhandled_input(event: InputEvent) -> void:
	var captured: bool = Input.mouse_mode == Input.MOUSE_MODE_CAPTURED

	if event is InputEventMouseMotion and captured:
		var motion := event as InputEventMouseMotion
		rotate_y(-motion.relative.x * mouse_sensitivity)
		_head.rotate_x(-motion.relative.y * mouse_sensitivity)
		var limit: float = deg_to_rad(max_pitch_degrees)
		_head.rotation.x = clampf(_head.rotation.x, -limit, limit)
	elif event is InputEventMouseButton and event.pressed and not captured:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("release_cursor"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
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


func _try_interact() -> void:
	if not _interaction_ray.is_colliding():
		return
	var target: Object = _interaction_ray.get_collider()
	if target != null and target.has_method("interact"):
		target.interact(self)
