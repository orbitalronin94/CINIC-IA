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
	print("MARPER SMOKE TEST: OK — main scene loads and prologue emits 3 lines.")
	quit()


func _on_line_changed(_line: Dictionary, _index: int, _total: int) -> void:
	line_count += 1


func _on_scene_finished() -> void:
	scene_finished = true


func _on_scene_error(message: String) -> void:
	scene_error_message = message
