"""Единая фабрика фигур — глобальная регистрация и создание по типу."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from shapes.base_shape import BaseShape


class ShapeRegistry:
    """Глобальная реестр фабрик фигур — единственная точка создания фигур по типу."""

    _factories: dict[str, Callable[[dict[str, Any]], BaseShape]] = {}

    @classmethod
    def register(
        cls, shape_type: str, from_dict_fn: Callable[[dict[str, Any]], BaseShape]
    ) -> None:
        """Зарегистрировать фабрику для типа фигуры."""
        cls._factories[shape_type] = from_dict_fn

    @classmethod
    def get_factory(cls, shape_type: str) -> Callable[[dict[str, Any]], BaseShape] | None:
        """Получить фабрику по типу фигуры."""
        return cls._factories.get(shape_type)

    @classmethod
    def create(cls, shape_type: str, data: dict[str, Any]) -> BaseShape | None:
        """Создать фигуру по типу и данным."""
        factory = cls._factories.get(shape_type)
        if factory is None:
            return None
        return factory(data)

    @classmethod
    def register_all(cls) -> None:
        """Зарегистрировать все встроенные фигуры."""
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
        from shapes.angle_shape import AngleShape, CentralAngleShape
        from shapes.arc_shape import ArcShape
        from shapes.circle_shape import CircleShape
        from shapes.circumscribed_quadrilateral_shape import CircumscribedQuadrilateralShape
        from shapes.congruent_triangles_shape import CongruentTrianglesShape
        from shapes.ellipse_shape import EllipseShape
        from shapes.formula_shape import FormulaShape
        from shapes.fractal_shape import RasterFractalShape, VectorFractalShape
        from shapes.graph_shape import GraphShape
        from shapes.hyperbola_shape import HyperbolaShape
        from shapes.inscribed_angle_chord_shape import InscribedAngleChordShape
        from shapes.inscribed_angle_diameter_shape import InscribedAngleDiameterShape
        from shapes.line_shape import LineShape
        from shapes.parabola_shape import ParabolaShape
        from shapes.parallelogram_shape import ParallelogramShape
        from shapes.pencil_shape import PencilShape
        from shapes.platonic_solid_shape import PlatonicSolidShape
        from shapes.point_shape import PointShape
        from shapes.polygon_shape import PolygonShape
        from shapes.polyline_shape import PolylineShape
        from shapes.quadrilateral_shape import QuadrilateralShape
        from shapes.rectangle_shape import RectangleShape
        from shapes.regular_polygon_shape import RegularPolygonShape
        from shapes.rhombus_shape import RhombusShape
        from shapes.sharygin_triangle_shape import SharyginTriangleShape
        from shapes.similar_triangles_shape import SimilarTrianglesShape
        from shapes.text_shape import TextShape
        from shapes.trapezoid_shape import TrapezoidShape
        from shapes.triangle_shape import TriangleShape
        from shapes.trig_circle_full_shape import TrigCircleFullShape
        from shapes.trig_circle_shape import TrigCircleShape
        from shapes.unit_circle_shape import UnitCircleShape

        cls._factories = {
            "point": PointShape.from_dict,
            "line": LineShape.from_dict,
            "ray": LineShape.from_dict,
            "infinite_line": LineShape.from_dict,
            "rectangle": RectangleShape.from_dict,
            "ellipse": EllipseShape.from_dict,
            "circle": CircleShape.from_dict,
            "polygon": PolygonShape.from_dict,
            "pencil": PencilShape.from_dict,
            "polyline": PolylineShape.from_dict,
            "arc": ArcShape.from_dict,
            "parabola": ParabolaShape.from_dict,
            "hyperbola": HyperbolaShape.from_dict,
            "text": TextShape.from_dict,
            "formula": FormulaShape.from_dict,
            "graph": GraphShape.from_dict,
            "triangle_equilateral": TriangleShape.from_dict,
            "triangle_isosceles": TriangleShape.from_dict,
            "triangle_right": TriangleShape.from_dict,
            "triangle_obtuse": TriangleShape.from_dict,
            "triangle_congruent": CongruentTrianglesShape.from_dict,
            "triangle_similar": SimilarTrianglesShape.from_dict,
            "triangle_sharygin": SharyginTriangleShape.from_dict,
            "parallelogram": ParallelogramShape.from_dict,
            "trapezoid_isosceles": TrapezoidShape.from_dict,
            "trapezoid": TrapezoidShape.from_dict,
            "angle": AngleShape.from_dict,
            "angle_central": CentralAngleShape.from_dict,
            "regular_triangle": RegularPolygonShape.from_dict,
            "square": RegularPolygonShape.from_dict,
            "regular_pentagon": RegularPolygonShape.from_dict,
            "regular_hexagon": RegularPolygonShape.from_dict,
            "tetrahedron": PlatonicSolidShape.from_dict,
            "cube": PlatonicSolidShape.from_dict,
            "octahedron": PlatonicSolidShape.from_dict,
            "dodecahedron": PlatonicSolidShape.from_dict,
            "icosahedron": PlatonicSolidShape.from_dict,
            "trigonometric_circle": TrigCircleShape.from_dict,
            "trig_circle_full": TrigCircleFullShape.from_dict,
            "unit_circle": UnitCircleShape.from_dict,
            "rhombus": RhombusShape.from_dict,
            "quadrilateral_irregular": QuadrilateralShape.from_dict,
            "circumscribed_quadrilateral": CircumscribedQuadrilateralShape.from_dict,
            # 3D тела
            "parallelepiped": ParallelepipedShape.from_dict,
            "sphere": SphereShape.from_dict,
            "cylinder": CylinderShape.from_dict,
            "cone": ConeShape.from_dict,
            "pyramid": PyramidShape.from_dict,
            "prism": PrismShape.from_dict,
            "truncated_cone": TruncatedConeShape.from_dict,
            "truncated_pyramid": TruncatedPyramidShape.from_dict,
            # Фракталы
            "fractal_koch": VectorFractalShape.from_dict,
            "fractal_sierpinski_triangle": VectorFractalShape.from_dict,
            "fractal_sierpinski_carpet": VectorFractalShape.from_dict,
            "fractal_pythagorean_tree": VectorFractalShape.from_dict,
            "fractal_cantor_set": VectorFractalShape.from_dict,
            "fractal_mandelbrot": RasterFractalShape.from_dict,
            "fractal_julia": RasterFractalShape.from_dict,
            "fractal_newton": RasterFractalShape.from_dict,
            # Вписанные углы
            "inscribed_angle_diameter": InscribedAngleDiameterShape.from_dict,
            "inscribed_angle_chord": InscribedAngleChordShape.from_dict,
        }

    @classmethod
    def clear(cls) -> None:
        """Очистить реестр (для тестов)."""
        cls._factories.clear()

    # ------------------------------------------------------------------
    # Кэшированные ссылки на классы фигур
    # ------------------------------------------------------------------

    _shape_classes: dict[str, type] = {}

    @classmethod
    def _cache_shape_classes(cls) -> None:
        """Кэшировать ссылки на классы фигур при первом обращении."""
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
        from shapes.angle_shape import AngleShape, CentralAngleShape
        from shapes.arc_shape import ArcShape
        from shapes.circle_shape import CircleShape
        from shapes.circumscribed_quadrilateral_shape import CircumscribedQuadrilateralShape
        from shapes.congruent_triangles_shape import CongruentTrianglesShape
        from shapes.ellipse_shape import EllipseShape
        from shapes.formula_shape import FormulaShape
        from shapes.fractal_shape import RasterFractalShape, VectorFractalShape
        from shapes.graph_shape import GraphShape
        from shapes.hyperbola_shape import HyperbolaShape
        from shapes.inscribed_angle_chord_shape import InscribedAngleChordShape
        from shapes.inscribed_angle_diameter_shape import InscribedAngleDiameterShape
        from shapes.line_shape import LineShape
        from shapes.parabola_shape import ParabolaShape
        from shapes.parallelogram_shape import ParallelogramShape
        from shapes.pencil_shape import PencilShape
        from shapes.platonic_solid_shape import PlatonicSolidShape
        from shapes.point_shape import PointShape
        from shapes.polygon_shape import PolygonShape
        from shapes.polyline_shape import PolylineShape
        from shapes.quadrilateral_shape import QuadrilateralShape
        from shapes.rectangle_shape import RectangleShape
        from shapes.regular_polygon_shape import RegularPolygonShape
        from shapes.rhombus_shape import RhombusShape
        from shapes.sharygin_triangle_shape import SharyginTriangleShape
        from shapes.similar_triangles_shape import SimilarTrianglesShape
        from shapes.text_shape import TextShape
        from shapes.trapezoid_shape import TrapezoidShape
        from shapes.triangle_shape import TriangleShape
        from shapes.trig_circle_full_shape import TrigCircleFullShape
        from shapes.trig_circle_shape import TrigCircleShape
        from shapes.unit_circle_shape import UnitCircleShape

        if not cls._shape_classes:
            cls._shape_classes = {
                "point": PointShape,
                "line": LineShape,
                "rectangle": RectangleShape,
                "ellipse": EllipseShape,
                "circle": CircleShape,
                "polygon": PolygonShape,
                "pencil": PencilShape,
                "polyline": PolylineShape,
                "arc": ArcShape,
                "parabola": ParabolaShape,
                "hyperbola": HyperbolaShape,
                "text": TextShape,
                "formula": FormulaShape,
                "graph": GraphShape,
                "triangle_equilateral": TriangleShape,
                "triangle_isosceles": TriangleShape,
                "triangle_right": TriangleShape,
                "triangle_obtuse": TriangleShape,
                "triangle_congruent": CongruentTrianglesShape,
                "triangle_similar": SimilarTrianglesShape,
                "triangle_sharygin": SharyginTriangleShape,
                "parallelogram": ParallelogramShape,
                "trapezoid_isosceles": TrapezoidShape,
                "trapezoid": TrapezoidShape,
                "angle": AngleShape,
                "angle_central": CentralAngleShape,
                "regular_triangle": RegularPolygonShape,
                "square": RegularPolygonShape,
                "regular_pentagon": RegularPolygonShape,
                "regular_hexagon": RegularPolygonShape,
                "tetrahedron": PlatonicSolidShape,
                "cube": PlatonicSolidShape,
                "octahedron": PlatonicSolidShape,
                "dodecahedron": PlatonicSolidShape,
                "icosahedron": PlatonicSolidShape,
                "trigonometric_circle": TrigCircleShape,
                "trig_circle_full": TrigCircleFullShape,
                "unit_circle": UnitCircleShape,
                "rhombus": RhombusShape,
                "quadrilateral_irregular": QuadrilateralShape,
                "circumscribed_quadrilateral": CircumscribedQuadrilateralShape,
                # 3D тела
                "parallelepiped": ParallelepipedShape,
                "sphere": SphereShape,
                "cylinder": CylinderShape,
                "cone": ConeShape,
                "pyramid": PyramidShape,
                "prism": PrismShape,
                "truncated_cone": TruncatedConeShape,
                "truncated_pyramid": TruncatedPyramidShape,
                # Фракталы
                "fractal_koch": VectorFractalShape,
                "fractal_sierpinski_triangle": VectorFractalShape,
                "fractal_sierpinski_carpet": VectorFractalShape,
                "fractal_pythagorean_tree": VectorFractalShape,
                "fractal_cantor_set": VectorFractalShape,
                "fractal_mandelbrot": RasterFractalShape,
                "fractal_julia": RasterFractalShape,
                "fractal_newton": RasterFractalShape,
                # Вписанные углы
                "inscribed_angle_diameter": InscribedAngleDiameterShape,
                "inscribed_angle_chord": InscribedAngleChordShape,
            }

    @classmethod
    def get_shape_class(cls, shape_type: str) -> type | None:
        """Получить класс фигуры по типу (для isinstance)."""
        cls._cache_shape_classes()
        return cls._shape_classes.get(shape_type)
