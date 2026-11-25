"""Pruebas de regresión de las relaciones matemáticas del LIM."""

import unittest

from lim_math import (
    PALETAS,
    check_interval,
    color_at,
    expression_positions,
    expression_values,
    is_counterexample,
    parse_positions,
    positions_between,
    validate_palette,
)


class TiraDeColoresTest(unittest.TestCase):
    def test_periodicidad_cuatro_colores(self):
        self.assertEqual(color_at(0, PALETAS[4]), 'Rojo')
        self.assertEqual(color_at(1, PALETAS[4]), 'Verde')
        self.assertEqual(color_at(2, PALETAS[4]), 'Naranja')
        self.assertEqual(color_at(3, PALETAS[4]), 'Amarillo')
        self.assertEqual(color_at(2815, PALETAS[4]), 'Amarillo')
        self.assertEqual(color_at(400, PALETAS[4]), 'Rojo')
        self.assertEqual(color_at(675, PALETAS[4]), 'Amarillo')

    def test_rojos_en_intervalo_infd(self):
        self.assertEqual(positions_between(59, 79, PALETAS[4], 'Rojo'),
                         [60, 64, 68, 72, 76])

    def test_extremos_intervalo(self):
        self.assertEqual(positions_between(2, 3, PALETAS[4], 'Rojo'), [])
        self.assertEqual(positions_between(4, 4, PALETAS[4], 'Rojo'), [4])
        self.assertEqual(positions_between(0, 0, PALETAS[4], 'Rojo'), [0])

    def test_lista_completa_vs_parcial(self):
        complete = check_interval(59, 79, PALETAS[4], 'Rojo', [76, 60, 64, 68, 72])
        self.assertTrue(complete.correct)
        self.assertEqual(complete.expected_count, 5)
        partial = check_interval(59, 79, PALETAS[4], 'Rojo', [60, 64, 68, 72])
        self.assertFalse(partial.correct)
        self.assertEqual(partial.missing, (76,))

    def test_lista_con_extra(self):
        result = check_interval(59, 79, PALETAS[4], 'Rojo', [60, 64, 65, 68, 72, 76])
        self.assertEqual(result.extra, (65,))

    def test_entrada_numeros(self):
        self.assertEqual(parse_positions('60, 64; 68\n72 76'), [60, 64, 68, 72, 76])
        with self.assertRaises(ValueError):
            parse_positions('60, 60')
        with self.assertRaises(ValueError):
            parse_positions('60, 6a')

    def test_paletado_distinto(self):
        with self.assertRaises(ValueError):
            validate_palette(['Rojo', 'Verde', 'Rojo'])

    def test_familias_cinco_colores(self):
        a = set(expression_positions(5, 4, 100))
        b = set(expression_positions(10, 4, 100))
        self.assertTrue(b < a)
        self.assertIn(9, a)
        self.assertNotIn(9, b)
        self.assertTrue(all(color_at(index, PALETAS[5]) == 'Naranja' for index in a))

    def test_valores_con_n_cero(self):
        self.assertEqual(expression_values(10, 4, 3), [4, 14, 24, 34])

    def test_contraejemplos_argumentos_2815(self):
        self.assertTrue(is_counterexample('I', 5))
        self.assertTrue(is_counterexample('II', 9))
        self.assertFalse(is_counterexample('I', 10))
        self.assertFalse(is_counterexample('II', 8))


if __name__ == '__main__':
    unittest.main()
