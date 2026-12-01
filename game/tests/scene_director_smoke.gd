extends SceneTree

var line_count := 0
var scene_finished := false
var scene_error_message := ""


func _initialize() -> void:
	call_deferred("_run_smoke_test")


func _run_smoke_test() -> void:
	var main_scene: PackedScene = load("res://scenes/main.tscn")
	assert(main_scene != null, "Main scene must load")

	var director = preload("res://scripts/scene_director.gd").new()
	root.add_child(director)
	director.line_changed.connect(_on_line_changed)
	director.scene_finished.connect(_on_scene_finished)
	director.scene_error.connect(_on_scene_error)

	director.start_from_file("res://data/story/prologue.json")
	assert(line_count == 1, "Starting the prologue must emit its first line")

	director.advance()
	director.advance()
	assert(line_count == 3, "The prologue must emit all three canonical lines")

	director.advance()
	assert(scene_finished, "Advancing past the final line must finish the scene")
	assert(scene_error_message.is_empty(), scene_error_message)
	var world_map = preload("res://scripts/world_map.gd").new()
	root.add_child(world_map)
	if not world_map._map_loaded:
		push_error("Kenney monastery map JSON and atlas must load")
		quit(1)
		return
	if world_map._map_width != 24 or world_map._map_height != 18:
		push_error("Imported sample map dimensions must match the generated crop")
		quit(1)
		return
	if world_map._tileset_texture == null:
		push_error("Kenney atlas texture must load")
		quit(1)
		return
	if not world_map._is_walkable(world_map.player_tile):
		push_error("Generated spawn must be on a walkable floor tile")
		quit(1)
		return
	if world_map._locations.size() != 5:
		push_error("The five monastery points of interest must resolve to map cells")
		quit(1)
		return
	if world_map._is_walkable(Vector2i(-1, 0)):
		push_error("Out-of-bounds cells must block movement")
		quit(1)
		return
	world_map.queue_free()

	print("MARPER SMOKE TEST: OK — prologue and top-down monastery map load.")
	quit()


func _on_line_changed(_line: Dictionary, _index: int, _total: int) -> void:
	line_count += 1


func _on_scene_finished() -> void:
	scene_finished = true


func _on_scene_error(message: String) -> void:
	scene_error_message = message
