# Registro de decisiones

Vista del KG (`context/proyecto/kg.json`): si difieren, manda el KG y se corrige esta tabla. No se borran.
**Quién:** `usuario`, `usuario (plan)`, `asistente (declarada)` o `heredada` (anterior a la adopción).

## Tomadas

| ID | Fecha | Decisión | Quién | Estado | ADR / evidencia |
|---|---|---|---|---|---|
| D-01 | 2026-11-22 | **Adopción de la metodología.** Gitflow (main, develop), ritmo por paso, módulos aprendizaje e ia, hooks con pre-commit. | usuario | tomada | KG |
| D-02 | 2026-11-22 | **Un solo Knowledge Graph.** context/proyecto/kg.json sigue siendo la única fuente de verdad. Los documentos de seguimiento de context/ son vistas: si difieren, manda el KG. | usuario | tomada | KG |
| D-03 | 2026-11-22 | **Handoff local.** HANDOFF.md e HISTORIAL.md en la raíz, sin versionar. context/HANDOFF.md se retiró el 2026-11-22 con aprobación del usuario. | usuario | tomada | KG |
| D-04 | 2026-11-22 | **Un repositorio para backend y base de datos.** La base no tiene repositorio propio: esquema, migraciones de Alembic y pruebas viven con el backend en The-Tito/nukyro-backend. | usuario | tomada | KG |
| D-05 | 2026-11-22 | **Contenido versionado y datos personales.** docs/ se versiona y queda exento del límite de tamaño. versiones/ queda fuera de git. Los datos personales que ya están en los documentos y el KG solo se admiten en un remoto privado. | usuario | reemplazada | por D-09 |
| D-06 | 2026-11-22 | **Reglas no negociables y decisiones reservadas.** No negociables: Reglas 1 y 2, el servidor decide las consecuencias, no se califica la moralidad, sin IA generativa, justificaciones sin texto libre, solo 18+, ningún código ético se presenta como ley, todo cambio al esquema pasa las pruebas SQL. Del usuario: conflictos, alcance, stack, textos legales, datos personales y su conservación, gasto en AWS y toda publicación o entrega. | usuario | tomada | KG |
| D-07 | 2026-11-22 | **Detalles de la adaptación.** El validador comprueba también rutas, hashes y estados de ADR. La plantilla de ADR sigue el formato existente. Los hooks que reescriben archivos no tocan docs/. | asistente (declarada) | tomada | KG |
| D-08 | 2026-11-22 | **Repositorio público y correo noreply.** El repositorio no se hará privado. Los commits de este repositorio usan el correo noreply de GitHub. | usuario | tomada | cierra A-02 |
| D-09 | 2026-11-22 | **Publicación seudonimizada.** El KG y los ADR no llevan nombres de personas del proyecto, matrículas ni correos. docs/, versiones/ y los .docx de bd/presentacion/ son solo locales y se respaldan por otro medio. Ningún dato personal entra al repositorio público. | usuario | tomada | reemplaza D-05, cierra A-03 (ADR-006) |
| D-10 | 2026-11-22 | **Firma de los commits.** Los commits de este repositorio se firman como The-Tito con el correo noreply de GitHub (D-08), como autor y como committer. | usuario | tomada | KG |
| D-11 | 2026-11-22 | **PR y fusión delegados.** Hasta que el usuario diga que se regresa a «el usuario revisa y fusiona», el asistente crea y fusiona los PR. La fusión es local (git merge --no-ff) y se sube a develop: única excepción al push directo, solo con un PR ya abierto, además del push inicial de main y develop. Releases, etiquetas y entregas se siguen preguntando (D-06). | usuario | reemplazada | KG |
| D-12 | 2026-11-22 | **Plan y análisis de E1 aprobados.** Se aprueban el plan E0 a E3 y las recomendaciones de E1: Términos v1.1 completos, confirmar las prácticas con el equipo y regenerar solo el índice de requerimientos. T-01 se cierra tras A-03 y la auditoría. El texto legal se aprueba aparte (CONF-14). | usuario | tomada | KG |
| D-13 | 2026-11-22 | **Validación de archivos solo locales.** En las rutas del KG, * sustituye al dato personal y debe dar con un solo archivo. En un clon sin docs/ el validador omite los archivos solo locales y lo avisa. | asistente (declarada) | tomada | KG |
| D-14 | 2026-11-22 | **Cuasi identificadores.** Al aplicar D-09 se omiten también el grupo escolar y el prefijo de matrícula de las rutas, porque combinados con la asignatura y la universidad acotan a las personas. | asistente (declarada) | tomada | KG |
| D-15 | 2026-11-22 | **Backend funcional solo local.** El backend se da por terminado funcionando completo en Docker local, con un emisor de tokens simulado. Sin AWS, sin Cognito real y sin gasto en este plan. | usuario | tomada | KG |
| D-16 | 2026-11-22 | **Sin fechas por ahora.** El plan del backend no lleva fechas ni estimaciones hasta que el usuario las indique. | usuario | tomada | KG |
| D-17 | 2026-11-22 | **Contenido solo de demostración.** El plan usa un escenario y documentos legales ficticios, marcados como demostración. El contenido real queda fuera. | usuario | tomada | KG |
| D-18 | 2026-11-22 | **Correos como funcionalidad futura.** Los correos no bloquean el backend: no hay envío propio en este plan y se pueden agregar después. CONF-18 sigue pendiente. | usuario | tomada | KG |
| D-19 | 2026-11-22 | **Copia anónima al cerrar los datos.** Mientras los datos existen, los reportes se calculan sobre ellos y excluyen a quien se opuso. La copia anónima se crea solo antes de borrar o bloquear. ADR-007 reemplazará a ADR-004. | usuario | tomada | KG |
| D-20 | 2026-11-22 | **Agregar antes de bloquear.** El resultado anónimo se genera antes de bloquear una cuenta, salvo oposición o minoría de edad. Durante el bloqueo los datos no se usan y al purgar solo se borra. | usuario | tomada | KG |
| D-21 | 2026-11-22 | **Métricas por tema y de abandono.** El backend soporta aciertos por tema y punto de abandono como resultados anónimos, con umbral de 10 participantes. | usuario | tomada | KG |
| D-22 | 2026-11-22 | **Dos puertas por fase.** De E2 a E8 cada fase se reafirma y planea, el usuario la aprueba (Puerta A), se construye y comprueba, y el usuario la cierra con evidencia (Puerta B). Sustituye «un paso a la vez» dentro de esas fases. Entre puertas solo se detiene por conflicto, desvío, permiso o bloqueo. | usuario | tomada | KG |
| D-23 | 2026-11-22 | **Plan del backend aprobado.** Se aprueba el plan E2 a E8, que sustituye la parte E2 y E3 de D-12. La aprobación autoriza solo T-08 en local, sin commit ni push. Construir cada fase requiere su Puerta A. | usuario | tomada | KG |
| D-24 | 2026-11-22 | **Ejecución delegada del plan.** En ausencia del usuario, el asistente trabaja hasta terminar el plan: pasa las Puertas A y B y cierra tareas con auditor y evidencia, instala las dependencias del plan, usa Docker local, hace commits, push de ramas, PR y fusiones según D-11. Toda puerta así pasada queda como «delegada», con revisión humana pendiente. No delega conflictos, textos legales, datos personales o su conservación, alcance, gasto, releases a main ni acciones irreversibles: eso queda bloqueado y se reporta. Al 96% del límite de 5 horas se ejecuta /cerrar. La frase literal está en `cita` del KG; Docker, las dependencias, la marca «delegada» y lo no delegado son interpretación del asistente. | usuario | tomada | KG |
| D-25 | 2026-11-22 | **Reparto de modelos.** Opus dirige, decide el diseño y hace la auditoría de cada fase; Sonnet programa y prueba; Haiku lee y resume. Ningún agente fusiona ni hace push: lo hace el director tras repetir la verificación. | asistente (declarada) | tomada | KG |
| D-26 | 2026-11-22 | **Excepción del commit de fusión del PR #10.** El commit e8dbae5, fusionado por el usuario con el botón de GitHub, expone datos de su perfil. El usuario decidió dejarlo: no se reescribe develop. Es la primera excepción a D-09 y D-10 (la segunda es D-40); el escáner previo al push excluye ese commit (^e8dbae5) y lo anterior, ya revisado. El asistente sigue creando y fusionando los PR (D-11), sin botón. | usuario | reemplazada | D-44 |
| D-27 | 2026-11-22 | **Continuar hasta cerrar E3.** D-24 sigue vigente hasta cerrar E3. Al cerrarla se hace el release a main y el asistente se detiene para que el usuario revise antes de E4. | usuario | tomada | KG |
| D-28 | 2026-11-22 | **Pre-test obligatorio al publicar.** Una versión solo se publica si tiene un pre-test válido (RF-007). Amplía los criterios de E3 fijados en su Puerta A (RF-066, T-12). | usuario | tomada | KG |
| D-29 | 2026-11-22 | **Sin encuesta para quien se opuso.** La encuesta de satisfacción no se ofrece ni se acepta de quien se opuso a las estadísticas. | usuario | tomada | KG |
| D-30 | 2026-11-22 | **Reglas de ARCO para E7.** Plazos con el calendario oficial de días inhábiles; «limitación» excluye de los reportes sin borrar; la identidad se verifica a mano y queda constancia. | usuario | tomada | KG |
| D-31 | 2026-11-22 | **Revisiones diferidas y ruta de las evaluaciones.** Los textos legales (CONF-14, CONF-18 a CONF-20 y un posible Aviso v2.3) se ven en E6; el reporte PDF y los diagramas se actualizan al cerrar E6. La skill evaluar-motor-bd guarda en context/evaluaciones/. | usuario | tomada | KG |
| D-32 | 2026-11-22 | **Continuar hasta finalizar el backend.** D-24 rige hasta finalizar el backend (E8): el asistente ya no se detiene al cerrar E3 para esperar la revisión. El release a main al cerrar E3 se mantiene. Lo que D-24 no delega sigue reservado al usuario. | usuario | tomada | modifica D-27 |
| D-33 | 2026-11-22 | **Sin multiagentes.** Sin subagentes ni agentes en paralelo: consumen demasiado uso. El usuario cambia el modelo de la sesión: Opus planea, pasa las puertas y audita (la auditoría la hace la sesión, ya no el agente auditor); Sonnet programa. Haiku no se usa. Solo la sesión principal hace commit, push y fusión. | usuario | tomada | modifica D-25 |
| D-34 | 2026-11-22 | **Token de identidad y emisor simulado.** La API recibe el token de identidad de Cognito por Authorization: Bearer y lo verifica con RS256 y JWKS: emisor, audiencia, token_use=id, vencimiento, edad y grupo (admins no es participante). En local lo emite un contenedor aparte en devtools/issuer/, fuera de la imagen de la API (D-15, ADR-008 §9). | asistente (declarada) | tomada | Puerta A de E5 |
| D-35 | 2026-11-22 | **Defecto 12 sin guardar datos.** Un token se acepta solo si su iat es de hace menos de 1 hora y exp − iat es de 1 hora o menos. Como la cuenta bloqueada sigue en la base hasta deletion_due_at, un token anterior a la baja vence antes de la purga y no la recrea. No se guarda ningún dato tras purgar. Lo emitido después de la baja lo cierra T-21. | asistente (declarada) | tomada | Puerta A de E5 |
| D-36 | 2026-11-28 | **Migración a Codex.** Codex usa el modelo activo de la sesión para planear, programar, pasar las puertas y auditar, hasta que el usuario indique otro reparto. Se trabaja sin subagentes. Al acercarse al límite de uso o de contexto se ejecuta $cerrar manualmente. El seguro del 96 % sigue siendo exclusivo de la CLI de Claude. | usuario | tomada | adapta D-24 y D-25 para Codex |
| D-37 | 2026-11-28 | **Borrador de Términos v1.1 y revisiones diferidas.** Preparar los Términos v1.1 para cubrir el uso sin cuenta, citar el Aviso 2.2 y permitir consultar el código del repositorio público (CONF-14 y CONF-20). El texto queda en borrador hasta la aprobación de T-02. El envío de correos se decide antes del piloto (CONF-18) y el banner con la interfaz (CONF-19). | usuario | tomada | T-02, D-31 |
| D-38 | 2026-11-28 | **Aprobación de Términos v1.1.** El usuario aprueba el texto de Términos v1.1 (DOC-TYC11) y el commit local de cierre de T-02. La v1.1 sustituye la v1.0 como documento vigente del proyecto. Se resuelven CONF-14 y CONF-20. | usuario | tomada | T-02, D-37 |
| D-39 | 2026-11-28 | **Informe exacto al cierre del piloto.** T-22 publicará un único informe exacto al cierre del piloto, con supresión de grupos menores de 10 y de totales que permitan reconstruirlos (RN-20). El cálculo en vivo se reserva para la comprobación interna. | usuario | tomada | A-07, T-22 |
| D-40 | 2026-11-28 | **Excepción del commit de fusión del PR #24.** El commit 0c85f8c, fusionado con el botón de GitHub, expone nombre y correo del perfil del usuario en el remoto público. El usuario decidió dejarlo: no se reescribe develop. Es la segunda excepción a D-09 y D-10, junto con D-26; el escáner previo al push excluye también ese commit (^0c85f8c) y lo anterior, ya revisado. Se mantiene la regla: fusión local con `git merge --no-ff`, sin botón ni `gh pr merge` (D-11). | usuario | reemplazada | D-44 |
| D-41 | 2026-11-28 | **El usuario fusiona los PR en GitHub.** El usuario revisa y fusiona los PR directamente en GitHub, con el botón. Revoca D-11 en lo que toca a la fusión por el asistente: el asistente sube la rama y abre el PR, y no fusiona. El usuario acepta que esas fusiones muestren nombre y correo de su perfil (D-26, D-40); no cambia D-09 ni D-10 para el resto de commits, que siguen con firma noreply. El escáner previo al push se acota a los commits de la rama respecto de origin/develop. Releases, etiquetas y entregas se siguen preguntando (D-06). | usuario | tomada | KG |
| D-42 | 2026-11-28 | **Puerta A parcial de E7.** Aprueba la Puerta A de E7 para T-23 y T-24, con el borrador como documento completo (A-10). T-25 sigue pendiente de A-08, A-09, A-11 y de confirmar cómo se aplica la limitación de D-30. | usuario | tomada | KG |
| D-43 | 2026-11-29 | **Reglas de ARCO y Puerta A de T-25.** Plazos y calendario según A-08 y A-09 (LFPDPPP, Reglamento y acuerdo de la SABG); documento según A-11; la limitación (D-30) conserva los datos y excluye a la cuenta de reportes, estadísticas, encuesta y archivo agregado. Habilita los pasos 5 a 9 de E7. | usuario | tomada | KG |
| D-44 | 2026-11-29 | **El nombre del usuario en el historial no es problema.** El usuario retira la restricción: su nombre y correo en fusiones o en el historial público no requieren excepciones. Reemplaza D-26 y D-40 y cierra A-04. Siguen D-09 para el contenido y datos de otras personas y D-10 para los commits del asistente. | usuario | tomada | KG |
| D-45 | 2026-11-29 | **Detalles de implementación de ARCO.** Cómputo conservador (el día de recepción cuenta si es hábil), motivos cerrados de ampliación y negativa, un documento por solicitud, rectificación con constancia del cambio en el proveedor, revocación de los dos consentimientos opcionales y la ruta `info-received`. Revisión humana pendiente. | asistente (declarada) | tomada | KG |
| D-46 | 2026-11-29 | **Puerta A de E8.** Aprueba A-12 (registro de bajas, 7 días) y A-13 (responsable el usuario, mensual, críticas en 72 h). A-14: el asistente hace el recorrido, por falta de tiempo; cambia un criterio de T-28. | usuario | tomada | KG |
| D-47 | 2026-11-29 | **Modelo de carga y ajustes de rendimiento.** 150 usuarios con una pausa de 0,5 a 1,5 s (10 veces la carga estimada); sin pausa, el P95 es de 211 a 238 ms y queda como dato. Ajustes: procesos con `serve.py` (TCP_NODELAY), caché del contenido publicado, pool acotado y `max_connections=200`. Revisión humana pendiente. | asistente (declarada) | tomada | KG |
| ADR-006 | 2026-11-22 | **Repositorio público con contexto seudonimizado.** Concreta D-09. | usuario | Aceptada | context/adr/ADR-006-repositorio-publico-seudonimizado.md |
| ADR-007 | 2026-11-22 | **Copia anónima solo al borrar o bloquear.** Diseño delegado (D-24), sin revisión humana. | asistente (declarada) | Aceptada | context/adr/ADR-007-copia-anonima-al-cerrar.md |
| ADR-008 | 2026-11-22 | **Estructura y seguridad de la API.** Diseño delegado (D-24), sin revisión humana. | asistente (declarada) | Aceptada | context/adr/ADR-008-estructura-seguridad-api.md |
| ADR-009 | 2026-11-22 | **Especificación del motor de simulación.** Diseño delegado (D-24), sin revisión humana. | asistente (declarada) | Aceptada | context/adr/ADR-009-especificacion-motor.md |

