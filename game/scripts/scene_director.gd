extends Node
class_name MarperSceneDirector

signal line_changed(line: Dictionary, current_index: int, total_lines: int)
signal scene_finished
signal scene_error(message: String)

var _lines: Array[Dictionary] = []
var _index: int = 0


func start_from_file(path: String) -> void:
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		scene_error.emit("No se pudo abrir la escena: " + path)
		return

	var parsed: Variant = JSON.parse_string(file.get_as_text())
	if not parsed is Dictionary:
		scene_error.emit("La escena no contiene un objeto JSON válido: " + path)
		return

	var raw_lines: Variant = parsed.get("lines", null)
	if not raw_lines is Array or raw_lines.is_empty():
		scene_error.emit("La escena no contiene líneas narrativas: " + path)
		return

	_lines.clear()
	for item in raw_lines:
		if not item is Dictionary or not item.has("text"):
			scene_error.emit("La escena contiene una línea narrativa inválida.")
			_lines.clear()
			return
		_lines.append(item)

	_index = 0
	_emit_current_line()


func advance() -> void:
	if _lines.is_empty():
		return
	if _index + 1 < _lines.size():
		_index += 1
		_emit_current_line()
	else:
		_lines.clear()
		scene_finished.emit()


func _emit_current_line() -> void:
	line_changed.emit(_lines[_index], _index, _lines.size())
