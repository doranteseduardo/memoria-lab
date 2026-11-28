# Memoria virtual: Electron, Rust y Eskiu

Compara el consumo de tres apps y observa cómo cambia la memoria al reservarla, escribirla y liberarla. También puedes resolver trazas de paginación con FIFO, LRU, Óptimo y Reloj.

Rust y Eskiu usan los mismos controles nativos de macOS. Electron incluye Chromium, Node y V8. La comparación te permite distinguir el costo de esa arquitectura del lenguaje utilizado. En la [web del ejercicio](https://memoria-lab-ssyso.doranteseduardo.chatgpt.site) puedes consultar los resultados y usar el simulador.

## Ejecutar

Requisitos: macOS, Xcode Command Line Tools, Node 24, Cargo y Eskiu 0.17. Las versiones usadas quedan en [VALIDACION.md](docs/VALIDACION.md).

```sh
npm ci
npm run build:native
npm start
```

Para las versiones nativas:

```sh
npm run rust
npm run eskiu
```

Para generar los tres bundles en `build/`:

```sh
python3 scripts/package-electron.py
```

Rust y Eskiu se generan con `build:native`. El último comando empaqueta Electron. Puedes abrir los tres archivos `.app` desde Finder.

Si la instalación de npm omite los scripts y falta el binario de Electron:

```sh
node node_modules/electron/install.js
```

## Prueba la memoria real

1. Abre una versión y anota su consumo en reposo.
2. En “Memoria real”, reserva 64 MiB. Predice la residencia antes de medirla.
3. Escribe el 25 % y después el 100 %. Anota la residencia en cada paso.
4. Libera la región y explica qué cambió.
5. Repite en las otras versiones. Para comparar su consumo total, usa el benchmark: también cuenta los auxiliares de Electron.

El experimento limita cada reserva a 256 MiB. El archivo mapeado es temporal, disperso y privado. Al escribir usa copy-on-write.

## Medir las tres versiones

Cierra las copias del laboratorio que hayas abierto. El script lanza cada bundle por separado y toma cinco muestras de RSS por etapa. Repite seis veces con orden rotativo.

```sh
python3 scripts/benchmark.py --runs 6
```

Rust y Eskiu arrancan sin enfocar el campo de texto y usan `NSFocusRingTypeNone` para evitar los buffers del halo. Conservan el cursor y la selección. El [diagnóstico](docs/CAUSA_MEMORIA.md) recoge la prueba controlada.

Los resultados y los PIDs quedan en [artifacts/benchmark.json](artifacts/benchmark.json). La suma de RSS puede contar páginas compartidas más de una vez. El tamaño en disco de las apps nativas excluye AppKit y las bibliotecas del sistema.

El benchmark recorre la interfaz y comprueba los resultados de Belady, los límites de entrada y el ciclo de la región. Las pruebas de los motores comparan el estado completo de cada acceso:

```sh
npm run test:js
npm test
```

## Web

```sh
npm run build:web
npm run web
```

Abre `http://127.0.0.1:4173`. La web ejecuta el simulador; la reserva de memoria real se hace en las apps de escritorio.

## Código

| Carpeta | Contenido |
| --- | --- |
| `apps/electron` | App Electron y módulo Node-API para `mmap` |
| `apps/rust/src` | Simulador y gestión de la región en Rust |
| `apps/eskiu` | Simulador y gestión de la región en Eskiu |
| `shared/native` | Controles AppKit e instrumentación Mach |
| `shared/frontend` | Interfaz de Electron y del simulador web |
| `web/dist` | Código de la web explicativa |
| `scripts` | Compilación, empaquetado y medición |
| `tests` | Resultados de referencia y paridad entre motores |

Los controles AppKit están escritos en Objective-C y se enlazan a ambos motores mediante C ABI. Las dos apps nativas ejecutan su propio código de paginación, reserva, escritura y liberación. El módulo C de Electron permite medir el mismo patrón de `mmap` en vez de comparar un Buffer con una región nativa.

Esta prueba sirve para hablar del peso de la arquitectura elegida. El consumo de una app también depende de sus datos, dependencias y trabajo. [METODOLOGIA.md](docs/METODOLOGIA.md) describe el alcance.

## Resuelve las trazas

[CLASE.md](docs/CLASE.md) contiene los conceptos y los ejercicios. Ten en cuenta la corrección del material: para `1, 2, 3, 1, 4, 2, 5` con tres marcos, FIFO da **5** fallos y LRU **6**. La tabla de la página 2 los intercambia.

Puedes consultar el caso reciente de Discord en su [anuncio de Project Phoenix](https://www.youtube.com/watch?v=zgdPbgWaobQ), publicado el 10 de noviembre de 2026. Habla de una reconstrucción del cliente hacia pruebas. El laboratorio tiene sus propias mediciones.
