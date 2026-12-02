"""Módulo de propagación electromagnética y atenuación atmosférica satelital."""

import numpy as np

from .constantes import VELOCIDAD_LUZ_M_S
from .entidades import Polarizacion

# Tabla simplificada de atenuación cenital por gases atmosféricos (oxígeno + vapor de agua)
# basada en valores de referencia de la recomendación UIT-R P.676 para atmósfera estándar.
_FRECUENCIAS_GASES_GHZ = np.array([1.0, 4.0, 6.0, 10.0, 12.0, 14.0, 18.0, 20.0, 22.235, 30.0])
_ATENUACION_CENITAL_GASES_DB = np.array([0.03, 0.04, 0.05, 0.07, 0.08, 0.11, 0.22, 0.35, 0.85, 0.25])

# Coeficientes aproximados (k, alpha) de la ley de potencia UIT-R P.838-3 para lluvia
_FRECUENCIAS_LLUVIA_GHZ = np.array([1.0, 4.0, 6.0, 10.0, 12.0, 14.0, 20.0, 30.0])
_K_H = np.array([0.0000387, 0.000650, 0.00175, 0.0101, 0.0188, 0.0367, 0.0751, 0.187])
_ALPHA_H = np.array([0.912, 1.121, 1.308, 1.276, 1.217, 1.154, 1.099, 1.021])
_K_V = np.array([0.0000352, 0.000591, 0.00155, 0.00887, 0.0168, 0.0335, 0.0691, 0.167])
_ALPHA_V = np.array([0.880, 1.075, 1.265, 1.264, 1.200, 1.128, 1.065, 1.000])


def calcular_ganancia_antena_dbi(
    diametro_m: float,
    frecuencia_ghz: float,
    eficiencia: float = 0.60,
) -> float:
    """Calcula la ganancia de una antena parabólica en dBi."""
    if diametro_m <= 0:
        raise ValueError("El diámetro de la antena debe ser positivo.")
    if frecuencia_ghz <= 0:
        raise ValueError("La frecuencia debe ser positiva.")
    if not 0.0 < eficiencia <= 1.0:
        raise ValueError("La eficiencia debe estar en el rango (0, 1].")

    frecuencia_hz = frecuencia_ghz * 1e9
    ganancia_lineal = eficiencia * ((np.pi * diametro_m * frecuencia_hz) / VELOCIDAD_LUZ_M_S) ** 2
    return float(10.0 * np.log10(ganancia_lineal))


def calcular_fspl_db(distancia_km: float, frecuencia_ghz: float) -> float:
    """Calcula la atenuación en el espacio libre (FSPL) en dB.

    Fórmula: FSPL = 20 * log10(4 * pi * d * f / c)
    """
    if distancia_km <= 0:
        raise ValueError("La distancia debe ser positiva.")
    if frecuencia_ghz <= 0:
        raise ValueError("La frecuencia debe ser positiva.")

    distancia_m = distancia_km * 1000.0
    frecuencia_hz = frecuencia_ghz * 1e9
    fspl = 20.0 * np.log10((4.0 * np.pi * distancia_m * frecuencia_hz) / VELOCIDAD_LUZ_M_S)
    return float(fspl)


def calcular_atenuacion_gases_db(frecuencia_ghz: float, elevacion_deg: float) -> float:
    """Estima la atenuación por gases atmosféricos en dB según frecuencia y elevación."""
    if frecuencia_ghz <= 0:
        raise ValueError("La frecuencia debe ser positiva.")

    elev_efectiva = max(float(elevacion_deg), 5.0)
    atenuacion_cenital = float(
        np.interp(frecuencia_ghz, _FRECUENCIAS_GASES_GHZ, _ATENUACION_CENITAL_GASES_DB)
    )
    return float(atenuacion_cenital / np.sin(np.deg2rad(elev_efectiva)))


def calcular_atenuacion_lluvia_db(
    frecuencia_ghz: float,
    elevacion_deg: float,
    tasa_lluvia_mm_h: float,
    polarizacion: Polarizacion = Polarizacion.CIRCULAR,
    altura_lluvia_km: float = 4.0,
    altitud_estacion_km: float = 0.0,
) -> float:
    """Estima la atenuación por lluvia en dB mediante la ley de potencia gamma_R = k * R^alpha."""
    if tasa_lluvia_mm_h < 0:
        raise ValueError("La tasa de lluvia no puede ser negativa.")
    if tasa_lluvia_mm_h == 0 or altura_lluvia_km <= altitud_estacion_km:
        return 0.0

    k_h = float(np.interp(frecuencia_ghz, _FRECUENCIAS_LLUVIA_GHZ, _K_H))
    alpha_h = float(np.interp(frecuencia_ghz, _FRECUENCIAS_LLUVIA_GHZ, _ALPHA_H))
    k_v = float(np.interp(frecuencia_ghz, _FRECUENCIAS_LLUVIA_GHZ, _K_V))
    alpha_v = float(np.interp(frecuencia_ghz, _FRECUENCIAS_LLUVIA_GHZ, _ALPHA_V))

    if polarizacion == Polarizacion.HORIZONTAL:
        k_coef, alpha_coef = k_h, alpha_h
    elif polarizacion == Polarizacion.VERTICAL:
        k_coef, alpha_coef = k_v, alpha_v
    else:
        k_coef = 0.5 * (k_h + k_v)
        alpha_coef = (k_h * alpha_h + k_v * alpha_v) / (2.0 * k_coef)

    gamma_r_db_km = k_coef * (tasa_lluvia_mm_h**alpha_coef)

    elev_rad = np.deg2rad(max(float(elevacion_deg), 5.0))
    longitud_oblicua_km = (altura_lluvia_km - altitud_estacion_km) / np.sin(elev_rad)
    proyeccion_horizontal_km = longitud_oblicua_km * np.cos(elev_rad)
    factor_reduccion = 1.0 / (1.0 + proyeccion_horizontal_km / 35.0)

    return float(gamma_r_db_km * longitud_oblicua_km * factor_reduccion)


def calcular_atenuacion_nubes_db(
    frecuencia_ghz: float,
    elevacion_deg: float,
    contenido_agua_nubes_kg_m2: float = 0.0,
) -> float:
    """Estima la atenuación por nubosidad en dB (aproximación cuadrática en frecuencia)."""
    if contenido_agua_nubes_kg_m2 < 0:
        raise ValueError("El contenido de agua en nubes no puede ser negativo.")
    if contenido_agua_nubes_kg_m2 == 0:
        return 0.0

    elev_rad = np.deg2rad(max(float(elevacion_deg), 5.0))
    # Coeficiente específico aproximado k_l ~ 0.0008 * f_GHz^2 [dB / (kg/m^2)]
    k_l = 0.0008 * (frecuencia_ghz**2)
    return float((k_l * contenido_agua_nubes_kg_m2) / np.sin(elev_rad))
