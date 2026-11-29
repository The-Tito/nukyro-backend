# E7 · Administración y ARCO: análisis y plan

> Estado: cerrada el 2026-11-29. Puerta A aprobada para T-23 y T-24 (D-42) y para T-25 (D-43). Las tres tareas se comprobaron y cerraron por delegación (D-32), y la Puerta B quedó delegada con EV-07. Aporta RF-069 y RF-081 a RF-087; con ellas los 87 RF quedarían comprobados en el alcance local.

## Objetivo

Que el equipo opere Nukyro sin SQL manual desde una API de administración (`/api/v1/admin`): acceso solo para el grupo `admins` (T-23), contenido de escenarios de punta a punta (T-24) y solicitudes ARCO de cuentas con plazos, verificación manual y documentos (T-25). No incluye la interfaz del panel (A-01), correos automáticos ni Cognito o S3 reales (D-15).

## Reafirmación

| Pregunta | Evidencia | Resultado |
|---|---|---|
| ¿Sigue funcionando lo anterior? | `./scripts/verify` desde cero en `develop` `2973272`, el 2026-11-28 | SQL 312 (reglas 57, defectos 234, concurrencia 21), unitarias 265, integración 465 y caja negra 90, sin fallos. `python3 context/validar_kg.py` en verde. Igual que EV-06. |
| ¿El objetivo sigue siendo el del KG? | E7, T-23 a T-25, D-30, RF-069 y RF-081 a RF-087 | Sí. Salida de E7: un escenario creado solo por API se juega completo, los seis derechos funcionan en sus plazos límite, al cerrar no queda documento y la bitácora no guarda respuestas. |
| ¿Lo construido coincide con lo decidido? | `bd/schema.sql`, `src/nukyro/`, ADR-002 §7, ADR-008 | En parte. Ya existen `admin_users`, `admin_audit_log` (solo SELECT e INSERT para `nukyro_admin`), `arco_requests`, los permisos del rol admin, `verify(token, admin=True)` y `publish` (P12, RF-066 y D-28). Faltan todas las rutas `/admin`, la verificación de identidad de ARCO, el calendario hábil, el almacén de documentos y la purga de solicitudes cerradas a los 12 meses (RET-07, el esquema la anuncia y `run_retention` no la hace). |
| ¿Cuánto falta de verdad? | Trazabilidad de E6 (79 de 87 RF) | Faltan 8 RF: RF-069 y RF-081 a RF-087. Todas son de E7. |
| ¿Qué aprendimos que cambie el plan? | Código revisado | 1) El defecto 13 exige tocar el esquema: sin columnas de verificación, sin guarda de transiciones y sin regla de limitación. 2) Hay que decidir A-08 a A-11 antes de T-24 y T-25. 3) La API ya lleva el login del rol admin (ADR-008, monolito), así que las rutas admin van en el mismo proceso. 4) No hay `openapi.json` público; el contrato de las rutas queda en este plan y en `tests/trazabilidad-e7.md`. |

## Dictamen

**Con ajuste.** La verificación de referencia pasó. El plan de ARCO se ajusta: el esquema se modifica (defecto 13, con pruebas SQL primero en rojo) y T-25 incluye la purga de solicitudes cerradas (RET-07). D-42 aprueba T-23 y T-24. T-25 espera las decisiones de ARCO.

## Análisis

