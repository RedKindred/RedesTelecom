"""Módulo de cálculo del presupuesto de enlace satelital (Link Budget)."""

import numpy as np

from .constantes import CONSTANTE_BOLTZMANN_J_K
from .entidades import (
    CondicionesAtmosfericas,
    EstacionTerrena,
    ParametrosEnlace,
    ResultadoGeometria,
    ResultadoPresupuestoEnlace,
    Satelite,
    TipoEnlace,
)
from .propagacion import (
    calcular_atenuacion_gases_db,
    calcular_atenuacion_lluvia_db,
    calcular_atenuacion_nubes_db,
    calcular_fspl_db,
)


def calcular_eirp_dbw(
    potencia_tx_dbw: float,
    ganancia_tx_dbi: float,
    perdidas_tx_db: float = 0.0,
) -> float:
    """Calcula la Potencia Isotrópica Radiada Equivalente (EIRP) en dBW."""
    return float(potencia_tx_dbw + ganancia_tx_dbi - perdidas_tx_db)


def calcular_potencia_ruido_dbw(temperatura_ruido_k: float, ancho_banda_hz: float) -> float:
    """Calcula la potencia de ruido térmico N = k_B * T * B en dBW."""
    if temperatura_ruido_k <= 0 or ancho_banda_hz <= 0:
        raise ValueError("La temperatura de ruido y el ancho de banda deben ser positivos.")
    ruido_w = CONSTANTE_BOLTZMANN_J_K * temperatura_ruido_k * ancho_banda_hz
    return float(10.0 * np.log10(ruido_w))


def _estimar_disponibilidad_pct(margen_db: float, viable: bool) -> float:
    """Estima porcentualmente la disponibilidad del enlace a partir del margen de desvanecimiento."""
    if not viable or margen_db <= 0:
        return 0.0
    if margen_db >= 12.0:
        return 99.99
    if margen_db >= 8.0:
        return 99.95
    if margen_db >= 5.0:
        return 99.90
    if margen_db >= 3.0:
        return 99.50
    return 99.00


