# Registro de prompts

Solo peticiones que deciden algo, inician una tarea o corrigen el rumbo.

## 2026-10-31 a 2026-11-10: trabajo previo a la adopción
**Modelo:** no registrado
**Prompt:** resumen; no se conservaron los textos
**Resultado:** KG, ADR-001 a ADR-005, modelo de datos, documentos y presentación (ver `meta.historial` del KG)
**Revisión humana:** aprobación del modelo v0.2 y decisiones registradas como DECISION-USUARIO; el resto, no registrada

## 2026-11-22: adopción de la metodología (D-01 a D-07)
**Modelo:** Claude Opus 5.5
**Prompt:** «todo lo recomendado, antes de nada, consideras necesario crear dos repositorios uno para el backend y otro para la base de datos? si no es asi, aqui tienes el repositorio del backend: git@github.com:The-Tito/nukyro-backend.git»
**Resultado:** metodología instalada y un solo repositorio (D-04)
**Revisión humana:** configuración aprobada; CLAUDE.md y cierre, pendientes

## 2026-11-22: cierre de la adopción (T-01)
**Modelo:** Claude Opus 5.5
**Prompt:** «apruebo 1,2,4, el tres no lo haremos, solo quiero que dejes la metodologia despeus seguire trabajando en el proyecto en otro chat, tu encargate de dejar la metodologia»
**Resultado:** CLAUDE.md integrado, D-08, A-03, plan y análisis de E1
**Revisión humana:** aprobó diff, traslado y correo; rechazó el repositorio privado; plan y cierre de T-01, pendientes

## 2026-11-22: cierre de E0, privacidad y PR (T-01)
**Modelo:** Claude Opus 5.5
**Prompt:** «todo lo recomendado, si quiero que hagas todo paso a paso, pero que tu hagas los PRs y los fusiiones, al finalizar todo continuamos, puedes levantar el docker, etc etc». Sobre el alcance del permiso: «hazta que yo te diga que regresamos a la configuracion de "el usuario revisa y fusiona"». Sobre la fusión eligió: «Fusión local y push».
**Resultado:** D-09 a D-14, ADR-006, KG seudonimizado, validador adaptado, pruebas SQL repetidas, auditoría con el agente auditor y sus bloqueos corregidos
**Revisión humana:** aprobó las decisiones, el plan y el cierre de T-01 tras la auditoría; delegó la revisión y fusión del PR, así que no revisó el diff

## 2026-11-22: análisis del estado del proyecto
**Modelo:** Claude Opus 5.5
**Prompt:** «quiero que hagas un analisis del proyecto y su estado actual, que ya hay definido, que ya hay de desarrollo, el proyecto ya esta listo y definido para su desarrollo, etc etc»
**Resultado:** diagnóstico con cobertura del plan, defectos por lectura y contradicciones; pruebas SQL no ejecutadas
**Revisión humana:** pendiente

## 2026-11-22: plan del backend (T-08)
**Modelo:** Claude Opus 5.5, con un agente de planeación (modelo no registrado)
**Prompt:** «quiero que hagas un plan para completar el desarrollo del backand, por cada fase haras una planeacion para reafirmar y comprobar que se va por el buen camino, deja eso definido, al concluir con el plan debemos tener el backend funcional de nukyro»
**Resultado:** plan E2 a E8 con dos puertas por fase, D-15 a D-23 en el KG y `context/plan.md`
**Revisión humana:** respondió ocho preguntas y aprobó el plan; diff del registro, pendiente

## 2026-11-22: pausa y cierre de sesión (T-08)
**Modelo:** Claude Opus 5.5
**Prompt:** «no quiero que empieces aun con el plan, quiero que hagamos /cerrar para que retome en un nuevo chat y empecemos con el plan»
**Resultado:** T-08 en pausa con registro parcial sin commit; bitácora y handoff
**Revisión humana:** pendiente

