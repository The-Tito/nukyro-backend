# Nukyro · Operación en producción (AWS)

Para quien opera el despliegue. Arquitectura y decisiones: `context/etapas/etapa-9.md`, D-50 y D-51.

## 1. Qué hay en AWS

Todo está en `us-east-1` y lleva la etiqueta `Project=nukyro`.

| Recurso | Nombre o id | Notas |
|---|---|---|
| EC2 `t4g.small` | `nukyro-prod`, `i-0457924f973b2cead` | Amazon Linux 2023 arm64, IP elástica `44.211.114.30`. Sin SSH: se entra por SSM. |
| RDS PostgreSQL 16 | `nukyro-prod` (`db.t4g.micro`) | Privada; solo el grupo `nukyro-app` llega al 5432. TLS obligatorio. Protección contra borrado activada. |
| Cognito | pool `us-east-1_Nl7Rt5Wvb`, cliente `1b2dff4a3bdm9sj34ug2k91n00` | Correo como usuario, `nickname` obligatorio y token de 60 min. Grupo `admins` para el panel. |
| IAM | rol y perfil `nukyro-app` | SSM, `AdminGetUser` y `AdminDeleteUser` del pool, el secreto maestro de RDS y el bucket de respaldos. |
| S3 | `nukyro-prod-backups-469332593110` | Privado y cifrado. `respaldos/` caduca a los 7 días; `config/` guarda `documents.json`. |
| Grupos de seguridad | `nukyro-app` (80 y 443) y `nukyro-db` (5432 desde la app) | |

DNS en Cloudflare: registros A `nukyro` y `api` hacia `44.211.114.30`, en modo «DNS only». Caddy obtiene y
renueva los certificados de Let's Encrypt.

En el servidor, `/opt/nukyro/` contiene:
- `backend/` y `frontend/`: los clones de los dos repositorios.
- `.env`: secretos, con permiso 600. Nunca se copia a git.
- `documents.json`: el Aviso v2.2 y los Términos v1.1. Tiene datos personales y no va a git (D-09).
- `rds-ca.pem`: el certificado de RDS.

## 2. Operación diaria

Todo se hace desde el equipo del operador, con la CLI de AWS:

```bash
deploy/desplegar estado                      # contenedores y salud por HTTPS
deploy/desplegar actualizar main dev         # backend en main, frontend en dev: construye, migra y levanta
deploy/desplegar actualizar v1.1.0 dev       # o una etiqueta del backend
deploy/desplegar tareas                      # caducidad y purgas, si hay que correrlas a mano
deploy/desplegar respaldo                    # respaldo a S3 fuera de horario
uv run --frozen python deploy/comprobar.py   # 15 comprobaciones contra producción (crea y borra usuarios de prueba)
```

`cron` corre solo las tareas a las 09:00 UTC y el respaldo a las 10:00 UTC (`deploy/nukyro.cron`).

**Despliegue automático (D-52):** cada 2 minutos, `servidor.sh vigilar` compara `main` del backend y `dev`
del frontend con lo desplegado y, si alguno cambió, construye y levanta. Lo que pasa en cada caso:
- **Tiempo:** un push queda en producción en unos 2 a 10 minutos, según lo que haya que construir.
- **Encimarse:** no hay dos despliegues a la vez; si hay uno manual en curso, espera.
- **Un commit que no compila:** el sitio sigue con la versión anterior y ese par de commits no se
  reintenta. El siguiente push vuelve a intentarlo. Para reintentar el mismo:
  `deploy/desplegar actualizar main dev`.
- **Registro:** `/var/log/nukyro-despliegue.log`, en el servidor.

Para pausarlo, comentar la línea `vigilar` de `/etc/cron.d/nukyro` en el servidor. Se restaura en el
siguiente despliegue.

### Publicar las prácticas

Comprueba que la versión de `dev` con el selector ya atiende tráfico y entra a Becas con un único caso publicado. Después ejecuta:

```bash
deploy/desplegar respaldo
PYTHONPATH=src uv run --frozen python deploy/publicar_practicas.py
PYTHONPATH=src uv run --frozen python deploy/publicar_practicas.py --publicar
uv run --frozen python deploy/comprobar.py
```

La primera carga conserva borradores validados. La segunda verifica que el contenido coincida con los archivos y publica los borradores uno por uno. Si alguno ya está publicado con el mismo contenido, la operación sigue con los pendientes. El verificador recorre Becas y llega a la primera decisión de cada práctica con cuenta y sin cuenta. Quienes participen en el piloto deben empezar por Becas (RN-18, D-54).

## 3. Revertir

- **Código:** `deploy/desplegar actualizar <etiqueta-anterior> <commit-anterior-del-frontend>`.
- **Base:** RDS guarda un día de restauración a un punto en el tiempo, y S3 guarda 7 días de respaldos
  lógicos. Para restaurar un respaldo de S3, en una sesión de SSM:
  1. `aws s3 cp s3://nukyro-prod-backups-469332593110/respaldos/<archivo> /tmp/r.dump`
  2. `pg_restore` con el rol owner sobre una base nueva.
  3. `docker compose ... run --rm api python -m nukyro.cli replay-erasures`, para que no vuelva nadie que se
     dio de baja (A-12).
  4. La retención.

  El registro de bajas vive en el volumen `erasure_ledger` de la EC2, fuera de los respaldos.

## 4. Entrar al servidor

```bash
aws ssm start-session --target i-0457924f973b2cead     # requiere el plugin de Session Manager
sudo -i; cd /opt/nukyro/backend
docker compose -f deploy/compose.prod.yaml --env-file /opt/nukyro/.env logs --tail 100 api
```

## 5. Primer despliegue (como se hizo)

1. Crear Cognito, RDS, la EC2 (con el `user-data` que instala Docker, Compose, buildx y swap), IAM, S3 y la
   IP elástica.
2. Clonar el backend en `/opt/nukyro/backend` con un comando de SSM. Después,
   `deploy/desplegar preparar <pool> <cliente> <host-rds> <arn-del-secreto-rds>` clona el frontend y genera
   `.env`.
3. Copiar `documents.json` a `s3://…/config/` y de ahí a `/opt/nukyro/documents.json`, con permiso 640.
4. `deploy/desplegar iniciar-base`: crea los roles en RDS (`deploy/rds-init.sql`).
5. `deploy/desplegar actualizar <rama> dev`.

## 6. Costo y apagado

Cuesta unos 1 USD/día: EC2, RDS, IP pública y discos. Se descuenta del crédito del plan gratuito, que la
cuenta comparte con otros proyectos. Si el crédito se acaba, AWS puede cerrar la cuenta.

Para pausar sin perder datos:
- `aws ec2 stop-instances --instance-ids i-0457924f973b2cead`
- `aws rds stop-db-instance --db-instance-identifier nukyro-prod`. RDS vuelve a arrancar sola a los 7 días.

Para borrar todo:
1. Quitar la protección contra borrado de RDS.
2. Borrar RDS (con o sin instantánea final), la EC2, la IP elástica, el bucket, el pool de Cognito (también
   con protección contra borrado), el rol, los grupos de seguridad y los grupos de subredes y de parámetros.
3. Quitar los dos registros de Cloudflare.

## 7. Qué no cubre

- Alta disponibilidad: una EC2 y RDS en una zona.
- Correos propios (CONF-18): Cognito usa su correo por omisión, con límite diario.
- Monitoreo y alertas: solo los registros de Docker.
- El panel de administración no tiene interfaz. Se usa la API con un token del grupo `admins`.
