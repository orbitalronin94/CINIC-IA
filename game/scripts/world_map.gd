extends Control

signal back_to_title
signal location_interacted(location_id: String, message: String)

const TILE := 48
const MAP_ORIGIN := Vector2(160, 76)
const MAP_SIZE := Vector2i(20, 12)
const PLAYER_START := Vector2i(2, 8)
const STEP_INTERVAL := 0.14

const LOCATIONS := {
	"cell": {"tile": Vector2i(2, 8), "name": "CELDA DE PERGAMINOS", "message": "Aquí despertó el Soñador. O eso recuerda."},
	"scriptorium": {"tile": Vector2i(9, 4), "name": "SCRIPTORIUM", "message": "El Monje lleva años glosando un códice infinito. Algunas páginas parecen escritas antes de que él las toque."},
	"convent": {"tile": Vector2i(15, 4), "name": "CLAUSTRO", "message": "El claustro está vacío. Hay una vela encendida donde ayer no había ninguna."},
	"console": {"tile": Vector2i(16, 9), "name": "CONSOLA", "message": "La consola permanece apagada. En su cristal se refleja una habitación distinta."},
	"abbey": {"tile": Vector2i(9, 1), "name": "ABADÍA DE SILICIO", "message": "Los vitrales representan figuras que todavía no has conocido."}
}

var player_tile := PLAYER_START
var _step_clock := 0.0
var _message := "Explora el monasterio. Acércate a un lugar y pulsa E para examinarlo."
var _nearby_id := ""
var _font: Font
var _interact_was_down := false


func _ready() -> void:
	focus_mode = Control.FOCUS_ALL
	_font = ThemeDB.fallback_font
	queue_redraw()
	grab_focus()


func _process(delta: float) -> void:
	_step_clock += delta
	if _step_clock >= STEP_INTERVAL:
		_step_clock = 0.0
		_read_movement()
	_update_nearby()
	var interact_down := Input.is_key_pressed(KEY_E) or Input.is_action_pressed("ui_accept")
	if interact_down and not _interact_was_down and not _nearby_id.is_empty():
		var location: Dictionary = LOCATIONS[_nearby_id]
		_message = str(location["message"])
		location_interacted.emit(_nearby_id, _message)
		queue_redraw()
	_interact_was_down = interact_down
	if Input.is_action_just_pressed("ui_cancel"):
		back_to_title.emit()


func _read_movement() -> void:
	var direction := Vector2i.ZERO
	if Input.is_action_pressed("ui_up") or Input.is_key_pressed(KEY_W):
		direction = Vector2i.UP
	elif Input.is_action_pressed("ui_down") or Input.is_key_pressed(KEY_S):
		direction = Vector2i.DOWN
	elif Input.is_action_pressed("ui_left") or Input.is_key_pressed(KEY_A):
		direction = Vector2i.LEFT
	elif Input.is_action_pressed("ui_right") or Input.is_key_pressed(KEY_D):
		direction = Vector2i.RIGHT
	if direction == Vector2i.ZERO:
		return
	var candidate := player_tile + direction
	if _is_walkable(candidate):
		player_tile = candidate
		queue_redraw()


func _is_walkable(tile: Vector2i) -> bool:
	if tile.x < 1 or tile.y < 1 or tile.x >= MAP_SIZE.x - 1 or tile.y >= MAP_SIZE.y - 1:
		return false
	# Columnas, estanterías y mobiliario. Pasillos abiertos entre las habitaciones.
	var obstacles := [
		Vector2i(5, 2), Vector2i(5, 3), Vector2i(5, 4), Vector2i(5, 5), Vector2i(5, 6),
		Vector2i(5, 9), Vector2i(5, 10),
		Vector2i(6, 2), Vector2i(7, 2), Vector2i(8, 2),
		Vector2i(11, 6), Vector2i(12, 6), Vector2i(13, 6),
		Vector2i(13, 7), Vector2i(13, 8),
		Vector2i(7, 8), Vector2i(8, 8), Vector2i(9, 8),
		Vector2i(10, 8), Vector2i(11, 8)
	]
	return not obstacles.has(tile)


