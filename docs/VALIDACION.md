# Validación

Medición UTC: 2026-11-28T05:33:00.951629+00:00. Equipo: Apple M4 Pro, arm64, 24 GiB RAM. Sistema: macOS-27.2.1-arm64-arm-64bit.

Herramientas usadas: Node 24.19.0, npm 11.17.0, Electron 45.5.0, Cargo 1.96.0 y Eskiu 0.17.0 con LLVM 22.1.8.

## Resultados

Medianas del RSS del conjunto de procesos. Tres ejecuciones por app y cinco muestras por etapa.

| Versión | Reposo MiB | Reserva MiB | Escrito 25 % MiB | Escrito 100 % MiB | Liberado MiB | Procesos | Bundle MiB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Electron | 395.88 | 404.39 | 420.38 | 468.22 | 405.20 | 4 | 251.09 |
| Rust | 112.77 | 120.30 | 136.70 | 184.75 | 121.14 | 1 | 0.37 |
| Eskiu | 124.58 | 130.78 | 147.20 | 195.33 | 131.86 | 1 | 0.14 |

Los datos completos incluyen las etapas de archivo mapeado, los PIDs y las líneas de comando. La suma de RSS puede contar páginas compartidas varias veces. El tamaño del bundle nativo excluye los frameworks de macOS.

## Comprobaciones

- Compilación de los tres bundles y firma local completadas.
- Ocho pruebas JavaScript aprobadas.
- 544 trazas de paridad aprobadas, con el estado completo de cada acceso.
- Nueve ejecuciones gráficas automatizadas. Cada una comprueba Belady, tres entradas inválidas, residencia y liberación.
- La región de 64 MiB alcanza al menos 63 MiB residentes tras escribir el 100 %, en las nueve ejecuciones.
- Recursos HTTP y enlaces internos de la web comprobados.
- En Chrome se comprobó el cambio de etapa, el selector de código y un acceso del simulador.
- Se revisaron las ventanas nativas y la eliminación de cabeceras. En Rust también se comprobó manualmente reserva, escritura del 25 % y liberación.
- `otool -L` confirma dependencias AppKit/Cocoa en Rust y Eskiu, sin WebKit.

La revisión visual se hizo en escritorio. El comportamiento en pantallas móviles, otros sistemas y otros equipos queda pendiente.

## Binarios medidos

SHA-256 de los ejecutables y el módulo de memoria al terminar la prueba.

| Archivo | SHA-256 |
| --- | --- |
| `build/Memoria Lab Rust.app/Contents/MacOS/engine` | `5dcaad5f774e7c89c43cf9ac67ec2594d6471c6780fdf9798bdf569dc2ea38e3` |
| `build/Memoria Lab Eskiu.app/Contents/MacOS/engine` | `40c692e3f666b98a5f450be36e35bfa2af786a5dfe0cfd8c565a9c6f2d9ff94b` |
| `build/Memoria Lab Electron.app/Contents/MacOS/Electron` | `f64302cd9607382d3a34db468229f5628913ff95c56939fac8b0fcc25ecfc5d5` |
| `build/memory.node` | `e85964cc6c2ce8e247a42306dfb39a8b18ada6e9bd43c862e1a93f17c8490fb9` |
