# Nukyro · Guía del backend local

Backend del simulador educativo Nukyro: FastAPI, PostgreSQL 16 y un emisor de identidad simulado, todo
en Docker local (D-15). Esta guía arranca el entorno desde un clon limpio, lo comprueba y explica cómo
operarlo. No cubre AWS, Cognito real ni la interfaz.

## 1. Requisitos

- Docker con Compose v2, en marcha (`open -a Docker` en macOS).
- [uv](https://docs.astral.sh/uv/) para las pruebas del anfitrión, y `python3` 3.12.
- Unos 4 GB libres para imágenes y volúmenes.

## 2. Comprobar todo con un comando

```bash
./scripts/verify
```

Levanta un proyecto de Compose propio desde una base vacía y lo borra al terminar. Ejecuta:
1. Revisa el KG, el SQL congelado, el contrato OpenAPI y el lint.
2. Migra la base y corre las pruebas SQL, unitarias, de integración (incluidas la carga, el respaldo y
   los registros) y de caja negra por HTTPS.
3. Comprueba la matriz de aceptación (`tests/aceptacion/matriz.json`).

Resultado esperado: `== verify OK`, el commit, los conteos de pruebas y el estado de los 87 RF. Tarda unos
6 minutos.

## 3. Entorno para usarlo a mano

```bash
scripts/gen-env .env                       # secretos locales aleatorios; .env no entra a git
docker compose -f compose.yaml -f compose.test.yaml up -d --build --wait proxy
docker compose port proxy 443              # puerto HTTPS en 127.0.0.1
```

- Salud: `https://localhost:<puerto>/api/v1/health`. La CA de Caddy está en
  `proxy:/data/caddy/pki/authorities/local/root.crt`.
- La siembra de DEMO-BECAS corre sola. Repetirla es seguro: no duplica.
  - Si falla, la API no arranca, porque espera a que la siembra termine bien.
  - Para ver el motivo: `docker compose logs seed`.
  - Corregido el problema, se repite con `docker compose up -d --wait proxy`.
- Recorrido guiado de la experiencia y la administración: `uv run --frozen python scripts/recorrido.py`.
- Tareas programadas (caducidad, purgas, bitácora, ARCO y registro de bajas):
  `docker compose run --rm jobs`.
- Para bajar el entorno y borrar sus datos: `docker compose -f compose.yaml -f compose.test.yaml down -v`.

## 4. Respaldo y restauración (RNF-14, A-12)

```bash
scripts/respaldo respaldo.dump             # pg_dump en formato propio con el rol owner (permiso 600)
scripts/restaurar respaldo.dump            # restaura sobre la base en uso
scripts/restaurar respaldo.dump otra_base  # o en una base aparte, para revisarla
```

Restaurar hace cuatro cosas:
1. Detiene la API, si el destino es la base en uso.
2. Recrea la base desde el respaldo.
3. Vuelve a aplicar el **registro de bajas**. Ahí se anotan, fuera del respaldo, el borrado anónimo, la
   oposición y las cancelaciones, oposiciones, limitaciones y revocaciones de ARCO, con solo el uuid, el
   tipo y la fecha.
4. Corre la retención.

Así, nadie que se dio de baja después del respaldo vuelve. El registro se conserva 7 días, lo mismo que el
respaldo más antiguo. Si se guardan respaldos más viejos, hay que alargar esa retención
(`src/nukyro/erasures.py`). Los respaldos contienen datos personales: se guardan con acceso restringido y
nunca en el repositorio.

## 5. Operación

- **Procesos:** la API corre `WEB_CONCURRENCY` procesos (10 por omisión, `NUKYRO_API_WORKERS`), con
  `src/nukyro/serve.py`. Cada proceso usa hasta 8 conexiones por rol, y la base local admite 200.
- **Carga:** P5 cumple un P95 menor de 200 ms con 150 usuarios que piensan entre 0,5 y 1,5 s por
  decisión (`tests/integration/test_carga.py`). Para medir sin pausa, que es un dato y no un criterio:
  `NUKYRO_CARGA_PAUSA=0`.
- **Registros:** solo método, ruta y estado. Una prueba revisa que no haya correos, tokens, cookies ni
  textos (RNF-15).
- **Contrato:** `contrato/openapi.json`. La API no publica `/docs` (ADR-008). Si cambian las rutas, se
  regenera con `uv run --frozen python scripts/openapi.py`.
- **Sabotajes:** `python3 scripts/sabotear.py` rompe a propósito cinco reglas: idempotencia, filtro de
  dueño, oposición, umbral y bloqueo de publicación. Cada sabotaje debe hacer fallar `verify`. Tarda unos
  6 minutos por sabotaje.

## 6. Dependencias (RNF-16, A-13)

- **Responsable:** el usuario del proyecto.
- **Frecuencia:** revisión mensual de los PR de Dependabot (`.github/dependabot.yml`) sobre `develop`, para
  uv, Docker, Compose y GitHub Actions. Las alertas de seguridad críticas se atienden en 72 horas.
- **Procedimiento por cada actualización:**
  1. La rama del PR pasa `./scripts/verify` en la CI.
  2. Si cambia una imagen, el digest queda fijado en el Dockerfile o en Compose.
  3. Si cambia una dependencia de Python, cambia `uv.lock`, y `uv sync --frozen` debe funcionar.
  4. El usuario revisa y fusiona en GitHub (D-41).
- Las imágenes están fijadas por digest. Para cambiar una a mano:
  `docker buildx imagetools inspect <imagen>:<etiqueta>`.

## 7. Qué no está probado

AWS (RDS, S3) y Cognito real se simulan en local (D-15). La interfaz y el panel gráfico dependen del
frontend, que lleva otro integrante (D-48; ver `contrato/INTEGRACION-FRONTEND.md`). Los efectos legales de los plazos de ARCO son una interpretación declarada (D-45, S-05).
