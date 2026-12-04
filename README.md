<div align="center">

# Nukyro · Backend

**API, motor de simulación y base de datos del simulador educativo para la toma de decisiones éticas
en el desarrollo de software**

[![CI](https://github.com/The-Tito/nukyro-backend/actions/workflows/ci.yml/badge.svg)](https://github.com/The-Tito/nukyro-backend/actions/workflows/ci.yml)
[![Versión](https://img.shields.io/badge/versión-1.2.2-4737FF)](https://github.com/The-Tito/nukyro-backend/releases)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.165-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![AWS](https://img.shields.io/badge/AWS-EC2_·_RDS_·_Cognito-232F3E?logo=amazonwebservices&logoColor=white)](deploy/GUIA-PRODUCCION.md)

[Sitio en producción](https://nukyro.asolo.tech) ·
[API](https://api.asolo.tech/api/v1/health) ·
[Interfaz web](https://github.com/lsprz2773/nukyro-frontend) ·
[Contrato OpenAPI](contrato/openapi.json)

</div>

## Contenido

1. [Descripción](#descripción)
2. [Principios del producto](#principios-del-producto)
3. [Arquitectura](#arquitectura)
4. [Módulos](#módulos)
5. [Modelo de datos](#modelo-de-datos)
6. [Seguridad y privacidad](#seguridad-y-privacidad)
7. [Instalación y ejecución](#instalación-y-ejecución)
8. [API](#api)
9. [Pruebas y calidad](#pruebas-y-calidad)
10. [Despliegue](#despliegue)
11. [Estructura del proyecto](#estructura-del-proyecto)
12. [Decisiones de arquitectura](#decisiones-de-arquitectura)
13. [Convenciones de trabajo](#convenciones-de-trabajo)
14. [Estado y licencia](#estado-y-licencia)

## Descripción

**Nukyro** es un simulador educativo en el que la persona participante recorre un caso realista del
desarrollo de software, decide, justifica sin texto libre y ve las consecuencias que el escenario
define. Antes y después responde evaluaciones que miden lo que aprendió.

Este repositorio contiene la **API**, el **motor de simulación**, la **base de datos** y el **contexto
del proyecto** (grafo de conocimiento, decisiones y bitácora). La interfaz vive en
[`nukyro-frontend`](https://github.com/lsprz2773/nukyro-frontend), donde también hay
[capturas de pantalla](https://github.com/lsprz2773/nukyro-frontend#capturas-de-pantalla) del recorrido.

## Principios del producto

Estas reglas no son preferencias: el servidor rechaza lo que no las cumple.

| Principio | Qué significa |
|---|---|
| **El servidor decide las consecuencias** | El cliente solo muestra los desenlaces, eventos y puntajes que calcula la API |
| **No se califica la moralidad de nadie** | El producto evalúa comprensión, no personas, y no usa IA generativa |
| **Justificaciones sin texto libre** | Se eligen razones de una lista; la participación es solo para mayores de 18 años |
| **Ningún código ético se presenta como ley** | Cada referencia lleva su categoría (ética, profesional, normativa o legal), y una ley siempre va limitada a su jurisdicción |
| **Privacidad por diseño** | Se puede participar sin cuenta, con una cookie anónima; los registros no guardan datos personales, y los derechos ARCO tienen plazos y purgas programadas |

## Arquitectura

```mermaid
flowchart LR
    B[Navegador] -->|HTTPS| P[Caddy]
    P --> W[Next.js · BFF]
    P -->|/api/v1/*| A[FastAPI]
    W --> A
    W --> C[Amazon Cognito]
    A --> D[(PostgreSQL 16)]
    A --> C
```

| Pieza | Tecnología |
|---|---|
| API | Python 3.12, FastAPI, SQLAlchemy 2, Alembic y psycopg 3 |
| Base de datos | PostgreSQL 16, con roles separados para API, administración, tareas y analítica |
| Identidad | Amazon Cognito en producción; emisor OIDC simulado en local |
| Motor de simulación | `src/nukyro/engine/`: escenarios versionados, condiciones y validación |
| Proxy | Caddy, con TLS automático y anti-CSRF por `Origin` y `X-Nukyro-Request` |
| Infraestructura | AWS: EC2 con Docker Compose, RDS privada con TLS, S3 para respaldos y SSM sin SSH |

## Módulos

Código en `src/nukyro/modules/`:

| Módulo | Responsabilidad |
|---|---|
| `entry` | Entrada sin cuenta y aceptación del Aviso de Privacidad, los Términos y la mayoría de edad |
| `account` | Cuenta vinculada al proveedor de identidad y preferencias opcionales |
| `simulation` | Sesiones, decisiones con razones y avance por el escenario |
| `assessment` | Pretest, postest, transferencia y comprensión causal |
| `summary` | Resumen final: puntajes, consecuencias (causales o de riesgo) y referencias |
| `survey` | Encuesta de utilidad, voluntaria |
| `rights` | Descarga de datos, oposición al uso estadístico y borrado |
| `publishing` | Publicación de escenarios versionados |
| `admin` | Panel de escenarios y solicitudes ARCO con calendario hábil |

## Modelo de datos

La base tiene **35 tablas en cinco dominios**. Las escrituras críticas entre dominios ocurren en una
sola transacción.

<p align="center">
  <img src="bd/diagramas/der-0-general.png" alt="Vista general del modelo de datos: contenido y administración, identidad, simulación, estadísticas anónimas y bitácora del panel" width="820">
</p>

El esquema está en [`bd/schema.sql`](bd/schema.sql), el modelo explicado en
[`bd/modelo-datos.md`](bd/modelo-datos.md) y los diagramas de cada dominio en
[`bd/diagramas/`](bd/diagramas/).

## Seguridad y privacidad

- **Mismo origen y anti-CSRF:** toda escritura exige `Origin` válido y la cabecera `X-Nukyro-Request`.
- **Participante anónimo:** cookie `__Host-nukyro_participant`, sin cuenta ni datos de contacto.
- **Roles de base separados:** la API, las tareas, la administración y la analítica tienen permisos
  mínimos distintos.
- **Estadísticas anónimas desde el diseño:** la analítica solo ve datos sin identidad.
- **Derechos ARCO:** descarga, oposición y borrado, con plazos en días hábiles y purgas programadas.
- **Sin secretos en git:** `pre-commit` con gitleaks y un escáner propio de datos personales. Los
  secretos de producción viven solo en el servidor y en un bucket privado.

## Instalación y ejecución

**Requisitos:** Docker con Compose v2, [uv](https://docs.astral.sh/uv/) y Python 3.12.

```bash
pre-commit install                     # una vez por clon
./scripts/verify                       # regresión completa desde una base vacía (~6 min)
```

`verify` revisa el grafo de conocimiento, el esquema congelado, el contrato OpenAPI y el lint. Luego
corre las pruebas SQL, unitarias, de integración y de caja negra por HTTPS, y comprueba la matriz de
aceptación (87 requisitos funcionales, cada uno con su prueba). Termina con `== verify OK`.

Entorno para usarlo a mano:

```bash
scripts/gen-env .env                   # secretos locales aleatorios; .env no entra a git
docker compose -f compose.yaml -f compose.test.yaml up -d --build --wait proxy
docker compose port proxy 443          # salud en https://localhost:<puerto>/api/v1/health
```

La guía completa, con la operación, el respaldo y el recorrido guiado, está en
[`GUIA-LOCAL.md`](GUIA-LOCAL.md).

## API

| Recurso | Descripción |
|---|---|
| [`contrato/openapi.json`](contrato/openapi.json) | Contrato de la API; `verify` comprueba que coincide con el código |
| [`contrato/INTEGRACION-FRONTEND.md`](contrato/INTEGRACION-FRONTEND.md) | Guía para la interfaz: mismo origen sin CORS, anti-CSRF, cookie del participante y mapa de vistas a rutas |
| `GET /api/v1/health` | Estado del servicio |

## Pruebas y calidad

| Qué | Dónde |
|---|---|
| Base de datos: restricciones, disparadores y permisos | `bd/pruebas/` |
| Unitarias e integración, incluidas la carga, el respaldo y los registros | `tests/unit/` y `tests/integration/` |
| Caja negra por HTTPS | `tests/blackbox/` |
| Aceptación por requisito | `tests/aceptacion/matriz.json` y `scripts/matriz.py` |
| Sabotajes: la regresión debe detectarlos | `scripts/sabotear.py` |
| Secretos y datos personales | `pre-commit`, con gitleaks y un escáner propio |

Última corrida de referencia (EV-09): `verify` OK con 359 pruebas SQL, 295 unitarias, 785 de
integración y 91 de caja negra, y `deploy/comprobar.py` con 15 de 15 comprobaciones contra
producción. La integración continua ([`ci.yml`](.github/workflows/ci.yml)) corre `verify` en cada PR.

## Despliegue

Producción en AWS (`us-east-1`). Cada 2 minutos, `deploy/servidor.sh vigilar` compara `main` de este
repositorio y `dev` de la interfaz con lo desplegado. Si algo cambió, construye, migra y levanta. Si la
construcción falla, el sitio sigue con la versión anterior.

```bash
deploy/desplegar estado                # contenedores y salud, por SSM
python3 deploy/comprobar.py            # 15 comprobaciones contra producción
```

La operación, los costos y cómo apagar o borrar todo están en
[`deploy/GUIA-PRODUCCION.md`](deploy/GUIA-PRODUCCION.md).

## Estructura del proyecto

```
src/nukyro/     API, motor de simulación, identidad, retención y CLI de tareas
bd/             esquema SQL, modelo de datos, diagramas y pruebas de la base
migrations/     migraciones de Alembic
tests/          unitarias, integración, caja negra y aceptación
contrato/       OpenAPI y guía de integración
deploy/         Compose de producción, Caddy, scripts del servidor y guía
demo/           escenario de demostración (caso de becas) y documentos de ejemplo
context/        grafo de conocimiento, decisiones, ADR, plan y bitácora
ia/             registro del uso de IA en el desarrollo
```

## Decisiones de arquitectura

| ADR | Decisión |
|---|---|
| [ADR-001](context/adr/ADR-001-contenido-versionado-hibrido.md) | Contenido del escenario versionado, híbrido y con claves estables |
| [ADR-002](context/adr/ADR-002-participante-raiz-identidad.md) | El participante como raíz de identidad, con o sin cuenta |
| [ADR-003](context/adr/ADR-003-decisiones-idempotentes-trazabilidad.md) | Registro idempotente de decisiones y trazabilidad causal |
| [ADR-004](context/adr/ADR-004-estadisticas-anonimas.md) | Estadísticas anónimas desde el diseño |
| [ADR-005](context/adr/ADR-005-postgresql-fastapi.md) | PostgreSQL 16 en Amazon RDS con backend FastAPI |
| [ADR-006](context/adr/ADR-006-repositorio-publico-seudonimizado.md) | Repositorio público con contexto seudonimizado |
| [ADR-007](context/adr/ADR-007-copia-anonima-al-cerrar.md) | Copia anónima solo al borrar o bloquear |
| [ADR-008](context/adr/ADR-008-estructura-seguridad-api.md) | Estructura y seguridad de la API |
| [ADR-009](context/adr/ADR-009-especificacion-motor.md) | Especificación del motor de simulación |

## Convenciones de trabajo

- **Fuente de verdad:** [`context/proyecto/kg.json`](context/proyecto/kg.json), el grafo de
  conocimiento del proyecto. Las decisiones (`D-xx`) y los ADR se registran ahí.
- **Git:** Gitflow, con `main` (versiones etiquetadas), `develop`, `feature/*`, `release/*` y
  `hotfix/*`. Todo cambio entra por PR.
- **Commits:** Conventional Commits en español, por ejemplo
  `fix(despliegue): da a la interfaz la configuración de Cognito (D-53)`.
- **Uso de IA:** documentado en [`ia/registro-prompts.md`](ia/registro-prompts.md).

## Estado y licencia

Versión **1.2.2**: el backend está completo y desplegado. Las versiones están en
[Releases](https://github.com/The-Tito/nukyro-backend/releases).

Proyecto académico de la asignatura de Ética. Este repositorio no declara una licencia de uso.
