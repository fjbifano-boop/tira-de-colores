"""Motor matemático del LIM La tira de colores.

El casillero 0 inicia el ciclo. Los colores son distintos y se repiten
periódicamente en el orden recibido; no se realizan suposiciones algebraicas
sobre las estrategias que pueden elegir los estudiantes.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


COLOR_HEX = {
    'Rojo': '#ed4141',
    'Verde': '#41c963',
    'Naranja': '#ffa62d',
    'Amarillo': '#f3d741',
    'Azul': '#4d91e6',
    'Negro': '#344054',
}

PALETAS = {
    3: ('Rojo', 'Verde', 'Naranja'),
    4: ('Rojo', 'Verde', 'Naranja', 'Amarillo'),
    5: ('Rojo', 'Azul', 'Verde', 'Amarillo', 'Naranja'),
    6: ('Rojo', 'Verde', 'Naranja', 'Amarillo', 'Azul', 'Negro'),
}


def validate_palette(colors: tuple[str, ...] | list[str]) -> tuple[str, ...]:
    palette = tuple(colors)
    if not 3 <= len(palette) <= 6:
        raise ValueError('La tira debe tener entre 3 y 6 colores.')
    if len(set(palette)) != len(palette):
        raise ValueError('Los colores de un período deben ser distintos.')
    if any(color not in COLOR_HEX for color in palette):
        raise ValueError('Se recibió un color desconocido.')
    return palette


def color_at(index: int, colors: tuple[str, ...] | list[str]) -> str:
    palette = validate_palette(colors)
    if index < 0:
        raise ValueError('Los casilleros empiezan en el 0.')
    return palette[index % len(palette)]


def positions_between(start: int, end: int, colors: tuple[str, ...] | list[str], color: str) -> list[int]:
    palette = validate_palette(colors)
    if start < 0 or end < start:
        raise ValueError('El intervalo debe comenzar en 0 o más y estar ordenado.')
    if color not in palette:
        raise ValueError('El color no pertenece a esta tira.')
    period = len(palette)
    residue = palette.index(color)
    first = start + ((residue - start) % period)
    return list(range(first, end + 1, period))


def parse_positions(raw: str) -> list[int]:
    stripped = raw.strip()
    if not stripped:
        return []
    tokens = [v for v in re.split(r'[,;\s]+', stripped) if v]
    if any(not token.isdecimal() for token in tokens):
        raise ValueError('Ingresá números naturales separados por comas, espacios o punto y coma.')
    values = [int(token) for token in tokens]
    if len(values) != len(set(values)):
        raise ValueError('Hay números repetidos en la lista.')
    return values


@dataclass(frozen=True)
class IntervalCheck:
    correct: bool
    missing: tuple[int, ...]
    extra: tuple[int, ...]
    expected_count: int


def check_interval(start: int, end: int, colors: tuple[str, ...] | list[str],
                   color: str, attempts: list[int]) -> IntervalCheck:
    expected = set(positions_between(start, end, colors, color))
    given = set(attempts)
    return IntervalCheck(
        correct=given == expected,
        missing=tuple(sorted(expected - given)),
        extra=tuple(sorted(given - expected)),
        expected_count=len(expected),
    )


def expression_values(a: int, b: int, max_n: int) -> list[int]:
    if a <= 0 or b < 0 or max_n < 0:
        raise ValueError('Se requiere a positivo, b y n no negativos.')
    return [a * n + b for n in range(max_n + 1)]


def expression_positions(a: int, b: int, max_position: int) -> list[int]:
    if a <= 0 or b < 0 or max_position < 0:
        raise ValueError('Parámetros fuera de rango.')
    if b > max_position:
        return []
    return list(range(b, max_position + 1, a))


def is_counterexample(argument: str, index: int) -> bool:
    """Refuta un criterio propuesto para concluir «no es verde» en k=4.

    I: divisible por 5; II: división por 4 no exacta.
    """
    if index < 0:
        raise ValueError('El casillero debe ser no negativo.')
    green = color_at(index, PALETAS[4]) == 'Verde'
    if argument == 'I':
        premise = (index % 5 == 0)
    elif argument == 'II':
        premise = (index % 4 != 0)
    else:
        raise ValueError('Solo se buscan contraejemplos para I o II.')
    return premise and green
