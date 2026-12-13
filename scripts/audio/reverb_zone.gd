extends Area3D
## Зона эха: пока игрок внутри (большой зал, лестница, гулкий коридор), на шину SFX
## плавно добавляется реверберация — шаги и звуки предметов звучат «в помещении».
## Шаги и звуки игрока не позиционные, поэтому встроенный reverb_bus у Area3D их не касается.

@export_range(0.0, 1.0) var room_size: float = 0.7
@export_range(0.0, 1.0) var wet: float = 0.22
@export_range(0.0, 1.0) var damping: float = 0.5

const BUS: StringName = &"SFX"
const FADE: float = 0.6

static var _reverb: AudioEffectReverb
static var _zones: Array = []
static var _tween: Tween


func _ready() -> void:
	monitoring = true
	monitorable = false
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)
	tree_exiting.connect(func() -> void: _leave())


func _on_body_entered(body: Node) -> void:
	if body.is_in_group(&"player") and not _zones.has(self):
		_zones.append(self)
		_apply()


func _on_body_exited(body: Node) -> void:
	if body.is_in_group(&"player"):
		_leave()


func _leave() -> void:
	if _zones.has(self):
		_zones.erase(self)
		_apply()


func _apply() -> void:
	var bus := AudioServer.get_bus_index(BUS)
	if bus < 0:
		return
	if _reverb == null:
		_reverb = AudioEffectReverb.new()
		_reverb.dry = 1.0
		_reverb.wet = 0.0
		_reverb.predelay_msec = 25.0
		_reverb.spread = 0.8
	var index := -1
	for i in AudioServer.get_bus_effect_count(bus):
		if AudioServer.get_bus_effect(bus, i) == _reverb:
			index = i
	if index < 0:
		AudioServer.add_bus_effect(bus, _reverb)
	var target := 0.0
	if not _zones.is_empty():
		var zone: Node = _zones.back()
		_reverb.room_size = zone.room_size
		_reverb.damping = zone.damping
		target = zone.wet
	if _tween != null and _tween.is_valid():
		_tween.kill()
	if not is_inside_tree():
		_reverb.wet = target
		return
	_tween = create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	_tween.tween_property(_reverb, "wet", target, FADE)
