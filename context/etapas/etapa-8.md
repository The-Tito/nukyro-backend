# E8 · Aceptación del backend: análisis y plan

> Estado: cerrada el 2026-11-29. Puerta A aprobada (D-46); Puerta B delegada (D-32) con EV-08. Tareas: T-26, T-27 y T-28. Decisiones: A-12, A-13 y A-14. Supuestos: S-03, S-04 y S-05.

## Objetivo

Demostrar el backend completo de punta a punta según la «Definición de backend funcional» de `context/plan.md`.
`./scripts/verify` debe pasar dos veces desde un clon limpio y declarar cada RF como demostrado, simulado o con
interfaz pendiente. Además debe fallar ante cinco sabotajes, cumplir la carga de P5 y restaurar un respaldo sin
devolver a nadie que se dio de baja. Se entregan una guía local, el contrato OpenAPI y el procedimiento de
dependencias, y E8 cierra con el recorrido guiado (A-14, D-46). No incluye la interfaz ni el panel gráfico (A-01), AWS ni Cognito
real (D-15), ni el release a `main`, que se pregunta al cerrar.

## Reafirmación

| Pregunta | Evidencia | Resultado |
|---|---|---|
| ¿Sigue funcionando lo anterior? | `./scripts/verify` desde cero en `develop` `3ecad71`, el 2026-11-29 | sql=359, unit=288, integration=782 y blackbox=91, sin fallos ni omisiones. Igual que EV-07. |
| ¿El objetivo sigue siendo el del KG? | E8, T-26 a T-28, D-15, D-32 y la definición de backend funcional | Sí: backend local completo, demostrado y entregable. |
| ¿Lo construido coincide con lo decidido? | `scripts/verify`, trazabilidades `tests/trazabilidad-e3.md` a `e7.md`, imágenes de Compose y Dockerfile | En parte. Hoy `verify` no cumple los puntos 5 a 8 de la definición. No liga cada RF del KG con una prueba ejecutada, no corre sabotajes, carga ni restauración, y no imprime el estado de cada RF. La trazabilidad está repartida en cinco archivos markdown que nadie comprueba. Las imágenes `python:3.12-slim`, `postgres:16` y `caddy:2-alpine` no están fijadas por digest. No hay guía de arranque en la raíz ni contrato OpenAPI exportado (ADR-008 desactiva `/docs`). |
| ¿Cuánto falta de verdad? | EV-07 y KG | Los 87 RF tienen pruebas por etapa, pero falta demostrarlo de forma comprobable. Faltan RNF-14 (respaldo y restauración), RNF-16 (dependencias), la carga de P5 y la deuda del HANDOFF. Las interfaces RIU, RIH, RIS y RIC son del frontend o del despliegue y quedan declaradas, no probadas. |
| ¿Qué aprendimos que cambie el plan? | Revisión de E7 y del código | 1) Restaurar un respaldo anterior a una baja devolvería a esa persona. Hace falta un registro de bajas fuera del respaldo, y eso toca la conservación de datos personales (A-12). 2) La API corre en un proceso con el pool de conexiones por omisión (5 más 10); con 150 usuarios es probable que haga fila y haya que ajustarlo. 3) Sin interfaz, el recorrido manual necesita una herramienta guiada (A-14). 4) Cuatro puntos de deuda solo están en el HANDOFF y entran a este plan: digests (T-27), arranque con siembra fallida (T-28), revisar `transfer_total` y `causal_total` (T-22) y los candados para renombrar claves (T-24). |

## Dictamen

**Con ajuste.** La base está en verde y el alcance no cambia, pero cambia el cómo. `verify` gana cuatro
comprobaciones: matriz, carga, restauración y estado por RF. Los sabotajes se corren con un comando propio. El
respaldo necesita una decisión sobre datos personales antes de construirse.

## Análisis

**T-26 · Matriz de aceptación.**
- **Matriz** `tests/aceptacion/matriz.json`: cada requerimiento del KG (87 RF, 21 RN, 19 RNF, 6 OR y 18 de
  interfaz) con un estado y sus pruebas. Los estados son `demostrado`, `simulado` (pasa con el emisor simulado o el
  almacén local, D-15), `interfaz_pendiente` (la API está probada y la pantalla no, A-01), `despliegue` (se
  comprueba en AWS, fuera de D-15) y `fuera_de_alcance`. Cada prueba se nombra por su id de pytest o de SQL
  (`sql:D13-01`).
- **Comprobador** `scripts/matriz`. Lee los ids del KG y los resultados de esa misma ejecución: el junit de
  pytest y el resumen SQL. Falla si un RF no tiene una prueba que haya pasado en esa ejecución, si la matriz nombra
  una prueba que no existe o si un id del KG falta en la matriz. Al final imprime el estado de cada RF.
  Recomendación: correrlo dentro de `verify`. Concepto: trazabilidad ejecutable, no declarada.
