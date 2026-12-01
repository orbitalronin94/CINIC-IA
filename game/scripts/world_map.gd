extends Control

signal back_to_title
signal location_interacted(location_id: String, message: String)

const MAP_DATA_PATH := "res://data/maps/monastery_kenney_indoor.json"
const FALLBACK_TEXTURE_PATH := "res://assets/tilesets/kenney_roguelike_rpg_pack/source/Spritesheet/roguelikeSheet_transparent.png"
const TILE_SOURCE_SIZE := 16.0
const ATLAS_STRIDE := 17.0
const STEP_INTERVAL := 0.14

const LOCATION_DEFINITIONS := {
	"cell": {"normalized": Vector2(0.50, 0.88), "name": "CELDA DE PERGAMINOS", "message": "Aquí despertó el Soñador. O eso recuerda."},
	"scriptorium": {"normalized": Vector2(0.22, 0.36), "name": "SCRIPTORIUM", "message": "El Monje lleva años glosando un códice infinito. Algunas páginas parecen escritas antes de que él las toque."},
	"convent": {"normalized": Vector2(0.78, 0.36), "name": "CLAUSTRO", "message": "El claustro está vacío. Hay una vela encendida donde ayer no había ninguna."},
	"console": {"normalized": Vector2(0.80, 0.16), "name": "CONSOLA", "message": "La consola permanece apagada. En su cristal se refleja una habitación distinta."},
	"abbey": {"normalized": Vector2(0.50, 0.14), "name": "ABADÍA DE SILICIO", "message": "Los vitrales representan figuras que todavía no has conocido."}
}

var player_tile := Vector2i.ZERO
var _step_clock := 0.0
var _interact_was_down := false
var _message := "Explora el monasterio. Acércate a un lugar y pulsa E para examinarlo."
var _nearby_id := ""
var _font: Font
var _tileset_texture: Texture2D
var _map_width := 0
var _map_height := 0
var _atlas_columns := 57
var _draw_tile_size := 32.0
var _map_origin := Vector2.ZERO
var _layers: Dictionary = {}
var _locations: Dictionary = {}
var _map_loaded := false


func _ready() -> void:
	focus_mode = Control.FOCUS_ALL
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_font = ThemeDB.fallback_font
	_load_map()
	_update_nearby()
	queue_redraw()
	grab_focus()


func _load_map() -> void:
	var file := FileAccess.open(MAP_DATA_PATH, FileAccess.READ)
	if file == null:
		_message = "No se pudo abrir el mapa Kenney. Revisa la importación de recursos."
		return
	var parsed: Variant = JSON.parse_string(file.get_as_text())
	if not parsed is Dictionary:
		_message = "El JSON del mapa Kenney no es válido."
		return
	var data: Dictionary = parsed
	_map_width = int(data.get("width", 0))
	_map_height = int(data.get("height", 0))
	var atlas: Dictionary = data.get("atlas", {})
	_atlas_columns = int(atlas.get("columns", 57))
	var texture_path := str(atlas.get("texture", FALLBACK_TEXTURE_PATH))
	_tileset_texture = load(texture_path) as Texture2D
	if _tileset_texture == null:
		_tileset_texture = load(FALLBACK_TEXTURE_PATH) as Texture2D
	if _tileset_texture == null or _map_width <= 0 or _map_height <= 0:
		_message = "El mapa Kenney existe, pero falta la textura o sus dimensiones."
		return
	for layer_value in data.get("layers", []):
		var layer: Dictionary = layer_value
		_layers[str(layer.get("name", "Layer"))] = layer.get("tiles", [])
	var spawn: Array = data.get("spawn", [int(_map_width / 2), int(_map_height / 2)])
	player_tile = Vector2i(int(spawn[0]), int(spawn[1]))
	_map_loaded = true
	for location_id in LOCATION_DEFINITIONS:
		var definition: Dictionary = LOCATION_DEFINITIONS[location_id]
		var normalized: Vector2 = definition["normalized"]
		var target := Vector2i(roundi(normalized.x * (_map_width - 1)), roundi(normalized.y * (_map_height - 1)))
		_locations[location_id] = _nearest_walkable(target)


func _process(delta: float) -> void:
	_step_clock += delta
	if _step_clock >= STEP_INTERVAL:
		_step_clock = 0.0
		_read_movement()
	_update_nearby()
	var interact_down := Input.is_key_pressed(KEY_E) or Input.is_action_pressed("ui_accept")
	if interact_down and not _interact_was_down and not _nearby_id.is_empty():
		var definition: Dictionary = LOCATION_DEFINITIONS[_nearby_id]
		_message = str(definition["message"])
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


