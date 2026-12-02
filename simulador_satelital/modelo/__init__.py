"""Paquete del Módulo de Modelo (Lógica de Negocio) – Simulador Satelital."""

from .entidades import (
    CondicionesAtmosfericas,
    EstacionTerrena,
    ParametrosEnlace,
    Polarizacion,
    ResultadoGeometria,
    ResultadoPresupuestoEnlace,
    ResultadoSimulacion,
    Satelite,
    TipoEnlace,
    TipoOrbita,
)
from .orbital import (
    calcular_geometria_orbital,
    calcular_periodo_orbital_min,
    calcular_retardo_propagacion_ms,
)
from .presupuesto_enlace import (
    calcular_eirp_dbw,
    calcular_potencia_ruido_dbw,
    evaluar_presupuesto_enlace,
)
from .propagacion import (
    calcular_atenuacion_gases_db,
    calcular_atenuacion_lluvia_db,
    calcular_atenuacion_nubes_db,
    calcular_fspl_db,
    calcular_ganancia_antena_dbi,
)
from .simulador import SimuladorEnlaceSatelital

__all__ = [
    "CondicionesAtmosfericas",
    "EstacionTerrena",
    "ParametrosEnlace",
    "Polarizacion",
    "ResultadoGeometria",
    "ResultadoPresupuestoEnlace",
    "ResultadoSimulacion",
    "Satelite",
    "SimuladorEnlaceSatelital",
    "TipoEnlace",
    "TipoOrbita",
    "calcular_atenuacion_gases_db",
    "calcular_atenuacion_lluvia_db",
    "calcular_atenuacion_nubes_db",
    "calcular_eirp_dbw",
    "calcular_fspl_db",
    "calcular_ganancia_antena_dbi",
    "calcular_geometria_orbital",
    "calcular_periodo_orbital_min",
    "calcular_potencia_ruido_dbw",
    "calcular_retardo_propagacion_ms",
    "evaluar_presupuesto_enlace",
]
