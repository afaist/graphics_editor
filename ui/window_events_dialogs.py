"""Диалоги создания фигур и фабрика фигур по параметрам."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from PySide6.QtCore import QPointF

from shapes.angle_shape import AngleShape
from shapes.arc_shape import ArcShape
from shapes.parallelogram_shape import ParallelogramShape
from shapes.platonic_solid_shape import PlatonicSolidShape
from shapes.rectangle_shape import RectangleShape
from shapes.rhombus_shape import RhombusShape
from shapes.trapezoid_shape import TrapezoidShape
from shapes.triangle_shape import TriangleShape
from tools.tool_types import ToolType

if TYPE_CHECKING:
    from shapes.quadrilateral_shape import QuadrilateralShape
    from ui.main_window import MainWindow


class DialogManager:
    """Управление диалогами ввода параметров фигур и созданием фигур."""

    def __init__(self, main_window: MainWindow):
        self._mw = main_window

    # ------------------------------------------------------------------
    # Вспомогательные методы построения фигур
    # ------------------------------------------------------------------

    @staticmethod
    def _build_rhombus_from_params(params: dict) -> list[tuple[float, float]]:
        """Построить вершины ромба из стороны и угла."""
        side_a = params.get("side_a", 120)
        angle_deg = params.get("angle_deg", 60)
        # Конвертируем сторону и угол в полу-диагонали
        angle_rad = math.radians(angle_deg / 2.0)
        dx = side_a * math.cos(angle_rad)
        dy = side_a * math.sin(angle_rad)
        # Сохраняем для kwargs_fn
        params["_dx"] = dx
        params["_dy"] = dy
        return RhombusShape.build(dx, dy)

    # ------------------------------------------------------------------
    # Оркестрация диалогов
    # ------------------------------------------------------------------

    def show_shape_dialog(self, tool_type, pos: QPointF) -> None:
        """Показывает диалог ввода параметров и создаёт фигуру."""
        mw = self._mw
        from ui.shape_dialogs import create_dialog_for_tool

        dialog = create_dialog_for_tool(tool_type)
        if dialog is None:
            # Фигуры без диалога — создаём с параметрами по умолчанию
            params: dict = {}
            if tool_type == ToolType.SQUARE:
                params = {"num_sides": 4, "radius": 100}
            shape = self._create_shape_from_params(tool_type, params, pos)
            if shape:
                mw.add_shape(shape)
            mw._event_manager._drawing.clear_temp_shape()
            return

        # Делаем главное окно родителем
        dialog.setParent(mw)
        dialog.setWindowTitle(dialog.windowTitle())

        from PySide6.QtWidgets import QDialog

        if dialog.exec() == QDialog.DialogCode.Accepted:
            params = dialog.get_params()
            # Для треугольников используем выбранный тип из диалога
            if tool_type in (
                ToolType.TRIANGLE_EQUILATERAL,
                ToolType.TRIANGLE_ISOSCELES,
                ToolType.TRIANGLE_RIGHT,
                ToolType.TRIANGLE_OBTUSE,
            ):
                triangle_type = params.get("triangle_type", "equilateral")
                type_map = {
                    "equilateral": ToolType.TRIANGLE_EQUILATERAL,
                    "isosceles": ToolType.TRIANGLE_ISOSCELES,
                    "right": ToolType.TRIANGLE_RIGHT,
                    "obtuse": ToolType.TRIANGLE_OBTUSE,
                }
                actual_tool_type = type_map.get(triangle_type, ToolType.TRIANGLE_EQUILATERAL)
            else:
                actual_tool_type = tool_type
            shape = self._create_shape_from_params(actual_tool_type, params, pos)
            if shape:
                mw.add_shape(shape)

        mw._event_manager._drawing.clear_temp_shape()

    # ------------------------------------------------------------------
    # Фабрика фигур по параметрам
    # ------------------------------------------------------------------

    def _create_shape_from_params(self, tool_type, params: dict, pos: QPointF):
        """Создаёт фигуру по параметрам из диалога."""
        mw = self._mw
        pen_color = mw._settings.default_pen_color
        pen_width = mw._settings.default_pen_width
        brush_color = mw._settings.default_brush_color

        # Фигуры с вершинами: (build_fn, center_div, type_name, kwargs_fn)
        vertex_shapes: dict[ToolType, tuple] = {
            ToolType.TRIANGLE_EQUILATERAL: (
                lambda p: TriangleShape.build_equilateral(p.get("side_a", 100)),
                3,
                "equilateral",
                lambda p: {
                    "side_a": p.get("side_a", 100),
                    "draw_height": p.get("draw_height", False),
                    "draw_median": p.get("draw_median", False),
                    "draw_bisector": p.get("draw_bisector", False),
                    "vertex_index": p.get("vertex_index", 0),
                    "draw_circumscribed": p.get("draw_circumscribed", False),
                    "draw_inscribed": p.get("draw_inscribed", False),
                    "draw_angles": p.get("draw_angles", False),
                },
            ),
            ToolType.TRIANGLE_ISOSCELES: (
                lambda p: TriangleShape.build_isosceles(
                    p.get("side_a", 150), p.get("height", 86.6)
                ),
                3,
                "isosceles",
                lambda p: {
                    "side_a": p.get("side_a", 150),
                    "height": p.get("height", 86.6),
                    "draw_height": p.get("draw_height", False),
                    "draw_median": p.get("draw_median", False),
                    "draw_bisector": p.get("draw_bisector", False),
                    "vertex_index": p.get("vertex_index", 0),
                    "draw_circumscribed": p.get("draw_circumscribed", False),
                    "draw_inscribed": p.get("draw_inscribed", False),
                    "draw_angles": p.get("draw_angles", False),
                },
            ),
            ToolType.TRIANGLE_RIGHT: (
                lambda p: TriangleShape.build_right(p.get("side_a", 100), p.get("side_b", 100)),
                3,
                "right",
                lambda p: {
                    "side_a": p.get("side_a", 100),
                    "side_b": p.get("side_b", 100),
                    "draw_height": p.get("draw_height", False),
                    "draw_median": p.get("draw_median", False),
                    "draw_bisector": p.get("draw_bisector", False),
                    "vertex_index": p.get("vertex_index", 0),
                    "draw_circumscribed": p.get("draw_circumscribed", False),
                    "draw_inscribed": p.get("draw_inscribed", False),
                    "draw_angles": p.get("draw_angles", False),
                },
            ),
            ToolType.TRIANGLE_OBTUSE: (
                lambda p: TriangleShape.build_obtuse(
                    p.get("side_a", 100), p.get("side_b", 100), p.get("angle_deg", 120)
                ),
                3,
                "obtuse",
                lambda p: {
                    "side_a": p.get("side_a", 100),
                    "side_b": p.get("side_b", 100),
                    "angle_deg": p.get("angle_deg", 120),
                    "draw_height": p.get("draw_height", False),
                    "draw_median": p.get("draw_median", False),
                    "draw_bisector": p.get("draw_bisector", False),
                    "vertex_index": p.get("vertex_index", 0),
                    "draw_circumscribed": p.get("draw_circumscribed", False),
                    "draw_inscribed": p.get("draw_inscribed", False),
                    "draw_angles": p.get("draw_angles", False),
                },
            ),
            ToolType.PARALLELOGRAM: (
                lambda p: ParallelogramShape.build(
                    p.get("side_a", 150), p.get("side_b", 100), p.get("angle_deg", 60)
                ),
                4,
                None,
                lambda p: {
                    "side_a": p.get("side_a", 150),
                    "side_b": p.get("side_b", 100),
                    "angle_deg": p.get("angle_deg", 60),
                    "show_heights": p.get("show_heights", False),
                    "show_diagonals": p.get("show_diagonals", False),
                    "show_circumcircle": p.get("show_circumcircle", False),
                    "height_from_vertex": p.get("height_from_vertex", -1),
                    "bisector_vertex_index": p.get("bisector_vertex_index", -1),
                },
            ),
            ToolType.TRAPEZOID: (
                lambda p: TrapezoidShape.build_scalene(
                    p.get("top_width", 100),
                    p.get("bottom_width", 200),
                    p.get("height", 100),
                    p.get("offset_left", 0),
                ),
                4,
                "scalene",
                lambda p: {
                    "trapezoid_type": "scalene",
                    "top_width": p.get("top_width", 100),
                    "bottom_width": p.get("bottom_width", 200),
                    "height": p.get("height", 100),
                    "offset_left": p.get("offset_left", 0),
                    "show_midline": p.get("show_midline", False),
                    "show_heights": p.get("show_heights", False),
                    "show_diagonals": p.get("show_diagonals", False),
                    "show_circumcircle": p.get("show_circumcircle", False),
                    "height_from_vertex": p.get("height_from_vertex", -1),
                    "bisector_vertex_index": p.get("bisector_vertex_index", -1),
                },
            ),
            ToolType.TRAPEZOID_ISOSCELES: (
                lambda p: TrapezoidShape.build_isosceles(
                    p.get("base_a", 200), p.get("base_b", 100), p.get("angle_deg", 60)
                ),
                4,
                "isosceles",
                lambda p: {
                    "trapezoid_type": "isosceles",
                    "base_a": p.get("base_a", 200),
                    "base_b": p.get("base_b", 100),
                    "angle_deg": p.get("angle_deg", 60),
                    "show_midline": p.get("show_midline", False),
                    "show_heights": p.get("show_heights", False),
                    "show_diagonals": p.get("show_diagonals", False),
                    "show_circumcircle": p.get("show_circumcircle", False),
                    "height_from_vertex": p.get("height_from_vertex", -1),
                    "bisector_vertex_index": p.get("bisector_vertex_index", -1),
                },
            ),
            ToolType.RHOMBUS: (
                lambda p: self._build_rhombus_from_params(p),
                4,
                None,
                lambda p: {
                    "dx": p.get("_dx", 100),
                    "dy": p.get("_dy", 75),
                    "show_heights": p.get("show_heights", False),
                    "show_diagonals": p.get("show_diagonals", False),
                    "height_from_vertex": p.get("height_from_vertex", -1),
                    "bisector_vertex_index": p.get("bisector_vertex_index", -1),
                },
            ),
        }

        if tool_type in vertex_shapes:
            build_fn, center_div, type_name, kwargs_fn = vertex_shapes[tool_type]
            raw = build_fn(params)
            kwargs = kwargs_fn(params)

            if tool_type in (
                ToolType.TRIANGLE_EQUILATERAL,
                ToolType.TRIANGLE_ISOSCELES,
                ToolType.TRIANGLE_RIGHT,
                ToolType.TRIANGLE_OBTUSE,
            ):
                centered = TriangleShape.center_vertices(raw)
                centered = TriangleShape.flip_y(centered)
                centered = TriangleShape.order_vertices_clockwise(centered)
            elif tool_type == ToolType.PARALLELOGRAM:
                centered = ParallelogramShape.center_vertices(raw)
                centered = ParallelogramShape.order_vertices_clockwise(centered)
            elif tool_type == ToolType.RHOMBUS:
                centered = RhombusShape.center_vertices(raw)
                centered = RhombusShape.order_vertices_clockwise(centered)
            else:
                centered = TrapezoidShape.center_vertices(raw)
                centered = TrapezoidShape.order_vertices_clockwise(centered)

            cx = sum(v[0] for v in centered) / center_div
            cy = sum(v[1] for v in centered) / center_div
            offset_x = pos.x() - cx
            offset_y = pos.y() - cy
            vertices = [(v[0] + offset_x, v[1] + offset_y) for v in centered]
            kwargs["vertices"] = vertices
            kwargs["pen_color"] = pen_color
            kwargs["pen_width"] = pen_width
            kwargs["brush_color"] = brush_color
            if type_name is not None and tool_type in (
                ToolType.TRIANGLE_EQUILATERAL,
                ToolType.TRIANGLE_ISOSCELES,
                ToolType.TRIANGLE_RIGHT,
                ToolType.TRIANGLE_OBTUSE,
            ):
                kwargs["triangle_type"] = type_name

            if tool_type in (
                ToolType.TRIANGLE_EQUILATERAL,
                ToolType.TRIANGLE_ISOSCELES,
                ToolType.TRIANGLE_RIGHT,
                ToolType.TRIANGLE_OBTUSE,
            ):
                return TriangleShape(**kwargs)
            elif tool_type == ToolType.PARALLELOGRAM:
                return ParallelogramShape(**kwargs)
            elif tool_type == ToolType.RHOMBUS:
                return RhombusShape(
                    center=(pos.x(), pos.y()),
                    **{k: v for k, v in kwargs.items() if k != "vertices"},
                )
            else:
                return TrapezoidShape(**kwargs)

        # Неправильный четырёхугольник
        if tool_type == ToolType.QUADRILATERAL_IRREGULAR:
            return self._create_quadrilateral(params, pos, pen_color, pen_width, brush_color)

        # Два равных треугольника
        if tool_type == ToolType.TRIANGLE_CONGRUENT:
            from shapes.congruent_triangles_shape import CongruentTrianglesShape

            side_a = params.get("side_a", 100)
            side_b = params.get("side_b", 100)
            angle_deg = params.get("angle_deg", 30)
            raw_vertices1 = TriangleShape.build_obtuse(side_a, side_b, angle_deg)
            centered1 = TriangleShape.center_vertices(raw_vertices1)
            centered1 = TriangleShape.flip_y(centered1)
            centered1 = TriangleShape.order_vertices_clockwise(centered1)
            cx1 = sum(v[0] for v in centered1) / 3
            cy1 = sum(v[1] for v in centered1)
            shifted1 = [(v[0] - cx1 + pos.x(), v[1] - cy1 + pos.y()) for v in centered1]

            # Второй треугольник — копия, сдвинутая вправо на ширину первого + 3*зазор
            min_x1 = min(v[0] for v in shifted1)
            max_x1 = max(v[0] for v in shifted1)
            width1 = max_x1 - min_x1
            gap = width1 * 0.2
            shifted2 = [(v[0] + width1 + 3 * gap, v[1]) for v in shifted1]

            return CongruentTrianglesShape(
                vertices1=shifted1,
                vertices2=shifted2,
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
            )

        # Два подобных треугольника
        if tool_type == ToolType.TRIANGLE_SIMILAR:
            from shapes.similar_triangles_shape import SimilarTrianglesShape

            side_a = params.get("side_a", 100)
            side_b = params.get("side_b", 100)
            angle_deg = params.get("angle_deg", 30)
            ratio = params.get("similarity_ratio", 2.0)
            raw_vertices1 = TriangleShape.build_obtuse(side_a, side_b, angle_deg)
            centered1 = TriangleShape.center_vertices(raw_vertices1)
            centered1 = TriangleShape.flip_y(centered1)
            centered1 = TriangleShape.order_vertices_clockwise(centered1)
            cx1 = sum(v[0] for v in centered1) / 3
            cy1 = sum(v[1] for v in centered1)
            shifted1 = [(v[0] - cx1 + pos.x(), v[1] - cy1 + pos.y()) for v in centered1]

            # Второй треугольник — масштабированный
            raw_vertices2 = [(v[0] * ratio, v[1] * ratio) for v in raw_vertices1]
            centered2 = TriangleShape.center_vertices(raw_vertices2)
            centered2 = TriangleShape.flip_y(centered2)
            centered2 = TriangleShape.order_vertices_clockwise(centered2)

            # Позиция: левый край второго = правый край первого + 3*зазор
            min_x1 = min(v[0] for v in shifted1)
            max_x1 = max(v[0] for v in shifted1)
            width1 = max_x1 - min_x1
            gap = width1 * 0.2

            # Выравнивание по нижней грани (max Y)
            max_y1 = max(v[1] for v in shifted1)

            # Вычисляем bounding box второго треугольника (до сдвига)
            min_x2 = min(v[0] for v in centered2)
            max_y2 = max(v[1] for v in centered2)

            # Сдвиг: левый край второго = правый край первого + 3*gap
            shift_x = max_x1 + 3 * gap - min_x2
            # Выравнивание по нижней грани
            shift_y = max_y1 - max_y2

            shifted2 = [(v[0] + shift_x, v[1] + shift_y) for v in centered2]

            return SimilarTrianglesShape(
                vertices1=shifted1,
                vertices2=shifted2,
                similarity_ratio=ratio,
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
            )

        # Треугольник Шарыгина
        if tool_type == ToolType.TRIANGLE_SHARYGIN:
            from shapes.sharygin_triangle_shape import SharyginTriangleShape

            size = params.get("size", 200)
            raw_vertices = TriangleShape.build_equilateral(size)
            centered = TriangleShape.center_vertices(raw_vertices)
            centered = TriangleShape.flip_y(centered)
            centered = TriangleShape.order_vertices_clockwise(centered)
            cx = sum(v[0] for v in centered) / 3
            cy = sum(v[1] for v in centered)
            shifted = [(v[0] - cx + pos.x(), v[1] - cy + pos.y()) for v in centered]

            return SharyginTriangleShape(
                vertices=shifted,
                size=size,
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
            )

        # Простые фигуры без вершин
        if tool_type == ToolType.ARC:
            return ArcShape(
                cx=pos.x(),
                cy=pos.y(),
                radius=params.get("radius", 100),
                start_angle=params.get("start_angle", 0),
                end_angle=params.get("end_angle", 180),
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
            )

        # Фракталы
        # Названия фракталов для заголовков
        _FRACTAL_TITLES: dict[ToolType, str] = {
            ToolType.FRACTAL_KOCH: "Снежинка Коха",
            ToolType.FRACTAL_SIERPINSKI_TRIANGLE: "Треугольник Серпинского",
            ToolType.FRACTAL_SIERPINSKI_CARPET: "Ковёр Серпинского",
            ToolType.FRACTAL_PYTHAGOREAN_TREE: "Дерево Пифагора",
            ToolType.FRACTAL_CANTOR_SET: "Множество Кантора",
            ToolType.FRACTAL_MANDELBROT: "Множество Мандельброта",
            ToolType.FRACTAL_JULIA: "Множество Жюлиа",
            ToolType.FRACTAL_NEWTON: "Бассейны Ньютона",
        }

        if tool_type == ToolType.FRACTAL_KOCH:
            from shapes.fractal_shape import VectorFractalShape
            from tools.fractal_tools import generate_koch_snowflake

            depth = params.get("depth", 4)
            size = params.get("size", 300)
            segments = generate_koch_snowflake(pos.x(), pos.y(), size / 2, depth)
            return VectorFractalShape(
                segments=segments,
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
                fractal_type="fractal_koch",
                title=_FRACTAL_TITLES.get(tool_type, ""),
            )

        if tool_type == ToolType.FRACTAL_SIERPINSKI_TRIANGLE:
            from shapes.fractal_shape import VectorFractalShape
            from tools.fractal_tools import generate_sierpinski_triangle

            depth = params.get("depth", 5)
            size = params.get("size", 300)
            # Создаём равносторонний треугольник
            h = size * math.sqrt(3) / 2
            x1, y1 = pos.x(), pos.y() + h / 3
            x2, y2 = pos.x() - size / 2, pos.y() - h / 3
            x3, y3 = pos.x() + size / 2, pos.y() - h / 3
            triangles = generate_sierpinski_triangle(x1, y1, x2, y2, x3, y3, depth)
            segments = [[(v[0], v[1]) for v in tri] + [tri[0]] for tri in triangles]
            return VectorFractalShape(
                segments=segments,
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
                fractal_type="fractal_sierpinski_triangle",
                title=_FRACTAL_TITLES.get(tool_type, ""),
            )

        if tool_type == ToolType.FRACTAL_SIERPINSKI_CARPET:
            from shapes.fractal_shape import VectorFractalShape
            from tools.fractal_tools import generate_sierpinski_carpet

            depth = params.get("depth", 4)
            size = params.get("size", 300)
            rects = generate_sierpinski_carpet(pos.x() - size / 2, pos.y() - size / 2, size, depth)
            # Ковёр — закрашенный квадрат с дырками
            carpet_brush = brush_color or (200, 220, 255)
            return VectorFractalShape(
                segments=[],
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=carpet_brush,
                rects=rects,
                fractal_type="fractal_sierpinski_carpet",
                title=_FRACTAL_TITLES.get(tool_type, ""),
            )

        if tool_type == ToolType.FRACTAL_PYTHAGOREAN_TREE:
            from shapes.fractal_shape import VectorFractalShape
            from tools.fractal_tools import generate_pythagorean_tree

            depth = params.get("depth", 7)
            size = params.get("size", 50)
            angle = params.get("angle", 45.0)
            # Основание: горизонтальная линия внизу, центр в pos
            ax, ay = pos.x() - size / 2, pos.y()
            bx, by = pos.x() + size / 2, pos.y()
            squares = generate_pythagorean_tree(ax, ay, bx, by, depth, angle)
            # Дерево Пифагора — закрашенные квадраты персикового цвета
            tree_brush = brush_color or (255, 200, 160)
            return VectorFractalShape(
                segments=[],
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=tree_brush,
                squares=squares,
                fractal_type="fractal_pythagorean_tree",
                title=_FRACTAL_TITLES.get(tool_type, ""),
            )

        if tool_type == ToolType.FRACTAL_CANTOR_SET:
            from shapes.fractal_shape import VectorFractalShape
            from tools.fractal_tools import generate_cantor_set

            depth = params.get("depth", 6)
            size = params.get("size", 400)
            colored_segs, _height = generate_cantor_set(
                pos.x() - size / 2, pos.y(), pos.x() + size / 2, depth
            )
            return VectorFractalShape(
                segments=[],
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
                colored_segments=colored_segs,
                fractal_type="fractal_cantor_set",
                title=_FRACTAL_TITLES.get(tool_type, ""),
            )

        if tool_type == ToolType.FRACTAL_MANDELBROT:
            from shapes.fractal_shape import RasterFractalShape
            from tools.fractal_tools import generate_mandelbrot

            fractal_size = int(params.get("size", 500))
            max_iter = params.get("max_iter", 256)
            data, x_scale, y_scale = generate_mandelbrot(
                fractal_size, fractal_size, -2.5, 1.5, -1.5, 1.5, max_iter
            )
            return RasterFractalShape(
                data=data,
                width=fractal_size,
                height=fractal_size,
                x_scale=x_scale,
                y_scale=y_scale,
                fractal_type="fractal_mandelbrot",
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
                title=_FRACTAL_TITLES.get(tool_type, ""),
                x=pos.x(),
                y=pos.y(),
            )

        if tool_type == ToolType.FRACTAL_JULIA:
            from shapes.fractal_shape import RasterFractalShape
            from tools.fractal_tools import generate_julia

            fractal_size = int(params.get("size", 500))
            max_iter = params.get("max_iter", 256)
            c_real = params.get("c_real", -0.7)
            c_imag = params.get("c_imag", 0.27015)
            data, x_scale, y_scale = generate_julia(
                fractal_size, fractal_size, -2.0, 2.0, -2.0, 2.0, c_real, c_imag, max_iter
            )
            return RasterFractalShape(
                data=data,
                width=fractal_size,
                height=fractal_size,
                x_scale=x_scale,
                y_scale=y_scale,
                fractal_type="fractal_julia",
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
                title=_FRACTAL_TITLES.get(tool_type, ""),
                x=pos.x(),
                y=pos.y(),
            )

        if tool_type == ToolType.FRACTAL_NEWTON:
            from shapes.fractal_shape import RasterFractalShape
            from tools.fractal_tools import generate_newton

            fractal_size = int(params.get("size", 500))
            max_iter = params.get("max_iter", 50)
            # Корни z³ - 1 = 0
            roots = [
                complex(1, 0),
                complex(-0.5, math.sqrt(3) / 2),
                complex(-0.5, -math.sqrt(3) / 2),
            ]
            data, w, h, x_scale, y_scale = generate_newton(
                fractal_size, fractal_size, -2.5, 2.5, -2.5, 2.5, roots, max_iter
            )
            return RasterFractalShape(
                data=data,
                width=w,
                height=h,
                x_scale=x_scale,
                y_scale=y_scale,
                fractal_type="fractal_newton",
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
                title=_FRACTAL_TITLES.get(tool_type, ""),
                x=pos.x(),
                y=pos.y(),
                is_rgba=True,
            )

        if tool_type == ToolType.PARABOLA:
            from shapes.parabola_shape import ParabolaShape

            return ParabolaShape(
                vertex_x=pos.x(),
                vertex_y=pos.y(),
                focal_length=params.get("focal_length", 80),
                direction=params.get("direction", "up"),
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
            )

        if tool_type == ToolType.HYPERBOLA:
            from shapes.hyperbola_shape import HyperbolaShape

            return HyperbolaShape(
                cx=pos.x(),
                cy=pos.y(),
                semi_axis_a=params.get("semi_axis_a", 80),
                semi_axis_b=params.get("semi_axis_b", 60),
                direction=params.get("direction", "horizontal"),
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
            )

        if tool_type == ToolType.ANGLE:
            return AngleShape(
                vertex=(pos.x(), pos.y()),
                side_a=params.get("side_a", 150),
                side_b=params.get("side_b", 100),
                angle_deg=params.get("angle_deg", 90),
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
                angle_type="single",
            )

        if tool_type == ToolType.ANGLE_ADJACENT:
            return AngleShape(
                vertex=(pos.x(), pos.y()),
                side_a=params.get("side_a", 150),
                side_b=params.get("side_b", 100),
                angle_deg=params.get("angle_deg", 90),
                side_c=params.get("side_c", 150),
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
                angle_type="adjacent",
            )

        if tool_type == ToolType.ANGLE_VERTICAL:
            return AngleShape(
                vertex=(pos.x(), pos.y()),
                side_a=params.get("side_a", 150),
                side_b=params.get("side_b", 100),
                angle_deg=params.get("angle_deg", 90),
                side_c=params.get("side_c", 150),
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
                angle_type="vertical",
            )

        if tool_type == ToolType.ANGLE_TRANSVERSAL:
            return AngleShape(
                vertex=(pos.x(), pos.y()),
                side_a=params.get("side_a", 150),
                side_b=params.get("side_b", 100),
                angle_deg=params.get("angle_deg", 45),
                parallel_distance=params.get("parallel_distance", 150),
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
                angle_type="transversal",
            )

        if tool_type == ToolType.ANGLE_CENTRAL:
            from shapes.angle_shape import CentralAngleShape

            return CentralAngleShape(
                center=(pos.x(), pos.y()),
                radius=params.get("radius", 100),
                angle_deg=params.get("angle_deg", 90),
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
                show_chord=params.get("show_chord", False),
            )

        if tool_type == ToolType.CIRCLE:
            from shapes.circle_shape import CircleShape

            return CircleShape(
                cx=pos.x(),
                cy=pos.y(),
                radius=params.get("radius", 100),
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
                show_radius=params.get("show_radius", True),
                radius_type=params.get("radius_type", 0),
                tangent_type=params.get("tangent_type", 0),
                show_chord=params.get("show_chord", False),
                tangent_angle=params.get("tangent_angle", 0.0),
            )

        if tool_type == ToolType.RECTANGLE:
            return RectangleShape(
                x=pos.x(),
                y=pos.y(),
                width=params.get("width", 200),
                height=params.get("height", 150),
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
                show_diagonals=params.get("show_diagonals", False),
                show_circumcircle=params.get("show_circumcircle", False),
                bisector_vertex_index=params.get("bisector_vertex_index", -1),
            )

        if tool_type == ToolType.CIRCUMSCRIBED_QUADRILATERAL:
            from shapes.circumscribed_quadrilateral_shape import (
                CircumscribedQuadrilateralShape,
            )

            return CircumscribedQuadrilateralShape(
                cx=pos.x(),
                cy=pos.y(),
                radius=params.get("radius", 100),
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
            )

        # Вписанный угол на диаметре
        if tool_type == ToolType.INSCRIBED_ANGLE_DIAMETER:
            from shapes.inscribed_angle_diameter_shape import (
                InscribedAngleDiameterShape,
            )

            radius = params.get("radius", 150)
            # Вершина A — на верхней части окружности (угол -pi/2)
            vertex_angle = -math.pi / 2
            # Диаметр горизонтальный
            diameter_angle = 0.0
            return InscribedAngleDiameterShape(
                cx=pos.x(),
                cy=pos.y(),
                radius=radius,
                vertex_angle=vertex_angle,
                diameter_angle=diameter_angle,
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
            )

        # Вписанный угол на хорде
        if tool_type == ToolType.INSCRIBED_ANGLE_CHORD:
            from shapes.inscribed_angle_chord_shape import (
                InscribedAngleChordShape,
            )

            radius = params.get("radius", 150)
            # Вершина A — на верхней части окружности
            vertex_angle = -math.pi / 2
            # Концы хорды — симметрично по бокам
            chord_angle_b = math.pi * 0.75  # левый нижний квадрант
            chord_angle_c = math.pi * 0.25  # правый нижний квадрант
            return InscribedAngleChordShape(
                cx=pos.x(),
                cy=pos.y(),
                radius=radius,
                vertex_angle=vertex_angle,
                chord_angle_b=chord_angle_b,
                chord_angle_c=chord_angle_c,
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
            )

        # Правильные многоугольники
        regular_polygon_tools = (
            ToolType.REGULAR_TRIANGLE,
            ToolType.SQUARE,
            ToolType.REGULAR_PENTAGON,
            ToolType.REGULAR_HEXAGON,
        )
        if tool_type in regular_polygon_tools:
            from shapes.regular_polygon_shape import RegularPolygonShape

            num_sides_map = {
                ToolType.REGULAR_TRIANGLE: 3,
                ToolType.SQUARE: 4,
                ToolType.REGULAR_PENTAGON: 5,
                ToolType.REGULAR_HEXAGON: 6,
            }
            num_sides = params.get("num_sides", num_sides_map.get(tool_type, 6))
            radius = params.get("radius", 100)
            return RegularPolygonShape(
                num_sides=num_sides,
                radius=radius,
                center=(pos.x(), pos.y()),
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
                selected=False,
                show_angles=params.get("show_angles", False),
                show_diagonals=params.get("show_diagonals", False),
                show_circumcircle=params.get("show_circumcircle", False),
            )

        # Платоновы тела
        platonic_tools = (
            ToolType.TETRAHEDRON,
            ToolType.CUBE,
            ToolType.OCTAHEDRON,
            ToolType.DODECAHEDRON,
            ToolType.ICOSAHEDRON,
        )
        if tool_type in platonic_tools:
            solid_type_map = {
                ToolType.TETRAHEDRON: "tetrahedron",
                ToolType.CUBE: "cube",
                ToolType.OCTAHEDRON: "octahedron",
                ToolType.DODECAHEDRON: "dodecahedron",
                ToolType.ICOSAHEDRON: "icosahedron",
            }
            solid_type = params.get("solid_type", solid_type_map.get(tool_type, "tetrahedron"))
            size = params.get("size", 150)
            return self._create_platonic_solid(
                solid_type=solid_type,
                size=size,
                pos=pos,
                pen_color=pen_color,
                pen_width=pen_width,
                brush_color=brush_color,
            )

        # 3D тела
        from shapes._3d_solids import (
            ConeShape,
            CylinderShape,
            ParallelepipedShape,
            PrismShape,
            PyramidShape,
            SphereShape,
            TruncatedConeShape,
            TruncatedPyramidShape,
        )

        solid3d_tools = (
            ToolType.PARALLELEPIPED,
            ToolType.SPHERE,
            ToolType.CYLINDER,
            ToolType.CONE,
            ToolType.PYRAMID,
            ToolType.PRISM,
            ToolType.TRUNCATED_CONE,
            ToolType.TRUNCATED_PYRAMID,
        )
        if tool_type in solid3d_tools:
            solid_type = params.get("solid_type", tool_type.value)
            size = params.get("size", 150)

            if tool_type == ToolType.PARALLELEPIPED:
                width = params.get("width", 200)
                length = params.get("length", 150)
                height = params.get("height", length * 2)
                return ParallelepipedShape(
                    width=width,
                    length=length,
                    height=height,
                    center=(pos.x(), pos.y()),
                    pen_color=pen_color,
                    pen_width=pen_width,
                    brush_color=brush_color,
                    selected=False,
                )
            elif tool_type == ToolType.SPHERE:
                return SphereShape(
                    radius=size / 2,
                    center=(pos.x(), pos.y()),
                    pen_color=pen_color,
                    pen_width=pen_width,
                    brush_color=brush_color,
                    selected=False,
                )
            elif tool_type == ToolType.CYLINDER:
                return CylinderShape(
                    radius=size / 2,
                    height=size * 1.2,
                    center=(pos.x(), pos.y()),
                    pen_color=pen_color,
                    pen_width=pen_width,
                    brush_color=brush_color,
                    selected=False,
                )
            elif tool_type == ToolType.CONE:
                return ConeShape(
                    radius=size / 2,
                    height=size * 1.2,
                    center=(pos.x(), pos.y()),
                    pen_color=pen_color,
                    pen_width=pen_width,
                    brush_color=brush_color,
                    selected=False,
                )
            elif tool_type == ToolType.PYRAMID:
                return PyramidShape(
                    size=size,
                    height=size * 1.2,
                    center=(pos.x(), pos.y()),
                    pen_color=pen_color,
                    pen_width=pen_width,
                    brush_color=brush_color,
                    selected=False,
                )
            elif tool_type == ToolType.PRISM:
                return PrismShape(
                    size=size,
                    height=size * 1.2,
                    center=(pos.x(), pos.y()),
                    pen_color=pen_color,
                    pen_width=pen_width,
                    brush_color=brush_color,
                    selected=False,
                )
            elif tool_type == ToolType.TRUNCATED_CONE:
                return TruncatedConeShape(
                    bottom_radius=size / 2,
                    top_radius=size / 3,
                    height=size * 1.2,
                    center=(pos.x(), pos.y()),
                    pen_color=pen_color,
                    pen_width=pen_width,
                    brush_color=brush_color,
                    selected=False,
                )
            elif tool_type == ToolType.TRUNCATED_PYRAMID:
                return TruncatedPyramidShape(
                    bottom_size=size,
                    top_size=size * 0.6,
                    height=size * 1.2,
                    center=(pos.x(), pos.y()),
                    pen_color=pen_color,
                    pen_width=pen_width,
                    brush_color=brush_color,
                    selected=False,
                )

        return None

    @staticmethod
    def _create_platonic_solid(
        solid_type: str,
        size: float,
        pos: QPointF,
        pen_color: tuple,
        pen_width: float,
        brush_color: tuple | None,
    ):
        """Создать платоново тело через 3D-2D проекцию."""
        return PlatonicSolidShape(
            solid_type=solid_type,
            size=size,
            center=(pos.x(), pos.y()),
            pen_color=pen_color,
            pen_width=pen_width,
            brush_color=brush_color,
            selected=False,
        )

    @staticmethod
    def _build_trapezoid_scalene(params: dict) -> list[tuple[float, float]]:
        """Построить произвольную трапецию с проверкой на равнобедренность."""
        top_width = params.get("top_width", 100)
        bottom_width = params.get("bottom_width", 200)
        height = params.get("height", 100)
        offset_left = params.get("offset_left", 0)

        offset_right = bottom_width - top_width - offset_left
        if abs(offset_left - offset_right) < 1e-6:
            offset_left = (bottom_width - top_width) / 2 + 10

        return TrapezoidShape.build_scalene(top_width, bottom_width, height, offset_left)

    @staticmethod
    def _create_quadrilateral(
        params: dict,
        pos: QPointF,
        pen_color: tuple,
        pen_width: float,
        brush_color: tuple | None,
    ) -> QuadrilateralShape:
        """Построить неправильный четырёхугольник по 4 сторонам и углу."""
        import math

        from shapes.quadrilateral_shape import QuadrilateralShape

        a = params.get("side_a", 150)
        b = params.get("side_b", 120)
        c = params.get("side_c", 180)
        d = params.get("side_d", 130)
        angle_deg = params.get("angle_deg", 75)
        angle_rad = math.radians(angle_deg)

        # Строим четырёхугольник: AB=a, BC=b, CD=c, DA=d
        # Угол при A = angle_deg
        x0, y0 = 0.0, 0.0
        x1, y1 = a, 0.0  # AB горизонтально
        x2 = x1 + b * math.cos(angle_rad)
        y2 = y1 - b * math.sin(angle_rad)  # Y вверх (будет инвертировано)
        # CD = c, DA = d — решаем систему
        # D находится на расстоянии d от A и c от C
        # (x3-x0)^2 + (y3-y0)^2 = d^2
        # (x3-x2)^2 + (y3-y2)^2 = c^2
        # Решаем геометрически
        dist_AC = math.sqrt((x2 - x0) ** 2 + (y2 - y0) ** 2)
        if dist_AC > c + d or dist_AC < abs(c - d):
            # Не получается — используем упрощённый вариант
            x3 = d * math.cos(angle_rad / 2)
            y3 = d * math.sin(angle_rad / 2)
        else:
            # Косинусная теорема для треугольника ACD
            cos_D = (c**2 + d**2 - dist_AC**2) / (2 * c * d) if c * d != 0 else 0
            cos_D = max(-1, min(1, cos_D))  # clamp
            angle_DAC = math.acos(cos_D)
            angle_OA = math.atan2(y2, x2)
            x3 = d * math.cos(angle_OA + angle_DAC)
            y3 = d * math.sin(angle_OA + angle_DAC)

        vertices = [(x0, y0), (x1, y1), (x2, y2), (x3, y3)]
        # Инвертируем Y для Qt
        vertices = [(v[0], -v[1]) for v in vertices]
        # Центрируем
        cx = sum(v[0] for v in vertices) / 4
        cy = sum(v[1] for v in vertices) / 4
        vertices = [(v[0] - cx + pos.x(), v[1] - cy + pos.y()) for v in vertices]

        return QuadrilateralShape(
            vertices=vertices,
            pen_color=pen_color,
            pen_width=pen_width,
            brush_color=brush_color,
            show_heights=params.get("show_heights", False),
            show_diagonals=params.get("show_diagonals", False),
            show_angles=params.get("show_angles", False),
            show_circumcircle=params.get("show_circumcircle", False),
            height_from_vertex=params.get("height_from_vertex", -1),
            bisector_vertex_index=params.get("bisector_vertex_index", -1),
        )