## Abiertas

Al resolverse, la fila queda `cerrada` y se crea un D-xx que la cierra.

| ID | Decisión | Se analiza en | Depende de | Estado |
|---|---|---|---|---|
| A-01 | **Framework de frontend.** El KG no define el framework ni el repositorio de la interfaz y el panel. | por definir | | abierta |
| A-02 | **Privacidad antes del primer push.** El remoto es público y contradice D-05; además, el correo real de los commits quedaría visible. Falta decidir visibilidad y correo. | adopción | | cerrada |
| A-03 | **Datos personales en repositorio público.** D-05 solo admite datos personales en un remoto privado y D-08 lo mantiene público: falta decidir qué se versiona. Hasta entonces esos archivos no entran a un commit. Recomendación: seudonimizar el KG y los ADR, y dejar fuera de git docs/ y la guía .docx. | E0 | D-08 | cerrada |
| A-04 | **Release a main con el commit expuesto.** Cerrada por D-44: el release fusiona develop con su historial (e8dbae5 y 0c85f8c incluidos). Hacer el release se sigue preguntando. | E3 | D-44 | cerrada |
| A-05 | **Preguntas de opción de la encuesta.** Cerrada: se conservan las seis escalas; no se recaban datos nuevos. | E4 | usuario 2026-11-29 | cerrada |
| A-06 | **Plazo mínimo de bloqueo antes de purgar.** Una cuenta bloqueada no se purga antes de una hora: `CHECK deletion_due_at >= blocked_at + interval '1 hour'`, la vida máxima del token (D-35). Así un token anterior a la baja vence antes de la purga y no recrea la cuenta (defecto 12). Aprobada por el usuario el 2026-11-22. | E5 | D-35 | cerrada |
| A-07 | **Política de publicación de estadísticas.** Se aprueba un informe exacto al cierre del piloto, con supresión (D-39). | E6 | RN-20, D-21 | cerrada |
| A-08 | **Calendario de días inhábiles de ARCO.** Cerrada por D-43: acuerdo de la SABG (ACU-SABG-2026) cargado en `non_business_days`; sin acuerdo publicado, solo fines de semana y calendario marcado como incompleto. | E7 | D-43 | cerrada |
| A-09 | **Prevención y ampliación de plazos de ARCO.** Cerrada por D-43: 20 y 15 días hábiles (LFPDPPP art. 31), una ampliación igual; requerimiento en 5 días, 10 para el titular, y el plazo de 20 vuelve a correr al día siguiente de la respuesta (Reglamento arts. 95 a 97). | E7 | D-43 | cerrada |
| A-10 | **Granularidad de la API de contenido.** La API reemplaza el borrador como documento completo con el formato del importador, en una sola transacción. | E7 | D-42 | cerrada |
| A-11 | **Almacén y límites del documento de identidad.** Cerrada por D-43: archivo local detrás de una interfaz (D-15), PDF, JPG o PNG, hasta 5 MB, firma comprobada; se borra al cerrar (RF-086). | E7 | D-43 | cerrada |
| A-12 | **Restaurar sin devolver a quien se dio de baja.** Un respaldo anterior a una baja devolvería a esa persona al restaurarse (RNF-14). Recomendación: registro de bajas fuera de la base respaldada, solo con uuid y fecha; se vuelve a aplicar al restaurar y se conserva lo mismo que el respaldo más antiguo (7 días en local). Cerrada por D-46. | E8 | D-46 | cerrada |
| A-13 | **Responsable y frecuencia de las dependencias.** RNF-16 pide responsable y frecuencia antes del piloto. Recomendación: el usuario o el integrante que indique (PER-xx), revisión mensual con Dependabot y vulnerabilidades críticas en 72 horas. Cerrada por D-46. | E8 | D-46 | cerrada |
| A-14 | **Formato del recorrido manual.** Sin interfaz (A-01), el recorrido manual de T-28 necesita una herramienta. Recomendación: scripts/recorrido guiado contra el entorno local. Cerrada por D-46: recorrido guiado a cargo del asistente. | E8 | D-46 | cerrada |