## 2026-11-22: ejecución autónoma del plan, T-08 y E2 (T-05, T-06, T-08, T-09, T-10)
**Modelo:** Claude Opus 5.5 (dirección, diseño y auditoría de fase), Claude Sonnet (programación y auditoría de T-08), Claude Haiku (lectura)
**Prompt:** «quiero que te quedes realizando el desarollo, quiero que uses distintos tipos de modelos, por ejemplo opus el cerebro, sonnet para programar,  haiku para leer archivos, etc etc, tu lo defines segun lo mejor, y empieces con el desarrollo, quiero que vayas haciendo commits, prs y los fusiones, verifiques que todo se vaya implementando correctamente y siguiendo el plan que es la base, pon un seguro que si se llega al 96% de uso del limite de 5 horas se haga automaticamente /cerrar para no quedarnos parados sin registrar en que, dicho esto te dejo trabajando, no estare para aprobar, verificar o hacer prs, tu haras todo hasta finalizar.»
**Resultado:** D-24, D-25, protocolo por fases, ADR-007 y ADR-008, esquema v0.3, base de la API, CI, recorrido de entrada y E2 cerrada por delegación (EV-01, EV-02). Código en `src/`, `bd/`, `tests/`.
**Revisión humana:** pendiente

## 2026-11-22: ejecución autónoma de E3, primera parte (T-11, T-07)
**Modelo:** Claude Opus 5.5 (especificación y revisión), Claude Sonnet (auditoría de ADR-009, motor y P5)
**Prompt:** la misma petición de la entrada anterior (D-24)
**Resultado:** plan de E3, ADR-009 y, sin fusionar, `src/nukyro/engine/` y `src/nukyro/modules/simulation/`
**Revisión humana:** pendiente

## 2026-11-22: sesión retomada, cierre de E3 (T-07, T-12, T-13)
**Modelo:** Claude Opus 5.5 (dirección y auditorías), Claude Sonnet (programación, contenido y auditorías acotadas)
**Prompt:** «si a todo, continua con el desarrollo, ya fusione el pr», «continuamos haciendo tu los prs y fusionando, nada mas» y «continuaras solo hasta finalizar el backend, dame un porcentaje estomado de cuanto llevas desarrollado y cuanto falta»
**Resultado:** D-26 a D-32, validador y publicación, DEMO-BECAS y E3 cerrada por delegación (EV-03)
**Revisión humana:** decisiones respondidas por el usuario; código, puertas y textos pendientes de revisar

## 2026-11-22: E4, experiencia educativa (T-14, T-15, T-16)
**Modelo:** Claude Opus 5.5 (plan, revisión y auditoría), Claude Sonnet (programación, pruebas y verificación final)
**Prompt:** «continuaras solo hasta finalizar el backend» (D-32)
**Resultado:** evaluaciones, resumen y encuesta; E4 cerrada por delegación (EV-04)
**Revisión humana:** pendiente

## 2026-11-22: cierre de la segunda sesión
**Modelo:** Claude Opus 5.5
**Prompt:** `/cerrar`, ejecutado por el asistente al 85 % del límite según la instrucción del usuario sobre el límite de uso (resumen)
**Resultado:** bitácora, registro de IA y handoff para retomar en E5
**Revisión humana:** pendiente

## 2026-11-22: retomar, D-33 y plan de E5 (T-17)
**Modelo:** Claude Opus 5.5
**Prompt:** «/retomar, una cosa, ya no trabajaremos con multi agentes, solo cambio de modelos segun lo acordado, los agentes el paralelo consumen demasiado uso»; luego «sí, confirma D-33 y arranca con /fase planear 5»
**Resultado:** D-33 en el KG y en sus vistas; CLAUDE.md y `.claude/commands/fase.md` ajustados; `context/etapas/etapa-5.md` con la Puerta A delegada; D-34, D-35 y A-06
**Revisión humana:** el usuario confirmó D-33; el plan de E5 está pendiente

## 2026-11-22: verificador de tokens y emisor simulado (T-17)
**Modelo:** Claude Sonnet 5.5 en la sesión principal, sin agentes (D-33)
**Prompt:** «sigue con T-17»
**Resultado:** `src/nukyro/identity.py`, `load_oidc_settings`, `devtools/issuer/`, el servicio `issuer` en Compose, PyJWT 2.15.1 y las pruebas `tests/unit/test_identity.py` y `tests/integration/test_identity.py`
**Revisión humana:** pendiente

## 2026-11-22: auditoría y cierre de T-17
**Modelo:** Claude Opus 5.5 en la sesión principal (D-33)
**Prompt:** «audita T-17»
**Resultado:** dos hallazgos corregidos (la caché de claves no esperaba tras un fallo; una prueba no llegaba a pedir las claves); sabotajes de la imagen y del verificador; T-17 cerrada; PR #18 fusionado en develop
**Revisión humana:** pendiente

