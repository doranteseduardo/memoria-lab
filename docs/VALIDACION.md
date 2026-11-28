# Validación

Medición UTC: 2026-11-28T05:55:30.593344+00:00. Equipo: Apple M4 Pro, arm64, 24 GiB RAM. Sistema: macOS-27.2.1-arm64-arm-64bit.

Herramientas: Node 24.19.0, npm 11.17.0, Electron 45.5.0, Cargo 1.96.0 y Eskiu 0.17.0 con LLVM 22.1.8.

## Resultados

Medianas del RSS del conjunto de procesos. Seis lanzamientos por versión, con cinco muestras por etapa.

| Versión | Reposo MiB | Rango en reposo MiB | Escrito 25 % MiB | Escrito 100 % MiB | Liberado MiB | Procesos | Bundle MiB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Electron | 393.75 | 390.50 a 397.31 | 418.10 | 466.42 | 402.26 | 4 | 251.09 |
| Rust | 109.23 | 109.02 a 109.94 | 133.38 | 181.52 | 117.88 | 1 | 0.37 |
| Eskiu | 109.27 | 108.94 a 109.55 | 133.48 | 181.75 | 117.96 | 1 | 0.14 |

La primera medición se conserva en `artifacts/benchmark-original.json`. En la medición actual, las apps nativas arrancan con el campo sin foco y desactivan su halo con `NSFocusRingTypeNone`. El benchmark comprueba esa configuración en cada etapa.

La suma de RSS puede contar páginas compartidas varias veces. El tamaño del bundle nativo excluye los frameworks de macOS. Puedes consultar los PIDs y las muestras de cada lanzamiento en `artifacts/benchmark.json`.

## Comprobaciones

- Compilación y firma local de los tres bundles completadas.
- Ocho pruebas JavaScript aprobadas.
- 544 trazas de paridad aprobadas, con el estado completo de cada acceso.
- Dieciocho ejecuciones gráficas automatizadas y 162 registros de etapas.
- Cada ejecución comprueba Belady, tres entradas inválidas, residencia y liberación.
- Las regiones alcanzan al menos 63 MiB residentes al escribir sus 64 MiB.
- Rust y Eskiu registran el halo desactivado en las 108 etapas nativas.
- Edición del campo y paginación revisadas en Eskiu. Seleccionar todo y escribir mediante teclado comprobados en Rust tras añadir el menú Edición.
- El sitio y el README contienen instrucciones para alumnos, sin tiempos de exposición ni indicaciones para dirigir la clase.
- La web sirve sus cinco recursos enlazados y los datos de las 162 etapas.
- En Chrome se revisaron las nuevas medianas y rangos y el cambio a la etapa de escritura del 100 %.
- `otool -L` confirma dependencias AppKit/Cocoa en Rust y Eskiu, sin WebKit.

La revisión visual corresponde a escritorio. Otros sistemas y pantallas móviles quedan fuera de la validación realizada.

## Binarios medidos

SHA-256 de los binarios compilados para esta medición.

| Archivo | SHA-256 |
| --- | --- |
| `build/Memoria Lab Rust.app/Contents/MacOS/engine` | `9be902dfae72df200c3eb6e153f9f7706931e69d9dc8d421c65c7b71a8a10221` |
| `build/Memoria Lab Eskiu.app/Contents/MacOS/engine` | `22314a229206f1bcf61f5efd64c7a217bde3535263e477fcaf54976531e962e4` |
| `build/Memoria Lab Electron.app/Contents/MacOS/Electron` | `f64302cd9607382d3a34db468229f5628913ff95c56939fac8b0fcc25ecfc5d5` |
| `build/memory.node` | `e85964cc6c2ce8e247a42306dfb39a8b18ada6e9bd43c862e1a93f17c8490fb9` |
