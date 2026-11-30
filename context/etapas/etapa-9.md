# Etapa 9 · Despliegue en AWS: análisis y plan

> Estado: aprobado el 2026-11-29 (D-50). Tareas: T-29, T-30, T-31. Decisiones: D-50, D-51. Cambio de alcance: CA-04.

## Objetivo

Nukyro en producción en AWS, con dos subdominios de `asolo.tech`:
- `nukyro.asolo.tech` sirve la interfaz y, en el mismo origen, la API en `/api/*`.
- `api.asolo.tech` sirve solo la API.

Las cuentas son de Amazon Cognito y la base es RDS PostgreSQL 16 (DEC-STACK). Los textos legales son los
vigentes: Aviso v2.2 y Términos v1.1.

No incluye:
- La conexión del frontend con la API, que hace otro integrante (D-48).
- Correos propios (CONF-18) ni el banner de cookies (CONF-19).
- Alta disponibilidad: una sola EC2 y RDS en una sola zona.

## Reafirmación

| Pregunta | Evidencia | Resultado |
|---|---|---|
| ¿Sigue funcionando lo anterior? | `./scripts/verify` en `6df06f7` (v1.0.0) | Sí: sql=359, unit=288, integration=785, blackbox=91 |
| ¿El objetivo sigue siendo el del KG? | CA-01 dejó AWS fuera solo para el plan del backend local (D-15) | El usuario lo retoma (CA-04, D-50) |
| ¿Lo construido coincide con lo decidido? | La API no tiene CORS y exige el mismo origen (ADR-008) | Caddy sirve interfaz y API en el mismo origen |
| ¿Cuánto falta de verdad? | No hay adaptador de Cognito para borrar identidades; RDS no da superusuario | T-30 |
| ¿Qué aprendimos que cambie el plan? | La cuenta está en el plan gratuito: limita los respaldos de RDS a 1 día | Respaldo lógico propio a S3, 7 días (D-51) |

## Dictamen

Con ajuste: respaldos de RDS de 1 día más un respaldo lógico a S3, y 2 procesos de API por el límite de
conexiones de `db.t4g.micro`.

## Análisis

- **Cómputo:** una EC2 `t4g.small` (2 GB más 2 GB de swap) con Docker Compose: Caddy, la API, la interfaz y
  las tareas. Se administra por SSM, sin SSH. Es la opción más barata que mantiene el mismo origen sin
  cambiar la API. App Runner no está disponible en el plan gratuito.
- **Base:** RDS `db.t4g.micro` (decidido por el usuario, D-50), privada y con TLS obligatorio (`verify-full`).
  Los roles se crean con `deploy/rds-init.sql`, porque el maestro de RDS no es superusuario.
- **Identidad:** pool de Cognito `nukyro-prod`, con correo como nombre de usuario, `nickname` obligatorio y
  token de identidad de 60 minutos (D-35). `CognitoIdentityProvider` usa `AdminGetUser` y `AdminDeleteUser`
  con el rol de la instancia. El emisor simulado no se publica.
- **Documentos:** `/opt/nukyro/documents.json` con el Aviso v2.2 y los Términos v1.1. Vive solo en el servidor
  y en el bucket privado, porque contiene datos personales de los responsables (D-09).
- **DNS:** el usuario crea dos registros A en Cloudflare en modo «DNS only». Caddy obtiene los certificados
  de Let's Encrypt.
- **Riesgo de costo:** unos 1 USD/día del crédito del plan gratuito, que se comparte con otros proyectos. Si
  el crédito se acaba, AWS puede cerrar la cuenta.

## Criterios por RF

| RF | Caso positivo | Caso negativo | Prueba |
|---|---|---|---|
| RF-062, RF-073 | Entrada anónima con las tres casillas y cookie `__Host-` por HTTPS | Sin casilla de edad responde 422; sin `X-Nukyro-Request` responde 403 | Recorrido contra producción (T-31) |
| RF-074 a RF-077 | Cuenta con token real de Cognito; `/account/login` y vinculación | Token de otro emisor responde 401 | Recorrido con un usuario de prueba de Cognito (T-31) |
| RF-078 a RF-080 | La purga borra la identidad en Cognito | Si Cognito falla, la purga no avanza | `tests/unit/test_cognito_provider.py` |
| Regresión | `verify` igual que en v1.0.0 | | `./scripts/verify` (T-30) |

## Contrato y esquema

Sin cambios en la API ni en el esquema. Se agregan `boto3`, `deploy/` y el proveedor de Cognito.

## Riesgos

| Riesgo | Mitigación |
|---|---|
| Se acaba el crédito del plan gratuito | Avisado al usuario; `deploy/GUIA-PRODUCCION.md` explica cómo apagar todo |
| La EC2 se queda sin memoria al construir Next.js | 2 GB de swap; si no alcanza, construir la imagen fuera |
| Datos personales en git | `documents.json` y `.env` solo en el servidor; escaneos antes del push |
| Restaurar devuelve a quien se dio de baja | El registro de bajas vive en la EC2 y se vuelve a aplicar al restaurar (A-12) |

## Plan breve

1. T-29: Cognito, RDS, EC2, IAM, S3 y la IP elástica. Hecho el 2026-11-29.
2. T-30: adaptador de Cognito, `deploy/`, regresión y `release/1.1.0`.
3. DNS del usuario, despliegue, migración y siembra.
4. T-31: recorrido contra producción, HTTPS, que el emisor no esté expuesto y que la base sea privada;
   respaldo a S3; guía de operación.

## Puerta A

Aprobada por el usuario el 2026-11-29 (D-50): «Sí, ejecútalo». Con RDS, Cognito real, los documentos
vigentes, el DNS a mano y la rama `dev` del frontend.

## Puerta B

Pendiente: requiere la evidencia de T-31.
