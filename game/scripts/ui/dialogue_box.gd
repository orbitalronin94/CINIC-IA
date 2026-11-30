extends PanelContainer
class_name MarperDialogueBox

signal advance_requested

var _speaker: Label
var _body: Label
var _advance: Button


func _ready() -> void:
	custom_minimum_size.y = 210
	var layout := VBoxContainer.new()
	layout.add_theme_constant_override("separation", 12)
	add_child(layout)

	_speaker = Label.new()
	_speaker.add_theme_font_size_override("font_size", 17)
	_speaker.add_theme_color_override("font_color", Color("#83c9bf"))
	layout.add_child(_speaker)

	_body = Label.new()
	_body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_body.add_theme_font_size_override("font_size", 24)
	_body.add_theme_color_override("font_color", Color("#eee9df"))
	layout.add_child(_body)

	var controls := HBoxContainer.new()
	controls.alignment = BoxContainer.ALIGNMENT_END
	layout.add_child(controls)

	_advance = Button.new()
	_advance.custom_minimum_size = Vector2(280, 54)
	_advance.add_theme_font_size_override("font_size", 20)
	_advance.pressed.connect(func() -> void: advance_requested.emit())
	controls.add_child(_advance)


func present(line: Dictionary, current_index: int, total_lines: int) -> void:
	_speaker.text = str(line.get("speaker", ""))
	_body.text = str(line.get("text", ""))
	_advance.text = "Continuar" if current_index < total_lines - 1 else "Cerrar escena"
