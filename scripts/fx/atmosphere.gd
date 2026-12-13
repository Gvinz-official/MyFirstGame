extends CanvasLayer
## Атмосфера во время игры: пост-обработка экрана (цвет двух реальностей, виньетка, зерно,
## аберрация, пульс напряжения) и пылинки в воздухе вокруг камеры.
## Лежит в GameUI на слое 0 — под HUD, поэтому интерфейс эффектами не искажается.
## Выключается в настройках («Киноэффекты»).

const SHADER := preload("res://assets/materials/fx/post_fx.gdshader")
const MIX_SPEED := 1.6          # скорость перетекания цветокоррекции при смене реальности
const DUST_COUNT := 160

var _rect: ColorRect
var _mat: ShaderMaterial
var _memory_mix := 0.0
var _tension := 0.0
var _beat := 0.0
var _dust: CPUParticles3D


func _ready() -> void:
	layer = 0
	process_mode = Node.PROCESS_MODE_ALWAYS
	_rect = ColorRect.new()
	_rect.name = "PostFX"
	_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_mat = ShaderMaterial.new()
	_mat.shader = SHADER
	_rect.material = _mat
	add_child(_rect)
	_memory_mix = 1.0 if _is_memory() else 0.0
	SettingsManager.settings_changed.connect(_apply_settings)
	_apply_settings()


func _exit_tree() -> void:
	if _dust and is_instance_valid(_dust):
		_dust.queue_free()


func _is_memory() -> bool:
	return RealityManager.current_state == RealityManager.State.MEMORY


func _apply_settings() -> void:
	var on: bool = SettingsManager.film_effects
	_rect.visible = on
	if _dust:
		_dust.emitting = on
		_dust.visible = on


func _process(delta: float) -> void:
	var target := 1.0 if _is_memory() else 0.0
	_memory_mix = move_toward(_memory_mix, target, delta * MIX_SPEED)
	_tension = lerpf(_tension, HorrorDirector.get_tension(), clampf(delta * 3.0, 0.0, 1.0))
	# Удар сердца: при напряжении выше 0.4 экран коротко «вздрагивает» в такт.
	var bpm := lerpf(60.0, 130.0, _tension)
	_beat = fmod(_beat + delta * bpm / 60.0, 1.0)
	var pulse := 0.0
	if _tension > 0.4:
		pulse = pow(maxf(0.0, 1.0 - _beat * 5.0), 2.0) * (_tension - 0.4) / 0.6
	_mat.set_shader_parameter("memory_mix", smoothstep(0.0, 1.0, _memory_mix))
	_mat.set_shader_parameter("tension", _tension)
	_mat.set_shader_parameter("pulse", pulse)
	_update_dust()


func _update_dust() -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	if _dust == null or not is_instance_valid(_dust):
		var host: Node = get_tree().current_scene
		if host == null:
			host = cam.get_parent()
		if host == null:
			return
		_dust = _make_dust()
		host.add_child(_dust)
		_apply_settings()
	_dust.global_position = cam.global_position
	var col := Color(0.75, 0.82, 0.9, 0.35).lerp(Color(1.0, 0.86, 0.6, 0.55), _memory_mix)
	(_dust.mesh.surface_get_material(0) as StandardMaterial3D).albedo_color = col


func _make_dust() -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.name = "AtmosphereDust"
	p.amount = DUST_COUNT
	p.lifetime = 9.0
	p.preprocess = 9.0
	p.local_coords = false
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(5, 2.5, 5)
	p.direction = Vector3(0, 1, 0)
	p.spread = 180.0
	p.gravity = Vector3(0, -0.01, 0)
	p.initial_velocity_min = 0.02
	p.initial_velocity_max = 0.08
	p.scale_amount_min = 0.5
	p.scale_amount_max = 1.2
	var curve := Curve.new()
	curve.add_point(Vector2(0, 0))
	curve.add_point(Vector2(0.2, 1))
	curve.add_point(Vector2(0.8, 1))
	curve.add_point(Vector2(1, 0))
	p.scale_amount_curve = curve
	var quad := QuadMesh.new()
	quad.size = Vector2(0.012, 0.012)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.albedo_color = Color(0.8, 0.85, 0.9, 0.4)
	quad.material = m
	p.mesh = quad
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return p
