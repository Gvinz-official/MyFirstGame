extends AudioStreamPlayer3D
## Позиционный звук, который слышен только в одной реальности (например, тиканье часов:
## в настоящем все часы стоят на 03:17, в прошлом они идут).

@export var play_in: RealityManager.State = RealityManager.State.MEMORY


func _ready() -> void:
	RealityManager.reality_changed.connect(func(_s: RealityManager.State) -> void: _update())
	_update()


func _update() -> void:
	var should_play: bool = RealityManager.current_state == play_in
	if should_play and not playing:
		play()
	elif not should_play and playing:
		stop()
