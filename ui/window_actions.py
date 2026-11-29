"""Модуль действий: undo/redo, операции, свойства, подключения."""

from __future__ import annotations

from typing import TYPE_CHECKING

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QUndoStack
from PySide6.QtWidgets import (
    QDockWidget,
    QMessageBox,
    QTabWidget,
    QUndoView,
)

from shapes.base_shape import ShapeType
from tools.tool_types import ToolType as ToolTypeEnum

if TYPE_CHECKING:
    from shapes.base_shape import BaseShape
    from ui.main_window import MainWindow

# ======================================================================
# Группы инструментов — используются в _update_tool_buttons и get_tool_button
# ======================================================================

LINE_TOOLS: tuple[str, ...] = ("line", "ray", "infinite_line")
CURVE_TOOLS: tuple[str, ...] = ("ellipse", "circle", "arc", "parabola", "hyperbola")
ANGLE_TOOLS: tuple[str, ...] = (
    "angle",
    "angle_adjacent",
    "angle_vertical",
    "angle_transversal",
    "angle_central",
    "inscribed_angle_diameter",
    "inscribed_angle_chord",
)
TRIANGLE_TOOLS: tuple[str, ...] = (
    "triangle_equilateral",
    "triangle_isosceles",
    "triangle_right",
    "triangle_obtuse",
    "triangle_sharygin",
)
TRAPEZOID_TOOLS: tuple[str, ...] = ("trapezoid", "trapezoid_isosceles")
GRAPH_TOOLS: tuple[str, ...] = (
    "graph_linear",
    "graph_quadratic",
    "graph_sin",
    "graph_cos",
    "graph_tan",
    "graph_log",
    "graph_exp",
    "graph_sqrt",
)
REGULAR_POLYGON_TOOLS: tuple[str, ...] = (
    "regular_pentagon",
    "regular_hexagon",
)
PLATONIC_SOLID_TOOLS: tuple[str, ...] = (
    "tetrahedron",
    "cube",
    "octahedron",
    "dodecahedron",
    "icosahedron",
)
QUADRILATERAL_TOOLS: tuple[str, ...] = (
    "rectangle",
    "square",
    "rhombus",
    "parallelogram",
    "trapezoid",
    "trapezoid_isosceles",
    "quadrilateral_irregular",
    "circumscribed_quadrilateral",
)
TRIGONOMETRY_TOOLS: tuple[str, ...] = ("trigonometric_circle", "trig_circle_full", "unit_circle")


