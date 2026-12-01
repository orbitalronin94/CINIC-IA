extends Control

const PROLOGUE_PATH := "res://data/story/prologue.json"
const StageViewScript = preload("res://scripts/ui/stage_view.gd")
const DialogueBoxScript = preload("res://scripts/ui/dialogue_box.gd")
const SceneDirectorScript = preload("res://scripts/scene_director.gd")
const WorldMapScript = preload("res://scripts/world_map.gd")

var _story: Dictionary = {}
var _dialogue: Control
var _director: Node
var _world_map: Control


func _ready() -> void:
	_director = SceneDirectorScript.new()
	add_child(_director)
	_director.line_changed.connect(_on_line_changed)
	_director.scene_finished.connect(_on_scene_finished)
	_director.scene_error.connect(_show_error)
	_show_title()


func _clear_screen() -> void:
	for child in get_children():
		if child == _director:
			continue
		remove_child(child)
		child.queue_free()


func _make_background(color: Color) -> void:
	var background := ColorRect.new()
	background.color = color
	background.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(background)


func _make_centered_column() -> VBoxContainer:
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	var column := VBoxContainer.new()
	column.custom_minimum_size = Vector2(560, 0)
	column.add_theme_constant_override("separation", 22)
	center.add_child(column)
	return column


func _make_button(caption: String) -> Button:
	var button := Button.new()
	button.text = caption
	button.custom_minimum_size = Vector2(280, 54)
	button.add_theme_font_size_override("font_size", 20)
	return button


func _show_title() -> void:
	_clear_screen()
	_make_background(Color("#100e17"))
	var column := _make_centered_column()

	var title := Label.new()
	title.text = "MARPER"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size", 58)
	title.add_theme_color_override("font_color", Color("#d6c6a0"))
	column.add_child(title)

	var subtitle := Label.new()
	subtitle.text = "La glosa no explica. La glosa registra."
	subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	subtitle.add_theme_font_size_override("font_size", 18)
	subtitle.add_theme_color_override("font_color", Color("#83c9bf"))
	column.add_child(subtitle)

	var spacer := Control.new()
	spacer.custom_minimum_size.y = 28
	column.add_child(spacer)

	var new_game := _make_button("Nueva partida")
	new_game.pressed.connect(_start_new_game)
	column.add_child(new_game)

	var footer := Label.new()
	footer.text = "PROTOTIPO DE PRODUCCIÓN · GODOT 4 · ARTE EN PREPARACIÓN"
	footer.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	footer.add_theme_font_size_override("font_size", 11)
	footer.add_theme_color_override("font_color", Color("#817b89"))
	column.add_child(footer)


func _start_new_game() -> void:
	var file := FileAccess.open(PROLOGUE_PATH, FileAccess.READ)
	if file == null:
		_show_error("No se pudo abrir el prólogo: " + PROLOGUE_PATH)
		return
	var parsed: Variant = JSON.parse_string(file.get_as_text())
	if not parsed is Dictionary:
		_show_error("El archivo de prólogo no contiene un objeto JSON válido.")
		return
	_story = parsed
	_show_story()
	_director.start_from_file(PROLOGUE_PATH)


func _show_story() -> void:
	_clear_screen()
	var layout := VBoxContainer.new()
	layout.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	layout.add_theme_constant_override("separation", 0)
	add_child(layout)

	var stage: Control = StageViewScript.new()
	stage.size_flags_vertical = Control.SIZE_EXPAND_FILL
	layout.add_child(stage)
	stage.configure(str(_story.get("background_source", "")), str(_story.get("location_label", "MARPER")))

	_dialogue = DialogueBoxScript.new()
	_dialogue.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	layout.add_child(_dialogue)
	_dialogue.advance_requested.connect(_director.advance)


func _on_line_changed(line: Dictionary, current_index: int, total_lines: int) -> void:
	if is_instance_valid(_dialogue):
		_dialogue.present(line, current_index, total_lines)


func _on_scene_finished() -> void:
	_show_prologue_end()


func _show_prologue_end() -> void:
	_clear_screen()
	_make_background(Color("#100e17"))
	var column := _make_centered_column()
	var heading := Label.new()
	heading.text = "PRÓLOGO · PRIMERA ESCENA"
	heading.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	heading.add_theme_font_size_override("font_size", 28)
	heading.add_theme_color_override("font_color", Color("#d6c6a0"))
	column.add_child(heading)

	var note := Label.new()
	note.text = "La escena se carga desde datos externos y utiliza componentes reutilizables.\nEl fondo aparecerá aquí cuando se apruebe e importe el recurso."
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note.add_theme_font_size_override("font_size", 17)
	note.add_theme_color_override("font_color", Color("#c8c1cb"))
	column.add_child(note)

	var explore := _make_button("Explorar el monasterio")
	explore.pressed.connect(_show_world_map)
	column.add_child(explore)

	var back := _make_button("Volver al título")
	back.pressed.connect(_show_title)
	column.add_child(back)


func _show_error(message: String) -> void:
	_clear_screen()
	_make_background(Color("#241419"))
	var column := _make_centered_column()
	var label := Label.new()
	label.text = message
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_color_override("font_color", Color("#f0c4c4"))
	column.add_child(label)
	var back := _make_button("Volver")
	back.pressed.connect(_show_title)
	column.add_child(back)


func _show_world_map() -> void:
	_clear_screen()
	_world_map = WorldMapScript.new()
	_world_map.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_world_map.back_to_title.connect(_show_title)
	_world_map.location_interacted.connect(_on_location_interacted)
	add_child(_world_map)


func _on_location_interacted(_location_id: String, _message: String) -> void:
	# La interacción queda en el propio mapa; este punto permite conectar después
	# escenas narrativas y eventos de historia sin acoplarlos al movimiento.
	pass
