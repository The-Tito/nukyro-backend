# Bitácora

Lo más reciente va al final. Formato de cada entrada:

    ## AAAA-MM-DD: T-xx, paso
    - **Resultado:** qué se hizo y qué resultó, con errores y descartes.
    - **Revisión:** cómo se comprobó y quién lo confirmó.
    - **Decisiones:** IDs.
    - **Evidencia:** rutas, PR, comandos.

## 2026-11-22: adopción, instalación
- **Resultado:** kit instalado y adaptado al KG existente (v1.14.0). Se retiró el `context/kg.json` del kit, se corrigió la ruta de REPORTE-BD-V2 y se copió el handoff a la raíz. Se descartó un repositorio aparte para la base.
- **Revisión:** `python3 context/validar_kg.py`. Pruebas SQL no ejecutadas (Docker apagado, esquema sin cambios). El usuario aún no confirma el cierre.
- **Decisiones:** D-01 a D-07, A-01, A-02, S-01.
- **Evidencia:** `context/proyecto/kg.json` (`meta.historial`).

## 2026-11-22: T-01, integración y cierre de sesión
- **Resultado:** CLAUDE.md integrado, context/HANDOFF.md retirado, correo noreply local, plan y análisis de E1 propuestos. El usuario rechazó hacer privado el repositorio: eso choca con D-05 y queda como A-03. Se quitaron de fuentes.md las rutas con nombres y matrículas.
- **Revisión:** validador, inventario de datos personales y ensayo de hooks en una copia. Sin agente auditor (revisión hecha por el mismo asistente). Pruebas SQL no ejecutadas. T-01 espera la confirmación del usuario.
- **Decisiones:** D-08 (cierra A-02), A-03.
- **Evidencia:** KG v1.15.0, `context/plan.md`, `context/etapas/etapa-1.md`. Sin commits ni push.

## 2026-11-22: T-01, paso 1, decisiones
- **Resultado:** el usuario aceptó las recomendaciones, delegó los PR y su fusión hasta nuevo aviso y eligió fusión local para conservar la firma de D-10.
- **Revisión:** decisiones confirmadas por el usuario.
- **Decisiones:** D-09 a D-13, ADR-006; A-03 cerrada y D-05 reemplazada.
- **Evidencia:** KG v1.16.0 (`meta.historial`), `context/decisiones.md`.

## 2026-11-22: T-01, paso 2, seudonimización
- **Resultado:** KG y ADR sin nombres, matrículas ni correo; docs/ y la guía .docx fuera de git; validador adaptado. Su primera versión falló con la ñ descompuesta de macOS y se corrigió comparando en NFC. Originales respaldados en versiones/ (solo local, misma máquina).
- **Revisión:** comparación del KG contra el respaldo; validador probado sin docs/, con sha256 alterado, patrón ambiguo, documento faltante y DDL faltante; 10 PNG revisados visualmente; 52/52 pruebas SQL en PostgreSQL 16.15.
- **Decisiones:** D-09, D-13.
- **Evidencia:** KG v1.17.0, `context/validar_kg.py`, `bd/pruebas/README.md`.

## 2026-11-22: T-01, paso 3, auditoría y cierre
- **Resultado:** el agente auditor (40 puntos) bloqueó el push por dos hallazgos y el cierre por otros. Se corrigieron: HANDOFF e HISTORIAL en .gitignore, grupo escolar y prefijos de matrícula omitidos (D-14), validador compatible con Python 3.9 y sin comodines fuera de lo local, espera en el README de pruebas. Los commits se rehicieron en una rama limpia antes de publicar. T-01 y E0 cerradas (D-12); el handoff se reescribe al cerrar la sesión.
- **Sin corregir, para decidir:** CLAUDE.md no detalla el push inicial de D-11; la skill evaluar-motor-bd guarda en docs/, que ya no se versiona; ningún hook revisa datos personales ni la identidad de git; el validador no compara el texto de las vistas; main no tiene el KG hasta el primer release, así que su hook fallaría. E0 no tuvo etapa-0.md porque la adopción fue anterior al método.
- **Revisión:** correcciones comprobadas por el mismo asistente, sin segunda auditoría: validador en 3.9 y 3.13, cuatro casos que deben fallar, comandos del README con 52/52 en PostgreSQL 16.15.
- **Decisiones:** D-14, S-02.
- **Evidencia:** KG v1.19.0, PR de feature/T-01-metodologia.

## 2026-11-22: análisis del estado del proyecto
- **Resultado:** sin código de aplicación, plan con tarea para 27 de 87 RF y defectos de diseño hallados por lectura (luego 13, con la revisión del agente de planeación). Las pruebas SQL **no se ejecutaron**: Docker estaba apagado y el control de permisos bloqueó dos veces un PostgreSQL temporal; no se insistió.
- **Revisión:** validador del KG, hooks y gitleaks en un clon, escáner de datos personales sobre las ramas publicadas (0 hallazgos). Los defectos no se reprodujeron (S-03).
- **Decisiones:** ninguna.
- **Evidencia:** `MODELO-DATOS.pendientes` del KG.

## 2026-11-22: T-08, plan del backend
- **Resultado:** el usuario respondió ocho preguntas y aprobó el plan E2 a E8. Un agente de planeación revisó el diseño.
- **Revisión:** reparto de los 87 RF comprobado por script, sin huecos ni repetidos.
- **Decisiones:** D-15 a D-23, CONF-15 a CONF-21, CA-01 a CA-03, S-03, S-04.
- **Evidencia:** `context/plan.md`, KG v1.20.0.

## 2026-11-22: T-08, en pausa y cierre de sesión
- **Resultado:** el usuario pidió no empezar el plan y retomarlo en otro chat. El mensaje llegó con el registro en el KG y las vistas ya escrito: se conservó sin commit. No se instalaron `/fase`, la plantilla, el cambio de CLAUDE.md ni las reglas del validador; no se programó nada.
- **Revisión:** validador, comparación del KG contra HEAD (0 nodos y 0 aristas perdidos) y de las vistas contra el KG. Sin auditor ni revisión humana del diff. T-08 sigue abierta.
- **Decisiones:** pausa registrada en la nota de T-08.
- **Evidencia:** rama local feature/T-08-plan-backend, KG v1.20.1.