**T-23 · Acceso administrativo (RF-081, RF-087).**
- Autenticación por `Authorization: Bearer` con el token de identidad. `verify(token, admin=True)` ya exige el grupo `admins` y rechaza a los demás; un participante con cookie o token común recibe 403 o 401, sin decir cuál fue el motivo (ADR-008 §8).
- El grupo de Cognito decide quién administra. La tabla `admin_users` sirve para atribuir cambios (ADR-002 §7): se crea la fila en el primer acceso válido y `is_active = false` bloquea aunque el token sea bueno.
- Como el token va en cabecera y no en cookie, el riesgo de CSRF no aplica a estas rutas. Se mantienen igual la comprobación de Origin y `X-Nukyro-Request` en escrituras, por uniformidad (ADR-008 §6).
- **Bitácora.** Una sola función de servicio escribe en la misma transacción que la acción: quién, qué acción, tipo de entidad, id y un `detail` con claves de una lista cerrada (ids, estados y conteos). Nunca correo, texto de solicitudes, respuestas de participantes ni tokens. Los accesos rechazados no tienen administrador al que atribuir (`admin_user_id` es NOT NULL): quedan en el log técnico de método, ruta y estado, no en la bitácora. Concepto: bitácora de solo inserción, porque el rol no tiene UPDATE ni DELETE; la purga a los 90 días ya la hace T-21.
- Recomendación: lo anterior. Riesgo: que `detail` filtre datos personales; se prueba con un contrato de claves y una búsqueda de patrones.

**T-24 · API de contenido (RF-082 a RF-084).** La decisión es A-10.
- **Opción 1 (recomendada): el borrador como documento.** `PUT` reemplaza todo el contenido del borrador con el mismo formato que ya usa el importador (`spec`: objetivos, nodos, decisiones, reglas, referencias, preguntas), en una transacción. Las claves son estables (ADR-001) y la escritura valida juntas las referencias entre filas. El panel comparte la escritura del importador y la validación de publicación con P12.
- **Opción 2: CRUD por cada elemento.** Más de 40 rutas y validación en cada paso. Conviene hasta que A-01 defina qué necesita la interfaz.
- Rutas: listar y leer escenarios y versiones; crear escenario con su borrador; crear borrador desde la versión publicada (copiar, RF-084); reemplazar borrador; validar sin publicar (RF-066); publicar (reutiliza `publish`, que retira la anterior, RF-083); retirar sin borrar (RF-084); borrar un borrador (RN-17).
- Reglas que ya impone la base y que la API traduce a 409: un solo borrador y una sola publicada por escenario (RN-16), lo publicado no se edita (trigger), ciclo `draft → published → retired`. Retirar la única versión publicada deja al escenario sin versión jugable para sesiones nuevas; se permite y se devuelve en la respuesta.
- Riesgo: la salida debe ser el inverso exacto de la entrada; se prueba con un viaje de ida y vuelta (importar, exportar, comparar).

