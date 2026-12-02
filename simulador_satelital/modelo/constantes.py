"""Constantes físicas y orbitales utilizadas en el simulador satelital."""

import numpy as np

# Velocidad de la luz en el vacío (m/s)
VELOCIDAD_LUZ_M_S: float = 299_792_458.0

# Constante de Boltzmann (J/K) y su valor en dBW/(K·Hz)
CONSTANTE_BOLTZMANN_J_K: float = 1.380649e-23
CONSTANTE_BOLTZMANN_DBW_K_HZ: float = float(10.0 * np.log10(CONSTANTE_BOLTZMANN_J_K))

# Parámetros terrestres (modelo esférico basado en radio ecuatorial WGS-84)
RADIO_TIERRA_KM: float = 6378.137
MU_TIERRA_KM3_S2: float = 398_600.4418  # Parámetro gravitacional estándar (km^3/s^2)

# Altitudes orbitales típicas de referencia (km)
ALTITUD_GEO_KM: float = 35_786.0
ALTITUD_MEO_TIPICA_KM: float = 20_200.0
ALTITUD_LEO_TIPICA_KM: float = 550.0
