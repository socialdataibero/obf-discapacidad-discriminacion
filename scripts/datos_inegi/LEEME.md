# Bases del INEGI de este proyecto

Este repositorio no guarda las bases crudas. Viven una sola vez en la carpeta
compartida `Datos-INEGI` (en parquet verificado) y los scripts las leen con
`datos_inegi.py`, que devuelve exactamente lo mismo que leer el archivo
original del INEGI.

- `manifiesto.csv`: las tablas que usa este proyecto, con su URL oficial y el
  SHA-256 del archivo con que se hicieron los análisis.
- `obtener_datos.py`: descarga del INEGI lo que falte, comprueba que sea la
  misma versión (mismo SHA-256) y lo convierte. Uso, desde la raíz del repo:

      python scripts/datos_inegi/obtener_datos.py

  Si no existe una carpeta `Datos-INEGI` arriba del repo, la crea junto a la
  carpeta que contiene al repositorio. Para otra ubicación, definir la variable
  de entorno `DATOS_INEGI`.

El sitio publicado no usa estas bases: el build lee los resultados ya generados
que están versionados en `src/`. Las bases solo hacen falta para regenerarlos.