**T-25 · API de derechos ARCO (RF-069, RF-085, RF-086; defecto 13).**
- **Verificación manual (D-30).** Nuevas columnas en `arco_requests`: `identity_verified_at`, `identity_verified_by` (administrador) y `identity_verification_method` con valores cerrados (`identity_document`, `account_data`). Un CHECK impide `accepted` y `executed` sin verificación. No se envía correo desde el sistema.
- **Limitación (D-30), confirmada por D-43.** Equivale a excluir de los reportes sin borrar: `participants.exclude_from_stats = true` en los participantes de la cuenta, igual que la oposición (RF-079). Ese indicador también deja a la persona sin encuesta (D-29) y fuera del archivo agregado. No se levanta en el MVP. Residual: lo ya archivado antes es anónimo (ADR-007) y no se puede retirar.
- **Los seis derechos, ejecutados por el administrador con los permisos que ya tiene:** acceso (entrega un JSON de la cuenta, sin guardarlo), rectificación (correo y nickname), cancelación (`block_account`, que archiva antes de bloquear, D-20), oposición y limitación (`exclude_from_stats`) y revocación (apaga los consentimientos y los registra en `consent_events`).
- **Plazos (RF-085, D-43).** Días hábiles (LFPDPPP art. 3 fr. VIII). 20 para comunicar la determinación desde la recepción y 15 para hacerla efectiva desde la respuesta (art. 31). Cada uno se amplía una sola vez por un periodo igual, y la ampliación se registra dentro del plazo que amplía (Reglamento art. 97). El requerimiento de información se hace una vez y dentro de los 5 días siguientes a la recepción; el titular tiene 10; sin respuesta la solicitud queda como no presentada (`withdrawn` con motivo cerrado); con respuesta, el plazo de 20 vuelve a correr completo al día siguiente (arts. 95 y 96). Se calculan en el servicio con una fecha inyectable y la tabla `non_business_days`: sábados y domingos más los días del acuerdo de la SABG de 2026 (ACU-SABG-2026). Para fechas sin acuerdo cargado (desde diciembre de 2026) solo cuentan fines de semana y la respuesta lo indica (`calendar_complete: false`). Un plazo vencido se marca como vencido en el listado; no cancela el derecho.
- **Estados.** `received → awaiting_info ↔ in_review → accepted → executed`, o `denied` o `withdrawn`. Una guarda en la base impide saltos, volver atrás una ampliación o cambiar el derecho y la fecha de recepción. Cada transición toma `FOR UPDATE` sobre la solicitud. Los motivos de rechazo y de ampliación son códigos cerrados, no texto libre (no se guardan datos personales en motivos).
- **Documentos (RF-086).** Almacén local detrás de una interfaz, como el proveedor de identidad simulado. Se sube con tipo y tamaño acotados (A-11). Al cerrar la solicitud se borra el archivo y después se anula `identity_doc_key`; si el archivo ya no existe se toma por borrado, así que repetir el cierre es seguro. El CHECK existente impide cerrar con clave.
- **Purga (RET-07).** `run_retention` borra las solicitudes cerradas a los 12 meses y su descripción; `nukyro_jobs` ya tiene el permiso.
- Reproducir primero el defecto 13 en rojo (una solicitud ejecutada sin verificación ni regla de limitación), luego corregirlo (`bd/pruebas/evidencia-rojo.md`).
- Riesgos: el documento de identidad es un dato personal sensible y vive poco tiempo; la descripción de la solicitud es texto libre del solicitante (límite de longitud y 12 meses de conservación); borrar el archivo y confirmar la base no son atómicos (se resuelve con el borrado idempotente).

**Decisiones para la Puerta A**

| Id | Pregunta | Recomendación | Bloquea |
|---|---|---|---|
| A-08 | ¿Qué calendario oficial de días inhábiles se usa y para qué años? | Acuerdo de la SABG de 2026 como datos; sin acuerdo, fines de semana y aviso (D-43). | Resuelta |
| A-09 | ¿La prevención de 10 días suspende o reinicia el plazo de 20? ¿Cuánto dura la ampliación única? | Interrumpe y reinicia; la ampliación es igual al plazo (Reglamento arts. 95 a 97; D-43). | Resuelta |
| A-10 | Granularidad de la API de contenido. | Aprobada la opción 1, el borrador como documento (D-42). | Resuelta |
| A-11 | Almacén y límites del documento de identidad. | Archivo local; PDF, JPG o PNG; hasta 5 MB; firma comprobada (D-43). | Resuelta |

## Criterios por RF

| RF | Caso positivo | Caso negativo | Prueba |
|---|---|---|---|
| RF-069 | Una solicitud de acceso, corrección o eliminación de una cuenta se atiende tras verificar la identidad | Sin verificación no se acepta ni ejecuta; la de una sesión sin cuenta no entra al panel (va por RF-078) | integración, SQL |
| RF-081 | Con el grupo `admins` se accede a `/api/v1/admin/me` | Sin token, con token de participante, cookie anónima, administrador inactivo o token vencido: 401 o 403 sin motivo | unitarias, integración, caja negra |
| RF-082 | El borrador se crea y se edita completo por API | Editar una versión publicada o retirada da 409; un campo desconocido se rechaza | integración |
| RF-083 | Un borrador válido se publica y reemplaza a la anterior; un escenario creado solo por API se juega completo | Un borrador inválido o sin pre-test válido (D-28) no se publica; lo publicado no se edita | integración, caja negra |
| RF-084 | Se crea un borrador desde la publicada y se retira una versión sin borrarla | Un segundo borrador del mismo escenario da 409; una versión retirada no cambia | integración, SQL |
| RF-085 | Cada derecho se ejecuta el último día de su plazo; cada transición válida se registra | Un día después queda marcado como vencido; segunda ampliación, salto de estado y ejecución sin verificación fallan | unitarias, integración, SQL |
| RF-086 | Al cerrar la solicitud no queda archivo ni clave | Cerrar dos veces o con el archivo ya borrado no falla; no se puede cerrar con clave | integración, SQL |
| RF-087 | Cada acción relevante deja una fila atribuida al administrador | La bitácora no contiene respuestas, correos, textos ni secretos; a los 90 días se purga | integración, SQL |

