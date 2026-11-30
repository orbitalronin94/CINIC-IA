extends Control
class_name MarperStageView

const IMPORTED_BACKGROUNDS := "res://assets/imported/backgrounds/"

var _texture: TextureRect
var _placeholder: Label
var _location: Label


func _ready() -> void:
	_texture = TextureRect.new()
	_texture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_texture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_texture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	add_child(_texture)

	_placeholder = Label.new()
	_placeholder.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_placeholder.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_placeholder.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_placeholder.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_placeholder.add_theme_font_size_override("font_size", 18)
	_placeholder.add_theme_color_override("font_color", Color("#b5aebc"))
	add_child(_placeholder)

	_location = Label.new()
	_location.position = Vector2(32, 24)
	_location.add_theme_font_size_override("font_size", 14)
	_location.add_theme_color_override("font_color", Color("#e0d4b8"))
	add_child(_location)


func configure(source_path: String, location_label: String) -> void:
	if not is_node_ready():
		await ready
	_location.text = location_label
	var imported_path := IMPORTED_BACKGROUNDS + source_path.get_file()
	if ResourceLoader.exists(imported_path):
		var resource: Resource = load(imported_path)
		if resource is Texture2D:
			_texture.texture = resource
			_placeholder.visible = false
			return
	_texture.texture = null
	_placeholder.visible = true
	_placeholder.text = "FONDO PENDIENTE DE IMPORTACIÓN\n" + source_path
