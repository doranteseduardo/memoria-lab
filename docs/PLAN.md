# Estado del trabajo

Objetivo: explicar memoria virtual y comparar Electron con apps nativas en Rust y Eskiu.

Las versiones Rust y Eskiu usan controles AppKit y tienen motores propios de paginación y gestión de la región. Electron usa su interfaz web y un módulo Node-API para el experimento con mmap.

Completado: tres builds, simulador, experimento real, ocho pruebas de referencia y 544 trazas de paridad. Web con resumen, corrección de la tabla del PDF y contexto de Project Phoenix verificado en el anuncio oficial de Discord. Texto revisado con las indicaciones del usuario.

En curso: última ronda de mediciones, comprobación visual y publicación del repositorio y la web. La evidencia final se registra en VALIDACION.md.
