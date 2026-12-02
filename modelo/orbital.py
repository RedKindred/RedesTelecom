"""Módulo de geometría orbital, visibilidad y retardos de propagación."""

from typing import Tuple

import numpy as np

from .constantes import MU_TIERRA_KM3_S2, RADIO_TIERRA_KM, VELOCIDAD_LUZ_M_S
from .entidades import EstacionTerrena, ResultadoGeometria, Satelite


def _geodetica_a_ecef_km(lat_deg: float, lon_deg: float, altitud_km: float) -> np.ndarray:
    """Convierte coordenadas geográficas (lat, lon, altitud) a vector ECEF en km."""
    lat = np.deg2rad(lat_deg)
    lon = np.deg2rad(lon_deg)
    radio = RADIO_TIERRA_KM + altitud_km
    return np.array(
        [
            radio * np.cos(lat) * np.cos(lon),
            radio * np.cos(lat) * np.sin(lon),
            radio * np.sin(lat),
        ],
        dtype=float,
    )


def calcular_periodo_orbital_min(altitud_km: float) -> float:
    """Calcula el periodo orbital kepleriano circular en minutos."""
    if altitud_km <= 0:
        raise ValueError("La altitud orbital debe ser positiva.")
    semieje_mayor_km = RADIO_TIERRA_KM + altitud_km
    periodo_s = 2.0 * np.pi * np.sqrt((semieje_mayor_km**3) / MU_TIERRA_KM3_S2)
    return float(periodo_s / 60.0)


def calcular_retardo_propagacion_ms(distancia_km: float) -> Tuple[float, float]:
    """Calcula el retardo de propagación unidireccional y de ida y vuelta (RTT) en ms."""
    if distancia_km <= 0:
        raise ValueError("La distancia debe ser positiva.")
    retardo_ida_ms = (distancia_km * 1000.0 / VELOCIDAD_LUZ_M_S) * 1000.0
    return float(retardo_ida_ms), float(2.0 * retardo_ida_ms)


def calcular_geometria_orbital(
    estacion: EstacionTerrena,
    satelite: Satelite,
    distancia_override_km: float | None = None,
) -> ResultadoGeometria:
    """Calcula distancia oblicua, elevación, azimut, visibilidad y retardos.

    Utiliza transformación ECEF -> ENU (Este-Norte-Arriba) centrada en la estación
    terrena, válida para constelaciones GEO, MEO y LEO.
    """
    r_estacion = _geodetica_a_ecef_km(
        estacion.latitud_deg, estacion.longitud_deg, estacion.altitud_km
    )
    r_satelite = _geodetica_a_ecef_km(
        satelite.latitud_subsatelital_deg,
        satelite.longitud_subsatelital_deg,
        satelite.altitud_km,
    )

    vector_rango = r_satelite - r_estacion
    distancia_km = float(np.linalg.norm(vector_rango))

    lat_g = np.deg2rad(estacion.latitud_deg)
    lon_g = np.deg2rad(estacion.longitud_deg)

    # Vectores unitarios del marco local ENU
    este = np.array([-np.sin(lon_g), np.cos(lon_g), 0.0], dtype=float)
    norte = np.array(
        [-np.sin(lat_g) * np.cos(lon_g), -np.sin(lat_g) * np.sin(lon_g), np.cos(lat_g)],
        dtype=float,
    )
    arriba = np.array(
        [np.cos(lat_g) * np.cos(lon_g), np.cos(lat_g) * np.sin(lon_g), np.sin(lat_g)],
        dtype=float,
    )

    comp_e = float(np.dot(vector_rango, este))
    comp_n = float(np.dot(vector_rango, norte))
    comp_u = float(np.dot(vector_rango, arriba))

    elevacion_deg = float(np.rad2deg(np.arcsin(np.clip(comp_u / distancia_km, -1.0, 1.0))))
    azimut_deg = float(np.rad2deg(np.arctan2(comp_e, comp_n)) % 360.0)

    if distancia_override_km is not None:
        distancia_final_km = float(distancia_override_km)
        visible = True
        if elevacion_deg < estacion.elevacion_minima_deg:
            elevacion_deg = 90.0
    else:
        distancia_final_km = distancia_km
        visible = elevacion_deg >= estacion.elevacion_minima_deg

    retardo_ida_ms, retardo_rtt_ms = calcular_retardo_propagacion_ms(distancia_final_km)
    periodo_min = calcular_periodo_orbital_min(satelite.altitud_km)

    return ResultadoGeometria(
        distancia_oblicua_km=round(distancia_final_km, 3),
        elevacion_deg=round(elevacion_deg, 3),
        azimut_deg=round(azimut_deg, 3),
        visible=visible,
        retardo_ida_ms=round(retardo_ida_ms, 3),
        retardo_ida_vuelta_ms=round(retardo_rtt_ms, 3),
        periodo_orbital_min=round(periodo_min, 3),
    )


def propagar_posicion_tle_opcional(tle_linea1: str, tle_linea2: str, julian_date: float, fraccion_dia: float = 0.0) -> np.ndarray:
    """Interfaz opcional para propagar efemérides TLE usando la librería `sgp4`.

    Permite integrar efemérides reales en Semanas 7-8 sin romper la ejecución
    base si `sgp4` aún no está instalada.
    """
    try:
        from sgp4.api import Satrec
    except ImportError as exc:
        raise ImportError(
            "La librería 'sgp4' no está instalada. Instálala con 'pip install sgp4' "
            "para propagar efemérides TLE."
        ) from exc

    sat = Satrec.twoline2rv(tle_linea1, tle_linea2)
    codigo_error, posicion_teme_km, _ = sat.sgp4(julian_date, fraccion_dia)
    if codigo_error != 0:
        raise RuntimeError(f"Error al propagar TLE con SGP4 (código {codigo_error}).")
    return np.array(posicion_teme_km, dtype=float)
