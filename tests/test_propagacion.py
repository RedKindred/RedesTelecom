"""Pruebas unitarias para el módulo de propagación y atenuación atmosférica."""

import unittest

from modelo.entidades import Polarizacion
from modelo.propagacion import (
    calcular_atenuacion_gases_db,
    calcular_atenuacion_lluvia_db,
    calcular_atenuacion_nubes_db,
    calcular_fspl_db,
    calcular_ganancia_antena_dbi,
)


class TestPropagacion(unittest.TestCase):
    """Valida FSPL, ganancia de antena y atenuación atmosférica/lluvia."""

    def test_fspl_escenario_geo_banda_ku(self) -> None:
        # Escenario: f = 14 GHz, d = 35,786 km -> FSPL ~ 206.45 dB
        fspl = calcular_fspl_db(distancia_km=35_786.0, frecuencia_ghz=14.0)
        self.assertAlmostEqual(fspl, 206.45, delta=0.05)

    def test_ganancia_antena_parabolica(self) -> None:
        # Antena de 1.8 m a 14 GHz con eficiencia 60% -> ~46.2 dBi
        ganancia = calcular_ganancia_antena_dbi(diametro_m=1.8, frecuencia_ghz=14.0, eficiencia=0.60)
        self.assertAlmostEqual(ganancia, 46.21, delta=0.15)

    def test_atenuacion_gases_crece_a_baja_elevacion(self) -> None:
        aten_alta = calcular_atenuacion_gases_db(frecuencia_ghz=14.0, elevacion_deg=60.0)
        aten_baja = calcular_atenuacion_gases_db(frecuencia_ghz=14.0, elevacion_deg=15.0)
        self.assertGreater(aten_baja, aten_alta)
        self.assertGreater(aten_alta, 0.0)

    def test_atenuacion_lluvia_cero_y_positiva(self) -> None:
        sin_lluvia = calcular_atenuacion_lluvia_db(14.0, 45.0, tasa_lluvia_mm_h=0.0)
        lluvia_moderada = calcular_atenuacion_lluvia_db(
            14.0, 45.0, tasa_lluvia_mm_h=10.0, polarizacion=Polarizacion.CIRCULAR
        )
        lluvia_fuerte = calcular_atenuacion_lluvia_db(
            14.0, 45.0, tasa_lluvia_mm_h=50.0, polarizacion=Polarizacion.CIRCULAR
        )
        self.assertEqual(sin_lluvia, 0.0)
        self.assertGreater(lluvia_moderada, 0.0)
        self.assertGreater(lluvia_fuerte, lluvia_moderada)

    def test_atenuacion_nubes(self) -> None:
        self.assertEqual(calcular_atenuacion_nubes_db(14.0, 45.0, 0.0), 0.0)
        self.assertGreater(calcular_atenuacion_nubes_db(14.0, 45.0, 1.0), 0.0)

    def test_validacion_entradas_invalidas(self) -> None:
        with self.assertRaises(ValueError):
            calcular_fspl_db(-100.0, 14.0)
        with self.assertRaises(ValueError):
            calcular_ganancia_antena_dbi(1.2, 14.0, eficiencia=1.5)


if __name__ == "__main__":
    unittest.main()
