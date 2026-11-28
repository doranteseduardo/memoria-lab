# Memoria virtual y gestión de memoria

Conceptos y ejercicios basados en “Clase conversacional - Software de Sistemas y Sistemas Operativos”.

La memoria virtual da a cada proceso un espacio de direcciones independiente de la cantidad de RAM. Una página pertenece al espacio virtual; un marco pertenece a la memoria física. La paginación por demanda carga las páginas cuando se necesitan.

Si un acceso requiere una página que no está residente, puede ocurrir un fallo de página. El núcleo valida el acceso, busca un marco, recupera los datos si hace falta, actualiza las tablas y reintenta la instrucción. Un fallo menor se resuelve sin leer del almacenamiento secundario. Un fallo mayor requiere E/S.

La TLB guarda traducciones recientes de direcciones. Puede fallar aunque la página siga en RAM. Con TLB de 10 ns, RAM de 100 ns, aciertos del 98 %, una consulta adicional de tabla y sin fallos de página:

`TAE = 0.98 × 110 + 0.02 × 210 = 112 ns`

## Reemplazo

| Política | Qué página retira |
| --- | --- |
| FIFO | La que entró primero |
| LRU | La menos recientemente utilizada |
| Óptimo | La que volverá a usarse más lejos en el futuro |
| Reloj | Recorre los marcos y da una segunda oportunidad a los que tienen el bit de referencia en 1 |

LRU actualiza el último uso también en los aciertos. Óptimo necesita conocer las referencias futuras; se usa como comparación teórica.

## Corrección de la página 2

Para `1, 2, 3, 1, 4, 2, 5` y tres marcos, la tabla del PDF intercambia los resultados de FIFO y LRU. Los valores correctos son:

| Acceso | FIFO: marcos | Resultado | LRU: marcos | Resultado |
| --- | --- | --- | --- | --- |
| 1 | 1, vacío, vacío | Fallo | 1, vacío, vacío | Fallo |
| 2 | 1, 2, vacío | Fallo | 1, 2, vacío | Fallo |
| 3 | 1, 2, 3 | Fallo | 1, 2, 3 | Fallo |
| 1 | 1, 2, 3 | Acierto | 1, 2, 3 | Acierto |
| 4 | 4, 2, 3 | Fallo, sale 1 | 1, 4, 3 | Fallo, sale 2 |
| 2 | 4, 2, 3 | Acierto | 1, 4, 2 | Fallo, sale 3 |
| 5 | 4, 5, 3 | Fallo, sale 2 | 5, 4, 2 | Fallo, sale 1 |
| Total | | **5 fallos** | | **6 fallos** |

Óptimo produce 5 fallos.

## Belady

En `1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5`:

| Política | 3 marcos | 4 marcos |
| --- | --- | --- |
| FIFO | 9 | 10 |
| LRU | 10 | 8 |
| Óptimo | 7 | 6 |

FIFO puede producir más fallos al aumentar los marcos. Esa es la anomalía de Belady.

## Conjunto de trabajo e hiperpaginación

El conjunto de trabajo contiene las páginas utilizadas en una ventana reciente. Si excede los marcos disponibles durante mucho tiempo, el sistema puede dedicar demasiado tiempo a recuperar páginas. Puede responder asignando más marcos, reduciendo procesos activos o suspendiendo alguno.

El simulador muestra el patrón de fallos. Para observar hiperpaginación real también se necesitan medidas de tiempo y E/S.

## Archivos mapeados

`mmap` incorpora un archivo al espacio virtual del proceso. El SO gestiona la carga de las páginas accedidas. Así se puede trabajar por partes con un archivo mayor que la RAM disponible. La localidad y la lectura anticipada influyen en el resultado.

## Ejercicios

Explica la diferencia entre direcciones virtuales y RAM, entre TLB y residencia, y entre FIFO y LRU. Después, resuelve la cadena de Belady con FIFO, LRU y Óptimo, primero con tres marcos y después con cuatro.

Entrega las seis trazas, una tabla de totales y media cuartilla de conclusiones. Explica cada reemplazo, por qué FIFO puede tener más fallos con cuatro marcos y cómo se relaciona el conjunto de trabajo con la memoria disponible.

Usa las cadenas de referencias incluidas en este documento y comprueba tus resultados con el simulador.
