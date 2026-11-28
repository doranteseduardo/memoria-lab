# Diferencia de memoria entre Rust y Eskiu

El dibujo del borde de foco de AppKit reproduce un salto de memoria mayor que la diferencia inicial entre lenguajes. En las copias de diagnóstico, desactivar solo ese efecto reduce el RSS de ambas versiones a unos 110 MiB.

## Prueba controlada

Se compilaron copias separadas en `build/memory-probe`. Durante el diagnóstico se conservaron las apps y los datos originales. Tras aplicar el ajuste, la primera medición quedó en `artifacts/benchmark-original.json`. Se midió antes de ejecutar las comprobaciones de Belady, con la interfaz ya abierta.

| Versión | Borde de foco normal, RSS MiB | Borde desactivado, RSS MiB |
| --- | --- | --- |
| Rust | 124.59 a 128.48 | 110.64 a 110.73 |
| Eskiu | 124.66 a 126.16 | 109.62 a 110.23 |

Son dos lanzamientos por configuración y lenguaje. Los rangos describen esta prueba; no establecen un orden de consumo entre lenguajes.

## De dónde salen las reservas

`MallocStackLogging`, `vmmap -fullStacks` y `malloc_history` localizaron tres regiones grandes en esta ruta:

```text
AppKit: _NSAutomaticFocusRing
AppKit: __drawnFocusRingBitmapForTime
CoreGraphics: RIPLayerCreate / rips_f_DrawRing
vImage: vImageDilate_Planar8
libsystem_malloc: _xzm_malloc_large_huge
```

Las tres regiones sumaban unos 11.6 MiB de espacio virtual. En una captura sin instrumentación, 5.125 MiB seguían residentes y aparecían como `Malloc Large (empty)`. El resto de la diferencia estaba principalmente en `Malloc Small` y CoreAnimation. El salto de RSS no debe confundirse con el tamaño virtual de esos tres buffers.

Al comparar dos lanzamientos del mismo binario Rust, el footprint pasó de 47.85 a 36.05 MiB. La diferencia de 11.80 MiB se repartía así:

| Categoría | Diferencia MiB |
| --- | --- |
| Malloc Large | 5.125 |
| Malloc Small | 4.719 |
| CoreAnimation | 0.922 |
| Untagged | 0.906 |

`vmmap` también mostró fragmentación del heap. La memoria asignada a objetos vivos era muy parecida: unos 14 MiB en ambas apps originales y unos 13 MiB en las copias de diagnóstico, antes de ejecutar las pruebas.

Las comprobaciones de Belady añadieron aproximadamente 0.1 a 0.2 MiB de heap vivo. Esperar a la siguiente vuelta del bucle de eventos apenas cambió el consumo. `malloc_zone_pressure_relief(NULL, 0)` devolvió cero bytes en estas capturas; no corrigió el salto.

## Qué explica del benchmark inicial

El benchmark inicial activaba las ventanas, pero no registraba ni fijaba su estado de foco. Con solo tres lanzamientos, Rust quedó dos veces en el rango bajo y Eskiu dos veces en el alto. El mismo binario de cualquiera de los dos lenguajes puede aparecer en ambos rangos.

El experimento controlado identifica el dibujo del foco como una causa concreta de ese salto. Las capturas iniciales no guardaron el estado visual de cada ventana, por lo que no se puede reconstruir exactamente cuánto aportó el foco a cada ejecución anterior. El resto de la variación del heap sigue dependiendo del arranque y del asignador.

## Repetir el diagnóstico

```sh
python3 scripts/investigate-memory.py
python3 scripts/investigate-memory.py --no-focus-ring
```

El script crea y firma copias de diagnóstico. `--no-focus-ring` aplica `NSFocusRingTypeNone` al campo de referencias de esas copias. Conserva su foco de teclado y modifica solo el efecto visual.

La captura con MallocStackLogging se usó para localizar llamadas. Esa instrumentación añade consumo y queda fuera de la comparación numérica. Los extractos están en `artifacts/memory-investigation/focus-ring-stacks.txt` y los eventos de cada región en los archivos `eskiu-large-empty-*-history.txt`.

El ajuste se aplicó después a las dos apps nativas: halo desactivado y campo sin foco al arrancar. La nueva medición usa seis lanzamientos por versión y muestra los rangos junto a las medianas. Los datos originales se conservan por separado.

Referencia: [Apple, análisis de memoria](https://developer.apple.com/videos/play/wwdc2022/10106/). Distingue RSS, footprint y regiones del asignador.
