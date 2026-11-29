"""Базовый класс Shape — родитель для всех геометрических фигур."""

from __future__ import annotations

import copy
import math
from abc import ABC, abstractmethod
from enum import Enum
from typing import Any

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen

from tools.quadrilateral_tools import (
    draw_circumcircle as _draw_circumcircle,
)


class ShapeType(Enum):
    """Типы фигур."""

    POINT = "point"
    LINE = "line"
    RAY = "ray"
    INFINITE_LINE = "infinite_line"
    RECTANGLE = "rectangle"
    ELLIPSE = "ellipse"
    CIRCLE = "circle"
    POLYGON = "polygon"
    PENCIL = "pencil"
    POLYLINE = "polyline"
    ARC = "arc"
    PARABOLA = "parabola"
    HYPERBOLA = "hyperbola"
    TEXT = "text"
    TRIANGLE_EQUILATERAL = "triangle_equilateral"
    TRIANGLE_ISOSCELES = "triangle_isosceles"
    TRIANGLE_RIGHT = "triangle_right"
    TRIANGLE_OBTUSE = "triangle_obtuse"
    TRIANGLE_CONGRUENT = "triangle_congruent"
    TRIANGLE_SIMILAR = "triangle_similar"
    TRIANGLE_SHARYGIN = "triangle_sharygin"
    PARALLELOGRAM = "parallelogram"
    TRAPEZOID_ISOSCELES = "trapezoid_isosceles"
    TRAPEZOID = "trapezoid"
    ANGLE = "angle"
    ANGLE_CENTRAL = "angle_central"
    FORMULA = "formula"
    GRAPH = "graph"
    REGULAR_TRIANGLE = "regular_triangle"
    SQUARE = "square"
    REGULAR_PENTAGON = "regular_pentagon"
    REGULAR_HEXAGON = "regular_hexagon"
    TETRAHEDRON = "tetrahedron"
    CUBE = "cube"
    OCTAHEDRON = "octahedron"
    DODECAHEDRON = "dodecahedron"
    ICOSAHEDRON = "icosahedron"
    # 3D тела
    PARALLELEPIPED = "parallelepiped"
    SPHERE = "sphere"
    CYLINDER = "cylinder"
    CONE = "cone"
    PYRAMID = "pyramid"
    PRISM = "prism"
    TRUNCATED_CONE = "truncated_cone"
    TRUNCATED_PYRAMID = "truncated_pyramid"
    TRIGONOMETRIC_CIRCLE = "trigonometric_circle"
    UNIT_CIRCLE = "unit_circle"
    TRIG_CIRCLE_FULL = "trig_circle_full"
    RHOMBUS = "rhombus"
    QUADRILATERAL_IRREGULAR = "quadrilateral_irregular"
    CIRCUMSCRIBED_QUADRILATERAL = "circumscribed_quadrilateral"
    # Фракталы
    FRACTAL_KOCH = "fractal_koch"
    FRACTAL_SIERPINSKI_TRIANGLE = "fractal_sierpinski_triangle"
    FRACTAL_SIERPINSKI_CARPET = "fractal_sierpinski_carpet"
    FRACTAL_PYTHAGOREAN_TREE = "fractal_pythagorean_tree"
    FRACTAL_CANTOR_SET = "fractal_cantor_set"
    FRACTAL_MANDELBROT = "fractal_mandelbrot"
    FRACTAL_JULIA = "fractal_julia"
    FRACTAL_NEWTON = "fractal_newton"
    # Вписанные углы
    INSCRIBED_ANGLE_DIAMETER = "inscribed_angle_diameter"
    INSCRIBED_ANGLE_CHORD = "inscribed_angle_chord"


class HandleType(Enum):
    """Типы маркеров преобразования."""

    NONE = 0
    MOVE = 1
    TOP_LEFT = 2
    TOP_RIGHT = 3
    BOTTOM_LEFT = 4
    BOTTOM_RIGHT = 5
    TOP_CENTER = 6
    BOTTOM_CENTER = 7
    LEFT_CENTER = 8
    RIGHT_CENTER = 9
    ROTATION = 10