## Contrato y esquema

Rutas bajo `/api/v1/admin`, todas con token del grupo `admins`:

| Tarea | Rutas |
|---|---|
| T-23 | `GET /me` |
| T-24 | `GET /scenarios`, `POST /scenarios`, `POST /scenarios/{id}/draft` (copia de la publicada), `GET` y `PUT /scenario-versions/{id}`, `POST /scenario-versions/{id}/validate`, `.../publish`, `.../retire`, `DELETE /scenario-versions/{id}` (solo borrador) |
| T-25 | `POST` y `GET /arco-requests`, `GET /arco-requests/{id}`, `POST .../request-info`, `.../info-received`, `PUT .../identity-document`, `POST .../verify-identity`, `.../extend`, `.../accept`, `.../deny`, `.../execute`, `.../withdraw` |

Esquema (T-25, con las pruebas SQL primero en rojo): tres columnas de verificación y sus CHECK en `arco_requests`, tabla `non_business_days`, guarda de transiciones y de campos inmutables. Se actualizan `bd/nukyro.dbml`, `bd/modelo-datos.md` y la migración inicial con `python3 scripts/freeze_schema.py` (aún no hay despliegue). Cada ruta nueva entra en `tests/acceso.py`.

## Riesgos

| Riesgo | Mitigación |
|---|---|
| Inventar fechas, plazos o efectos legales | Plazos citados de la LFPDPPP y su Reglamento; fechas solo del acuerdo publicado, como datos; sin acuerdo se avisa (regla 6). El Reglamento de 2011 se supone vigente (S-05) |
| La bitácora filtra datos personales | Claves de `detail` en lista cerrada y prueba de patrones |
| Documentos de identidad que sobreviven al cierre | CHECK existente, borrado idempotente y prueba de cierre repetido |
| Dos administradores actúan a la vez sobre una solicitud o un borrador | `FOR UPDATE` y los candados existentes de versión |
| Las credenciales del rol admin viven en el proceso de la API (ADR-008) | Riesgo aceptado del monolito; las rutas exigen el grupo y la base limita al rol |
| Ya hay datos archivados cuando llega una limitación | Se declara en la respuesta y en la guía: no se retira lo anónimo (ADR-007) |

## Plan breve

