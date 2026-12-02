# Proyecto 2 – Semana 4: Módulo de Modelo (Lógica de Negocio)

Código base estructurado del **Modelo** (patrón MVC) y pruebas unitarias independientes para el *Simulador para diseño y establecimiento de enlaces de una red de telecomunicaciones basado en sistemas satelitales*.

## Estructura del paquete

```text
simulador_satelital_semana4/
├── modelo/
│   ├── __init__.py             # Exporta la API pública del Modelo
│   ├── constantes.py           # Constantes físicas (c, k_B, R_Tierra, mu_Tierra, altura GEO)
│   ├── entidades.py            # Dataclasses: EstacionTerrena, Satelite, CondicionesAtmosfericas, ParametrosEnlace y resultados
│   ├── orbital.py              # Geometría orbital (ECEF->ENU): distancia oblicua, elevación, azimut, visibilidad, retardos y soporte opcional TLE/SGP4
│   ├── propagacion.py          # Ganancia parabólica, FSPL, atenuación por gases (UIT-R P.676 simplificado), lluvia (UIT-R P.838) y nubes
│   ├── presupuesto_enlace.py   # EIRP, potencia recibida (Prx), ruido térmico (N), C/N, C/N0, Eb/N0, margen de desvanecimiento y viabilidad
│   └── simulador.py            # Fachada SimuladorEnlaceSatelital para desacoplar el Modelo del Controlador MVC
├── tests/
│   ├── test_orbital.py
│   ├── test_propagacion.py
│   └── test_presupuesto_enlace.py
└── requirements.txt
```

## Cómo ejecutar las pruebas unitarias

1. Crea y activa un entorno virtual (opcional, recomendado):
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate   # En Windows: .venv\Scripts\activate
   ```
2. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
3. Ejecuta las pruebas unitarias desde la carpeta raíz del proyecto:
   ```bash
   python3 -m unittest discover -s tests -v
   ```