class BaseShape(ABC):
    """Абстрактный базовый класс для всех геометрических фигур."""

    def __init__(
        self,
        pen_color: tuple[int, int, int] = (0, 0, 0),
        pen_width: float = 2.0,
        brush_color: tuple[int, int, int] | None = None,
        selected: bool = False,
    ):
        # ID будет назначен менеджером фигур
        self.id: int = -1
        self._shape_type: ShapeType = self._get_shape_type()

        # Валидация входных данных
        if not math.isfinite(pen_width) or pen_width < 0.5:
            raise ValueError("Pen width must be a finite number >= 0.5")

        self._pen_color = QColor(*self._validate_color(pen_color))
        self._pen_width = pen_width
        self._brush_color = (
            QColor(*self._validate_color(brush_color)) if brush_color is not None else None
        )
        self._selected = selected
        self._rotation: float = 0.0  # угол поворота в градусах
        self._group_id: int | None = None

    @staticmethod
    def _validate_color(color: tuple[int, int, int]) -> tuple[int, int, int]:
        """Валидация цвета: проверка диапазона и типа."""
        if len(color) != 3:
            raise ValueError("Color must be a tuple of 3 integers")
        if not all(isinstance(c, int) and 0 <= c <= 255 for c in color):
            raise ValueError("Color components must be integers in range 0–255")
        return color

    @abstractmethod
    def _get_shape_type(self) -> ShapeType:
        """Возвращает тип фигуры (ShapeType). Должен быть переопределён в потомках."""
        pass

    @property
    def shape_type(self) -> ShapeType:
        """Возвращает тип фигуры."""
        return self._shape_type

    # ------------------------------------------------------------------
    # Свойства
    # ------------------------------------------------------------------

    @property
    def pen_color(self) -> QColor:
        """Возвращает QColor контура фигуры."""
        return self._pen_color

    @pen_color.setter
    def pen_color(self, color: tuple[int, int, int]) -> None:
        """Устанавливает цвет контура из кортежа (R, G, B)."""
        self._pen_color = QColor(*self._validate_color(color))

    @property
    def pen_width(self) -> float:
        """Возвращает толщину контура."""
        return self._pen_width

    @pen_width.setter
    def pen_width(self, w: float) -> None:
        """Устанавливает толщину контура (минимум 0.5)."""
        if w < 0.5:
            raise ValueError("Pen width must be at least 0.5")
        self._pen_width = w

    @property
    def brush_color(self) -> QColor | None:
        """Возвращает QColor заливки или None."""
        return self._brush_color

    @brush_color.setter
    def brush_color(self, color: tuple[int, int, int] | None) -> None:
        """Устанавливает цвет заливки из кортежа (R, G, B) или None."""
        if color is None:
            self._brush_color = None
        else:
            self._brush_color = QColor(*self._validate_color(color))

    @property
    def selected(self) -> bool:
        """Возвращает True если фигура выделена."""
        return self._selected

    @selected.setter
    def selected(self, value: bool) -> None:
        """Устанавливает состояние выделения фигуры."""
        self._selected = value

    @property
    def rotation(self) -> float:
        """Возвращает угол поворота в градусах."""
        return self._rotation

    @rotation.setter
    def rotation(self, angle: float) -> None:
        """Устанавливает угол поворота в градусах (0-360)."""
        self._rotation = angle % 360.0

    @property
    def group_id(self) -> int | None:
        """Возвращает ID группы или None если фигура не в группе."""
        return self._group_id

    @group_id.setter
    def group_id(self, gid: int | None) -> None:
        """Устанавливает ID группы для объединения фигур."""
        self._group_id = gid

    # ------------------------------------------------------------------
    # Абстрактные методы (должны реализовать потомки)
    # ------------------------------------------------------------------

    def set_end_point(self, x: float, y: float) -> None:
        """Задать конечную точку. Переопределяется в LineShape и др."""
        pass

    def set_size(self, width: float, height: float) -> None:
        """Задать размер. Переопределяется в EllipseShape, RectangleShape и др."""
        pass

    def add_vertex(self, x: float, y: float) -> None:
        """Добавить вершину. Переопределяется в PolygonShape, PolylineShape."""
        pass

    def _rotation_center(self) -> tuple[float, float] | None:
        """Возвращает центр поворота для фигуры.

        Возвращает None если поворот не поддерживается или
        центр может быть вычислён по вершинам.
        """
        return None

    def _draw_shape_content(self, painter: QPainter) -> None:
        """Рисует геометрию фигуры (без save/restore, pen/brush, selection).

        Переопределяется в потомках. Вызывается из шаблонного draw().
        """
        pass

    def draw(self, painter: QPainter) -> None:
        """Отрисовать фигуру с общей рамкой save/restore, pen/brush и selection.

        Шаблонный метод:
        1. painter.save()
        2. Создание pen/brush
        3. Применение поворота
        4. Вызов _draw_shape_content()
        5. Рамка выделения через _draw_selection_box()
        6. painter.restore()
        """
        painter.save()
        try:
            pen = QPen(self.pen_color, self.pen_width)
            painter.setPen(pen)
            if self.brush_color:
                painter.setBrush(QBrush(self.brush_color))
            else:
                painter.setBrush(Qt.BrushStyle.NoBrush)

            # Поворот
            rot_center = self._rotation_center()
            if abs(self._rotation) > 0.01 and rot_center is not None:
                cx, cy = rot_center
                painter.translate(cx, cy)
                painter.rotate(self._rotation)
                painter.translate(-cx, -cy)

            # Геометрия фигуры
            self._draw_shape_content(painter)

            # Рамка выделения
            self._draw_selection_box(painter)
        finally:
            painter.restore()

    @abstractmethod
    def move(self, dx: float, dy: float) -> None:
        """Переместить фигуру на (dx, dy)."""
        pass

    def rotate(self, angle: float, center: QPointF | None = None) -> None:
        """Повернуть фигуру на angle градусов."""
        self._rotation = (self._rotation + angle) % 360.0

    @abstractmethod
    def scale(self, factor: float, center: QPointF | None = None) -> None:
        """Масштабировать фигуру."""
        pass

    @abstractmethod
    def bounding_rect(self) -> QRectF:
        """Вернуть bounding box фигуры."""
        pass

    def get_handles(self) -> list[QPointF]:
        """Вернуть список маркеров преобразования."""
        return [QPointF(hx, hy) for hx, hy in self._handle_positions()]

    @abstractmethod
    def _handle_positions(self) -> list[tuple[float, float]]:
        """Позиции маркеров. Переопределяется в потомках."""
        pass

    def get_handle_type(self, point: QPointF, tolerance: float = 5.0) -> HandleType:
        """Определить тип маркера под указанной точкой."""
        for i, (hx, hy) in enumerate(self._handle_positions()):
            dx = point.x() - hx
            dy = point.y() - hy
            if math.sqrt(dx * dx + dy * dy) <= tolerance:
                handle_val = i + 2
                if handle_val <= HandleType.ROTATION.value:
                    return HandleType(handle_val)
        return HandleType.NONE

    @abstractmethod
    def apply_handle_transform(
        self,
        handle: HandleType,
        point: QPointF,
        mouse_pos: QPointF,
        shift_pressed: bool = False,
        vertex_index: int = -1,
    ) -> None:
        """Применить преобразование через маркер."""
        pass

    def set_arc_params(self, sx: float, sy: float, width: float, height: float) -> None:
        """Задать параметры дуги (переопределяется в ArcShape)."""
        pass

    # ------------------------------------------------------------------
    # Методы для записи/восстановления позиции (используются в undo)
    # ------------------------------------------------------------------

    def get_position_data(self) -> dict[str, Any]:
        """Вернуть словарь с координатами фигуры для записи в undo-стек.

        Переопределяется в потомках. Возвращает пустой словарь по умолчанию.
        """
        return {}

    def restore_position_data(self, data: dict[str, Any]) -> None:
        """Восстановить координаты фигуры из словаря, записанного get_position_data().

        Переопределяется в потомках. Ничего не делает по умолчанию.
        """
        pass

    def copy(self) -> BaseShape:
        """Создать глубокую копию фигуры с новым ID."""
        new_shape = copy.deepcopy(self)
        new_shape.id = -1  # ID будет назначен менеджером
        return new_shape

    def offset(self, dx: float, dy: float) -> None:
        """Переместить фигуру на (dx, dy). Универсальный метод для всех типов фигур."""
        self.move(dx, dy)

    def to_dict(self) -> dict[str, Any]:
        """Сериализовать фигуру в словарь."""
        return {
            "id": self.id,
            "type": self.shape_type.value,
            "pen_color": (
                self._pen_color.red(),
                self._pen_color.green(),
                self._pen_color.blue(),
            ),
            "pen_width": self._pen_width,
            "brush_color": (
                (
                    self._brush_color.red(),
                    self._brush_color.green(),
                    self._brush_color.blue(),
                )
                if self._brush_color is not None
                else None
            ),
            "rotation": self._rotation,
            "group_id": self._group_id,
            "selected": self._selected,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> BaseShape:
        """Десериализовать фигуру из словаря. Реализуется в потомках."""
        shape = cls(
            pen_color=data["pen_color"],
            pen_width=data["pen_width"],
            brush_color=data.get("brush_color"),
            selected=data.get("selected", False),
        )
        shape.id = data["id"]
        shape._rotation = data.get("rotation", 0.0)
        shape._group_id = data.get("group_id")
        return shape

    @staticmethod
    def _safe_rect(x: float, y: float, w: float, h: float) -> QRectF:
        """Создать QRectF, проверяя координаты на NaN/inf.

        Возвращает пустой QRectF() если любые координаты невалидны.
        """
        if not all(math.isfinite(v) for v in (x, y, w, h)):
            return QRectF()
        return QRectF(x, y, w, h)

    @staticmethod
    def _compute_bounding_padding(pen_width: float) -> float:
        """Вычислить отступ для bounding_rect."""
        return max(pen_width / 2 + 5, 6)

    def intersects(self, other: BaseShape) -> bool:
        """Проверить пересечение с другой фигурой (упрощённо через bounding box)."""
        return self.bounding_rect().intersects(other.bounding_rect())

    def get_properties(self) -> dict[str, Any]:
        """Вернуть свойства фигуры в виде словаря для панели свойств."""
        brush_color = None
        if self._brush_color is not None:
            brush_color = (
                self._brush_color.red(),
                self._brush_color.green(),
                self._brush_color.blue(),
            )
        return {
            "pen_color": (
                self._pen_color.red(),
                self._pen_color.green(),
                self._pen_color.blue(),
            ),
            "pen_width": self._pen_width,
            "pen_style": getattr(self, "_pen_style", 0),
            "brush_color": brush_color,
            "rotation": self._rotation,
        }

    def apply_properties(self, properties: dict[str, Any]) -> None:
        """Применить свойства, полученные из панели свойств."""
        if properties is None:
            return

        # Применяем цвет контура
        if "pen_color" in properties:
            pen_color = properties["pen_color"]
            # Конвертируем кортеж обратно в QColor через валидатор
            if isinstance(pen_color, tuple) and len(pen_color) == 3:
                self.pen_color = pen_color
            elif isinstance(pen_color, QColor):
                self.pen_color = (pen_color.red(), pen_color.green(), pen_color.blue())

        # Применяем толщину контура
        if "pen_width" in properties:
            self.pen_width = properties["pen_width"]

        # Применяем стиль линии
        if "pen_style" in properties:
            self._pen_style = properties["pen_style"]

        # Применяем цвет заливки
        if "brush_color" in properties:
            brush_color = properties["brush_color"]
            if brush_color is None:
                self.brush_color = None
            elif isinstance(brush_color, tuple) and len(brush_color) == 3:
                self.brush_color = brush_color
            elif isinstance(brush_color, QColor):
                self.brush_color = (
                    brush_color.red(),
                    brush_color.green(),
                    brush_color.blue(),
                )

        # Применяем поворот
        if "rotation" in properties:
            self.rotation = properties["rotation"]

    # ------------------------------------------------------------------
    # Общие вспомогательные методы для отрисовки
    # ------------------------------------------------------------------

    def _project_point_on_line(
        self, point: QPointF, line_p1: QPointF, line_p2: QPointF
    ) -> QPointF:
        """Проецирует точку на прямую, проходящую через line_p1 и line_p2."""
        dx = line_p2.x() - line_p1.x()
        dy = line_p2.y() - line_p1.y()
        length_sq = dx * dx + dy * dy
        if length_sq < 1e-10:
            return line_p1
        t = ((point.x() - line_p1.x()) * dx + (point.y() - line_p1.y()) * dy) / length_sq
        return QPointF(line_p1.x() + t * dx, line_p1.y() + t * dy)

    def _draw_vertex_labels(self, painter: QPainter) -> None:
        """Отрисовать подписи вершин."""
        if not self._vertices:
            return

        n = len(self._vertices)
        cx = sum(v.x() for v in self._vertices) / n
        cy = sum(v.y() for v in self._vertices) / n

        font = QFont()
        font.setFamily("Arial")
        font.setPointSizeF(9)
        painter.setFont(font)
        painter.setPen(QColor(50, 50, 50))

        offset = 16

        for i, v in enumerate(self._vertices):
            dx = v.x() - cx
            dy = v.y() - cy
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < 0.01:
                continue
            dx /= dist
            dy /= dist

            label_x = v.x() + dx * offset
            label_y = v.y() + dy * offset

            text_rect = QRectF(label_x - 10, label_y - 10, 20, 20)
            painter.drawText(
                text_rect,
                Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter,
                self._labels[i],
            )

    def _draw_diagonals(self, painter: QPainter) -> None:
        """Рисует диагонали четырёхугольника (пунктиром, синий цвет)."""
        from tools.drawing_styles import DIAGONAL_PEN

        if len(self._vertices) < 4:
            return

        A, B, C, D = (
            self._vertices[0],
            self._vertices[1],
            self._vertices[2],
            self._vertices[3],
        )

        painter.setPen(DIAGONAL_PEN)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        painter.drawLine(A, C)
        painter.drawLine(B, D)

    def _point_in_polygon(self, point: QPointF) -> bool:
        """Проверка точки в выпуклом полигоне (ray casting)."""
        n = len(self._vertices)
        inside = False
        x, y = point.x(), point.y()

        p1x, p1y = self._vertices[0].x(), self._vertices[0].y()
        for i in range(1, n + 1):
            p2x, p2y = self._vertices[i % n].x(), self._vertices[i % n].y()
            if y > min(p1y, p2y):
                if y <= max(p1y, p2y):
                    if x <= max(p1x, p2x):
                        if p1y != p2y:
                            xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                            if p1x == p2x or x <= xinters:
                                inside = not inside
                        elif p1x == p2x:
                            inside = not inside
            p1x, p1y = p2x, p2y

        return inside

    def draw_circumcircle(self, painter: QPainter) -> None:
        """Рисует описанную окружность (обёртка над _draw_circumcircle)."""
        _draw_circumcircle(painter, self)

    def _draw_axes(self, painter: QPainter) -> None:
        """Рисует координатные оси с стрелками (для тригонометрических окружностей)."""
        pen = QPen(
            QColor(self.pen_color.red(), self.pen_color.green(), self.pen_color.blue()),
            max(self.pen_width, 1.5),
        )
        painter.setPen(pen)

        r = self._radius
        ext = r * 0.15

        # Ось X
        painter.drawLine(
            QPointF(self._cx - r - ext, self._cy),
            QPointF(self._cx + r + ext, self._cy),
        )
        # Ось Y
        painter.drawLine(
            QPointF(self._cx, self._cy - r - ext),
            QPointF(self._cx, self._cy + r + ext),
        )

        # Стрелки
        arrow_size = 8
        # Стрелка X (вправо)
        painter.drawLine(
            QPointF(self._cx + r + ext, self._cy),
            QPointF(self._cx + r + ext - arrow_size, self._cy - arrow_size / 2),
        )
        painter.drawLine(
            QPointF(self._cx + r + ext, self._cy),
            QPointF(self._cx + r + ext - arrow_size, self._cy + arrow_size / 2),
        )
        # Стрелка Y (вверх)
        painter.drawLine(
            QPointF(self._cx, self._cy - r - ext),
            QPointF(self._cx - arrow_size / 2, self._cy - r - ext + arrow_size),
        )
        painter.drawLine(
            QPointF(self._cx, self._cy - r - ext),
            QPointF(self._cx + arrow_size / 2, self._cy - r - ext + arrow_size),
        )

    def _draw_circle(self, painter: QPainter) -> None:
        """Рисует окружность."""
        pen = QPen(
            QColor(self.pen_color.red(), self.pen_color.green(), self.pen_color.blue()),
            max(self.pen_width, 2),
        )
        painter.setPen(pen)
        painter.drawEllipse(
            QPointF(self._cx, self._cy),
            self._radius,
            self._radius,
        )

    def _draw_selection_box(self, painter: QPainter) -> None:
        """Рисует рамку выделения (синие квадратики на маркерах)."""
        if not self._selected:
            return
        pen = QPen(QColor(0, 120, 255), 1)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for hx, hy in self._handle_positions():
            painter.drawRect(int(hx) - 4, int(hy) - 4, 8, 8)

    def _draw_common(
        self,
        painter: QPainter,
        rotation_center: tuple[float, float] | None = None,
    ) -> None:
        """Общий шаблон отрисовки четырёхугольников.

        Вызывается из draw() после save(). Рисует:
        - перо/кисть
        - поворот
        - маркеры вершин
        - подписи вершин
        - рамку выделения

        Подкласс должен вызвать painter.save() до и painter.restore() после.
        """
        pen = QPen(self.pen_color, self.pen_width)
        painter.setPen(pen)
        if self.brush_color:
            painter.setBrush(QBrush(self.brush_color))
        else:
            painter.setBrush(Qt.BrushStyle.NoBrush)

        # Поворот
        if abs(self._rotation) > 0.01 and len(self._vertices) > 0:
            if rotation_center is not None:
                cx, cy = rotation_center
            else:
                cx = sum(v.x() for v in self._vertices) / len(self._vertices)
                cy = sum(v.y() for v in self._vertices) / len(self._vertices)
            painter.translate(cx, cy)
            painter.rotate(self._rotation)
            painter.translate(-cx, -cy)

        # Маркеры вершин
        pen.setColor(QColor(80, 80, 80))
        pen.setWidth(1)
        painter.setPen(pen)
        painter.setBrush(QBrush(QColor(255, 255, 255)))
        for v in self._vertices:
            painter.drawEllipse(v, 3, 3)

        # Подписи вершин
        self._draw_vertex_labels(painter)

        # Рамка выделения
        self._draw_selection_box(painter)

    @staticmethod
    def _dist_to_segment(
        px: float, py: float, x1: float, y1: float, x2: float, y2: float
    ) -> float:
        """Вычислить расстояние от точки (px, py) до отрезка [x1,y1)-(x2,y2)."""
        dx, dy = x2 - x1, y2 - y1
        lsq = dx * dx + dy * dy
        if lsq == 0:
            return math.hypot(px - x1, py - y1)
        t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / lsq))
        proj_x = x1 + t * dx
        proj_y = y1 + t * dy
        return math.hypot(px - proj_x, py - proj_y)

    @staticmethod
    def _rotate_vertices(
        vertices: list, center_x: float, center_y: float, angle_deg: float
    ) -> None:
        """Повернуть все вершины списка на angle_deg вокруг центра.

        Метод изменяет вершины на месте.
        """
        rad = math.radians(angle_deg)
        cos_a, sin_a = math.cos(rad), math.sin(rad)
        for v in vertices:
            dx = v.x() - center_x
            dy = v.y() - center_y
            v.setX(center_x + dx * cos_a - dy * sin_a)
            v.setY(center_y + dx * sin_a + dy * cos_a)

    @staticmethod
    def _scale_vertices(vertices: list, center_x: float, center_y: float, factor: float) -> None:
        """Масштабировать все вершины списка относительно центра.

        Метод изменяет вершины на месте.
        """
        for v in vertices:
            v.setX(center_x + (v.x() - center_x) * factor)
            v.setY(center_y + (v.y() - center_y) * factor)

    @staticmethod
    def _center_of_vertices(vertices: list) -> tuple[float, float]:
        """Вычислить центр масс списка вершин."""
        if not vertices:
            return 0.0, 0.0
        cx = sum(v.x() for v in vertices) / len(vertices)
        cy = sum(v.y() for v in vertices) / len(vertices)
        return cx, cy

    @staticmethod
    def _apply_rect_handle(
        handle: HandleType,
        dx: float,
        dy: float,
        x: float,
        y: float,
        width: float,
        height: float,
        shift_pressed: bool = False,
    ) -> tuple[float, float, float, float]:
        """Применить трансформацию маркера к прямоугольной фигуре.

        Возвращает кортеж (new_x, new_y, new_width, new_height).
        Поддерживает угловые и центральные маркеры с Shift для сохранения пропорций.
        """
        nx, ny, nw, nh = x, y, width, height

        if handle == HandleType.TOP_LEFT:
            if shift_pressed:
                delta = max(abs(dx), abs(dy))
                dx = -delta
                dy = -delta
            nx += dx
            ny += dy
            nw -= dx
            nh -= dy
        elif handle == HandleType.TOP_RIGHT:
            if shift_pressed:
                delta = max(abs(dx), abs(dy))
                dx = delta
                dy = -delta
            ny += dy
            nw += dx
            nh -= dy
        elif handle == HandleType.BOTTOM_LEFT:
            if shift_pressed:
                delta = max(abs(dx), abs(dy))
                dx = -delta
                dy = delta
            nx += dx
            nw -= dx
            nh += dy
        elif handle == HandleType.BOTTOM_RIGHT:
            if shift_pressed:
                delta = max(abs(dx), abs(dy))
                dx = delta
                dy = delta
            nw += dx
            nh += dy
        elif handle == HandleType.LEFT_CENTER:
            nx += dx
            nw -= dx
        elif handle == HandleType.RIGHT_CENTER:
            nw += dx
        elif handle == HandleType.TOP_CENTER:
            ny += dy
            nh -= dy
        elif handle == HandleType.BOTTOM_CENTER:
            nh += dy

        # Защита от слишком малых размеров
        if abs(nw) < 0.1:
            if nw < 0:
                nx += nw
                nw = -nw
            if nw < 0.1:
                nw = 0.1
        if abs(nh) < 0.1:
            if nh < 0:
                ny += nh
                nh = -nh
            if nh < 0.1:
                nh = 0.1

        return nx, ny, nw, nh


