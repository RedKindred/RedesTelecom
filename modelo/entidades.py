"""Entidades de dominio y estructuras de resultados del patrón MVC (Modelo)."""

from dataclasses import asdict, dataclass
from enum import Enum
from typing import Any, Dict, Optional


class TipoOrbita(str, Enum):
    """Tipos de órbita soportados por el simulador."""

    GEO = "GEO"
    MEO = "MEO"
    LEO = "LEO"


class TipoEnlace(str, Enum):
    """Dirección del enlace de radiofrecuencia."""

    UPLINK = "uplink"
    DOWNLINK = "downlink"


class Polarizacion(str, Enum):
    """Polarización de la onda electromagnética."""

    HORIZONTAL = "horizontal"
    VERTICAL = "vertical"
    CIRCULAR = "circular"


@dataclass
class EstacionTerrena:
    """Representa una estación terrena transmisora o receptora."""

    nombre: str
    latitud_deg: float
    longitud_deg: float
    altitud_km: float = 0.0
    potencia_tx_dbw: float = 10.0
    ganancia_antena_dbi: float = 40.0
    perdidas_alimentador_db: float = 1.0
    temperatura_ruido_k: float = 150.0
    sensibilidad_rx_dbw: float = -150.0
    elevacion_minima_deg: float = 5.0

    def __post_init__(self) -> None:
        if not -90.0 <= self.latitud_deg <= 90.0:
            raise ValueError("La latitud debe estar entre -90 y 90 grados.")
        if not -180.0 <= self.longitud_deg <= 180.0:
            raise ValueError("La longitud debe estar entre -180 y 180 grados.")
        if self.temperatura_ruido_k <= 0:
            raise ValueError("La temperatura de ruido debe ser mayor que 0 K.")


@dataclass
class Satelite:
    """Representa un satélite en órbita GEO, MEO o LEO."""

    nombre: str
    tipo_orbita: TipoOrbita
    altitud_km: float
    latitud_subsatelital_deg: float = 0.0
    longitud_subsatelital_deg: float = -99.0
    potencia_tx_dbw: float = 15.0
    ganancia_antena_dbi: float = 35.0
    perdidas_alimentador_db: float = 1.0
    temperatura_ruido_k: float = 500.0
    sensibilidad_rx_dbw: float = -140.0
    eirp_fijo_dbw: Optional[float] = None
    tle_linea1: Optional[str] = None
    tle_linea2: Optional[str] = None

    def __post_init__(self) -> None:
        if self.altitud_km <= 0:
            raise ValueError("La altitud orbital debe ser positiva.")
        if not -90.0 <= self.latitud_subsatelital_deg <= 90.0:
            raise ValueError("La latitud subsatelital debe estar entre -90 y 90 grados.")
        if not -180.0 <= self.longitud_subsatelital_deg <= 180.0:
            raise ValueError("La longitud subsatelital debe estar entre -180 y 180 grados.")


@dataclass
class CondicionesAtmosfericas:
    """Condiciones meteorológicas y pérdidas adicionales del canal."""

    tasa_lluvia_mm_h: float = 0.0
    contenido_agua_nubes_kg_m2: float = 0.0
    polarizacion: Polarizacion = Polarizacion.CIRCULAR
    altura_lluvia_km: float = 4.0
    perdidas_adicionales_db: float = 0.0

    def __post_init__(self) -> None:
        if self.tasa_lluvia_mm_h < 0:
            raise ValueError("La tasa de lluvia no puede ser negativa.")
        if self.contenido_agua_nubes_kg_m2 < 0:
            raise ValueError("El contenido de agua en nubes no puede ser negativo.")


@dataclass
class ParametrosEnlace:
    """Parámetros de radiofrecuencia del enlace a simular."""

    frecuencia_ghz: float
    ancho_banda_hz: float
    c_n_minimo_db: float = 10.0
    tipo_enlace: TipoEnlace = TipoEnlace.DOWNLINK
    tasa_bits_bps: Optional[float] = None
    eirp_override_dbw: Optional[float] = None
    distancia_override_km: Optional[float] = None

    def __post_init__(self) -> None:
        if self.frecuencia_ghz <= 0:
            raise ValueError("La frecuencia portadora debe ser mayor que 0 GHz.")
        if self.ancho_banda_hz <= 0:
            raise ValueError("El ancho de banda debe ser mayor que 0 Hz.")
        if self.tasa_bits_bps is not None and self.tasa_bits_bps <= 0:
            raise ValueError("La tasa de bits debe ser mayor que 0 bps.")
        if self.distancia_override_km is not None and self.distancia_override_km <= 0:
            raise ValueError("La distancia debe ser mayor que 0 km.")


@dataclass
class ResultadoGeometria:
    """Resultados de geometría orbital y visibilidad estación-satélite."""

    distancia_oblicua_km: float
    elevacion_deg: float
    azimut_deg: float
    visible: bool
    retardo_ida_ms: float
    retardo_ida_vuelta_ms: float
    periodo_orbital_min: float

    def a_diccionario(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ResultadoPresupuestoEnlace:
    """Resultados del cálculo del presupuesto de enlace satelital."""

    eirp_dbw: float
    fspl_db: float
    perdidas_gases_db: float
    perdidas_lluvia_db: float
    perdidas_nubes_db: float
    perdidas_adicionales_db: float
    perdidas_totales_propagacion_db: float
    potencia_recibida_dbw: float
    potencia_ruido_dbw: float
    c_n_db: float
    c_n0_db_hz: float
    eb_n0_db: Optional[float]
    c_n_minimo_db: float
    margen_desvanecimiento_db: float
    disponibilidad_estimada_pct: float
    viable: bool
    motivo_dictamen: str

    def a_diccionario(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ResultadoSimulacion:
    """Resultado completo devuelto por el Modelo hacia el Controlador MVC."""

    estacion: str
    satelite: str
    tipo_orbita: str
    tipo_enlace: str
    frecuencia_ghz: float
    geometria: ResultadoGeometria
    presupuesto: ResultadoPresupuestoEnlace

    def a_diccionario(self) -> Dict[str, Any]:
        return asdict(self)
