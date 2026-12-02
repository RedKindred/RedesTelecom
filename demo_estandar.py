import json
from modelo import (
    CondicionesAtmosfericas,
    EstacionTerrena,
    ParametrosEnlace,
    Satelite,
    SimuladorEnlaceSatelital,
    TipoEnlace,
    TipoOrbita,
)

sim = SimuladorEnlaceSatelital()
res = sim.simular(
    EstacionTerrena("Estación CDMX", 19.4326, -99.1332, 2.24, ganancia_antena_dbi=45.0, perdidas_alimentador_db=1.0, temperatura_ruido_k=150.0, sensibilidad_rx_dbw=-130.0),
    Satelite("Satélite GEO Ku", TipoOrbita.GEO, 35786.0, 0.0, -99.1332, eirp_fijo_dbw=50.0),
    ParametrosEnlace(14.0, 36e6, c_n_minimo_db=10.0, tipo_enlace=TipoEnlace.DOWNLINK, tasa_bits_bps=20e6, eirp_override_dbw=50.0, distancia_override_km=35786.0),
    CondicionesAtmosfericas(tasa_lluvia_mm_h=0.0),
)
print(json.dumps(res.a_diccionario(), indent=2, ensure_ascii=False))