# ====================================================================
# Названия фигур на русском
# ====================================================================

SHAPE_NAMES_RU: dict[str, str] = {
    "point": "Точка",
    "line": "Отрезок",
    "ray": "Луч",
    "infinite_line": "Прямая",
    "rectangle": "Прямоугольник",
    "ellipse": "Эллипс",
    "circle": "Окружность",
    "polygon": "Контур",
    "pencil": "Карандаш",
    "polyline": "Ломаная",
    "arc": "Дуга",
    "parabola": "Парабола",
    "hyperbola": "Гипербола",
    "text": "Текст",
    "triangle_equilateral": "Правильный треугольник",
    "triangle_isosceles": "Равнобедренный треугольник",
    "triangle_right": "Прямоугольный треугольник",
    "triangle_obtuse": "Тупоугольный треугольник",
    "triangle_congruent": "Два равных треугольника",
    "triangle_similar": "Два подобных треугольника",
    "triangle_sharygin": "Треугольник Шарыгина",
    "parallelogram": "Параллелограмм",
    "trapezoid_isosceles": "Равнобедренная трапеция",
    "trapezoid": "Трапеция",
    "angle": "Угол",
    "angle_central": "Центральный угол",
    "formula": "Формула",
    "graph": "График",
    "regular_triangle": "Правильный треугольник",
    "square": "Квадрат",
    "regular_pentagon": "Правильный пятиугольник",
    "regular_hexagon": "Правильный шестиугольник",
    "tetrahedron": "Тетраэдр",
    "cube": "Куб",
    "octahedron": "Октаэдр",
    "dodecahedron": "Додекаэдр",
    "icosahedron": "Икосаэдр",
    "trigonometric_circle": "Тригонометрическая окружность",
    "unit_circle": "Единичная окружность",
    "trig_circle_full": "Тригонометрическая окружность с осями tg и ctg",
    "rhombus": "Ромб",
    "quadrilateral_irregular": "Неправильный четырёхугольник",
    "circumscribed_quadrilateral": "Описанный четырёхугольник",
    # 3D тела
    "parallelepiped": "Параллелепипед",
    "sphere": "Сфера",
    "cylinder": "Цилиндр",
    "cone": "Конус",
    "pyramid": "Пирамида",
    "prism": "Призма",
    "truncated_cone": "Усечённый конус",
    "truncated_pyramid": "Усечённая пирамида",
    # Фракталы
    "fractal_koch": "Снежинка Коха",
    "fractal_sierpinski_triangle": "Треугольник Серпинского",
    "fractal_sierpinski_carpet": "Ковёр Серпинского",
    "fractal_pythagorean_tree": "Дерево Пифагора",
    "fractal_cantor_set": "Множество Кантора",
    "fractal_mandelbrot": "Множество Мандельброта",
    "fractal_julia": "Множество Жюлиа",
    "fractal_newton": "Бассейны Ньютона",
    # Вписанные углы
    "inscribed_angle_diameter": "Вписанный угол на диаметре",
    "inscribed_angle_chord": "Вписанный угол на хорде",
}
