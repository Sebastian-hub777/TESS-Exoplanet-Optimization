# Propuesta científica original

## Priorización óptima de candidatos exoplanetarios de TESS

**Título propuesto en inglés:** *Physics-Constrained Multiobjective Optimization of TESS Exoplanet Follow-Up Prioritization Using Transit Sensitivity and Observational Uncertainty*

**Complejidad:** Media-alta.  
**Acceso a datos:** Alto.  
**Proyección:** Alta si se demuestra utilidad observacional.

## Base de datos abierta y acceso

NASA Exoplanet Archive (tabla TOI y parámetros estelares) y Mikulski Archive for Space Telescopes (MAST), con curvas de luz TESS.

Fuentes oficiales:
1. NASA Exoplanet Archive: https://exoplanetarchive.ipac.caltech.edu/
2. TAP / API: https://exoplanetarchive.ipac.caltech.edu/docs/TAP/usingTAP.html
3. Archivo TESS de MAST: https://archive.stsci.edu/missions-and-data/tess

## Pregunta de investigación

¿Qué candidatos TESS conviene priorizar para observaciones de seguimiento si existe un presupuesto limitado de tiempo y errores en sus parámetros?

## Actividades principales del equipo

1. Consultar programáticamente candidatos TOI y parámetros de sus estrellas.
2. Definir un objetivo observacional concreto: fotometría de seguimiento, espectroscopía o refinamiento de efemérides.
3. Modelar detectabilidad y utilidad científica utilizando radio planetario, radio estelar, magnitud y propiedades orbitales.
4. Propagar incertidumbre mediante jacobianos e incorporar el costo de observación en un problema multiobjetivo.
5. Descargar curvas de luz TESS para una muestra y validar retrospectivamente las prioridades respecto a evidencia posterior.

## Aplicación del cálculo de varias variables

La profundidad aproximada del tránsito se expresa como:

δ ≈ (R_p / R_*)²

Sus derivadas parciales son:

∂δ/∂R_p = 2R_p / R_*²

∂δ/∂R_* = −2R_p² / R_*³

Donde:
- δ: profundidad aproximada del tránsito.
- R_p: radio planetario.
- R_*: radio estelar.

Se utilizará propagación lineal de incertidumbre cuando sus hipótesis sean razonables.
La formulación podrá ampliarse utilizando matrices de covarianza, jacobianos y simulaciones Monte Carlo cuando resulte necesario.

## Contribución científica propuesta

Desarrollar un sistema de priorización observacional física y estadísticamente justificable que equilibre detectabilidad, incertidumbre y costos y demuestre ventajas frente a métricas heurísticas tradicionales.

## Validación exigida

1. Validación temporal sin utilizar información futura.
2. Análisis de curvas de luz.
3. Comparación con rankings tradicionales.
4. Análisis de sensibilidad a supuestos instrumentales.
5. Evaluación del beneficio observacional.

## Revistas internacionales potenciales

1. The Astronomical Journal (AAS/IOP).
2. The Astrophysical Journal (AAS/IOP).
3. Astronomy and Computing (Elsevier).

## Herramientas Python

1. astroquery
2. lightkurve
3. astropy
4. numpy
5. scipy.optimize
6. pymoo

## Precaución científica inicial

No es necesario descubrir planetas nuevos.
Para que el manuscrito sea convincente, primero se debe definir el tipo de telescopio, el escenario instrumental y el objetivo real de la observación.

## Producto final esperado

Obtener un ranking reproducible de candidatos TOI, propagación de incertidumbre y evaluación del beneficio observacional.