## 2026-11-22: T-08, protocolo instalado y ejecución delegada
- **Resultado:** el usuario delegó la ejecución (D-24). Quedaron `/fase`, la plantilla, CLAUDE.md, `retomar` y las reglas del validador. Seguro local del límite de 5 horas al 96%.
- **Revisión:** 12 casos de `context/pruebas/probar_validador.py` y rechazos repetidos sobre una copia del KG real. Sin revisión humana.
- **Decisiones:** D-24, D-25.
- **Evidencia:** línea base SQL 52/52 en PostgreSQL 16.15, antes de tocar el esquema.

## 2026-11-22: T-08, auditada y cerrada por delegación; Puerta A de E2
- **Resultado:** T-08 cerrada con EV-01. E2 planeada en `context/etapas/etapa-2.md` y en curso.
- **Revisión:** auditor con Sonnet sin bloqueos; se completó la cita de D-24. Revisión humana pendiente.
- **Decisiones:** Puerta A de E2 delegada (D-24).
- **Evidencia:** EV-01, KG v1.23.0.

## 2026-11-22: T-09, esquema v0.3
- **Resultado:** ADR-007 y ADR-008, defectos 2 a 9 corregidos en la base, funciones de archivo y permisos por columna.
- **Revisión:** la dirección repitió la suite, reprodujo el defecto 2 y halló dos fallos más (reabrir y completar un intento enviado), de rojo a verde. Sin revisión humana.
- **Decisiones:** ADR-004 reemplazada por ADR-007.
- **Evidencia:** `bd/pruebas/ejecutar.sh`: 239 comprobaciones; `bd/pruebas/evidencia-rojo.md`.

