"""Fachada principal del Módulo de Modelo para integración con el Controlador MVC."""

from .entidades import (
    CondicionesAtmosfericas,
    EstacionTerrena,
    ParametrosEnlace,
    ResultadoSimulacion,
    Satelite,
)
from .orbital import calcular_geometria_orbital
from .presupuesto_enlace import evaluar_presupuesto_enlace


class SimuladorEnlaceSatelital:
    """Orquesta los cálculos orbitales, de propagación y de presupuesto de enlace.

    Esta clase actúa como punto de entrada único del Modelo (MVC), de modo que el
    Controlador (Flask, FastAPI o Streamlit en Semanas 5-6) pueda invocar
    `simular(...)` sin acoplarse a las fórmulas internas.
    """

    def simular(
        self,
        estacion: EstacionTerrena,
        satelite: Satelite,
        parametros: ParametrosEnlace,
        condiciones: CondicionesAtmosfericas | None = None,
    ) -> ResultadoSimulacion:
        """Ejecuta una simulación completa de enlace estación terrena - satélite."""
        condiciones_actuales = condiciones or CondicionesAtmosfericas()

        geometria = calcular_geometria_orbital(
            estacion=estacion,
            satelite=satelite,
            distancia_override_km=parametros.distancia_override_km,
        )

        presupuesto = evaluar_presupuesto_enlace(
            estacion=estacion,
            satelite=satelite,
            parametros=parametros,
            condiciones=condiciones_actuales,
            geometria=geometria,
        )

        return ResultadoSimulacion(
            estacion=estacion.nombre,
            satelite=satelite.nombre,
            tipo_orbita=satelite.tipo_orbita.value,
            tipo_enlace=parametros.tipo_enlace.value,
            frecuencia_ghz=parametros.frecuencia_ghz,
            geometria=geometria,
            presupuesto=presupuesto,
        )