| Paso | Qué | Entregable | Cómo se verifica |
|---|---|---|---|
| 1 | T-23: dependencia de administrador, alta en el primer acceso y servicio de bitácora | `modules/admin/` y `GET /me` | Matriz de acceso, bitácora sin datos personales |
| 2 | T-24: exportar el borrador como documento y comparar con la entrada | Función de exportación y prueba de ida y vuelta | Viaje de ida y vuelta idéntico |
| 3 | T-24: rutas de lectura, creación, copia, reemplazo y validación | Rutas del contrato | Casos de RF-082 y RF-084 |
| 4 | T-24: publicar, retirar y borrar borrador | Rutas del contrato | Un escenario creado solo por API se juega completo con la API de participantes |
| 5 | T-25 (tras aprobar su Puerta A): defecto 13 en rojo y migración del esquema | Pruebas SQL, columnas, calendario y guarda | Rojo y luego verde, sin romper las 312 pruebas SQL |
| 6 | T-25: calendario hábil y plazos con fecha inyectable | Servicio de plazos | Fronteras de 10, 15 y 20 días, fines de semana, inhábiles y ampliación |
| 7 | T-25: registro, listado y transiciones | Rutas del contrato | Transiciones válidas e inválidas, concurrencia |
| 8 | T-25: ejecución de los seis derechos y almacén de documentos | Rutas `execute` e `identity-document` | Cada derecho en su plazo límite; al cerrar no queda archivo |
| 9 | T-25: purga a los 12 meses (RET-07) | Ampliación de `run_retention` | Frontera de 12 meses y repetición idempotente |
| 10 | Cierre: `./scripts/verify` desde cero, auditoría, escaneos, EV-07, trazabilidad de E7, KG y modelo | `tests/trazabilidad-e7.md` y EV-07 | `comprobar 7` y `cerrar 7` |

## Puerta A

Aprobada el 2026-11-28 para los criterios de T-23 y T-24 y la opción 1 de A-10 (D-42). Se habilitan los pasos 1 a 4. La verificación se hace en Docker local.

Aprobada el 2026-11-29 para T-25 (D-43), con las reglas de A-08, A-09, A-11 y la limitación de D-30. Se habilitan los pasos 5 a 9.

## Puerta B

Delegada el 2026-11-29 (D-32), con revisión humana pendiente. EV-07: `./scripts/verify` en `d65e889` desde una base vacía, con sql=359, unit=288, integration=782 y blackbox=91. La trazabilidad de los 8 RF está en `tests/trazabilidad-e7.md`. La auditoría en la sesión no tuvo hallazgos que bloqueen y los escaneos salieron limpios. Lo no probado: Cognito y S3 reales, la interfaz del panel, los efectos legales de los plazos y el calendario desde diciembre de 2026.

**Cómo comprobarlo:** `./scripts/verify` (resultado esperado: `verify OK` con esos conteos) y `bd/pruebas/ejecutar.sh` (las tres suites pasan).

## Verificación de T-25

- **Defecto 13:** de rojo (36 FAIL contra `d619b6b`) a verde (281 PASS en la suite de defectos).
- **Criterios:** decididos por el usuario (D-30, D-43); los seis derechos ejecutados el último día de su plazo, con su efecto; sin documento al cerrar (archivo, clave y CHECK); defecto 13 corregido.
- **Cambios al contrato (D-45):** se agregó `POST .../info-received`, porque el titular responde fuera del sistema y alguien debe registrarlo. La subida del documento es `PUT .../identity-document`, con el archivo como cuerpo, porque así no hace falta una dependencia nueva para formularios. La ejecución recibe cuerpo solo en la rectificación.
- **Hallazgos que no bloquean, para revisión humana:** 1) la rectificación depende de que el administrador cambie el dato en Cognito, porque el inicio de sesión lo vuelve a copiar; 2) el cómputo de plazos es una interpretación conservadora (D-45) y no una opinión legal; 3) los avisos al titular (requerimiento, ampliación y respuesta) son manuales porque no hay correo (CONF-18); 4) falta cargar el acuerdo de días inhábiles de diciembre de 2026 y de 2027 cuando se publique; 5) los diagramas PNG y `bd/presentacion/flujo-bd.html` no se regeneraron.

## Verificación de T-23 y T-24

`./scripts/verify` terminó desde una base vacía con 312 comprobaciones SQL, 265 pruebas unitarias,
596 de integración y 91 de caja negra. El recorrido por HTTPS completó un escenario creado por
el panel después de que su versión fuera reemplazada y retirada. La
[trazabilidad](../../tests/trazabilidad-e7.md) registra los casos de acceso, rollback, publicación,
copia concurrente y purga de la bitácora. La auditoría de los cuatro criterios de cierre de T-23
y T-24 los encontró respaldados. La revisión humana sigue pendiente (D-32).