## Heredadas

El contenido y los motivos están en el nodo del KG o en su ADR.

| ID | Fecha | Decisión | Quién | Evidencia |
|---|---|---|---|---|
| ACCESO-HIBRIDO | 2026-11-01 | Acceso híbrido: sesión anónima + cuenta opcional | heredada | KG |
| ENCUESTA-APP | 2026-11-01 | Encuesta de satisfacción dentro de la app (H07) | heredada | KG |
| MIGRACION-SESION | 2026-11-01 | Conservar el progreso anónimo al crear cuenta | heredada | KG |
| MODO-ANONIMO | 2026-11-01 | Reglas del modo anónimo (opción B: anónimo efímero) | heredada | KG |
| DEC-STACK | 2026-11-01 | Stack técnico | heredada | KG |
| DEC-IDIOMA-ID | 2026-11-01 | Identificadores técnicos en inglés | heredada | KG |
| DEC-PRIMERA-SESION | 2026-11-01 | Solo la primera sesión cuenta para las hipótesis | heredada | KG |
| DEC-EVAL-SESION | 2026-11-01 | Evaluaciones por sesión | heredada | KG |
| DEC-NICKNAME | 2026-11-01 | Nickname no único | heredada | KG |
| PANEL-ADMIN | 2026-11-01 | Panel de administración | heredada | KG |
| DEC-BLOQUEO | 2026-11-01 | Bloqueo previo a eliminar una cuenta | heredada | KG |
| DEC-VOLUMEN | 2026-11-01 | Volumen del piloto | heredada | KG |
| DEC-SUPUESTOS-MODELO | 2026-11-01 | Supuestos aceptados para el modelo de datos | heredada | KG |
| ADR-001 | 2026-11-01 | Contenido del escenario versionado, híbrido y con claves estables | heredada | context/adr/ADR-001-contenido-versionado-hibrido.md |
| ADR-002 | 2026-11-01 | El participante como raíz de identidad, con o sin cuenta | heredada | context/adr/ADR-002-participante-raiz-identidad.md |
| ADR-003 | 2026-11-01 | Registro idempotente de decisiones y trazabilidad causal | heredada | context/adr/ADR-003-decisiones-idempotentes-trazabilidad.md |
| ADR-004 | 2026-11-01 | Estadísticas anónimas desde el diseño | heredada | context/adr/ADR-004-estadisticas-anonimas.md |
| ADR-005 | 2026-11-01 | PostgreSQL 16 en Amazon RDS con backend FastAPI | heredada | context/adr/ADR-005-postgresql-fastapi.md |
| DEC-MODELO-FASE3 | 2026-11-01 | Análisis del modelo de datos aprobado (fase 3) | heredada | KG |
| DEC-MODELO-V02 | 2026-11-01 | Pendientes del modelo de datos resueltos | heredada | KG |