## 2026-11-22: cuenta, vinculación y aislamiento (T-18, T-19)
**Modelo:** Claude Sonnet 5.5 (programación y pruebas) y Claude Opus 5.5 (auditoría), en la sesión principal (D-33)
**Prompt:** «sigue con T-18»; luego «audita T-18 y T-19, y al final dime en que punto del backend vamos, y cuanto hace falta»
**Resultado:** `link_participant`, módulo `account`, `nukyro.auth`, inventario de rutas (`tests/acceso.py`) con sus pruebas de aislamiento, CSRF y cuenta bloqueada; auditoría con cinco correcciones menores; T-19 cerrada y T-18 en espera de A-06
**Revisión humana:** pendiente

## 2026-11-22: A-06 y cierre de la tercera sesión
**Modelo:** Claude Opus 5.5
**Prompt:** «sí, apruebo A-06, luego /cerrar»
**Resultado:** A-06 cerrada en el KG y en `context/decisiones.md`; bitácora, registro de IA y handoff para retomar con el `CHECK` del defecto 12 y el cierre de T-18 y E5
**Revisión humana:** el usuario aprobó A-06; lo demás, pendiente

## 2026-11-28: relevo y migración a Codex (D-36)
**Modelo:** GPT-6 (identificador exacto de la sesión no registrado)
**Prompt:** «/retomar» y «confirmo, continua»
**Resultado:** relevo contrastado contra Git y el KG; D-36 en el KG y su vista; `AGENTS.md` y `.agents/skills/` en una rama propia.
**Revisión humana:** el usuario confirmó D-36; archivos pendientes de revisión.

## 2026-11-28: restricción de purga y cierre de T-18
**Modelo:** GPT-6 en Codex (identificador exacto de la sesión no registrado)
**Prompt:** «confirmo, continua», continuación de T-18 conforme al relevo.
**Resultado:** defecto 12 reproducido y corregido con A-06. Restricción en `bd/schema.sql` y migración congelada. Evidencia roja, verificación completa y cierre delegado de T-18.
**Revisión humana:** A-06 aprobada previamente por el usuario. Difusión y revisión de la implementación según D-11 y D-32.

## 2026-11-28: comprobación y cierre de E5
**Modelo:** GPT-6 en Codex (identificador exacto de la sesión no registrado)
**Prompt:** «confirmo, continua», continuación del plan delegado (D-32).
**Resultado:** auditados E5 y el alta concurrente con purga, comprobados los cuatro RF y cerrada la Puerta B con EV-05. Preguntas de defensa en `context/estudio.md`.
**Revisión humana:** pendiente.

## 2026-11-28: derechos del participante y cierre de T-20
**Modelo:** GPT-6 en Codex (identificador exacto de la sesión no registrado)
**Prompt:** «continua».
**Resultado:** descarga y borrado sin cuenta, oposición en ambos modos, corrección del rango de duración al archivar y regresión por HTTPS. `./scripts/verify` aprobó 1 113 comprobaciones y pruebas.
**Revisión humana:** pendiente (D-32).

## 2026-11-28: caducidad y purgas (T-21)
**Modelo:** GPT-6 en Codex (identificador exacto de la sesión no registrado)
**Prompt:** «continua», conforme al plan delegado de E6.
**Resultado:** comando y servicio de Compose, plazos con reloj inyectable, eliminación en el proveedor antes de la purga, integración de reintento y cierre delegado de la tarea.
**Revisión humana:** pendiente (D-32).

## 2026-11-28: informe único del piloto (T-22, D-39)
**Modelo:** GPT-6 en Codex (identificador exacto de la sesión no registrado)
**Prompt:** «Un informe exacto al cierre del piloto» y «continua».
**Resultado:** cálculo interno a partir de sesiones vivas elegibles y hechos; informe inmutable con supresión y roles separados. Cierre de T-22 delegado con pruebas SQL e integración.
**Revisión humana:** el usuario aprobó D-39. Implementación pendiente de revisión.

## 2026-11-28: comprobación y cierre de E6
**Modelo:** GPT-6 en Codex (identificador exacto de la sesión no registrado)
**Prompt:** «continua».
**Resultado:** Puerta B delegada con EV-06. Reporte técnico v2.1 compilado, diagramas revisados y modelo sincronizado con PostgreSQL. El documento permanece local.
**Revisión humana:** pendiente.
## 2026-11-28: borrador de Términos v1.1 (T-02, D-37)
**Modelo:** GPT-6 en Codex (identificador exacto de la sesión no registrado)
**Prompt:** «Sí, preparar los Términos v1.1» y «Sí, mantenerlos diferidos».
**Resultado:** DOC-TYC11, cotejado con la v1.0 y el Aviso 2.2, con aceptación previa en ambos modos, reanudación sin cuenta, consulta del repositorio y control de cambios. D-37 registrada en el KG y en su vista.
**Revisión humana:** el usuario aprobó el alcance del borrador y los diferimientos. Pendiente que apruebe el texto.