class ActionManager:
    """Управление действиями: undo/redo, операции, свойства, подключения."""

    # Словарь отображения названия инструмента (str) -> читаемое название
    TOOL_NAMES = {
        "select": "Выделение",
        "move": "Перемещение",
        "point": "Точка",
        "line": "Отрезок",
        "ray": "Луч",
        "infinite_line": "Прямая",
        "rectangle": "Прямоугольник",
        "ellipse": "Эллипс",
        "circle": "Окружность",
        "polygon": "Контур",
        "polyline": "Ломаная",
        "pencil": "Карандаш",
        "text": "Текст",
        "formula": "Формула",
        "arc": "Дуга",
        "parabola": "Парабола",
        "hyperbola": "Гипербола",
        "graph_linear": "График линейной",
        "graph_quadratic": "График квадратичной",
        "graph_sin": "График синуса",
        "graph_cos": "График косинуса",
        "graph_tan": "График тангенса",
        "graph_log": "График логарифма",
        "graph_exp": "График экспоненты",
        "graph_sqrt": "График корня",
        "regular_triangle": "Правильный треугольник",
        "square": "Квадрат",
        "triangle_equilateral": "Правильный треугольник",
        "triangle_isosceles": "Равнобедренный треугольник",
        "triangle_right": "Прямоугольный треугольник",
        "triangle_obtuse": "Тупоугольный треугольник",
        "triangle_congruent": "Два равных треугольника",
        "triangle_similar": "Два подобных треугольника",
        "triangle_sharygin": "Треугольник Шарыгина",
        "parallelogram": "Параллелограмм",
        "trapezoid_isosceles": "Равнобедренная трапеция",
        "trapezoid": "Произвольная трапеция",
        "angle": "Угол",
        "angle_adjacent": "Смежные углы",
        "angle_vertical": "Вертикальные углы",
        "angle_transversal": "Трансверсаль",
        "angle_central": "Центральный угол",
        "inscribed_angle_diameter": "Вписанный угол на диаметре",
        "inscribed_angle_chord": "Вписанный угол на хорде",
        "regular_pentagon": "Правильный пятиугольник",
        "regular_hexagon": "Правильный шестиугольник",
        "tetrahedron": "Тетраэдр",
        "cube": "Куб",
        "octahedron": "Октаэдр",
        "dodecahedron": "Додекаэдр",
        "icosahedron": "Икосаэдр",
        "trigonometric_circle": "Тригонометрическая окружность",
        "unit_circle": "Единичная окружность",
        "trig_circle_full": "Тригонометрическая с осями tg/ctg",
        "rhombus": "Ромб",
        "quadrilateral_irregular": "Неправильный четырёхугольник",
        "circumscribed_quadrilateral": "Описанный четырёхугольник",
    }

    def __init__(self, main_window: MainWindow):
        self._mw = main_window

    # ==================================================================
    # Подключения сигналов
    # ==================================================================

    def setup_connections(self):
        """Настройка соединений сигналов между компонентами MainWindow.

        Соединяет сигналы менеджера фигур, управления инструментами,
        холста и панели свойств с соответствующими слотами MainWindow.
        """
        mw = self._mw
        canvas = mw._canvas
        assert canvas is not None, "Canvas must be initialized before setup_connections"
        property_panel = mw._property_panel

        # Используем lambda или методы для перехвата аргументов, если нужно
        # Но так как сигнал mouse_position_changed передает аргументы, slot должен их принимать

        connections = [
            (mw._manager.shapes_changed, mw._on_shapes_changed),
            (mw._manager.selection_changed, mw._on_selection_changed),
            (mw._tool_manager.tool_changed, mw._on_tool_changed),
            (canvas.mouse_position_changed, mw._on_mouse_position_changed),
            (canvas.zoom_changed, mw._on_zoom_changed),
            (property_panel.properties_changed, mw._on_properties_changed),  # type: ignore[union-attr]
            # События мыши
            (canvas.mouse_pressed, mw._on_canvas_mouse_press),
            (canvas.mouse_moved, mw._on_canvas_mouse_move),
            (canvas.mouse_released, mw._on_canvas_mouse_release),
        ]

        for signal, slot in connections:
            signal.connect(slot)

        # Привязка к сцене (event filter) - важно для перехвата кликов по viewport, если это не делается в canvas
        # if canvas.viewport():
        # # canvas.viewport().installEventFilter(mw)
        # Убрано: canvas.viewport().installEventFilter(mw)
        # Причина: Пункт 2.3 плана. Обработка Ctrl+Scroll должна быть в Canvas,
        # чтобы избежать дублирования и проблем с событийной моделью Qt.
        # MainWindow больше не нужен как filter для viewport.

    # ==================================================================
    # Инструменты
    # ==================================================================

    def set_tool(self, tool_type: ToolTypeEnum):
        """Установить текущий инструмент и обновить состояние кнопок в UI."""
        mw = self._mw
        mw._tool_manager.current_tool = tool_type
        self._update_tool_buttons(tool_type.value)

    def _update_tool_buttons(self, tool_type: str):
        """Обновление состояния кнопок инструментов в UI."""
        mw = self._mw

        # Обновляем кнопку "Линии"
        btn_attr = "_btn_lines"
        if hasattr(mw, btn_attr):
            btn = getattr(mw, btn_attr)
            is_selected = tool_type.lower() in LINE_TOOLS
            btn.setChecked(is_selected)

        # Обновляем кнопку "Кривые"
        btn_attr = "_btn_curves"
        if hasattr(mw, btn_attr):
            btn = getattr(mw, btn_attr)
            is_selected = tool_type.lower() in CURVE_TOOLS
            btn.setChecked(is_selected)

        # Обновляем кнопку "Углы"
        btn_attr = "_btn_angle"
        if hasattr(mw, btn_attr):
            btn = getattr(mw, btn_attr)
            is_selected = tool_type.lower() in ANGLE_TOOLS
            btn.setChecked(is_selected)

        # Обновляем кнопку "Треугольники"
        btn_attr = "_btn_triangle"
        if hasattr(mw, btn_attr):
            btn = getattr(mw, btn_attr)
            is_selected = tool_type.lower() in TRIANGLE_TOOLS
            btn.setChecked(is_selected)

        # Обновляем кнопку "Трапеции"
        btn_attr = "_btn_trapezoid"
        if hasattr(mw, btn_attr):
            btn = getattr(mw, btn_attr)
            is_selected = tool_type.lower() in TRAPEZOID_TOOLS
            btn.setChecked(is_selected)

        # Обновляем кнопку "Графики"
        btn_attr = "_btn_graph"
        if hasattr(mw, btn_attr):
            btn = getattr(mw, btn_attr)
            is_selected = tool_type.lower() in GRAPH_TOOLS
            btn.setChecked(is_selected)

        # Обновляем кнопку "Правильные многоугольники"
        btn_attr = "_btn_regular_polygons"
        if hasattr(mw, btn_attr):
            btn = getattr(mw, btn_attr)
            is_selected = tool_type.lower() in REGULAR_POLYGON_TOOLS
            btn.setChecked(is_selected)

        # Обновляем кнопку "Платоновы тела"
        btn_attr = "_btn_platonic_solids"
        if hasattr(mw, btn_attr):
            btn = getattr(mw, btn_attr)
            is_selected = tool_type.lower() in PLATONIC_SOLID_TOOLS
            btn.setChecked(is_selected)

        # Обновляем кнопку "Тригонометрия"
        btn_attr = "_btn_trigonometry"
        if hasattr(mw, btn_attr):
            btn = getattr(mw, btn_attr)
            is_selected = tool_type.lower() in TRIGONOMETRY_TOOLS
            btn.setChecked(is_selected)

        # Обновляем кнопку "Четырёхугольники"
        btn_attr = "_btn_quadrilaterals"
        if hasattr(mw, btn_attr):
            btn = getattr(mw, btn_attr)
            is_selected = tool_type.lower() in QUADRILATERAL_TOOLS
            btn.setChecked(is_selected)

        # Обновляем остальные кнопки инструментов
        for tool in ToolTypeEnum:
            if (
                tool.value.lower() in LINE_TOOLS
                or tool.value.lower() in CURVE_TOOLS
                or tool.value.lower() in ANGLE_TOOLS
                or tool.value.lower() in TRIANGLE_TOOLS
                or tool.value.lower() in TRAPEZOID_TOOLS
                or tool.value.lower() in REGULAR_POLYGON_TOOLS
                or tool.value.lower() in PLATONIC_SOLID_TOOLS
                or tool.value.lower() in QUADRILATERAL_TOOLS
                or tool.value.lower() in TRIGONOMETRY_TOOLS
            ):
                continue
            btn_attr = f"_btn_{tool.value.lower()}"
            if hasattr(mw, btn_attr):
                btn = getattr(mw, btn_attr)
                is_selected = tool.value.lower() == tool_type.lower()
                btn.setChecked(is_selected)

    def get_tool_button(self, tool_type: ToolTypeEnum):
        """Получение кнопки инструмента по типу.

        Возвращает родительскую кнопку для групп инструментов
        (линии, кривые, углы и т.д.) или индивидуальную кнопку.
        """
        # Для всех типов линий возвращаем одну кнопку
        if tool_type.value.lower() in LINE_TOOLS:
            return getattr(self._mw, "_btn_lines", None)
        # Для всех типов кривых возвращаем одну кнопку
        if tool_type.value.lower() in CURVE_TOOLS:
            return getattr(self._mw, "_btn_curves", None)
        # Для всех типов углов возвращаем одну кнопку
        if tool_type.value.lower() in ANGLE_TOOLS:
            return getattr(self._mw, "_btn_angle", None)
        # Для всех типов треугольников возвращаем одну кнопку
        if tool_type.value.lower() in TRIANGLE_TOOLS:
            return getattr(self._mw, "_btn_triangle", None)
        # Для всех типов трапеций возвращаем одну кнопку
        if tool_type.value.lower() in TRAPEZOID_TOOLS:
            return getattr(self._mw, "_btn_trapezoid", None)
        # Для всех типов правильных многоугольников возвращаем одну кнопку
        if tool_type.value.lower() in REGULAR_POLYGON_TOOLS:
            return getattr(self._mw, "_btn_regular_polygons", None)
        # Для всех типов платоновых тел возвращаем одну кнопку
        if tool_type.value.lower() in PLATONIC_SOLID_TOOLS:
            return getattr(self._mw, "_btn_platonic_solids", None)
        # Для всех типов тригонометрии возвращаем одну кнопку
        if tool_type.value.lower() in TRIGONOMETRY_TOOLS:
            return getattr(self._mw, "_btn_trigonometry", None)
        # Для всех типов четырёхугольников возвращаем одну кнопку
        if tool_type.value.lower() in QUADRILATERAL_TOOLS:
            return getattr(self._mw, "_btn_quadrilaterals", None)
        btn_attr = f"_btn_{tool_type.value.lower()}"
        return getattr(self._mw, btn_attr, None)

    def on_tool_changed(self, tool_type: str):
        """Обработчик смены инструмента (из ToolManager)."""
        self._update_tool_buttons(tool_type)
        self.update_tool_label(tool_type)
        self._mw._event_manager.update_cursor()
        # Обновляем панель свойств при смене инструмента
        if self._mw._property_panel is not None:
            self._mw._property_panel.on_tool_changed(tool_type)

    def update_tool_label(self, tool_type: str):
        """Обновление подписи выбранного инструмента в статусбаре."""
        name = self.TOOL_NAMES.get(tool_type)
        if hasattr(self._mw, "_tool_label") and self._mw._tool_label is not None:
            self._mw._tool_label.setText(f"Инструмент: {name}")

    # ==================================================================
    # Обработчики сигналов
    # ==================================================================

    def on_shapes_changed(self):
        """Обработчик изменения списка фигур."""
        mw = self._mw
        mw._canvas_manager.sync_scene_with_manager()

        # Принудительная перерисовка сцены
        if mw._scene:
            mw._scene.update()

        self.update_statusbar()

    def on_selection_changed(self):
        """Обработчик изменения выделения."""
        mw = self._mw
        selected_count = len(mw._manager.selected_shapes)

        if selected_count == 0:
            mw._status_label.setText("Готово")  # type: ignore[union-attr]
        else:
            mw._status_label.setText(f"Выбрано фигур: {selected_count}")  # type: ignore[union-attr]

        # Обновляем панель свойств при изменении выделения
        self.update_property_panel()

        # Перерисовываем canvas — чтобы появились/исчезли ручки
        if mw._canvas:
            mw._canvas.viewport().update()

    def on_mouse_position_changed(self, x: float, y: float):
        """Обновление координат курсора в статусбаре."""
        self._mw._coords_label.setText(f"X: {x:.1f}  Y: {y:.1f}")  # type: ignore[union-attr]

    def on_zoom_changed(self, zoom_factor: float):
        """Обновление масштаба в статусбаре."""
        percentage = int(zoom_factor * 100)
        self._mw._zoom_label.setText(f"Масштаб: {percentage}%")  # type: ignore[union-attr]

    # ==================================================================
    # Операции с фигурами
    # ==================================================================

    def delete_selected(self):
        """Удаление выделенных фигур с undo."""
        self._mw._manager.delete_selected_undo()

    def copy_selected(self):
        """Копирование выделенных фигур."""
        self._mw._manager.copy_selected()

    def paste_clipboard(self):
        """Вставка из буфера обмена."""
        self._mw._manager.paste_from_clipboard()

    def cut_selected(self):
        """Вырезание выделенных фигур."""
        self._mw._manager.cut_selected()

    # ==================================================================
    # Undo / Redo
    # ==================================================================

    def undo(self):
        """Отмена последнего действия."""
        if self._mw._manager.undo_stack.canUndo:
            self._mw._manager.undo_stack.undo()
            self.update_statusbar()

    def redo(self):
        """Повтор отменённого действия."""
        if self._mw._manager.undo_stack.canRedo:
            self._mw._manager.undo_stack.redo()
            self.update_statusbar()

    def setup_undo_redo(self):
        """Настройка стека отмены/повтора и UI панели истории."""
        mw = self._mw
        undo_stack = QUndoStack(mw)
        mw._manager.undo_stack = undo_stack

        # Создаём QUndoView и привязываем к стеку
        undo_view = QUndoView(undo_stack)
        undo_view.setWindowTitle("История действий")

        # Находим правый док по title и заменяем содержимое
        for dock in mw.findChildren(QDockWidget):
            if "История действий" in dock.windowTitle():
                widget = dock.widget()
                if isinstance(widget, QTabWidget):
                    # Убираем временную заглушку и вставляем настоящий виджет истории
                    # Индекс 1 предполагается на основе предшествующего кода создания Main Window
                    if widget.count() > 1:
                        widget.removeTab(1)
                    widget.insertTab(1, undo_view, "История действий")
                break

    def cleanChanged(self, clean: bool):
        """Обработчик изменения чистоты стека undo для заголовка окна.

        Устанавливает флаг модификации окна (setWindowModified) в зависимости
        от того, есть ли несохранённые изменения.
        """
        mw = self._mw
        if not mw:
            return

        # Проверяем, существует ли объект.
        # Проверка onDestroyed или использование try/except для Qt объектов.
        # В PySide/PyQt, если объект уже удален, обращение к нему вызовет RuntimeError.
        # Можно попробовать поймать исключение или проверить валидность через Qt.
        # Самый надежный способ для Qt объектов - проверка на наличие родителя или статуса,
        # но так как QMainWindow может быть в процессе удаления, лучше обернуть в try/except.
        try:
            if self._mw._manager.undo_stack:
                if hasattr(mw, "setWindowModified"):
                    mw.setWindowModified(not clean)
        except RuntimeError:
            # Объект уже удален, игнорируем
            pass
        except AttributeError:
            # Атрибуты объекта могут быть уже недоступны
            pass

    # ==================================================================
    # Настройки вида
    # ==================================================================

    def toggle_grid(self, state: int):
        """Переключение видимости сетки."""
        visible = state == Qt.CheckState.Checked.value
        self._mw._settings.grid_visible = visible
        if self._mw._canvas:
            self._mw._canvas.viewport().update()
            self._mw._canvas.update()

    def toggle_snap(self, state: int):
        """Переключение привязки к сетке."""
        snap = state == Qt.CheckState.Checked.value
        self._mw._settings.snap_to_grid = snap
        # При переключении привязки можно пересчитать позиции текущих выделенных фигур, если нужно

    # ==================================================================
    # Панель свойств
    # ==================================================================

    def update_property_panel(self):
        """Обновление панели свойств для выделенных фигур."""
        mw = self._mw
        property_panel = mw._property_panel
        if property_panel is None:
            return

        selected_shapes = mw._manager.selected_shapes

        if selected_shapes:
            if len(selected_shapes) == 1:
                shape = selected_shapes[0]
                props = self.get_shape_properties_dict(shape)
                property_panel.set_properties(props)
            else:
                # Если выделено несколько фигур, панель может показывать "..." или общие свойства
                property_panel.set_multiple_shapes(selected_shapes)
        else:
            property_panel.clear()

    def get_shape_properties_dict(self, shape: BaseShape) -> dict:
        """Преобразование фигуры в словарь свойств."""
        # Оптимизация работы с QColor
        pen_color = self._color_to_tuple(shape.pen_color, default=(0, 0, 0))
        pen_width = shape.pen_width

        brush_color = self._color_to_tuple(shape.brush_color, default=None)

        rotation = shape.rotation

        result = {
            "pen_color": pen_color,
            "pen_width": pen_width,
            "brush_color": brush_color,
            "rotation": rotation,
        }

        # Добавляем тип фигуры и координаты
        try:
            shape_type_val = shape.shape_type.value
        except RecursionError:
            shape_type_val = "text"
        except Exception:
            shape_type_val = "unknown"
        result["_shape_type"] = shape_type_val

        # Для фигур с геометрией добавляем координаты и размеры из bounding_rect
        br = shape.bounding_rect()
        if not br.isEmpty():
            result["_x"] = br.left()
            result["_y"] = br.top()
            if shape_type_val == ShapeType.CIRCLE.value:
                # Для окружности храним реальный радиус напрямую
                result["_radius"] = shape.radius  # type: ignore[attr-defined]
            elif shape_type_val == ShapeType.CIRCUMSCRIBED_QUADRILATERAL.value:
                # Для описанного четырёхугольника храним реальный радиус напрямую
                result["_radius"] = shape.radius  # type: ignore[attr-defined]
            else:
                result["_width"] = br.width()
                result["_height"] = br.height()

        # Для дуги добавляем дополнительные параметры
        if shape_type_val == ShapeType.ARC.value:
            result["_radius"] = shape.radius  # type: ignore[attr-defined]
            result["_start_angle"] = shape.start_angle  # type: ignore[attr-defined]
            result["_end_angle"] = shape.end_angle  # type: ignore[attr-defined]

        # Для угла добавляем дополнительные параметры
        if shape_type_val == ShapeType.ANGLE.value:
            result["_side_a"] = shape.side_a  # type: ignore[attr-defined]
            result["_side_b"] = shape.side_b  # type: ignore[attr-defined]
            result["_angle_deg"] = shape.angle_deg  # type: ignore[attr-defined]
            if hasattr(shape, "angle_type"):
                result["_angle_type"] = shape.angle_type  # type: ignore[attr-defined]
            if hasattr(shape, "side_c"):
                result["_side_c"] = shape.side_c  # type: ignore[attr-defined]
            if hasattr(shape, "parallel_distance"):
                result["_parallel_distance"] = shape.parallel_distance  # type: ignore[attr-defined]

        # Для центрального угла добавляем дополнительные параметры
        if shape_type_val == ShapeType.ANGLE_CENTRAL.value:
            result["_radius"] = shape.radius  # type: ignore[attr-defined]
            result["_angle_deg"] = shape.angle_deg  # type: ignore[attr-defined]

        # Для текста добавляем свойства шрифта
        if shape_type_val == ShapeType.TEXT.value:
            if hasattr(shape, "font_family"):
                result["font_family"] = shape.font_family
            if hasattr(shape, "font_size"):
                result["font_size"] = shape.font_size
            if hasattr(shape, "font_weight"):
                result["font_weight"] = shape.font_weight
            if hasattr(shape, "italic"):
                result["italic"] = shape.italic
            if hasattr(shape, "underline"):
                result["underline"] = shape.underline
            if hasattr(shape, "strikethrough"):
                result["strikethrough"] = shape.strikethrough

        # Для формулы добавляем свойства шрифта
        if shape_type_val == ShapeType.FORMULA.value:
            if hasattr(shape, "fontset"):
                result["fontset"] = shape.fontset
            if hasattr(shape, "font_size"):
                result["font_size"] = shape.font_size

        return result

    def _color_to_tuple(self, color, default=None):
        """Вспомогательный метод для преобразования QColor в кортеж RGB."""
        if color is None:
            return default
        if isinstance(color, QColor):
            return (color.red(), color.green(), color.blue())
        if isinstance(color, tuple):
            return color
        return default

    def on_properties_changed(self):
        """Обработчик изменения свойств фигуры через панель свойств."""
        mw = self._mw
        selected_shapes = mw._manager.selected_shapes
        if not selected_shapes:
            return

        try:
            property_panel = mw._property_panel
            if property_panel is None:
                QMessageBox.warning(mw, "Ошибка", "Панель свойств не активирована")
                return

            new_properties = property_panel.get_updated_properties()

            if not new_properties:
                return

            # Используем созданную команду для изменения свойств
            selected_ids = {s.id for s in selected_shapes}

            if hasattr(mw._manager, "undo_stack"):
                from manager.undo_commands import ChangePropertiesCommand

                cmd = ChangePropertiesCommand(mw._manager, selected_ids, new_properties)
                mw._manager.undo_stack.push(cmd)
            else:
                # Fallback, если undo_stack нет (например, при инициализации)
                for shape in selected_shapes:
                    shape.apply_properties(new_properties)
                self.refresh_canvas()

            self.update_statusbar()

        except Exception as e:
            QMessageBox.warning(mw, "Ошибка", f"Не удалось применить свойства: {str(e)}")

    # ==================================================================
    # Привязка к сетке
    # ==================================================================

    def snap_to_grid(self, pos: QPointF) -> QPointF:
        """Привязка координат к сетке, если включена."""
        settings = self._mw._settings
        if settings.snap_to_grid and settings.grid_spacing > 0:
            spacing = settings.grid_spacing
            x = round(pos.x() / spacing) * spacing
            y = round(pos.y() / spacing) * spacing
            return QPointF(x, y)
        return pos

    def get_snapped_position(self, event) -> QPointF:
        """Получение позиции с учётом привязки к сетке."""
        if self._mw._canvas is None:
            return QPointF(0, 0)
        pos = self._mw._canvas.mapToScene(event.pos())
        return self.snap_to_grid(pos)

    # ==================================================================
    # Статусбар и холст
    # ==================================================================

    def update_statusbar(self):
        """Обновление статусбара."""
        if self._mw._status_label is None:
            return
        shape_count = len(self._mw._manager.shapes)
        self._mw._status_label.setText(f"Фигур: {shape_count}")

    def refresh_canvas(self):
        """Принудительное обновление холста."""
        if self._mw._canvas:
            self._mw._canvas.update()

    def reset_drawing_state(self):
        """Сброс состояния рисования."""
        mw = self._mw
        mw._is_drawing = False
        mw._last_mouse_pos = None
        mw._selection_rect_start = None
        mw._selection_start_pos = None
        mw._is_dragging = False
        mw._is_selecting = False
        mw._is_resizing = False
        mw._resize_shape = None

        if mw._event_manager:
            mw._event_manager.clear_temp_shape()
        if mw._tool_manager:
            mw._tool_manager.reset_current_shape()