- **Sabotajes** `scripts/sabotear`. Cada uno es un parche chico en `tests/aceptacion/sabotajes/`. El comando lo
  aplica en un worktree temporal, corre `verify` ahí y exige que falle en la prueba esperada. Son cinco:
  idempotencia de P5, filtro de dueño, oposición en el archivo, umbral de supresión (RN-20) y bloqueo de
  publicación inválida.
  - Recomendación: un comando aparte, porque cada sabotaje es un `verify` completo (unos 6 min). Se corre al
    comprobar E8 y queda como evidencia.
  - Riesgo: un sabotaje que no falla revela una prueba débil. Se reporta y se corrige la prueba.

**T-27 · Seguridad y operación local.**
- **Carga** `scripts/carga`, con `httpx` asíncrono, ya dependencia de desarrollo. Crea 150 participantes con su
  sesión; luego los 150 deciden a la vez durante 60 s y se mide el P95 de `POST /sessions/{id}/decisions` por HTTPS.
  - Criterio: P95 menor de 200 ms en este equipo; se declaran el equipo y la versión.
  - Si no se cumple, se ajusta el pool de SQLAlchemy y los procesos de uvicorn, y se reporta el antes y el después.
    No se cambia el criterio.
- **Respaldo y restauración** `scripts/respaldo` y `scripts/restaurar`: `pg_dump` en formato propio con el rol
  owner, restauración en una base nueva y comprobación de conteos.
  - El riesgo es que restaurar resucite a quien se dio de baja después del respaldo. Hace falta un registro de
    bajas fuera del respaldo (A-12).
  - Prueba: respaldar, dar de baja (borrado anónimo, purga de cuenta y ARCO cancelación), restaurar y comprobar que
    nadie volvió y que el agregado sigue igual.
- **Seguridad:**
  - Revisar la salida de la API tras un recorrido completo: sin correos, tokens, cookies ni respuestas (RNF-15).
  - Imágenes fijadas por digest en los tres Dockerfile y en Compose.
  - Comprobar que la API y el emisor corren sin root, con sistema de archivos de solo lectura y sin
    capacidades.
  - Repasar ASVS en lo que aplica al backend local: sesión, validación, control de acceso y registros (REF-09,
    RNF-13 y RNF-17).
- **Dependencias (RNF-16):** procedimiento escrito con responsable y frecuencia (A-13) y Dependabot para pip,
  Docker y GitHub Actions. No agrega dependencias.

**T-28 · Entrega del backend.**
- **Guía local** `GUIA-LOCAL.md`: requisitos, arranque, salud, recorrido, pruebas, respaldo y restauración, y cómo
  bajar el entorno. Se prueba desde un clon limpio en una carpeta temporal y ahí `verify` pasa dos veces seguidas.
- **OpenAPI**: `contrato/openapi.json`, exportado de `create_app()`. `verify` exige que coincida con el código,
  igual que el SQL congelado, y la API sigue sin publicar `/docs` (ADR-008).
- **Arranque con siembra fallida** (deuda): hoy la API no arranca si la siembra falla (`depends_on`). Se prueba que
  repetir la siembra es seguro y la guía explica qué hacer.
- **Recorrido manual** (A-14): `scripts/recorrido` te guía paso a paso contra el entorno local. Cubre entrada,
  pre-test, escenario, evaluaciones, resumen, encuesta, cuenta, descarga y baja, y luego contenido, ARCO, tareas
  programadas y reporte. En cada paso muestra la petición y la respuesta y te deja observar el resultado.
- **Auditoría total en la sesión** (D-33): 87 RF, defectos 1 a 13, la auditoría de E2 que no se repitió tras sus
  correcciones, `transfer_total` y `causal_total`, y los candados de claves de T-24.

**Decisiones para la Puerta A**

| Id | Pregunta | Recomendación | Bloquea |
|---|---|---|---|
| A-12 | ¿Cómo se evita que restaurar un respaldo devuelva a alguien que se dio de baja? | Registro de bajas fuera de la base respaldada: solo el id interno (uuid) de cada participante o cuenta borrados y la fecha, sin correo ni nombre. Al restaurar se vuelven a aplicar esas bajas y después corre la retención. El registro se conserva lo mismo que el respaldo más antiguo (7 días en local) y luego se borra. | T-27, respaldo |
| A-13 | RNF-16: ¿quién actualiza dependencias y cada cuánto? | Tú (o el integrante que indiques, por `PER-xx`), revisión mensual de Dependabot, y vulnerabilidades críticas en 72 horas. | T-27, T-28 |
| A-14 | ¿Cómo haces el recorrido manual sin interfaz? | Con `scripts/recorrido` guiado contra el entorno local, una sesión de unos 20 minutos. | T-28 |

## Criterios por RF