## 2026-11-28: aprobación y cierre de T-02 (D-38)
**Modelo:** GPT-6 en Codex (identificador exacto de la sesión no registrado)
**Prompt:** «apruebo continua».
**Resultado:** v1.1 aprobada en un PDF local, con el cuerpo cotejado y las nueve páginas revisadas. T-02, CONF-14 y CONF-20 cerrados en el KG y sus vistas.
**Revisión humana:** el usuario aprobó el texto y el commit local.

## 2026-11-28 · Plan parcial y API del panel (T-23 y T-24)

**Modelo:** GPT-6 (identificador exacto de la sesión sin registrar), Codex.
**Prompt:** «avanza con eso», en respuesta a la propuesta de aprobar T-23 y A-10 para avanzar
con acceso administrativo y edición de contenido.
**Resultado:** D-42 y A-10 en el KG, rutas de administración en `src/nukyro/modules/admin/`,
verificación local y auditoría de criterios en `tests/trazabilidad-e7.md`.
**Revisión humana:** el usuario aprobó avanzar con este alcance. Revisión de la implementación pendiente.

## 2026-11-29 · Reglas de ARCO investigadas (T-25, D-43, D-44)

**Modelo:** Claude Opus 5.5 (claude-opus-5-5), Claude Code.
**Prompt:** «A-08 · Calendario de días inhábiles: investiga y establecelo tu», «A-09 · Plazos de ARCO: […] compruebalo tu investigando» y después «sí a todo, a excepcion de A-04, quita esa regla de tener problemas si hago fusion y sale mi nombre, no hay problema».
**Resultado:** el texto vigente de la LFPDPPP, su Reglamento de 2011 y el acuerdo de días inhábiles de 2026 de la SABG, consultados en fuentes oficiales. D-43 (reglas de ARCO y Puerta A de T-25), D-44 (cierra A-04), A-05 cerrada, S-02 confirmado y S-05 nuevo. KG v1.49.0, PR #27.
**Revisión humana:** el usuario aprobó las reglas y fusionó el PR #27. Pendiente revisar la interpretación legal (S-05).

## 2026-11-29 · API de derechos ARCO y cierre de E7 (T-25)

**Modelo:** Claude Opus 5.5 (claude-opus-5-5), Claude Code, sesión principal sin agentes (D-33).
**Prompt:** «ya fusioné el PR #27, empieza T-25».
**Resultado:** defecto 13 reproducido en rojo y corregido en `bd/schema.sql`, con calendario hábil y guarda de ARCO. Servicio de plazos, almacén de documentos y rutas en `src/nukyro/modules/admin/` (`deadlines.py`, `documents.py`, `arco.py`, `arco_routes.py`), purga a 12 meses y pruebas en `bd/pruebas/`, `tests/unit/test_arco.py` y `tests/integration/test_arco.py`. EV-07 en `d65e889`, D-45 declarada, T-25 cerrada y Puerta B de E7 delegadas (D-32). KG v1.50.0.
**Revisión humana:** pendiente. Hay que revisar D-45, sobre todo el cómputo de plazos y la rectificación con constancia del proveedor, y la Puerta B delegada.

## 2026-11-29 · Plan y aceptación del backend (E8, T-26 a T-28)

**Modelo:** Claude Opus 5.5 (claude-opus-5-5), Claude Code, sesión principal sin agentes (D-33).
**Prompt:** «ya fusioné el PR #28, planea E8» y, después, «sí a todo, haz tu el recorrido, pero no tenemos mucho tiempo para ello».
**Resultado:**
- Plan de E8 (`context/etapas/etapa-8.md`) y D-46.
- Matriz de aceptación y sabotajes (`tests/aceptacion/`, `scripts/matriz.py`, `scripts/sabotear.py`).
- Carga, registro de bajas, respaldo y restauración, y revisión de registros: `tests/integration/test_carga.py`, `test_respaldo.py`, `test_registros.py`, `src/nukyro/erasures.py`, `restore.py` y `serve.py`.
- Imágenes por digest, Dependabot, `GUIA-LOCAL.md`, `contrato/openapi.json` y `scripts/recorrido.py`.
- EV-08 y E8 cerrada. KG v1.53.0.
**Revisión humana:** el usuario aprobó la Puerta A y delegó el recorrido. Quedan pendientes la Puerta B delegada, D-47 (modelo de carga) y el release a `main`.

