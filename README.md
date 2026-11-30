# Nukyro · Backend

[![CI](https://github.com/The-Tito/nukyro-backend/actions/workflows/ci.yml/badge.svg)](https://github.com/The-Tito/nukyro-backend/actions/workflows/ci.yml)

Backend de **Nukyro**, un simulador educativo para practicar la toma de decisiones éticas en el
desarrollo de software. La persona participante recorre un caso, decide y justifica sin texto libre, y
ve las consecuencias que el escenario define. Antes y después responde evaluaciones que miden lo que
aprendió.

En producción: https://nukyro.asolo.tech (interfaz y API en el mismo origen) y https://api.asolo.tech.
La interfaz vive en [`nukyro-frontend`](https://github.com/lsprz2773/nukyro-frontend).

## Principios del producto

Estas reglas no son preferencias: el servidor rechaza lo que no las cumple.

- **El servidor decide las consecuencias.** El cliente solo muestra los desenlaces, eventos y
  puntajes que calcula la API.
- **No se califica la moralidad de nadie** y el producto no usa IA generativa.
- **Justificaciones sin texto libre.** Se eligen razones de una lista y la participación es solo para
  mayores de 18 años.
- **Ningún código ético se presenta como ley.** Cada referencia lleva su categoría (ética,
  profesional, normativa o legal), y una ley siempre va limitada a su jurisdicción.
- **Privacidad por diseño.** Se puede participar sin cuenta, con una cookie anónima. Los registros no
  guardan datos personales, y los derechos ARCO tienen plazos y purgas programadas.

## Arquitectura

```
Navegador ──HTTPS──► Caddy ──► Next.js (BFF) ──► FastAPI ──► PostgreSQL 16
                       └── /api/v1/* ──────────────┘   │
                                                  Amazon Cognito (cuentas)
```

| Pieza | Tecnología |
|---|---|
| API | Python 3.12, FastAPI, SQLAlchemy 2, Alembic y psycopg 3 |
| Base de datos | PostgreSQL 16, con roles separados para API, administración, tareas y analítica |
| Identidad | Amazon Cognito en producción; emisor OIDC simulado en local |
| Motor de simulación | `src/nukyro/engine/`: escenarios versionados, condiciones y validación |
| Proxy | Caddy, con TLS automático y anti-CSRF por `Origin` y `X-Nukyro-Request` |
| Despliegue | AWS: EC2 con Docker Compose, RDS privada con TLS, S3 para respaldos y SSM sin SSH |

### Módulos (`src/nukyro/modules/`)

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

## Inicio rápido

Requisitos: Docker con Compose v2, [uv](https://docs.astral.sh/uv/) y Python 3.12.

```bash
pre-commit install                     # una vez por clon
./scripts/verify                       # regresión completa desde una base vacía (~6 min)
```

`verify` revisa el KG, el esquema congelado, el contrato OpenAPI y el lint. Luego corre las pruebas
SQL, unitarias, de integración y de caja negra por HTTPS, y comprueba la matriz de aceptación (87
requisitos funcionales, cada uno con su prueba). Termina con `== verify OK`.

Entorno para usarlo a mano:

```bash
scripts/gen-env .env                   # secretos locales aleatorios; .env no entra a git
docker compose -f compose.yaml -f compose.test.yaml up -d --build --wait proxy
docker compose port proxy 443          # salud en https://localhost:<puerto>/api/v1/health
```

La guía completa, con la operación, el respaldo y el recorrido guiado, está en
[`GUIA-LOCAL.md`](GUIA-LOCAL.md).

## API

- Contrato: [`contrato/openapi.json`](contrato/openapi.json). `verify` comprueba que coincide con el código.
- Guía para la interfaz: [`contrato/INTEGRACION-FRONTEND.md`](contrato/INTEGRACION-FRONTEND.md). Cubre
  el mismo origen sin CORS, el anti-CSRF, la cookie `__Host-nukyro_participant` y el mapa de vistas a rutas.

## Pruebas y calidad

| Qué | Dónde |
|---|---|
| Base de datos: restricciones, disparadores y permisos | `bd/pruebas/` |
| Unitarias e integración | `tests/unit/` y `tests/integration/`, incluidas la carga, el respaldo y los registros |
| Caja negra por HTTPS | `tests/blackbox/` |
| Aceptación por requisito | `tests/aceptacion/matriz.json` y `scripts/matriz.py` |
| Sabotajes: la regresión debe detectarlos | `scripts/sabotear.py` |
| Secretos y datos personales | `pre-commit`, con gitleaks y un escáner propio |

La integración continua (`.github/workflows/ci.yml`) corre `verify` en cada PR.

## Despliegue

Producción en AWS (`us-east-1`). Cada 2 minutos, `deploy/servidor.sh vigilar` compara `main` de este
repo y `dev` del frontend con lo desplegado. Si cambió algo, construye, migra y levanta. Si la
construcción falla, el sitio sigue con la versión anterior.

```bash
deploy/desplegar estado                # contenedores y salud, por SSM
python3 deploy/comprobar.py            # 15 comprobaciones contra producción
```

La operación, los costos y cómo apagar o borrar todo están en
[`deploy/GUIA-PRODUCCION.md`](deploy/GUIA-PRODUCCION.md). Los secretos y los datos de los responsables
viven solo en el servidor y en un bucket privado, nunca en git.

## Estructura

```
src/nukyro/     API, motor de simulación, identidad, retención y CLI de tareas
bd/             esquema SQL, modelo de datos y pruebas de la base
migrations/     migraciones de Alembic
tests/          unitarias, integración, caja negra y aceptación
contrato/       OpenAPI y guía de integración
deploy/         Compose de producción, Caddy, scripts del servidor y guía
demo/           escenario de demostración (caso de becas) y documentos de ejemplo
context/        grafo de conocimiento, decisiones, ADR, plan y bitácora
ia/             registro del uso de IA en el desarrollo
```

## Cómo se trabaja

- **Fuente de verdad:** [`context/proyecto/kg.json`](context/proyecto/kg.json), el grafo de
  conocimiento del proyecto. Las decisiones (`D-xx`) y las de arquitectura
  ([`context/adr/`](context/adr/)) se registran ahí.
- **Git:** Gitflow, con `main` (versiones etiquetadas), `develop`, `feature/*`, `release/*` y
  `hotfix/*`. Todo cambio entra por PR.
- **Commits:** Conventional Commits en español, por ejemplo
  `fix(despliegue): da a la interfaz la configuración de Cognito (D-53)`.
- **Uso de IA:** queda documentado en [`ia/registro-prompts.md`](ia/registro-prompts.md).

## Estado

Versión **1.2.2**. El backend está completo y desplegado. Las versiones están en
[Releases](https://github.com/The-Tito/nukyro-backend/releases).

Proyecto académico de la materia de Ética. Este repositorio no declara una licencia de uso.