def evaluar_presupuesto_enlace(
    estacion: EstacionTerrena,
    satelite: Satelite,
    parametros: ParametrosEnlace,
    condiciones: CondicionesAtmosfericas,
    geometria: ResultadoGeometria,
) -> ResultadoPresupuestoEnlace:
    """Ejecuta el balance de potencia completo y determina la viabilidad del enlace."""
    if parametros.tipo_enlace == TipoEnlace.UPLINK:
        tx_potencia = estacion.potencia_tx_dbw
        tx_ganancia = estacion.ganancia_antena_dbi
        tx_perdidas = estacion.perdidas_alimentador_db
        rx_ganancia = satelite.ganancia_antena_dbi
        rx_perdidas = satelite.perdidas_alimentador_db
        rx_temp_k = satelite.temperatura_ruido_k
        rx_sensibilidad = satelite.sensibilidad_rx_dbw
        eirp_base = calcular_eirp_dbw(tx_potencia, tx_ganancia, tx_perdidas)
    else:
        tx_potencia = satelite.potencia_tx_dbw
        tx_ganancia = satelite.ganancia_antena_dbi
        tx_perdidas = satelite.perdidas_alimentador_db
        rx_ganancia = estacion.ganancia_antena_dbi
        rx_perdidas = estacion.perdidas_alimentador_db
        rx_temp_k = estacion.temperatura_ruido_k
        rx_sensibilidad = estacion.sensibilidad_rx_dbw
        eirp_base = (
            satelite.eirp_fijo_dbw
            if satelite.eirp_fijo_dbw is not None
            else calcular_eirp_dbw(tx_potencia, tx_ganancia, tx_perdidas)
        )

    eirp_dbw = (
        float(parametros.eirp_override_dbw)
        if parametros.eirp_override_dbw is not None
        else eirp_base
    )

    fspl_db = calcular_fspl_db(geometria.distancia_oblicua_km, parametros.frecuencia_ghz)
    perdidas_gases_db = calcular_atenuacion_gases_db(
        parametros.frecuencia_ghz, geometria.elevacion_deg
    )
    perdidas_lluvia_db = calcular_atenuacion_lluvia_db(
        frecuencia_ghz=parametros.frecuencia_ghz,
        elevacion_deg=geometria.elevacion_deg,
        tasa_lluvia_mm_h=condiciones.tasa_lluvia_mm_h,
        polarizacion=condiciones.polarizacion,
        altura_lluvia_km=condiciones.altura_lluvia_km,
        altitud_estacion_km=estacion.altitud_km,
    )
    perdidas_nubes_db = calcular_atenuacion_nubes_db(
        frecuencia_ghz=parametros.frecuencia_ghz,
        elevacion_deg=geometria.elevacion_deg,
        contenido_agua_nubes_kg_m2=condiciones.contenido_agua_nubes_kg_m2,
    )

    perdidas_totales_prop_db = (
        fspl_db
        + perdidas_gases_db
        + perdidas_lluvia_db
        + perdidas_nubes_db
        + condiciones.perdidas_adicionales_db
    )

    potencia_recibida_dbw = eirp_dbw + rx_ganancia - rx_perdidas - perdidas_totales_prop_db
    potencia_ruido_dbw = calcular_potencia_ruido_dbw(rx_temp_k, parametros.ancho_banda_hz)
    c_n_db = potencia_recibida_dbw - potencia_ruido_dbw
    c_n0_db_hz = c_n_db + float(10.0 * np.log10(parametros.ancho_banda_hz))

    eb_n0_db = None
    if parametros.tasa_bits_bps is not None:
        eb_n0_db = c_n0_db_hz - float(10.0 * np.log10(parametros.tasa_bits_bps))

    margen_db = c_n_db - parametros.c_n_minimo_db

    if not geometria.visible:
        viable = False
        motivo = (
            f"Enlace no viable: satélite por debajo de la elevación mínima "
            f"({geometria.elevacion_deg:.2f}° < {estacion.elevacion_minima_deg:.2f}°)."
        )
    elif potencia_recibida_dbw < rx_sensibilidad:
        viable = False
        motivo = (
            f"Enlace no viable: potencia recibida ({potencia_recibida_dbw:.2f} dBW) "
            f"inferior a la sensibilidad del receptor ({rx_sensibilidad:.2f} dBW)."
        )
    elif margen_db <= 0:
        viable = False
        motivo = (
            f"Enlace no viable: relación C/N ({c_n_db:.2f} dB) no supera el umbral "
            f"mínimo requerido ({parametros.c_n_minimo_db:.2f} dB)."
        )
    else:
        viable = True
        motivo = (
            f"Enlace viable: supera el umbral C/N con un margen de desvanecimiento "
            f"positivo de {margen_db:.2f} dB."
        )

    disponibilidad_pct = _estimar_disponibilidad_pct(margen_db, viable)

    return ResultadoPresupuestoEnlace(
        eirp_dbw=round(eirp_dbw, 3),
        fspl_db=round(fspl_db, 3),
        perdidas_gases_db=round(perdidas_gases_db, 3),
        perdidas_lluvia_db=round(perdidas_lluvia_db, 3),
        perdidas_nubes_db=round(perdidas_nubes_db, 3),
        perdidas_adicionales_db=round(condiciones.perdidas_adicionales_db, 3),
        perdidas_totales_propagacion_db=round(perdidas_totales_prop_db, 3),
        potencia_recibida_dbw=round(potencia_recibida_dbw, 3),
        potencia_ruido_dbw=round(potencia_ruido_dbw, 3),
        c_n_db=round(c_n_db, 3),
        c_n0_db_hz=round(c_n0_db_hz, 3),
        eb_n0_db=round(eb_n0_db, 3) if eb_n0_db is not None else None,
        c_n_minimo_db=round(parametros.c_n_minimo_db, 3),
        margen_desvanecimiento_db=round(margen_db, 3),
        disponibilidad_estimada_pct=disponibilidad_pct,
        viable=viable,
        motivo_dictamen=motivo,
    )