func _update_nearby() -> void:
	var previous := _nearby_id
	_nearby_id = ""
	for location_id in LOCATIONS:
		var target: Vector2i = LOCATIONS[location_id]["tile"]
		if absi(player_tile.x - target.x) + absi(player_tile.y - target.y) <= 1:
			_nearby_id = location_id
			break
	if previous != _nearby_id:
		queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color("#111019"))
	var map_rect := Rect2(MAP_ORIGIN, Vector2(MAP_SIZE) * TILE)
	draw_rect(map_rect, Color("#24232a"))
	for y in range(MAP_SIZE.y):
		for x in range(MAP_SIZE.x):
			var tile := Vector2i(x, y)
			var rect := Rect2(MAP_ORIGIN + Vector2(x, y) * TILE, Vector2(TILE - 2, TILE - 2))
			var wall := x == 0 or y == 0 or x == MAP_SIZE.x - 1 or y == MAP_SIZE.y - 1
			var floor_color := Color("#34313a") if (x + y) % 2 == 0 else Color("#302e36")
			if wall:
				floor_color = Color("#17151e")
			draw_rect(rect, floor_color)
			if not wall and (x == 5 or y == 6) and (x + y) % 3 == 0:
				draw_rect(rect.grow(-13), Color("#4b4140"))
	_draw_room_details()
	for location_id in LOCATIONS:
		var location: Dictionary = LOCATIONS[location_id]
		var tile: Vector2i = location["tile"]
		var center := MAP_ORIGIN + (Vector2(tile) + Vector2(0.5, 0.5)) * TILE
		var active := location_id == _nearby_id
		draw_circle(center, 13 if active else 10, Color("#d5b879") if active else Color("#8c7882"))
		draw_string(_font, center + Vector2(18, 5), str(location["name"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color("#e0d5c1"))
	var player_center := MAP_ORIGIN + (Vector2(player_tile) + Vector2(0.5, 0.5)) * TILE
	draw_circle(player_center + Vector2(0, 5), 13, Color(0, 0, 0, 0.35))
	draw_circle(player_center, 12, Color("#8fc8bd"))
	draw_circle(player_center + Vector2(0, -3), 5, Color("#f0dfc2"))
	draw_rect(Rect2(Vector2(24, 20), Vector2(size.x - 48, 38)), Color("#1b1922"))
	draw_string(_font, Vector2(40, 45), "MARPER  /  MONASTERIO", HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color("#d6c6a0"))
	draw_string(_font, Vector2(24, size.y - 68), _message, HORIZONTAL_ALIGNMENT_LEFT, size.x - 48, 15, Color("#ddd5ca"))
	draw_string(_font, Vector2(24, size.y - 36), "WASD / FLECHAS: MOVER     E / ENTER: EXAMINAR     ESC: VOLVER", HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color("#9b929f"))
	if not _nearby_id.is_empty():
		draw_string(_font, Vector2(24, size.y - 92), "E  ·  " + str(LOCATIONS[_nearby_id]["name"]), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color("#d5b879"))


func _draw_room_details() -> void:
	# Mobiliario geométrico temporal; se sustituirá por tiles aprobados sin cambiar navegación.
	for tile in [Vector2i(2, 3), Vector2i(3, 3), Vector2i(2, 4), Vector2i(3, 4), Vector2i(8, 3), Vector2i(9, 3), Vector2i(10, 3), Vector2i(15, 3), Vector2i(16, 3), Vector2i(8, 9), Vector2i(9, 9)]:
		var pos := MAP_ORIGIN + Vector2(tile) * TILE + Vector2(5, 5)
		draw_rect(Rect2(pos, Vector2(TILE - 12, TILE - 12)), Color("#65564d"))
		draw_rect(Rect2(pos + Vector2(4, 4), Vector2(TILE - 20, 5)), Color("#a58a69"))
