# Cómo se compara

El objetivo es observar la carga de Electron frente a dos implementaciones con controles nativos. Las tres versiones ofrecen las mismas políticas de reemplazo, trazas y operaciones de memoria.

Rust y Eskiu comparten una interfaz AppKit en Objective-C. Cada lenguaje implementa su simulador y gestiona su región. Electron usa HTML, CSS y JavaScript, con un módulo Node-API para acceder a `mmap`. Los tres consultan la misma instrumentación C.

## Carga de trabajo

Se abre cada app por separado. La interfaz resuelve Belady con FIFO y LRU y comprueba tres entradas inválidas. Luego recorre estas etapas:

| Etapa | Operación |
| --- | --- |
| Reposo | Interfaz abierta y región vacía |
| Reserva | `mmap` anónimo de 64 MiB |
| Escritura 25 % | Un byte por página en los primeros 16 MiB |
| Escritura 100 % | Un byte por página en los 64 MiB |
| Liberación | `munmap` |
| Archivo | Mapeo privado de un archivo temporal disperso de 64 MiB |
| Escritura del archivo | Un byte por página; copy-on-write |
| Liberación del archivo | `munmap` |

Se consulta el tamaño de página al SO. La reserva se mantiene entre etapas. La prueba se repite seis veces, rotando el orden de las apps.

## Estado de la interfaz

Las dos apps nativas desactivan el halo del campo con `NSFocusRingTypeNone` y arrancan sin enfocarlo. El halo generaba buffers gráficos que cambiaban el RSS entre lanzamientos. El benchmark registra su configuración y comprueba que esté desactivado. Las apps conservan la edición, el cursor y la selección de texto. Electron arranca sin enfocar campos de entrada.

La primera medición se conserva en `artifacts/benchmark-original.json`. Su estado de foco no estaba controlado. El diagnóstico está en `docs/CAUSA_MEMORIA.md`.

## Métricas

- RSS del grupo: suma de RSS de los procesos de la app, consultada con `ps`. Incluye descendientes y auxiliares cuya línea de comando contiene la ruta exacta del bundle.
- RSS principal y tamaño virtual: `task_info` con `MACH_TASK_BASIC_INFO`.
- Residencia de la región: `mincore`.
- Fallos y page-ins: contadores acumulados de `TASK_EVENTS_INFO`.
- Tamaño de la app: bytes de los archivos del bundle, excluyendo enlaces simbólicos.

En cada etapa se toman cinco muestras de RSS, separadas por 150 ms. El valor de una ejecución es su mediana. La web muestra la mediana de las seis ejecuciones y su rango.

## Alcance

La suma de RSS puede contar páginas compartidas varias veces. Sirve para repetir una comparación con el mismo criterio, pero no equivale a memoria física exclusiva. El tamaño virtual incluye grandes reservas del runtime.

Las apps nativas usan frameworks que ya están en macOS. Su tamaño de bundle no incluye esas dependencias compartidas. Electron lleva su runtime dentro de la app.

Se usan cachés del sistema. El tiempo hasta cada etapa no es una medición de arranque en frío. La prueba mide memoria; CPU, batería, latencia y rendimiento de disco quedan fuera.

El archivo temporal es disperso. Accederlo no reproduce la lectura de un archivo de datos frío. Los contadores de fallos pertenecen al proceso completo. Un page-in no basta para deducir actividad de swap.

Al comparar Electron con las apps nativas cambian lenguaje, UI y runtime. Por ello, el resultado describe estas arquitecturas. Rust y Eskiu comparten el host para reducir las diferencias entre sus versiones.

## Lectura del código

La versión Eskiu muestra las operaciones con punteros, ciclos y liberación explícita. La versión Rust usa su biblioteca estándar y bloques `unsafe` para las llamadas al SO. La facilidad de lectura se puede discutir sobre el código; los MiB no la miden.

Las tres versiones usan C ABI e instrumentación compartida. En Rust el estado del backend es global y se accede desde el hilo principal del host. Esta elección facilita la comparación, pero no representa todas las formas de estructurar una app Rust.
