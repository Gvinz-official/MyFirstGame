extends CharacterBody3D
## Игрок от первого лица: движение, прыжок, обзор мышью, фонарик и луч взаимодействия.
## Логика конкретных объектов живёт в самих объектах (методы interact() и get_interaction_prompt()).
## Курсором и паузой управляет GameUI, а не игрок.
## Может прятаться в укрытиях (HidingSpot): тело выключается, камера стоит внутри укрытия.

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
## Насколько можно повернуть голову влево/вправо, сидя в укрытии.
@export_range(10.0, 90.0) var hiding_yaw_limit_degrees: float = 50.0

## Приближение при осмотре: FOV сужается, пока Элиас рассматривает предмет.
@export_group("Examine zoom")
@export_range(0.4, 1.0) var examine_zoom: float = 0.68
@export var examine_zoom_time: float = 0.45

const EXAMINABLE_SCRIPT: Script = preload("res://scripts/interactables/examinable.gd")

## false — игрок не двигается и не взаимодействует (постановочные моменты, затемнение).
var controls_enabled: bool = true

var _current_prompt: String = ""
var _hiding_spot: Node3D
var _hiding_yaw: float = 0.0
var _base_fov: float = 75.0
var _zoom_tween: Tween
var _zooming: bool = false
var _zoom_origin: Vector3

@onready var _head: Node3D = $Head
@onready var _interaction_ray: RayCast3D = $Head/Camera3D/InteractionRay
@onready var _flashlight: SpotLight3D = $Head/Camera3D/Flashlight
@onready var _collision: CollisionShape3D = $CollisionShape3D
@onready var _camera: Camera3D = $Head/Camera3D


func _ready() -> void:
	_interaction_ray.add_exception(self)
	_base_fov = _camera.fov
	DialogueManager.dialogue_finished.connect(func(_d: DialogueData) -> void: _end_examine_zoom())
	RealityManager.reality_changed.connect(func(_s: RealityManager.State) -> void: _unstick_after_shift())


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			_look(event as InputEventMouseMotion)
	elif event.is_action_pressed("toggle_flashlight"):
		_flashlight.visible = not _flashlight.visible
	elif event.is_action_pressed("interact") and controls_enabled:
		if is_hidden():
			exit_hiding()
		else:
			_try_interact()


func _physics_process(delta: float) -> void:
	if _zooming and global_position.distance_to(_zoom_origin) > 0.6:
		_end_examine_zoom()
	if is_hidden():
		velocity = Vector3.ZERO
		_update_interaction_prompt()
		return

	if not is_on_floor():
		velocity += get_gravity() * delta
	elif Input.is_action_just_pressed("jump") and controls_enabled:
		velocity.y = jump_velocity

	var input_dir: Vector2 = Vector2.ZERO
	if controls_enabled:
		input_dir = Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var direction: Vector3 = (transform.basis * Vector3(input_dir.x, 0.0, input_dir.y)).normalized()
	var target: Vector3 = direction * walk_speed
	var weight: float = clampf(acceleration * delta, 0.0, 1.0)
	velocity.x = lerpf(velocity.x, target.x, weight)
	velocity.z = lerpf(velocity.z, target.z, weight)

	move_and_slide()
	_update_interaction_prompt()


func _look(motion: InputEventMouseMotion) -> void:
	var sensitivity: float = base_mouse_sensitivity * SettingsManager.mouse_sensitivity
	if is_hidden():
		var yaw_limit: float = deg_to_rad(hiding_yaw_limit_degrees)
		var offset: float = wrapf(rotation.y - motion.relative.x * sensitivity - _hiding_yaw, -PI, PI)
		rotation.y = _hiding_yaw + clampf(offset, -yaw_limit, yaw_limit)
	else:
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
	var target: Object = null if is_hidden() else _get_interaction_target()
	_set_highlight(target as Node)
	if is_hidden():
		prompt = "Выйти из укрытия"
	elif target != null:
		prompt = target.get_interaction_prompt() if target.has_method("get_interaction_prompt") else "Взаимодействовать"
	if prompt != _current_prompt:
		_current_prompt = prompt
		interaction_prompt_changed.emit(prompt)


## Спрятаться: тело выключается, камера переносится в точку обзора укрытия.
func enter_hiding(spot: Node3D) -> void:
	if is_hidden() or spot == null:
		return
	_hiding_spot = spot
	var view: Node3D = spot.get_view_point()
	_collision.set_deferred("disabled", true)
	velocity = Vector3.ZERO
	global_position = view.global_position - Vector3(0, _head.position.y, 0)
	rotation.y = view.global_rotation.y
	_hiding_yaw = rotation.y
	_head.rotation.x = 0.0
	spot.on_player_entered(self)


