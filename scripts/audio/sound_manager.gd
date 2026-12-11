extends Node
## Autoload. Общие звуковые события.
## play_3d() проигрывает звук в точке мира; report_sound() сообщает «миру», что звук прозвучал —
## на это реагируют слушатели (например, The Hollow запоминает услышанные звуки, чтобы копировать их).

signal sound_reported(tag: StringName, stream: AudioStream, position: Vector3, source: Node)


## Одноразовый позиционный звук. Узел живёт в текущей сцене и удаляется после проигрывания.
func play_3d(stream: AudioStream, position: Vector3, volume_db: float = 0.0, pitch: float = 1.0, bus: StringName = &"SFX") -> AudioStreamPlayer3D:
	var scene: Node = get_tree().current_scene
	if stream == null or scene == null:
		return null
	var player := AudioStreamPlayer3D.new()
	player.stream = stream
	player.volume_db = volume_db
	player.pitch_scale = pitch
	player.bus = bus
	player.unit_size = 4.0
	player.max_distance = 30.0
	scene.add_child(player)
	player.global_position = position
	player.finished.connect(player.queue_free)
	# Страховка: удалить по длине звука, даже если finished не придёт (например, без аудиоустройства).
	var lifetime := Timer.new()
	lifetime.one_shot = true
	lifetime.timeout.connect(player.queue_free)
	player.add_child(lifetime)
	lifetime.start(stream.get_length() / maxf(pitch, 0.01) + 0.25)
	player.play()
	return player


func report_sound(tag: StringName, stream: AudioStream, position: Vector3, source: Node) -> void:
	sound_reported.emit(tag, stream, position, source)