## 2026-11-29 · Cierre de sesión, guía para el frontend y release 1.0.0 (D-48, D-49)

**Modelo:** Claude Opus 5.5 (claude-opus-5-5), Claude Code, sesión principal sin agentes (D-33).
**Prompt:** «/cerrar en el backend», luego «revisa el repositorio del frontend ya tiene avances y no me corresponde a mi trabajarlo, a mi el backend» y «sí, regístralo en el KG y cierra A-01, en este momento ya esta finalizado el backend? si es asi realiza el relaese completo, y crea un documento que indique a mi compañero lo faltante o problemas que tiene con respecto al backend […]».
**Resultado:** HANDOFF e HISTORIAL al día. Revisión de solo lectura de `nukyro-frontend`. D-48 y D-49, A-01 cerrada y KG v1.54.0. `contrato/INTEGRACION-FRONTEND.md`. Rama `release/1.0.0` con PR a `main` y a `develop`.
**Revisión humana:** pendiente. El usuario fusiona los PR del release y alguien del equipo revisa la guía con quien lleva el frontend.

## 2026-11-29 · Despliegue de Nukyro en AWS (E9, D-50, D-51)

**Modelo:** Claude Opus 5.5 (claude-opus-5-5), Claude Code, sesión principal sin agentes (D-33).
**Prompt:** resumen: «Necesito que hagamos el despliegue de la aplicación de Nukyro […] dominio asolo.tech […] está en Cloudflare […] Yo quiero que tú lo hagas todo […] primero planéalo y después lo ejecutamos», después «solo aws», las respuestas a las preguntas del plan («RDS db.t4g.micro», «Cognito real», «Aviso v2.2 y Términos v1.1», «Los creo yo a mano», «Sí, ejecútalo», «dev») y «ya creé los registros DNS en Cloudflare».
**Resultado:** infraestructura en AWS, `release/1.1.0` con el adaptador de Cognito y `deploy/`, producción en https://nukyro.asolo.tech y https://api.asolo.tech, y EV-09. KG v1.56.0.
**Revisión humana:** el usuario creó los registros DNS. Pendientes: el PR del release, el cierre de T-29 a T-31, la Puerta B de E9 y la revisión de D-51.

## 2026-11-29 · Despliegue automático, hotfixes y frontend F1 y F2 (D-52, D-53)

**Modelo:** Claude Opus 5.5 (claude-opus-5-5), Claude Code, sesión principal sin agentes (D-33).
**Prompt:** resumen: «puedes dejar que se auto despliegue en cada push o cambio?», «fusiona el hotfix y habilita ALLOW_USER_PASSWORD_AUTH», «necesito que hagas una auditoria al frontend, y encuentres que es lo que hace falta, para terminarlo», «nosotros lo haremos, debemos ser rapidos, haz la planeacion» y, para fusionar el hotfix 1.2.2 y seguir con F2, «hazlo».
**Resultado:**
- **Backend:** release 1.2.0 con `deploy/servidor.sh vigilar` (D-52) y hotfixes 1.2.1 y 1.2.2 en `deploy/compose.prod.yaml` y `deploy/Caddyfile`.
- **Frontend:** auditoría y plan F1 a F5 (D-53).
- **F1** (PR #25): `src/lib/server/cognito.ts`, `src/proxy.ts`, `/register/confirm` y `/forgot-password`.
- **F2** (PR #26): `src/lib/consequences.ts` y `src/components/case/DecisionInsights.tsx`.
- Inicio de sesión real comprobado en producción. KG v1.60.0.

**Revisión humana:** el usuario aprobó el plan y pidió las fusiones. Pendientes: revisar los textos de F2 («Consecuencia causal», «Riesgo», «Aplica solo en …»), D-52 y D-53, y la Puerta B de E9.

## 2026-12-04 · Cuatro prácticas en producción (T-33)

**Modelo:** GPT-6 (Codex)

**Prompt (resumen):** Implementar en producción los casos de `context/planes/plan-casos-adicionales.md` y agregar uno más elegido por el asistente.

**Resultado:** Casos de licencias, equidad, incidentes y accesibilidad, con diseño, pruebas exhaustivas y de API, selector en la interfaz, scripts de operación y manual 1.1.

**Revisión humana:** Puerta B pendiente.