| Grupo | Caso positivo | Caso negativo | Prueba |
|---|---|---|---|
| RF-001 a RF-087 | Cada RF tiene al menos una prueba que pasó en la misma ejecución, y su estado se imprime | Quitar una prueba de la matriz, nombrar una inexistente o dejar un RF sin prueba hace fallar `verify` | `scripts/matriz` en `verify` |
| RN, RNF, OR e interfaces | Cada id tiene un estado declarado y, si está demostrado, sus pruebas | Un id del KG ausente de la matriz hace fallar `verify` | `scripts/matriz` |
| Sabotajes | — | Los cinco parches hacen fallar `verify` en la prueba esperada | `scripts/sabotear todos` |
| RNF-09 y RNF-17 (P5) | P95 menor de 200 ms con 150 usuarios | Una respuesta 5xx, o un duplicado de decisión durante la carga, falla | `scripts/carga` en `verify` |
| RNF-14 | El respaldo restaurado conserva cuentas, sesiones, contenido y agregado | Quien se dio de baja tras el respaldo no vuelve | `scripts/restaurar` en `verify` |
| RNF-15 | Los registros muestran método, ruta y estado | La salida de la API no contiene correos, tokens, cookies ni respuestas | Integración |
| RNF-16 | El procedimiento tiene responsable, frecuencia y herramienta | — | Revisión documental |

## Contrato y esquema

- Sin cambios al esquema previstos. Si A-12 elige el registro de bajas, este vive fuera de `bd/schema.sql`, en un
  archivo del volumen de respaldos.
- Archivos nuevos: `tests/aceptacion/` (matriz y sabotajes), `scripts/{matriz,sabotear,carga,respaldo,restaurar,recorrido}`,
  `contrato/openapi.json`, `GUIA-LOCAL.md` y `.github/dependabot.yml`.

## Riesgos

| Riesgo | Mitigación |
|---|---|
| Una matriz que solo declara (trazabilidad de papel) | El comprobador exige pruebas que pasaron en esa misma ejecución |
| El mismo asistente escribe las pruebas y la matriz | Sabotajes, auditoría total en la sesión y tu recorrido manual |
| El P95 depende del equipo | Se declara el equipo; si falla, se ajusta y se reporta sin cambiar el criterio |
| El registro de bajas guarda identificadores de personas que se fueron | Solo uuid y fecha, conservación acotada a la del respaldo (A-12) |
| `verify` se vuelve lento | Los sabotajes van aparte; la carga dura 60 s |
| Fijar por digest impide recibir parches | Dependabot propone las actualizaciones (A-13) |

## Plan breve

| Paso | Qué | Entregable | Cómo se verifica |
|---|---|---|---|
| 1 | T-26: matriz y comprobador, primero en rojo | `tests/aceptacion/matriz.json`, `scripts/matriz` | Falla con un RF sin prueba y pasa al completar |
| 2 | T-26: huecos que revele la matriz | Pruebas nuevas | `verify` con la matriz en verde |
| 3 | T-26: cinco sabotajes | `scripts/sabotear` y parches | Cada uno hace fallar `verify` |
| 4 | T-27: carga de P5 | `scripts/carga` en `verify` | P95 menor de 200 ms con 150 usuarios |
| 5 | T-27: respaldo y restauración (tras A-12) | `scripts/respaldo` y `scripts/restaurar` | Nadie dado de baja vuelve |
| 6 | T-27: seguridad y dependencias (tras A-13) | Digests, revisión de registros, `dependabot.yml`, procedimiento | Pruebas de registros; imágenes con digest |
| 7 | T-28: OpenAPI, siembra fallida y guía | `contrato/openapi.json`, `GUIA-LOCAL.md` | `verify` comprueba el contrato; la guía corre |
| 8 | T-28: clon limpio | Evidencia | `verify` pasa dos veces desde un clon limpio |
| 9 | T-28: tu recorrido manual (A-14) | `scripts/recorrido` | Lo completas y lo confirmas |
| 10 | Cierre: auditoría total, EV-08 y KG | Trazabilidad de E8 | `comprobar 8` y `cerrar 8` |

## Puerta A

Aprobada el 2026-11-29 (D-46), con las recomendaciones de A-12 y A-13. En A-14 el usuario decidió que el recorrido lo haga el asistente, porque tiene poco tiempo; el criterio de T-28 cambió en consecuencia. Se habilitan los pasos 1 a 10. La verificación se hace en Docker local.

## Puerta B

Delegada el 2026-11-29 (D-32), con revisión humana pendiente. EV-08 registra dos corridas de `./scripts/verify` en `1af9b8f` desde un clon limpio, las dos con sql=359, unit=288, integration=785 y blackbox=91. Los 87 RF tienen prueba ejecutada: 59 demostrados, 22 con interfaz pendiente y 6 simulados. Los cinco sabotajes se detectaron. El recorrido guiado completó sus 16 pasos y la auditoría en la sesión no tuvo hallazgos que bloqueen. Detalle en `tests/trazabilidad-e8.md`.

**Cómo comprobarlo:** `./scripts/verify` (resultado esperado: `verify OK` y el estado de los 87 RF), `python3 scripts/sabotear.py` (resultado esperado: «5 de 5») y `uv run --frozen python scripts/recorrido.py` con el entorno local levantado.

**Lo no probado:** AWS, Cognito real, la interfaz y los efectos legales de los plazos. Sin pausa entre decisiones, el P95 es de 211 a 238 ms (D-47).

**Pendiente del usuario:** el release a `main` (D-44), que no está delegado, y la revisión humana de las puertas delegadas y de D-45 y D-47.
