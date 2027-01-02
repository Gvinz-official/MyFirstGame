extends Node
## Бюджет отрисовки: мелкие предметы не рисуются и не отбрасывают тени издалека,
## дальние источники света плавно гасят тени. Работает для всех уровней сразу,
## по мере появления узлов в дереве, поэтому генераторы уровней менять не нужно.
##
## Тени ламп (OmniLight3D/SpotLight3D с тенями) дорогие: каждая рисует сцену ещё раз в куб-карту.
## Поэтому тени включены только у нескольких ближайших к камере ламп (по настройке «Качество теней»),
## у остальных свет остаётся, а тень выключена. Луна на среднем качестве — 2 каскада, на низком — 1.
##
## Порог по размеру — самая длинная сторона AABB меши в мировом масштабе.
## Существо (hollow.tscn) не трогаем: его должно быть видно в конце любого коридора.

const SKIP_SCENES: Array[String] = ["res://scenes/horror/hollow.tscn"]
## [макс. размер, м; дальность видимости, м; отбрасывает тень]
const TIERS: Array = [
	[0.2, 10.0, false],
	[0.5, 18.0, false],
	[1.2, 32.0, true],
	[3.0, 60.0, true],
]
## Запас, чтобы предмет не мигал на границе дальности.
const RANGE_MARGIN: float = 2.0
## Источники света: тени гаснут раньше самого света.
const LIGHT_FADE_BEGIN: float = 45.0
const LIGHT_SHADOW_FADE_BEGIN: float = 18.0
const LIGHT_FADE_LENGTH: float = 8.0
## Сколько ближайших ламп отбрасывают тени: низкое, среднее, высокое качество.
const SHADOW_LIGHTS_BY_QUALITY: Array[int] = [0, 2, 4]
const SHADOW_UPDATE_INTERVAL: float = 0.2

var enabled: bool = true
var _shadow_lights: Array[Light3D] = []
var _suns: Array[DirectionalLight3D] = []
var _timer: float = 0.0


func _ready() -> void:
	get_tree().node_added.connect(_on_node_added)
	SettingsManager.settings_changed.connect(_apply_sun_quality)


func _process(delta: float) -> void:
	_timer -= delta
	if _timer > 0.0:
		return
	_timer = SHADOW_UPDATE_INTERVAL
	_update_shadow_lights()


## Тени только у ближайших ламп в пределах дальности теней.
func _update_shadow_lights() -> void:
	var camera: Camera3D = get_viewport().get_camera_3d()
	if camera == null:
		return
	var origin: Vector3 = camera.global_position
	var alive: Array[Light3D] = []
	for light in _shadow_lights:
		if is_instance_valid(light) and light.is_inside_tree():
			alive.append(light)
	_shadow_lights = alive
	var limit: int = SHADOW_LIGHTS_BY_QUALITY[SettingsManager.shadow_quality] if enabled else _shadow_lights.size()
	var reach: float = LIGHT_SHADOW_FADE_BEGIN + LIGHT_FADE_LENGTH
	var candidates: Array = []
	for light in _shadow_lights:
		var d: float = origin.distance_to(light.global_position)
		if light.is_visible_in_tree() and (d < reach or not enabled):
			candidates.append([d, light])
	candidates.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	var on: Dictionary = {}
	for i in mini(limit, candidates.size()):
		on[candidates[i][1]] = true
	for light in _shadow_lights:
		var want: bool = on.has(light)
		if light.shadow_enabled != want:
			light.shadow_enabled = want


func _apply_sun_quality() -> void:
	for sun in _suns:
		if not is_instance_valid(sun):
			continue
		var original: int = sun.get_meta(&"budget_mode", sun.directional_shadow_mode)
		match SettingsManager.shadow_quality:
			0: sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
			1: sun.directional_shadow_mode = mini(original, DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS)
			_: sun.directional_shadow_mode = original


func _on_node_added(node: Node) -> void:
	if not enabled:
		return
	if node is MeshInstance3D or node is Light3D:
		# Трансформ и сетка готовы только после входа в дерево целиком.
		_apply.call_deferred(node)


func _apply(node: Node) -> void:
	if not is_instance_valid(node) or not node.is_inside_tree() or _is_skipped(node):
		return
	if node is MeshInstance3D:
		_apply_mesh(node as MeshInstance3D)
	elif node is DirectionalLight3D:
		var sun := node as DirectionalLight3D
		if sun.shadow_enabled and not _suns.has(sun):
			sun.set_meta(&"budget_mode", sun.directional_shadow_mode)
			_suns.append(sun)
			_apply_sun_quality()
	elif node is Light3D:
		_apply_light(node as Light3D)


func _apply_mesh(mi: MeshInstance3D) -> void:
	if mi.mesh == null or mi.visibility_range_end > 0.0:
		return
	var aabb: AABB = mi.get_aabb()
	var s: Vector3 = mi.global_transform.basis.get_scale().abs()
	var size: float = maxf(aabb.size.x * s.x, maxf(aabb.size.y * s.y, aabb.size.z * s.z))
	for tier in TIERS:
		if size <= tier[0]:
			mi.visibility_range_end = tier[1]
			mi.visibility_range_end_margin = RANGE_MARGIN
			if not tier[2]:
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			return


func _apply_light(light: Light3D) -> void:
	if light.shadow_enabled and not _shadow_lights.has(light):
		_shadow_lights.append(light)
	if light.distance_fade_enabled:
		return
	light.distance_fade_enabled = true
	light.distance_fade_begin = LIGHT_FADE_BEGIN
	light.distance_fade_shadow = LIGHT_SHADOW_FADE_BEGIN
	light.distance_fade_length = LIGHT_FADE_LENGTH


func _is_skipped(node: Node) -> bool:
	var n: Node = node
	while n != null:
		if n.scene_file_path in SKIP_SCENES:
			return true
		n = n.get_parent()
	return false