func _tile_at(layer_name: String, tile: Vector2i) -> int:
	if tile.x < 0 or tile.y < 0 or tile.x >= _map_width or tile.y >= _map_height:
		return -1
	var values: Array = _layers.get(layer_name, [])
	var index := tile.y * _map_width + tile.x
	if index < 0 or index >= values.size():
		return -1
	return int(values[index])


func _is_walkable(tile: Vector2i) -> bool:
	if not _map_loaded or _tile_at("Floor", tile) < 0:
		return false
	if _tile_at("Objects", tile) >= 0:
		return false
	return true


func _nearest_walkable(target: Vector2i) -> Vector2i:
	var best := Vector2i(-1, -1)
	var best_distance := 2147483647
	for y in range(_map_height):
		for x in range(_map_width):
			var candidate := Vector2i(x, y)
			if not _is_walkable(candidate):
				continue
			var distance := absi(x - target.x) + absi(y - target.y)
			if distance < best_distance:
				best_distance = distance
				best = candidate
	if best.x < 0:
		return Vector2i(clampi(target.x, 0, _map_width - 1), clampi(target.y, 0, _map_height - 1))
	return best


func _update_nearby() -> void:
	var previous := _nearby_id
	_nearby_id = ""
	for location_id in _locations:
		var target: Vector2i = _locations[location_id]
		if absi(player_tile.x - target.x) + absi(player_tile.y - target.y) <= 1:
			_nearby_id = location_id
			break
	if previous != _nearby_id:
		queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color("#111019"))
	draw_rect(Rect2(Vector2(16, 12), Vector2(size.x - 32, 42)), Color("#1b1922"))
	draw_string(_font, Vector2(32, 39), "MARPER  /  MONASTERIO", HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color("#d6c6a0"))
	if _map_loaded:
		_draw_kenney_map()
	else:
		draw_string(_font, Vector2(32, 100), _message, HORIZONTAL_ALIGNMENT_LEFT, size.x - 64, 16, Color("#f0c4c4"))
	draw_rect(Rect2(Vector2(16, size.y - 112), Vector2(size.x - 32, 96)), Color("#1b1922"))
	draw_string(_font, Vector2(32, size.y - 82), _message, HORIZONTAL_ALIGNMENT_LEFT, size.x - 64, 15, Color("#ddd5ca"))
	draw_string(_font, Vector2(32, size.y - 38), "WASD / FLECHAS: MOVER     E / ENTER: EXAMINAR     ESC: VOLVER", HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color("#9b929f"))
	if not _nearby_id.is_empty():
		var label := str(LOCATION_DEFINITIONS[_nearby_id]["name"])
		draw_string(_font, Vector2(32, size.y - 124), "E  ·  " + label, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color("#d5b879"))


func _draw_kenney_map() -> void:
	var area_top := 70.0
	var area_bottom := size.y - 132.0
	var area_height := maxf(120.0, area_bottom - area_top)
	_draw_tile_size = minf(40.0, minf((size.x - 64.0) / _map_width, area_height / _map_height))
	_draw_tile_size = maxf(12.0, _draw_tile_size)
	var map_pixels := Vector2(_map_width, _map_height) * _draw_tile_size
	_map_origin = Vector2((size.x - map_pixels.x) * 0.5, area_top + (area_height - map_pixels.y) * 0.5)
	var layer_order := ["Floor", "Carpet", "Objects", "Details"]
	for layer_name in layer_order:
		var values: Array = _layers.get(layer_name, [])
		for index in range(values.size()):
			var tile_id := int(values[index])
			if tile_id < 0:
				continue
			var atlas_x := tile_id % _atlas_columns
			var atlas_y := int(tile_id / _atlas_columns)
			var source_position := Vector2(atlas_x * ATLAS_STRIDE, atlas_y * ATLAS_STRIDE)
			var destination_position := _map_origin + Vector2(index % _map_width, int(index / _map_width)) * _draw_tile_size
			var source_rect := Rect2(source_position, Vector2(TILE_SOURCE_SIZE, TILE_SOURCE_SIZE))
			var destination_rect := Rect2(destination_position, Vector2(_draw_tile_size, _draw_tile_size))
			draw_texture_rect_region(_tileset_texture, destination_rect, source_rect)
	for location_id in _locations:
		var tile: Vector2i = _locations[location_id]
		var center := _map_origin + (Vector2(tile) + Vector2(0.5, 0.5)) * _draw_tile_size
		var active := location_id == _nearby_id
		draw_circle(center, 5.0 if active else 3.5, Color("#f0d39a") if active else Color("#8c7882"))
	var player_center := _map_origin + (Vector2(player_tile) + Vector2(0.5, 0.5)) * _draw_tile_size
	draw_circle(player_center + Vector2(0, 4), 8, Color(0, 0, 0, 0.35))
	draw_circle(player_center, 7, Color("#8fc8bd"))
	draw_circle(player_center + Vector2(0, -2), 3, Color("#f0dfc2"))