func exit_hiding() -> void:
	if not is_hidden():
		return
	var spot: Node3D = _hiding_spot
	_hiding_spot = null
	global_position = spot.get_exit_position()
	_collision.set_deferred("disabled", false)
	spot.on_player_exited(self)


func is_hidden() -> bool:
	return _hiding_spot != null


func get_save_data() -> Dictionary:
	# Сохраняясь в укрытии, записываем точку выхода, чтобы после загрузки не оказаться внутри шкафа.
	var pos: Vector3 = _hiding_spot.get_exit_position() if is_hidden() else global_position
	return {
		"position": [pos.x, pos.y, pos.z],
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
		# После interact(): новая реплика уже запущена, а «конец» прежней не сбросит приближение.
		if target.get_script() == EXAMINABLE_SCRIPT and DialogueManager.is_playing():
			_start_examine_zoom()


func _start_examine_zoom() -> void:
	_zooming = true
	_zoom_origin = global_position
	_tween_fov(_base_fov * examine_zoom, examine_zoom_time)


func _end_examine_zoom() -> void:
	if not _zooming:
		return
	_zooming = false
	_tween_fov(_base_fov, examine_zoom_time * 1.2)


func _tween_fov(target_fov: float, duration: float) -> void:
	if _zoom_tween:
		_zoom_tween.kill()
	_zoom_tween = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_zoom_tween.tween_property(_camera, "fov", target_fov, duration)


# --- Контур предмета под прицелом ---------------------------------------------------------------
const OUTLINE_SHADER: Shader = preload("res://assets/materials/interact_outline.gdshader")
var _outline_material: ShaderMaterial
var _highlighted: Node
var _outlined: Array[GeometryInstance3D] = []


func _set_highlight(target: Node) -> void:
	if target == _highlighted and (target == null or is_instance_valid(target)):
		return
	for g in _outlined:
		if is_instance_valid(g) and g.material_overlay == _outline_material:
			g.material_overlay = null
	_outlined.clear()
	_highlighted = target
	if target == null or not SettingsManager.interact_outline:
		return
	if _outline_material == null:
		_outline_material = ShaderMaterial.new()
		_outline_material.shader = OUTLINE_SHADER
	for g in target.find_children("*", "GeometryInstance3D", true, false):
		var gi := g as GeometryInstance3D
		# Только видимые меши и без своего наложения; подписи (Label3D) и частицы не обводим.
		if gi is MeshInstance3D and gi.is_visible_in_tree() and gi.material_overlay == null:
			gi.material_overlay = _outline_material
			_outlined.append(gi)


## Защита от застревания при смене реальности: если там, где стоит игрок, появилось препятствие
## (коробка, мебель или фигура, которые есть только в одной реальности), игрока мягко выносит
## на ближайшее свободное место рядом — по эту же сторону стен.
func _unstick_after_shift() -> void:
	for i in 3:
		if not is_inside_tree():
			return
		await get_tree().physics_frame
	if not is_inside_tree() or _collision.disabled or is_hidden():
		return
	var space := get_world_3d().direct_space_state
	var shape := CapsuleShape3D.new()
	shape.radius = 0.33
	shape.height = 1.7
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.collision_mask = collision_mask
	q.exclude = [get_rid()]
	var lift := Vector3(0, 0.92, 0)
	q.transform = Transform3D(Basis(), global_position + lift)
	var hits := space.intersect_shape(q, 8)
	if hits.is_empty():
		return
	var trapped: Array[RID] = [get_rid()]
	for h in hits:
		trapped.append(h.rid)
	var origin := global_position
	for step in range(1, 13):
		var r := step * 0.25
		for k in 16:
			var a := TAU * k / 16.0
			var cand := origin + Vector3(cos(a) * r, 0, sin(a) * r)
			q.transform = Transform3D(Basis(), cand + lift)
			q.exclude = [get_rid()]
			if not space.intersect_shape(q, 1).is_empty():
				continue
			# Не выносить сквозь стену: луч от игрока к точке задевает только то, во что он застрял.
			var ray := PhysicsRayQueryParameters3D.create(origin + Vector3(0, 1.0, 0), cand + Vector3(0, 1.0, 0), collision_mask, trapped)
			if not space.intersect_ray(ray).is_empty():
				continue
			# Под точкой должен быть пол.
			var down := PhysicsRayQueryParameters3D.create(cand + Vector3(0, 0.5, 0), cand + Vector3(0, -1.0, 0), collision_mask, [get_rid()])
			if space.intersect_ray(down).is_empty():
				continue
			global_position = cand
			velocity = Vector3.ZERO
			return
