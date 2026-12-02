"""Pruebas unitarias para el presupuesto de enlace y el escenario estándar del proyecto."""

import unittest

from modelo import (
    CondicionesAtmosfericas,
    EstacionTerrena,
    ParametrosEnlace,
    Satelite,
    SimuladorEnlaceSatelital,
    TipoEnlace,
    TipoOrbita,
    calcular_eirp_dbw,
    calcular_potencia_ruido_dbw,
)
from modelo.constantes import ALTITUD_GEO_KM


class TestPresupuestoEnlace(unittest.TestCase):
    """Valida cálculos de EIRP, ruido térmico, C/N, margen de desvanecimiento y viabilidad."""

    def setUp(self) -> None:
        self.simulador = SimuladorEnlaceSatelital()

    def test_eirp_y_ruido_termico(self) -> None:
        self.assertAlmostEqual(calcular_eirp_dbw(10.0, 41.0, 1.0), 50.0, places=3)
        # T = 150 K, B = 36 MHz -> N ~ -131.27 dBW
        ruido = calcular_potencia_ruido_dbw(temperatura_ruido_k=150.0, ancho_banda_hz=36e6)
        self.assertAlmostEqual(ruido, -131.27, delta=0.05)

    def test_escenario_estandar_pdf_geo_banda_ku_14ghz(self) -> None:
        """Valida el escenario de pruebas oficial (Sección 4 del PDF):
        - Enlace GEO en banda Ku a 14 GHz
        - Distancia aproximada d = 35,786 km
        - EIRP = 50 dBW
        - Debe calcular FSPL, potencia recibida, C/N y clasificar como viable con margen > 0.
        """
        estacion = EstacionTerrena(
            nombre="Estación Terrena CDMX",
            latitud_deg=19.4326,
            longitud_deg=-99.1332,
            altitud_km=2.24,
            ganancia_antena_dbi=45.0,
            perdidas_alimentador_db=1.0,
            temperatura_ruido_k=150.0,
            sensibilidad_rx_dbw=-130.0,
        )
        satelite = Satelite(
            nombre="Satélite GEO Banda Ku",
            tipo_orbita=TipoOrbita.GEO,
            altitud_km=ALTITUD_GEO_KM,
            latitud_subsatelital_deg=0.0,
            longitud_subsatelital_deg=-99.1332,
            eirp_fijo_dbw=50.0,
        )
        parametros = ParametrosEnlace(
            frecuencia_ghz=14.0,
            ancho_banda_hz=36e6,
            c_n_minimo_db=10.0,
            tipo_enlace=TipoEnlace.DOWNLINK,
            tasa_bits_bps=20e6,
            eirp_override_dbw=50.0,
            distancia_override_km=35_786.0,
        )
        condiciones = CondicionesAtmosfericas(tasa_lluvia_mm_h=0.0)

        resultado = self.simulador.simular(estacion, satelite, parametros, condiciones)

        self.assertAlmostEqual(resultado.presupuesto.eirp_dbw, 50.0, places=2)
        self.assertAlmostEqual(resultado.presupuesto.fspl_db, 206.45, delta=0.05)
        self.assertGreater(resultado.presupuesto.c_n_db, parametros.c_n_minimo_db)
        self.assertGreater(resultado.presupuesto.margen_desvanecimiento_db, 0.0)
        self.assertTrue(resultado.presupuesto.viable)
        self.assertIsNotNone(resultado.presupuesto.eb_n0_db)
        # Verificar serialización limpia para el Controlador MVC
        salida_dict = resultado.a_diccionario()
        self.assertIn("geometria", salida_dict)
        self.assertIn("presupuesto", salida_dict)

    def test_enlace_no_viable_por_lluvia_extrema_y_baja_potencia(self) -> None:
        estacion = EstacionTerrena(
            nombre="Estación Pequeña",
            latitud_deg=19.43,
            longitud_deg=-99.13,
            ganancia_antena_dbi=30.0,
            temperatura_ruido_k=250.0,
        )
        satelite = Satelite(
            nombre="GEO-Debil",
            tipo_orbita=TipoOrbita.GEO,
            altitud_km=ALTITUD_GEO_KM,
            longitud_subsatelital_deg=-99.13,
            eirp_fijo_dbw=35.0,
        )
        parametros = ParametrosEnlace(
            frecuencia_ghz=14.0,
            ancho_banda_hz=36e6,
            c_n_minimo_db=12.0,
            tipo_enlace=TipoEnlace.DOWNLINK,
        )
        condiciones = CondicionesAtmosfericas(tasa_lluvia_mm_h=60.0)

        resultado = self.simulador.simular(estacion, satelite, parametros, condiciones)

        self.assertFalse(resultado.presupuesto.viable)
        self.assertLessEqual(resultado.presupuesto.margen_desvanecimiento_db, 0.0)


if __name__ == "__main__":
    unittest.main()
