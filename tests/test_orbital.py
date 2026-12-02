"""Pruebas unitarias para el módulo de geometría orbital y visibilidad."""

import unittest

from modelo.constantes import ALTITUD_GEO_KM, ALTITUD_LEO_TIPICA_KM
from modelo.entidades import EstacionTerrena, Satelite, TipoOrbita
from modelo.orbital import (
    calcular_geometria_orbital,
    calcular_periodo_orbital_min,
    calcular_retardo_propagacion_ms,
)


class TestGeometriaOrbital(unittest.TestCase):
    """Valida cálculos de distancia oblicua, elevación, azimut, visibilidad y retardos."""

    def test_geo_en_cenit_exacto(self) -> None:
        estacion = EstacionTerrena(nombre="Ecuador", latitud_deg=0.0, longitud_deg=-99.0)
        satelite = Satelite(
            nombre="GEO-99W",
            tipo_orbita=TipoOrbita.GEO,
            altitud_km=ALTITUD_GEO_KM,
            latitud_subsatelital_deg=0.0,
            longitud_subsatelital_deg=-99.0,
        )
        res = calcular_geometria_orbital(estacion, satelite)
        self.assertAlmostEqual(res.distancia_oblicua_km, ALTITUD_GEO_KM, delta=0.5)
        self.assertAlmostEqual(res.elevacion_deg, 90.0, delta=0.1)
        self.assertTrue(res.visible)
        self.assertAlmostEqual(res.retardo_ida_ms, 119.369, delta=0.2)
        self.assertAlmostEqual(res.retardo_ida_vuelta_ms, 238.738, delta=0.4)

    def test_geo_desde_cdmx(self) -> None:
        cdmx = EstacionTerrena(nombre="CDMX", latitud_deg=19.4326, longitud_deg=-99.1332, altitud_km=2.24)
        sat_geo = Satelite(
            nombre="MexSat-GEO",
            tipo_orbita=TipoOrbita.GEO,
            altitud_km=ALTITUD_GEO_KM,
            latitud_subsatelital_deg=0.0,
            longitud_subsatelital_deg=-99.1332,
        )
        res = calcular_geometria_orbital(cdmx, sat_geo)
        self.assertTrue(res.visible)
        # Al estar al norte del satélite sobre el mismo meridiano, el azimut apunta al sur (~180°)
        self.assertAlmostEqual(res.azimut_deg, 180.0, delta=0.5)
        self.assertGreater(res.elevacion_deg, 60.0)
        self.assertGreater(res.distancia_oblicua_km, ALTITUD_GEO_KM)

    def test_satelite_no_visible_en_hemisferio_opuesto(self) -> None:
        cdmx = EstacionTerrena(nombre="CDMX", latitud_deg=19.43, longitud_deg=-99.13)
        sat_opuesto = Satelite(
            nombre="GEO-Opuesto",
            tipo_orbita=TipoOrbita.GEO,
            altitud_km=ALTITUD_GEO_KM,
            latitud_subsatelital_deg=0.0,
            longitud_subsatelital_deg=80.0,
        )
        res = calcular_geometria_orbital(cdmx, sat_opuesto)
        self.assertFalse(res.visible)
        self.assertLess(res.elevacion_deg, 0.0)

    def test_periodo_orbital_geo_y_leo(self) -> None:
        periodo_geo = calcular_periodo_orbital_min(ALTITUD_GEO_KM)
        periodo_leo = calcular_periodo_orbital_min(ALTITUD_LEO_TIPICA_KM)
        # Día sidéreo ~ 1436 min; órbita LEO a 550 km ~ 95.6 min
        self.assertAlmostEqual(periodo_geo, 1436.1, delta=2.0)
        self.assertAlmostEqual(periodo_leo, 95.6, delta=1.5)

    def test_retardo_propagacion_leo(self) -> None:
        ida, rtt = calcular_retardo_propagacion_ms(ALTITUD_LEO_TIPICA_KM)
        self.assertAlmostEqual(ida, 1.835, delta=0.05)
        self.assertAlmostEqual(rtt, 3.669, delta=0.1)


if __name__ == "__main__":
    unittest.main()
