extends Node3D
class_name NavGraph
## Простой граф проходов для The Hollow (он не физическое тело и иначе прошёл бы сквозь стойки).
## Дочерние Marker3D — узлы; связи заданы метаданными "links" (PackedStringArray имён соседей),
## связь в одну сторону достаточно указать у одного из двух узлов.
## path(from, to) — точки маршрута: ближайший к from узел -> кратчайший путь по графу -> to.

var _pos: Dictionary = {}    # name -> Vector3
var _adj: Dictionary = {}    # name -> Array[String]


func _ready() -> void:
	for child in get_children():
		if child is Marker3D:
			_pos[String(child.name)] = (child as Node3D).global_position
			_adj[String(child.name)] = []
	for child in get_children():
		if child is Marker3D and child.has_meta("links"):
			for other in child.get_meta("links"):
				_link(String(child.name), String(other))


func _link(a: String, b: String) -> void:
	if not _pos.has(a) or not _pos.has(b):
		push_warning("NavGraph: unknown link %s-%s" % [a, b])
		return
	if not _adj[a].has(b):
		_adj[a].append(b)
	if not _adj[b].has(a):
		_adj[b].append(a)


func nearest(point: Vector3) -> String:
	var best := ""
	var best_d := INF
	for key in _pos:
		var d := _flat(_pos[key], point)
		if d < best_d:
			best_d = d
			best = key
	return best


func node_position(key: String) -> Vector3:
	return _pos.get(key, Vector3.ZERO)


func node_names() -> Array:
	return _pos.keys()


## Маршрут от from до to (to добавляется последней точкой).
func path(from: Vector3, to: Vector3) -> Array[Vector3]:
	var result: Array[Vector3] = []
	var start := nearest(from)
	var goal := nearest(to)
	if start == "" or goal == "":
		result.append(to)
		return result
	# Дейкстра на маленьком графе.
	var dist: Dictionary = {start: 0.0}
	var prev: Dictionary = {}
	var open: Array = [start]
	while not open.is_empty():
		var cur: String = open[0]
		for key in open:
			if dist[key] < dist[cur]:
				cur = key
		open.erase(cur)
		if cur == goal:
			break
		for nb in _adj[cur]:
			var nd: float = dist[cur] + _pos[cur].distance_to(_pos[nb])
			if nd < dist.get(nb, INF):
				dist[nb] = nd
				prev[nb] = cur
				if not open.has(nb):
					open.append(nb)
	var chain: Array[String] = []
	var node := goal
	while node != "":
		chain.push_front(node)
		node = prev.get(node, "")
	if chain.is_empty() or chain[0] != start:
		chain = [start]
	for key in chain:
		result.append(_pos[key])
	result.append(to)
	return result


static func _flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()