## 2026-11-22: T-05, base de la API
- **Resultado:** FastAPI con una conexión por rol, Compose con HTTPS y migración inicial congelada (PR #4).
- **Revisión:** la dirección leyó el código. La prueba de equivalencia contra `bd/schema.sql` pasa y detecta un GRANT de más.
- **Decisiones:** ADR-008.
- **Evidencia:** `./scripts/verify`, integración; S3 comprobado en local.

## 2026-11-22: T-06, verificación y CI
- **Resultado:** `scripts/verify`, CI y hooks de Python (PR #5).
- **Revisión:** se quitó una variable que permitía sustituir las pruebas SQL y se corrigió el conteo de suites.
- **Decisiones:** ninguna.
- **Evidencia:** sabotajes con exit 1: una prueba fallida (paso integration) y una omitida (paso unit, «no se admiten skipped»). CI en verde.

## 2026-11-22: T-10, recorrido de entrada
- **Resultado:** aceptación, participante y sesión por HTTPS, con contenido de demostración (PR #6).
- **Revisión:** la auditoría de E2 con Opus halló 5 bloqueos, atendidos en el PR #7. El principal, de rojo a verde: al cambiar la versión de un documento, quien tenía cookie no podía volver a aceptar.
- **Decisiones:** excepción de CSRF en los GET, declarada en ADR-008.
- **Evidencia:** prueba del orden físico vista fallar al quitar el orden aleatorio; dos inicios simultáneos dejan una primera sesión.

## 2026-11-22: E2 cerrada por delegación
- **Resultado:** Puerta B delegada (D-24). 8 de 87 RF: 6 demostrados y 2 con interfaz pendiente.
- **Revisión:** auditor con Opus, hallazgos atendidos; no se volvió a auditar después del arreglo. Sin revisión humana.
- **Decisiones:** ninguna.
- **Evidencia:** EV-02: `./scripts/verify` con sql=242, unit=14, integration=26, blackbox=40.

## 2026-11-22: E3 planeada y T-11, especificación del motor
- **Resultado:** Puerta A de E3 delegada y ADR-009 con cuatro recorridos calculados a mano.
- **Revisión:** `./scripts/verify` en verde sobre develop (705dd90) antes de planear. Sin auditor ni revisión humana de ADR-009.
- **Decisiones:** ADR-009.
- **Evidencia:** `context/etapas/etapa-3.md`.
- **Auditoría de T-11:** Sonnet recalculó los cuatro ejemplos; 5 observaciones sin bloqueo, precisadas en ADR-009.

## 2026-11-22: T-07 a medias y cierre de sesión por límite de uso
- **Resultado:** motor puro y P5 con sus rutas, en `feature/T-07-motor`, sin fusionar.
- **Revisión:** la dirección corrigió de rojo a verde tres fallos del motor (un evento en la ruta no avanzaba, variables sin límite, justificación no pedida) y uno de P5 (no renovaba la actividad: RF-080 habría borrado a alguien activo).
- **Decisiones:** ninguna. Pendiente: qué hace una versión sin pre-test al llegar al desenlace (el CHECK lo exige y hoy da 409).
- **Evidencia:** `./scripts/verify` con sql=242, unit=59, integration=45, blackbox=40. Sin caja negra de E3 ni auditor.

## 2026-11-22: sesión retomada y respuestas del usuario
- **Resultado:** el usuario aceptó las recomendaciones pendientes y pidió continuar. Había fusionado el PR #10 con el botón de GitHub, lo que expuso datos de su perfil en e8dbae5: decidió dejarlo.
- **Revisión:** alcance comprobado: un solo commit remoto, main limpio, sin forks, mismo árbol que d6ab902.
- **Decisiones:** D-26 a D-31, CONF-21 resuelto. S-02 sigue por verificar: no se indicó dónde está el respaldo.
- **Evidencia:** escáner acotado con `^e8dbae5`: 0 hallazgos.

## 2026-11-22: T-07 cerrada y D-32
- **Resultado:** caja negra de E3, matriz `tests/trazabilidad-e3.md` y prueba de vivacidad. El usuario pidió continuar hasta finalizar el backend.
- **Revisión:** auditor con Sonnet sin bloqueos; se agregó la carrera con alternativas distintas y se precisó ADR-009.
- **Decisiones:** D-32.
- **Evidencia:** `./scripts/verify`; 1 000 pares concurrentes con 0 duplicados (S4) y un fallo inyectado en cada escritura sin cambios.

## 2026-11-22: T-12, validación y publicación
- **Resultado:** validador de RF-066 (23 códigos) y P12, con pre-test obligatorio.
- **Revisión:** la dirección corrigió de rojo a verde que el validador rechazaba eventos en la ruta y no revisaba sus salidas. Auditor con Sonnet sin bloqueos.
- **Decisiones:** D-28 aplicada.
- **Evidencia:** `./scripts/verify`; dos sabotajes del bloqueo hicieron fallar la carrera editar contra publicar.
- **Escáner:** un correo ficticio en `example.invalid` detuvo el push de T-12. Se cambió a `example.test` y la rama se rehízo desde develop sin tocar el escáner; la anterior nunca se subió.

## 2026-11-22: T-13, escenario de demostración
- **Resultado:** DEMO-BECAS ficticio (8 decisiones, 3 variables, 2 eventos, 3 desenlaces, evaluaciones 6, 6, 5 y 5), sembrado por P12.
- **Revisión:** la primera auditoría de E3 con Opus dio 8 bloqueos y la reauditoría 4: conteos del instrumento, claves falsas en algunas rutas, introducción oculta y pistas de forma que aprobaban a ciegas. La verificación final no dejó bloqueos. La dirección halló además una siembra que borraba borradores.
- **Decisiones:** precisiones de ADR-009.
- **Evidencia:** prueba sobre las 6 561 rutas; 15 estrategias ciegas antes, 0 después.

## 2026-11-22: E3 cerrada por delegación
- **Resultado:** Puerta B delegada (D-32). 39 de 87 RF. El release a main no se hizo: llevaría e8dbae5 a main (A-04).
- **Revisión:** tres auditorías de la fase. Sin revisión humana.
- **Decisiones:** A-04 abierta.
- **Evidencia:** EV-03: `./scripts/verify` con sql=242, unit=188, integration=108, blackbox=61.

## 2026-11-22: E4 planeada
- **Resultado:** Puerta A delegada y criterios en `context/etapas/etapa-4.md`.
- **Revisión:** `./scripts/verify` en verde sobre develop (b44b08b). Sin revisión humana.
- **Decisiones:** A-05 abierta, sin bloquear RF-060.
- **Evidencia:** plan de la fase.

## 2026-11-22: T-14, evaluaciones
- **Resultado:** pre-test, post-test, transferencia y causal por API; hitos de una sola escritura en la base.
- **Revisión:** la dirección cerró de rojo a verde una fuga: la puntuación salía al enviar cada evaluación y revelaba respuestas. T30 se adaptó al trigger sin cambiar su regla.
- **Decisiones:** la puntuación se ve al terminar todas las evaluaciones.
- **Evidencia:** `./scripts/verify` con sql=256, unit=217, integration=129, blackbox=69; defecto 10 visto en rojo.

## 2026-11-22: T-15, reconstrucción y resumen
- **Resultado:** resumen con historial, causas guardadas, retroalimentación, referencias y resultados por evaluación (PR #15).
- **Revisión:** la auditoría de E4 halló pruebas que no afirmaban lo declarado; se agregó integración con valores exactos.
- **Decisiones:** ninguna.
- **Evidencia:** defecto 11 y filtro por alternativa vistos en rojo, también por la dirección (`tests/evidencia-rojo-e4.md`).

## 2026-11-22: T-16, encuesta no vinculada
- **Resultado:** `submit_survey`; la API ya no inserta encuestas directamente. Opuesto: no se ofrece ni se acepta (D-29).
- **Revisión:** diff de la función y de D2-07 y D3-08, que fijaban el INSERT viejo.
- **Decisiones:** A-05 sigue abierta.
- **Evidencia:** 13 pruebas SQL nuevas (xmin común y orden físico).

## 2026-11-22: E4 cerrada por delegación
- **Resultado:** Puerta B delegada (D-32). 70 de 87 RF.
- **Revisión:** auditoría con Opus (3 bloqueos) y verificación final sin bloqueos. Sin revisión humana.
- **Decisiones:** ninguna.
- **Evidencia:** EV-04: `./scripts/verify` con sql=269, unit=217, integration=140, blackbox=77.

## 2026-11-22: cierre de la segunda sesión autónoma
- **Resultado:** E3 y E4 cerradas por delegación (PR #11 a #16). 70 de 87 RF; siguen E5 a E8. Se cerró al 85 % del límite de 5 horas: una tarea de E5 no cabía antes del seguro del 96 %.
- **Revisión:** validador, vistas y KG al día; sin PR abiertos antes de este. Sin revisión humana del código, las puertas ni los textos.
- **Decisiones:** esperan al usuario A-04 (release) y A-05 (encuesta). S-02 sigue por verificar.
- **Evidencia:** EV-03, EV-04, KG v1.36.0.

## 2026-11-22: E5 planeada y D-33
- **Resultado:** `context/etapas/etapa-5.md`, Puerta A delegada (D-32). Dictamen: con ajuste.
- **Revisión:** verify sobre develop en d54c24a (sql=269, unit=217, integration=140, blackbox=77) y validador en verde. Sin revisión humana.
- **Decisiones:** D-33 del usuario (sin multiagentes, modifica D-25; CLAUDE.md y `fase.md` ajustados). Declaradas: D-34 (token de identidad y emisor aparte) y D-35 (defecto 12 por edad del token). Abierta: A-06 (plazo mínimo de bloqueo).
- **Evidencia:** KG v1.37.0.

## 2026-11-22: T-17 construida, pendiente de auditoría
- **Resultado:** `src/nukyro/identity.py` (RS256 con JWKS, emisor, audiencia, `token_use=id`, vencimiento, edad y vida de 1 hora según D-35, grupo `admins`), `load_oidc_settings`, emisor simulado en `devtools/issuer/` con su contenedor y PyJWT 2.15.1 fijado. Faltar el emisor o la audiencia impide arrancar la API.
- **Revisión:** `./scripts/verify`: sql=269, unit=254, integration=157, blackbox=77. Ocho sabotajes del verificador hacen fallar las pruebas. Falta la auditoría en Opus (D-33); T-17 sigue en curso.
- **Decisiones:** sin descubrimiento OIDC: la URL de claves por omisión es `{emisor}/.well-known/jwks.json`. Anotado: Cognito real debe fijar el token de identidad en 1 hora o menos.
- **Evidencia:** pruebas `tests/unit/test_identity.py` y `tests/integration/test_identity.py`.

## 2026-11-22: T-17 auditada y cerrada
- **Resultado:** T-17 cerrada por delegación (D-32). Cumple sus dos criterios: rechaza firma, emisor, audiencia, tipo, vencimiento y grupo inválidos, y el emisor no entra en la imagen de la API.
- **Revisión:** auditoría en la sesión con Opus (D-33), sin agentes. Dos hallazgos, corregidos:
  1. `JwksCache` reintentaba en cada petición con el emisor caído, y con el candado puesto cada petición esperaba su propio tiempo de espera. Ahora espera 10 s tras un fallo y conserva las claves anteriores.
  2. La prueba de integración del emisor caído usaba un token mal formado y nunca llegaba a pedir las claves. Ahora usa un token real y espera `jwks_unavailable`.
- **Sabotajes:** la imagen de la API con `devtools/` copiado dentro es detectada por la misma búsqueda de la prueba. Quitar la espera tras fallo hace fallar su prueba. Se repitieron los ocho del verificador.
- **Para T-18:** `WrongGroup` hereda de `InvalidToken`; hay que atraparla antes para responder 403 y no 401. La comprobación de edad es redundante con la de vida (si exp − iat ≤ 1 h y no venció, la edad es menor de 1 h); se conserva como defensa.
- **Evidencia:** `./scripts/verify`: sql=269, unit=260, integration=157, blackbox=77. Escáner de datos personales con 0 hallazgos y gitleaks del historial limpio.

## 2026-11-22: T-18 construida, falta el defecto 12 (A-06)
- **Resultado:** `link_participant` (función del owner, solo `nukyro_api`), módulo `account` (`POST /api/v1/account/login`, `GET /api/v1/account`), `nukyro.auth` (token o cookie; el token manda y uno inválido no cae a la cookie), códigos `account_blocked` (403) y `documents_required` (409). Todas las rutas aceptan `Authorization: Bearer`.
- **Defecto 9 (vinculación):** el traslado recalcula `has_prior_session` por `(started_at, id)`: queda una sola primera sesión, la más antigua. Visto en rojo al quitar el recálculo (L-07, L-09, CC5, CC6; `bd/pruebas/evidencia-rojo.md`).
- **Revisión:** `./scripts/verify`: sql=294 (57 + 216 + 21), unit=260, integration=198, blackbox=90. Falta la auditoría en Opus.
- **Defecto 12:** pendiente. D-35 necesita el `CHECK` de una hora entre bloqueo y purga (A-06), que toca la conservación de datos personales y no se delegó. Sin él T-18 no cierra.
- **Declarado al construir:**
  - La cookie anónima se borra en todo inicio de sesión con cuenta (`Max-Age=0`), haya vinculado o no.
  - Se registran las dos casillas del registro en `consent_events`, también cuando están sin marcar.
  - Cuenta sin participante: las rutas de sesión responden 409 `documents_required`.
  - Cuenta sin haber iniciado sesión: 401.
- **Evidencia:** `tests/trazabilidad-e5.md`.

## 2026-11-22: T-19 construida, pendiente de auditoría
- **Resultado:** `tests/acceso.py` (inventario: pública, entrada, propia o de sesión) y tres pruebas que lo recorren: aislamiento (dueño y intruso, anónimo o con cuenta), CSRF por ruta y cuenta bloqueada en las 14 rutas con identidad. `tests/unit/test_inventario_rutas.py` falla si una ruta no está en el inventario o no autentica.
- **Revisión:** `./scripts/verify`: sql=294, unit=265, integration=403, blackbox=90. Siete sabotajes detectados (ver `tests/trazabilidad-e5.md`). Falta la auditoría en Opus.
- **Hallazgo propio:** `entry.service.get_session` y `entry.queries.session_by_id` no los usa ninguna ruta (la de simulación los sustituye); el primer sabotaje cayó ahí y no probaba nada. Queda como código muerto para la auditoría.
- **Excepción de los GET (ADR-008 §6):** se mantiene. Un GET autenticado solo mueve `last_activity_at` y no hay CORS: una página ajena no lee la respuesta.

## 2026-11-22: auditoría de T-18 y T-19
- **Resultado:** T-19 cerrada por delegación (D-32). T-18 sigue en curso: falta el defecto 12, que espera A-06.
- **Revisión:** en la sesión con Opus (D-33), sin agentes.
  - Orden de bloqueo: las rutas con token bloquean solo al participante, y `link_participant` toma la cuenta y después los participantes; no hay ciclo con `block_account`, la caducidad ni otra vinculación.
  - Un GET de evaluación no escribe (`write=False`, sin crear intentos).
  - Ningún bloqueo. Correcciones:
    1. `test_t19_lo_inexistente_da_el_mismo_404_que_lo_ajeno` comparaba lo inexistente con un id mal formado, no con lo ajeno. Ahora la sustituye `test_t19_lo_inexistente_y_lo_ajeno_responden_lo_mismo`: mismo código y mismo cuerpo en los tres casos, con intruso anónimo y con cuenta.
    2. El correo sin verificar daba un 403 indistinguible del grupo `admins`: ahora tiene el código `email_not_verified`.
    3. Si la cuenta se purga entre el INSERT y el bloqueo, el inicio de sesión daba 500: ahora da 401.
    4. `Auth.secret_hash` usaba `assert`, que `python -O` quitaría.
    5. Se borró `entry.service.get_session`, que no usaba ninguna ruta.
- **Evidencia:** `./scripts/verify` sobre f5e87c2 más las correcciones: sql=294, unit=265, integration=421, blackbox=90.

## 2026-11-22: A-06 aprobada
- **Resultado:** el usuario aprueba el `CHECK` de una hora entre bloqueo y purga. Se aplica al empezar la próxima sesión, con sus pruebas, y con él se cierran el defecto 12 y T-18.
- **Decisiones:** A-06 cerrada con la aprobación del usuario.

## 2026-11-28: D-36, migración a Codex
- **Resultado:** se incorporan `AGENTS.md` y las skills de `.agents/skills/`, usando enlaces para las tres skills compartidas. Codex usa el modelo activo de la sesión y ejecuta `$cerrar` manualmente al acercarse a su límite.
- **Revisión:** el usuario confirmó D-36. Se comprobó el KG y la existencia de los destinos de los enlaces.
- **Evidencia:** KG v1.39.0 y `context/decisiones.md`.

## 2026-11-28: T-18, A-06 aplicada y cierre delegado
- **Resultado:** PostgreSQL exige una hora desde `blocked_at` hasta `deletion_due_at`. Se regeneró la migración inicial y se verificaron el mínimo exacto y el instante anterior.
- **Revisión:** los cuatro criterios de T-18 tienen respaldo. CC5, CC6 y la integración comprobaron la primera sesión única y la idempotencia. El defecto 9 está documentado en rojo. Para el defecto 12, SQL devolvió 23514 en plazos menores y el mismo token recibió 403 mientras la cuenta estuvo bloqueada y 401 en el instante de purga. La cuenta quedó ausente. Revisión humana del código pendiente.
- **Decisiones:** A-06, D-35 y cierre delegado por D-32.
- **Evidencia:** `./scripts/verify` desde una base vacía dio sql=298, unit=260, integration=199, blackbox=90. El rojo se conserva en `bd/pruebas/evidencia-rojo.md`.
- **Revisión del cierre:** una petición podía validar el token a tiempo y llegar al INSERT después de la purga. Ahora el alta vuelve a verificar el mismo token dentro de la transacción y se revierte si venció. La integración controla el reloj y el orden de ambos pasos.

## 2026-11-28: E5, Puerta B delegada
- **Resultado:** E5 cerrada con T-17 a T-19. RF-074 a RF-077 tienen cobertura positiva y negativa, con 74 de 87 RF comprobados en el alcance local.
- **Revisión:** siete criterios respaldados en `context/etapas/etapa-5.md`. Un GET de sesión añadido en memoria sin registro produjo «rutas sin caso de acceso ajeno». Los defectos 9 y 12 tienen evidencia de rojo a verde. Las pruebas usaron Docker local y un emisor simulado. Cognito y AWS RDS quedan pendientes de prueba.
- **Decisiones:** Puerta B delegada (D-32). Revisión humana pendiente.
- **Evidencia:** EV-05, `./scripts/verify` en `12c6430` con sql=298, unit=265, integration=422, blackbox=90.

## 2026-11-28: Puerta A de E6
- **Resultado:** plan de derechos, caducidad y estadísticas. T-20 en curso. La política de publicación de T-22 espera la decisión del usuario (A-07).
- **Revisión:** `./scripts/verify` en `develop` `283e3f7`, con 298 comprobaciones SQL, 265 unitarias, 422 de integración y 90 de caja negra. Validador del KG en verde.
- **Decisiones:** D-32, RN-20, A-07.
- **Evidencia:** `context/etapas/etapa-6.md`.

## 2026-11-28: T-22, política de publicación
- **Resultado:** el usuario elige un único informe exacto al cierre del piloto (D-39). Se preserva el umbral y se suprimen totales que permitan despejar grupos pequeños.
- **Evidencia:** comparación de alternativas en `context/etapas/etapa-6.md`; A-07 cerrada.

## 2026-11-28: T-20, derechos del participante y cierre delegado

| Criterio | Dictamen | Evidencia |
|---|---|---|
| Archivar antes de bloquear, salvo oposición o minoría de edad | Respaldado | D8-22 a D8-27 y `test_rf078_borrar_invalida_el_secreto_y_archiva_segun_la_oposicion` |
| Bloqueo terminal y purga sin archivo | Respaldado | D7-01 a D7-05, D8-28 a D8-33 y matriz de cuenta bloqueada por HTTPS |
| Defecto 2 reproducido y corregido | Respaldado | Evidencia roja en el esquema de `60e867e`, D2-18, D2-19 y CC2 |
| Titularidad de descarga, borrado y oposición | Respaldado | `tests/integration/test_rights.py` e inventario y matriz T-19 |

- **Resultado:** descarga JSON, borrado sin cuenta y oposición en ambos modos. La exportación usa una proyección explícita y la identidad resuelve el titular en el servidor. El borrado viejo devolvía 500 cuando la duración en minutos excedía el rango de `smallint`. Se corrigió con `integer` y se congeló la migración.
- **Evidencia:** `./scripts/verify` desde base vacía. SQL 298, unitarias 265, integración 460 y caja negra 90. Verificación de Cognito real y AWS RDS fuera del alcance local (D-15).
- **Decisión:** cierre delegado (D-32), revisión humana pendiente.

## 2026-11-28: T-21, caducidad y purgas

| Criterio | Dictamen | Evidencia |
|---|---|---|
| Límites de 30 días, 12 meses y 90 días | Respaldado | Instantes a ambos lados de los límites, incluido un aniversario de año bisiesto, en `test_retention.py`. |
| Repetición y concurrencia no pierden ni duplican operaciones | Respaldado | Dos ejecuciones simultáneas, CC4 de concurrencia con una petición, purga fallida, reintento y caso en que el proveedor ya borró. |
| Defecto 8 reproducido y corregido | Respaldado | Evidencia de E2 en `bd/pruebas/evidencia-rojo.md`, D8-01 a D8-36 y nuevo comando con el rol jobs. |
| Token emitido durante el bloqueo no recrea una cuenta purgada | Respaldado | Prueba con token aún vigente. El proveedor rechaza la identidad eliminada y el alta se revierte. |

- **Resultado:** el comando local ejecuta la caducidad, bloquea cuentas inactivas y purga después de confirmar la baja en el proveedor. La bitácora se purga a los 90 días (RF-087).
- **Evidencia:** `./scripts/verify` aprobó SQL 298, unitarias 265, integración 464 y caja negra 90. Pruebas con Docker local y un proveedor simulado. AWS RDS y Cognito real quedan fuera de D-15.
- **Decisión:** cierre delegado (D-32). Revisión humana pendiente.

## 2026-11-28: T-22, informe de cierre

| Criterio | Dictamen | Evidencia |
|---|---|---|
| El agregado se conserva antes y después del borrado | Respaldado | R-03 a R-05, con sesiones y temas vivos antes de archivar. |
| El umbral suprime a nueve y muestra a diez | Respaldado | R-01 y R-02, con supresión de caminos cuando una categoría es pequeña. |
| No hay dos cortes publicables para deducir a una persona | Respaldado | R-06 a R-14, dos cierres concurrentes por Compose y una única fila. |
| El archivo y el informe respetan la oposición | Respaldado | R-11 y `test_rights.py`. |

- **Resultado:** proyecciones comunes para sesiones activas elegibles y archivo. Informe único persistido, roles separados y diagrama de estadísticas actualizado.
- **Evidencia:** `./scripts/verify`: 312 SQL, 265 unitarias, 465 de integración y 90 de caja negra. Datos de prueba sintéticos (D-15).
- **Decisión:** cierre delegado (D-32), revisión humana pendiente.

## 2026-11-28: E6, Puerta B delegada
- **Resultado:** las tareas T-20 a T-22 están cerradas con cobertura para RF-070, RF-072 y RF-078 a RF-080. El reporte técnico v2.1 integra el catálogo de PostgreSQL y los diagramas de dominios, identidad y estadísticas. El PDF de 33 páginas y el LaTeX quedan en `docs/` (D-09).
- **Revisión:** evidencia local desde una base vacía, auditoría de criterios en `context/etapas/etapa-6.md`, renderizado visual del PDF, huellas de las dos versiones y escaneos de secretos y datos personales. La revisión humana de los cambios técnicos está pendiente.
- **Decisiones:** D-31, D-32, D-39.
- **Evidencia:** EV-06, `./scripts/verify` en `5aa1901`: 312 SQL, 265 unitarias, 465 de integración y 90 de caja negra. 79 de 87 RF en alcance local.
## 2026-11-28: T-02, borrador de Términos v1.1
- **Resultado:** DOC-TYC11 agrega aceptación antes de la primera sesión con o sin cuenta, cita el Aviso 2.2, describe la cookie de reanudación y permite consultar el código publicado. El borrador incluye control de cambios.
- **Revisión:** cotejo con DOC-TYC y las secciones pertinentes del Aviso, validación de texto, renderizado de nueve páginas y comprobación de la huella del PDF v1.0. Falta que el usuario apruebe el texto. DOC-TYC sigue vigente.
- **Decisiones:** D-37. CONF-14 y CONF-20 tienen una propuesta de redacción. CONF-18 queda para antes del piloto y CONF-19 para la interfaz.
- **Evidencia:** DOC-TYC11 y su huella en el KG. PDF local en `docs/`.

## 2026-11-28: T-02, aprobación del texto y cierre
- **Resultado:** DOC-TYC11 sustituye a DOC-TYC. Se guardó la v1.1 aprobada en un archivo local nuevo y se registró su huella. El borrador y la v1.0 se conservaron.
- **Revisión:** cinco criterios de T-02 respaldados. El texto cotejado coincide con el borrador aprobado tras descontar los rótulos de estado. Se inspeccionaron las nueve páginas. El usuario aprobó el texto y el cierre en un commit local.
- **Decisiones:** D-38, CONF-14 y CONF-20 resueltos. CONF-18 y CONF-19 siguen diferidos según D-37.
- **Evidencia:** DOC-TYC11, sus secciones 1, 4, 7.4 y el control de cambios. `python3 context/validar_kg.py`.

## 2026-11-28: T-02, rebase sobre develop y excepción del PR #24
- **Resultado:** T-02 se rebasó sobre `origin/develop` (v1.43.0). El KG se fusionó por id (nodos, aristas, conflictos) y quedó en v1.44.0; las vistas conservaron ambos lados.
- **Hallazgo:** el escáner de datos personales falló en develop: 0c85f8c (PR #24) se fusionó con el botón de GitHub y expone nombre y correo del perfil. Ya estaba en el remoto antes de este cambio.
- **Decisiones:** D-40 (el usuario deja el commit, sin reescribir historia; escáner con `^0c85f8c`). KG v1.45.0. A-04 incluye ambos commits.
- **Evidencia:** `python3 context/validar_kg.py`, escáner y gitleaks del historial.

## 2026-11-28: E7, planear (propuesta)
- **Resultado:** `context/etapas/etapa-7.md` con dictamen «Con ajuste». Puerta A pendiente: A-08 a A-11 esperan al usuario y D-24 no delega plazos ni textos legales. T-23 y T-24 pueden empezar; T-25 espera A-08 y A-09.
- **Revisión:** `./scripts/verify` desde cero en `develop` `2973272`: SQL 312, unitarias 265, integración 465 y caja negra 90, sin fallos. Faltan 8 RF (RF-069, RF-081 a RF-087). El defecto 13 exige cambio de esquema; RET-07 (purga de solicitudes cerradas a los 12 meses) no está implementada.
- **Decisiones:** D-41, el usuario fusiona los PR en GitHub y reemplaza D-11. KG v1.46.0.
- **Evidencia:** `python3 context/validar_kg.py`; baseline igual a EV-06.

## 2026-11-28 · Acceso y contenido del panel (T-23 y T-24)

- D-42 registra la aprobación del usuario para estos trabajos. A-10 queda cerrada con edición del
  borrador como documento. La API comparte el importador y la publicación de T-12.
- Completados los pasos 1 a 4 del plan. El token de administrador habilita el panel y la bitácora
  se escribe en la transacción de cada acción. Un borrador se crea, lee, reemplaza, valida, copia,
  publica, retira o borra según su estado.
- En la primera verificación, Docker excluyó `tests/demo_spec.py` del contexto de la imagen de
  caja negra. Se corrigió la inclusión del archivo y se repitió la verificación desde cero.
- `./scripts/verify` pasó con SQL 312, unitarias 265, integración 596 y caja negra 91. La auditoría
  respaldó los cuatro criterios de cierre en `tests/trazabilidad-e7.md`. El KG v1.48.0 registra el
  cierre delegado (D-32) de T-23 y T-24. El flujo ARCO de T-25 sigue pendiente.

## 2026-11-29 · Reglas de ARCO y Puerta A de T-25

- **Investigación (A-08, A-09):** texto vigente de la LFPDPPP (DOF 20-03-2025, última reforma 14-11-2025), arts. 3 fr. VIII, 4 y 31; Reglamento de 2011, arts. 95 a 97; acuerdo de días inhábiles de 2026 de la SABG (DOF 27-11-2025). No se encontró reglamento nuevo ni acuerdo para diciembre de 2026 o 2027 (S-05).
- **Decisiones:** D-43 (reglas de ARCO y Puerta A de T-25; cierra A-08, A-09 y A-11; la limitación queda como en D-30). D-44 (el nombre del usuario en el historial no es problema; cierra A-04 y reemplaza D-26 y D-40). A-05 cerrada con las seis escalas. S-02 confirmado. KG v1.49.0.
- **Evidencia:** `python3 context/validar_kg.py` y `python3 context/pruebas/probar_validador.py` en verde.

## 2026-11-29 · T-25, derechos ARCO, y cierre de E7

- **Defecto 13 en rojo:** 47 pruebas `D13-*` contra `d619b6b`, con 36 FAIL. Se aceptaba y ejecutaba sin verificar
  la identidad, una limitación quedaba ejecutada sin excluir a nadie y `jobs` borraba solicitudes abiertas
  (`bd/pruebas/evidencia-rojo.md`).
- **Corrección:** columnas de verificación, ampliación por plazo, requerimiento y desistimiento; calendario
  `business_calendars` y `non_business_days` con ACU-SABG-2026; trigger `trg_guard_arco_request`. Servicio de
  plazos puro, almacén local de documentos con volumen propio, 12 rutas del panel y purga a 12 meses (RET-07).
- **Hallazgo:** el inicio de sesión copia el correo y el nickname desde el token, así que la rectificación exige
  confirmar el cambio en el proveedor. Se declaró en D-45 junto con el cómputo conservador de plazos.
- **EV-07:** `./scripts/verify` en `d65e889` desde una base vacía: sql=359, unit=288, integration=782,
  blackbox=91. 87 de 87 RF en el alcance local. Auditoría en la sesión sin hallazgos que bloqueen. Escaneos limpios.
- **Decisiones:** T-25 cerrada y Puerta B de E7 delegadas (D-32). KG v1.50.0.

## 2026-11-29: E8, planear (propuesta)
- **Resultado:** `context/etapas/etapa-8.md` con dictamen «Con ajuste». `verify` aún no liga cada RF con una prueba ejecutada ni corre sabotajes, carga o restauración; las imágenes no están fijadas por digest y no hay guía ni OpenAPI exportado.
- **Revisión:** `./scripts/verify` desde cero en `develop` `3ecad71`: sql=359, unit=288, integration=782 y blackbox=91, sin fallos.
- **Decisiones:** A-12 (restaurar sin devolver bajas), A-13 (responsable de dependencias) y A-14 (recorrido manual) abiertas para la Puerta A. KG v1.51.0.
- **Evidencia:** `python3 context/validar_kg.py`.

## 2026-11-29 · E8, aceptación del backend, y cierre
- **T-26:** `tests/aceptacion/matriz.json` y `scripts/matriz.py` en `verify`. Sin resultados de pruebas, el comprobador falla; en verde, los 87 RF quedan con prueba ejecutada. `scripts/sabotear.py` detectó 5 de 5 sabotajes.
- **T-27:**
  - Carga: con un solo proceso, el P95 sin pausa era de 1 269 ms. Con varios procesos se encontró que `uvicorn --workers` no activa TCP_NODELAY y cada petición sumaba unos 40 ms; se corrigió con `src/nukyro/serve.py`. Se agregó la caché del contenido publicado y el pool acotado. Con pausa, el P95 quedó en 13 a 15 ms (D-47).
  - Registro de bajas y `scripts/respaldo` y `scripts/restaurar` (A-12).
  - Prueba de que los registros no guardan datos personales, imágenes fijadas por digest y Dependabot con alertas activadas (A-13).
- **T-28:** `GUIA-LOCAL.md`, `contrato/openapi.json` comprobado en `verify` y recorrido guiado de 16 pasos (A-14, D-46).
- **EV-08:** `verify` dos veces desde un clon limpio en `1af9b8f`: sql=359, unit=288, integration=785, blackbox=91.
- **Decisiones:** D-46 y D-47. KG v1.53.0. Release a `main` pendiente del usuario.

## 2026-11-29 · Frontend de otro integrante, guía de integración y release 1.0.0
- **Revisión del frontend:** `nukyro-frontend` (rama `dev`, PR #13, `6df04c5`) tiene 15 vistas con datos fijos y ninguna llamada a la API. Choques con el backend: correo y contraseña en lugar del token del proveedor (D-35), una sola casilla frente a las tres de RF-073, un `textarea` de reflexión libre (D-06) y el desenlace fijo en el cliente. Falta la vista de la evaluación `causal`.
- **Resultado:** `contrato/INTEGRACION-FRONTEND.md`, con las reglas, la conexión en el mismo origen (CSRF y cookie `__Host-`), el mapa de vistas a rutas, los problemas y el orden sugerido. La configuración local con `rewrites` de Next.js no está probada y así se declara.
- **Decisiones:** D-48 (frontend de otro integrante; cierra A-01) y D-49 (release 1.0.0). Versión 1.0.0 en `pyproject.toml` y `uv.lock`. KG v1.54.0.
- **Evidencia:** `python3 context/validar_kg.py` y `python3 context/pruebas/probar_validador.py`.

## 2026-11-29 · E9, despliegue en AWS
- **Decisiones:** D-50 (solo AWS, RDS, Cognito real, Aviso v2.2 y Términos v1.1, DNS a mano y rama `dev`; Puerta A) y D-51 (ajustes por el plan gratuito). CA-04 retira CA-01.
- **Infraestructura (T-29):** Cognito `us-east-1_Nl7Rt5Wvb`, RDS `nukyro-prod` privada con TLS, EC2 `nukyro-prod` con IP elástica y SSM sin SSH, rol `nukyro-app` de permisos mínimos, bucket de respaldos y grupos de seguridad, todo con `Project=nukyro`. El plan gratuito no permite 7 días de respaldo en RDS: se usa 1 día, más un `pg_dump` diario a S3.
- **Backend (T-30):** `CognitoIdentityProvider` (`AdminGetUser` y `AdminDeleteUser`) con 7 pruebas unitarias; `deploy/` con Compose, Caddy, el Dockerfile del frontend, `rds-init.sql`, `servidor.sh`, `desplegar`, `nukyro.cron` y `GUIA-PRODUCCION.md`. `documents.json` y `.env` viven solo en el servidor (D-09).
- **Hallazgos:** la red local se cortó varias veces y Docker Desktop se detuvo; dos corridas de `verify` fallaron por eso, sin llegar a las pruebas. El `.venv` conservaba rutas de la carpeta anterior y se regeneró.
- **EV-09:** `verify` OK en `54185bd` (sql=359, unit=295, integration=785, blackbox=91). `deploy/comprobar.py`, 15 de 15 contra producción. Tareas sin fallas y respaldo en S3. No se probó la restauración en producción. KG v1.56.0.

## 2026-11-29 · D-52 y hotfix 1.2.1
- **D-52 (v1.2.0):** despliegue automático con `servidor.sh vigilar` cada 2 minutos. PR #39 y #40 fusionados por el asistente a pedido del usuario. Cron activo en el servidor.
- **Hallazgo:** el frontend agregó un BFF con rutas `/api/session`, `/api/notice` y `/api/my-data`, y variables propias. En producción Caddy las mandaba a la API (404) y el contenedor no tenía `BACKEND_URL`. Hotfix 1.2.1: solo `/api/v1/*` va a la API y la interfaz recibe su configuración. Su proveedor de Cognito sigue pendiente en el frontend. KG v1.58.0.

## 2026-11-29 · Frontend F1 y F2, hotfix 1.2.2
- **D-53:** el usuario y el asistente terminan el frontend (plan F1 a F5). El asistente fusiona los PR a `dev` cuando pasan lint, typecheck, Vitest, e2e y build.
- **F1, Cognito (frontend PR #25, `a35fbfe`):** el BFF llama a la API JSON de Cognito con `fetch` (`USER_PASSWORD_AUTH` y `REFRESH_TOKEN_AUTH`). Agrega confirmación del registro por código, recuperación de contraseña y renovación en `src/proxy.ts`. La política del pool (10 caracteres, mayúscula, minúscula y número) se mantiene y la interfaz valida lo mismo.
- **Hotfix 1.2.2 (PR #43 y #44):** la interfaz recibe `COGNITO_REGION` y `COGNITO_CLIENT_ID`. En producción, un usuario temporal del pool inició sesión con dos cookies httpOnly y luego se borró. Con la contraseña mala, el mensaje no revela si la cuenta existe.
- **F2 (frontend PR #26, `a709832`):** el recorrido muestra en cada decisión el alcance de la retroalimentación y las referencias. Las leyes van limitadas a su jurisdicción (RF-048). Las consecuencias se etiquetan como causales o de riesgo (RF-041) en el resumen y en el recorrido.
- **Hallazgos:** dos e2e fallan también en `dev` sin estos cambios, así que no los causó F2. Son `session.spec.ts` «register, sign out and sign in again» e `instructions.spec.ts` «shows the notice in force»; este último solo falla en la suite completa con `next dev`. Pasan a F5.
- **Evidencia:** Vitest 344 de 344 y e2e 115 de 117, con 2 omitidas. KG v1.60.0, validado con `python3 context/validar_kg.py`.

## 2026-12-04 · Plan de pruebas, accesibilidad AA y README presentables
- **Plan de pruebas (frontend PR #28):** regresión, auditoría WCAG 2.2 AA y protocolo con personas sordas en `docs/testing/plan-pruebas-demo.md` del frontend. 0 violaciones AA en 26 vistas y estados y en producción. Se corrigió la caja desplazable del aviso en móvil (WCAG 2.1.1); comprobado en producción tras el despliegue automático.
- **README (frontend PR #29 y este cambio):** índice, insignias, diagrama de arquitectura, modelo de datos y tabla de ADR en el backend; capturas del recorrido en el frontend, tomadas con DEMO-BECAS contra el backend en Docker, sin datos de producción ni personales.
- **Pendiente:** ensayo completo en producción y sesión con personas sordas (D-6 y D-7 del plan). El README del backend solo aparece en la portada de GitHub cuando llegue a `main` con un release.
- **Release 1.2.3 (a pedido del usuario, 2026-12-04):** solo documentación, para que el README presentable aparezca en la portada de GitHub. Versión en `pyproject.toml`, `uv.lock` y el README; etiqueta `v1.2.3`.

## 2026-12-04 · T-33, cuatro prácticas en producción

- D-54 y CA-05 registran la ampliación. Becas permanece como caso del piloto y se muestra primero. El informe del piloto sigue pendiente de cierre y el selector orienta a sus participantes a empezar por Becas (RN-18).
- Las cuatro prácticas se documentaron en las fichas de investigación. Se validaron 26 244 combinaciones localmente. Las pruebas de integración publicaron los cuatro archivos y completaron las cuatro evaluaciones en los tres desenlaces de cada caso.
- `./scripts/verify` pasó con 359 pruebas SQL, 299 unitarias, 789 integraciones y 91 de caja negra. El frontend pasó lint, TypeScript, compilación, 345 pruebas unitarias, 118 pruebas de navegador de la suite base y dos para el selector con varios casos.
- El frontend `a82a27a` se desplegó con Becas como único caso y se comprobó el inicio. Se respaldó la base antes de cargar. La API de administración validó y publicó los cuatro borradores en versión 1.
- En producción, el navegador inició los cinco casos y mostró el selector en escritorio y móvil. `uv run --frozen python deploy/comprobar.py` pasó sus 23 comprobaciones, incluidas sesiones anónimas y con Cognito en las cuatro prácticas. Una sesión preliminar de comprobación sin respuestas sigue sujeta a la caducidad anónima. La Puerta B humana sigue pendiente.
