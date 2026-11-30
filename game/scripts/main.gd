extends Control

const PROLOGUE_PATH := "res://data/story/prologue.json"

var _story: Dictionary = {}
var _line_index: int = 0
var _speaker_label: Label
var _dialogue_label: Label
var _continue_button: Button


func _ready() -> void:
	_show_title()


func _clear_screen() -> void:
	for child in get_children():
		remove_child(child)
		child.queue_free()


func _make_background(color: Color) -> ColorRect:
	var background := ColorRect.new()
	background.color = color
	background.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(background)
	return background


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
	_line_index = 0
	if not _story.has("lines") or not _story["lines"] is Array or _story["lines"].is_empty():
		_show_error("El prólogo no contiene líneas narrativas.")
		return

	_show_story()


func _show_story() -> void:
	_clear_screen()
	_make_background(Color("#17151b"))

	var layout := VBoxContainer.new()
	layout.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	layout.add_theme_constant_override("separation", 0)
	add_child(layout)

	var stage := Control.new()
	stage.size_flags_vertical = Control.SIZE_EXPAND_FILL
	layout.add_child(stage)

	var stage_color := ColorRect.new()
	stage_color.color = Color("#29252d")
	stage_color.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	stage.add_child(stage_color)

	var location := Label.new()
	location.text = str(_story.get("location_label", "MARPER"))
	location.position = Vector2(34, 24)
	location.add_theme_font_size_override("font_size", 14)
	location.add_theme_color_override("font_color", Color("#c5b99d"))
	stage.add_child(location)

	var pending := Label.new()
	pending.text = "FONDO PENDIENTE DE IMPORTACIÓN\n" + str(_story.get("background_source", ""))
	pending.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	pending.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	pending.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	pending.add_theme_font_size_override("font_size", 18)
	pending.add_theme_color_override("font_color", Color("#77717d"))
	stage.add_child(pending)

	var dialogue_panel := PanelContainer.new()
	dialogue_panel.custom_minimum_size.y = 210
	dialogue_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	layout.add_child(dialogue_panel)

	var story_panel := VBoxContainer.new()
	story_panel.add_theme_constant_override("separation", 12)
	dialogue_panel.add_child(story_panel)

	_speaker_label = Label.new()
	_speaker_label.add_theme_font_size_override("font_size", 17)
	_speaker_label.add_theme_color_override("font_color", Color("#83c9bf"))
	story_panel.add_child(_speaker_label)

	_dialogue_label = Label.new()
	_dialogue_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_dialogue_label.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_dialogue_label.add_theme_font_size_override("font_size", 24)
	_dialogue_label.add_theme_color_override("font_color", Color("#eee9df"))
	story_panel.add_child(_dialogue_label)

	var controls := HBoxContainer.new()
	controls.alignment = BoxContainer.ALIGNMENT_END
	story_panel.add_child(controls)

	_continue_button = _make_button("Continuar")
	_continue_button.pressed.connect(_advance_story)
	controls.add_child(_continue_button)

	_render_current_line()


func _render_current_line() -> void:
	var lines: Array = _story["lines"]
	var line: Dictionary = lines[_line_index]
	_speaker_label.text = str(line.get("speaker", ""))
	_dialogue_label.text = str(line.get("text", ""))
	_continue_button.text = "Continuar" if _line_index < lines.size() - 1 else "Volver al título"


func _advance_story() -> void:
	var lines: Array = _story["lines"]
	if _line_index < lines.size() - 1:
		_line_index += 1
		_render_current_line()
	else:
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
	note.text = "La secuencia de diálogo ya se carga desde datos externos.\nFaltan integrar el fondo y los sprites revisados, y continuar el guion."
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note.add_theme_font_size_override("font_size", 17)
	note.add_theme_color_override("font_color", Color("#c8c1cb"))
	column.add_child(note)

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
