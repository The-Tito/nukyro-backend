# Nukyro · Guía para conectar el frontend con el backend 1.0.0

Para quien desarrolla `nukyro-frontend`. Dice qué ofrece el backend, cómo conectarlo desde Next.js, qué
partes del frontend actual chocan con el backend y en qué orden avanzar. Revisado contra la rama `dev` del
frontend (PR #13, `6df04c5`) y el backend `v1.0.0`.

- Contrato completo: [`contrato/openapi.json`](openapi.json). La API no publica `/docs`: este archivo
  es la referencia.
- Levantar el backend en local: [`GUIA-LOCAL.md`](../GUIA-LOCAL.md). Producción: §8.
- Dudas o cambios en el backend: con quien lleva el backend. El backend no modifica tu repositorio.

## 1. Estado

El backend está terminado en local (Docker, emisor de identidad simulado, sin AWS). Cubre los 87 RF de
su alcance con pruebas ejecutadas. El frontend en `dev` tiene las 15 vistas con datos fijos y **ninguna
llamada a la API**. Lo que falta es la conexión: los `TODO(backend)` ya marcan los lugares.

## 2. Reglas del backend que la interfaz debe respetar

No son preferencias de estilo: el servidor rechaza las peticiones que no las cumplen, o son reglas del
proyecto.

| Regla | Qué implica en la interfaz |
|---|---|
| **El servidor decide las consecuencias.** | El cliente no calcula desenlaces, eventos, puntajes ni resultados. Solo muestra lo que devuelve la API. |
| **Sin texto libre del participante.** | Las justificaciones son casillas (`reason_keys`). No hay campos de texto para el participante. |
| **Tres casillas antes de cualquier sesión (RF-073).** | 18 años o más, Aviso de Privacidad y Términos y Condiciones, cada una con la versión que se acepta. Aplica con y sin cuenta. |
| **Sin calificar la moralidad.** | Los textos de retroalimentación no dicen «bien» o «mal» sobre la persona. Usa los que manda el servidor. |
| **Ningún código ético se presenta como ley.** | Las referencias llegan con su categoría (`ethical`, `professional`, `normative`, `legal`). Muestra la categoría tal cual. |
| **Sin datos personales en los registros.** | No envíes correos ni tokens en la URL ni en parámetros de consulta. |

## 3. Cómo se conecta el navegador

### 3.1 Misma origen, sin CORS

La API **no tiene CORS**. Está pensada para servirse en el mismo origen que la interfaz (`/api/v1/...`).
Además:

- **Anti-CSRF.** Toda petición que no sea `GET` o `HEAD` debe llevar dos cabeceras. Sin ellas responde
  `403 forbidden`:
  - `Origin` igual a `NUKYRO_ORIGIN`. El navegador la pone solo, así que debe coincidir el origen de tu
    página.
  - `X-Nukyro-Request: 1`. Ponla tú en el cliente HTTP.
- **Cookie anónima.** `__Host-nukyro_participant` con `Secure`, `HttpOnly`, `SameSite=Lax`, `Path=/` y
  30 días renovables. Es `HttpOnly`: el JavaScript no la lee ni la necesita. Usa `credentials:
  "same-origin"` (lo que hace `fetch` por omisión) y sirve la página por **HTTPS**, porque `Secure` y el
  prefijo `__Host-` lo exigen.
- **Sin caché.** Todas las respuestas traen `Cache-Control: no-store`. En Next.js, las llamadas desde el
  servidor deben ir con `cache: "no-store"`. Lo más simple es llamar a la API desde componentes cliente.

### 3.2 Configuración local recomendada (no probada)

> Esta configuración no se ha probado contra el frontend. Si falla, avisa: la alternativa es que el proxy
> del backend (Caddy) sirva también Next.js, y ese cambio va en el backend.

1. Levanta el backend: `scripts/gen-env .env` y luego
   `NUKYRO_ORIGIN=https://localhost:3000 docker compose -f compose.yaml -f compose.test.yaml up -d --build --wait proxy`.
   La API queda en `https://localhost:8443`.
2. Copia la CA local de Caddy, que Node necesita para confiar en el certificado del proxy:
   `docker compose cp proxy:/data/caddy/pki/authorities/local/root.crt ./caddy-root.crt`. No la subas a git.
3. En `next.config.ts`, reescribe la API al proxy para que el navegador la vea en tu mismo origen:

   ```ts
   async rewrites() {
     return [{ source: "/api/v1/:path*", destination: "https://localhost:8443/api/v1/:path*" }];
   }
   ```

4. Arranca Next.js por HTTPS y con la CA:
   `NODE_EXTRA_CA_CERTS=./caddy-root.crt next dev --experimental-https`.
5. Comprueba la salud en `https://localhost:3000/api/v1/health`. Luego haz una escritura, por ejemplo
   `POST /api/v1/participants`, y confirma que no responde `403`. Si responde `403`, el `Origin` que llega
   a la API no coincide con `NUKYRO_ORIGIN`.

### 3.3 Errores

Todas las respuestas de error tienen la misma forma:
`{"error": {"code": "<código>", "message": "<texto genérico>"}}`. Decide con `code`, nunca con `message`.

| Estado | `code` | Qué hacer |
|---|---|---|
| 401 | `unauthorized` | No hay cookie ni token, o no sirven. Llevar a la entrada o al login. |
| 403 | `forbidden` | Faltan `Origin` o `X-Nukyro-Request`, o el token no es de administrador. |
| 403 | `account_blocked` | La cuenta está bloqueada o en baja. Mostrar un aviso y no reintentar. |
| 403 | `email_not_verified` | El proveedor no ha verificado el correo. |
| 409 | `documents_required` | La cuenta existe, pero aún no acepta los documentos: llevar a las tres casillas. |
| 422 | `validation_error` / `http_error` | Entrada inválida, o un paso fuera de orden (por ejemplo, decidir en un nodo que no es el actual). Volver a leer la sesión con `GET /sessions/{id}`. |
| 500 | `internal_error` | Mostrar el estado de error y permitir reintentar. |

## 4. Identidad: con cuenta y sin cuenta

### Sin cuenta (participante anónimo)

1. `GET /api/v1/entry` devuelve el responsable (`privacy_notice`), los documentos vigentes (`documents`,
   cada uno con `type` y `version`) y los escenarios publicados (`scenarios`).
2. `POST /api/v1/participants` con
   `{"age_confirmed": true, "privacy_notice_version": "<version>", "terms_version": "<version>"}`.
   Las versiones salen de `entry.documents`, no se escriben a mano. Responde `201` y deja la cookie; `200`
   si ya existía.
3. A partir de ahí, la cookie identifica al participante en todas las rutas.

### Con cuenta

El backend **no recibe correo ni contraseña**. Recibe un **token de identidad** del proveedor (Amazon
Cognito en producción) en `Authorization: Bearer <id_token>`. El registro, el inicio de sesión, la
verificación del correo y la recuperación de contraseña son del proveedor, no del backend.

1. El frontend obtiene el `id_token` del proveedor.
   - **En local:** el emisor simulado da uno con
     `POST http://127.0.0.1:<puerto>/token` y el cuerpo `{"email": "...", "nickname": "..."}`. El puerto sale
     de `docker compose -f compose.yaml -f compose.test.yaml port issuer 8080`. Esto es solo para desarrollo.
   - El token dura una hora como máximo y debe tener menos de una hora de emitido. Cuando venza, hay que
     pedir otro.
2. `POST /api/v1/account/login` con `{"newsletter_opt_in": false, "surveys_opt_in": false}` (opcional).
   Devuelve `nickname`, `has_participant` y `linked`. Si había una cookie anónima, su progreso se vincula a
   la cuenta (`linked: true`) y la cookie se borra.
3. Si `has_participant` es `false`: las mismas tres casillas, con `POST /api/v1/participants` y el token.
4. `GET /api/v1/account` devuelve `nickname`, `email` y las preferencias, para el menú de usuario.
5. Con cuenta, **toda** petición lleva `Authorization`. El token manda sobre la cookie, y un token inválido
   da `401`: no se cae de vuelta a la cookie.

> Cognito real queda fuera del backend 1.0.0 (solo local). Conviene dejar la obtención del token en un solo
> módulo, para cambiar el emisor simulado por Cognito sin tocar las vistas.

## 5. Mapa de vistas a rutas

`{id}` es el `id` de la sesión. `kind` es `pretest`, `posttest`, `transfer` o `causal`.

| Vista del frontend | Rutas | Notas |
|---|---|---|
| Bienvenida (`/`) | `GET /entry`, `GET /sessions` | `GET /sessions` devuelve `401` si es la primera vez. Si hay una sesión en curso, se ofrece retomarla. |
| Registro y login | Proveedor de identidad, `POST /account/login`, `GET /account` | Ver §4. |
| Instrucciones y Aviso | `GET /entry`, `POST /participants` | El texto del Aviso y las versiones salen de `entry`. |
| Inicio del caso | `POST /sessions` con `{"scenario_key": "...", "self_reported_first": true}` | `scenario_key` sale de `entry.scenarios`. Responde `201` con la sesión. |
| Pre-test | `GET /sessions/{id}/assessments/pretest`, `PUT .../answers/{question_key}` con `{"option_key": "..."}`, `POST .../submit` | Cada respuesta se guarda al elegirla (sirve para retomar). Se envía una vez. |
| Simulador | `GET /sessions/{id}`, `POST /sessions/{id}/advance` con `{"from_node_key": "..."}`, `POST /sessions/{id}/decisions` con `{"node_key", "option_key", "reason_keys"}` | `current_node.type` dice qué mostrar: `intro`, `info`, `decision`, `event` u `outcome`. Las opciones y justificaciones vienen en `options` y `reasons`. Repetir la misma decisión devuelve `replayed: true` y no la duplica. |
| Resultado y recorrido | `GET /sessions/{id}`, `GET /sessions/{id}/summary` | El desenlace es el nodo `outcome` al que llegó el servidor. `events` lista los eventos ocurridos. |
| Post-test y transferencia | `.../assessments/posttest` y `.../assessments/transfer` | Igual que el pre-test. |
| Comprensión causal | `.../assessments/causal` | **No hay vista en el frontend** (ver §6). |
| Resumen | `GET /sessions/{id}/summary` | `decisions`, `consequences` (con `causes`), `justifications`, `pretest_score`, `posttest_score`, `difference` y `results`. |
| Encuesta | `GET /sessions/{id}/survey`, `POST /sessions/{id}/survey` | `available` y `can_skip` controlan si se muestra. `usefulness` es obligatoria; las demás van de 1 a 5 y son opcionales. Omitirla es no enviarla. |
| Mis datos | `GET /participants/me/data`, `DELETE /participants/me/data`, `PUT /participants/me/statistics-opposition` | Descarga, borrado y oposición a estadísticas del participante anónimo. |

Orden de una sesión completa, el mismo que comprueba `scripts/recorrido.py`:
entrada → aceptación → sesión → pre-test → avance desde `intro` → decisiones hasta `outcome` → post-test →
transferencia → causal → resumen → encuesta.

El panel de administración (`/api/v1/admin/...`) exige un token del grupo `admins`. Sus rutas están en el
contrato, y su interfaz no está en el frontend actual.

## 6. Problemas encontrados en el frontend actual

Por orden de importancia. Las rutas de archivo son de la rama `dev`.

1. **Login y registro con correo y contraseña contra la app**
   (`src/features/access/useLoginForm.ts`, `useRegisterForm.ts`, `validation.ts`). El backend no recibe
   contraseñas. Esos formularios deben hablar con el proveedor de identidad (Cognito, o el emisor
   simulado en local) y luego llamar a `POST /account/login` con el token. «¿Olvidaste tu contraseña?» es
   del proveedor.
2. **Una sola casilla, la del Aviso** (`RegisterView.tsx`, `noticeRead`). Se necesitan tres: 18 años o más,
   Aviso y Términos, con su versión. Deben aparecer antes de la primera sesión **también sin cuenta**
   (en Instrucciones, por ejemplo), porque el participante anónimo pasa por `POST /participants`. Sin la
   casilla de edad, la API responde `422`.
3. **Campo de reflexión libre** (`src/features/case/JourneyView.tsx`, dos `textarea`, «Escribe tu reflexión
   (opcional)»). Las reglas del proyecto no permiten texto libre del participante, y la API no tiene dónde
   guardarlo. Hay que quitar el campo o, si es solo para que la persona piense, dejarlo sin enviarlo ni
   guardarlo. Esto último requiere confirmarlo con el equipo.
4. **Desenlace, recorrido y resumen fijos en el cliente** (`case/content.ts`, `OutcomeView.tsx`,
   `summary/content.ts`). Deben salir de `GET /sessions/{id}` y `/summary`. El cliente no debe deducir el
   desenlace a partir de las opciones.
5. **Contenido de ejemplo en las evaluaciones** (`pretest/content.ts`, `posttest/content.ts`,
   `transfer/content.ts`). Las preguntas y opciones reales vienen de `GET .../assessments/{kind}`, con
   `selected_option_key` para retomar.
6. **Falta la evaluación de comprensión causal** (`kind = causal`). El backend la espera después de la
   transferencia y la usa en el resumen. Hace falta una vista, que puede reutilizar la de transferencia.
7. **«Descartar la sesión anterior»** (`welcome/NewSessionDialog.tsx`). El backend no tiene una ruta para
   descartar sesiones: «Continuar» debe iniciar una sesión nueva con `POST /sessions`, sin borrar la
   anterior. Si se necesita otra cosa, se pide como cambio al backend.
8. **Aviso de privacidad de prototipo** (`instructions/content.ts`, `NoticeDetail.tsx`). El texto y la
   versión salen de `GET /entry`. En local son documentos de demostración (`DEMO-1`).
9. **Cerrar sesión** (`UserMenu.tsx`, `MobileMenu.tsx`). Con cuenta, basta con olvidar el token. Sin cuenta
   no hay «cerrar sesión», solo el borrado de datos (`DELETE /participants/me/data`).
10. **Preferencia de animación en el perfil** (`src/lib/motion.ts`). El backend no la guarda. Puede quedarse
    en el navegador.
11. **Estado de Nukyo** (varios `NukyoAvatar` y `NukyoTip`). Es presentación: puede derivarse de
    `current_node.type` y del estado de la sesión. No hay un campo específico en la API.

**Pendientes del proyecto que tocan a la interfaz:**
- **CONF-19, banner de cookies.** El Aviso lo menciona y ningún RF lo pide. Lo decide quien lleva la
  interfaz, con el equipo.
- **CONF-18, correos.** Fuera del backend 1.0.0; se resuelve antes del piloto.

## 7. Orden sugerido para terminar la conexión

1. **Cliente HTTP único** (`src/lib/api.ts`): base `/api/v1`, `X-Nukyro-Request: 1` en las escrituras,
   `Authorization` cuando haya token, `cache: "no-store"` y conversión de `{"error": {"code"}}` a un tipo.
   Generar los tipos desde `openapi.json`, por ejemplo con `openapi-typescript`, que sería una dependencia
   de desarrollo de tu repo.
2. **Configuración local** de §3.2 y comprobación con `GET /health` y una escritura.
3. **Entrada anónima:** `/entry`, las tres casillas y `POST /participants`, y retomar con `GET /sessions`.
4. **Simulador:** `POST /sessions`, `advance` y `decisions`, con las vistas guiadas por `current_node.type`.
   Quitar el desenlace fijo.
5. **Evaluaciones:** pretest, posttest, transfer y causal, con guardado por respuesta y `submit`.
6. **Resumen y encuesta.**
7. **Cuenta:** el token del emisor simulado, `/account/login`, la vinculación del progreso y el menú.
8. **Mis datos:** descarga, borrado y oposición.
9. **Prueba de punta a punta** (Playwright) del mismo recorrido que `scripts/recorrido.py`, contra el
   backend en Docker.

Se puede considerar terminado cuando una persona sin cuenta y otra con cuenta completan DEMO-BECAS desde
la interfaz y el resumen coincide con lo que da el backend (por ejemplo, el desenlace `OUT_SOLID` del
recorrido de referencia en `demo/recorridos-esperados.md`), sin datos fijos en el cliente.

## 8. Producción (AWS)

Desde el backend 1.1.0 (E9), Nukyro corre en AWS:

| Qué | Valor |
|---|---|
| Interfaz | `https://nukyro.asolo.tech`, construida desde la rama `dev` de `nukyro-frontend` |
| API en el mismo origen | `https://nukyro.asolo.tech/api/v1/...`: **es la que debe usar el navegador** |
| API sola | `https://api.asolo.tech/api/v1/...`, para pruebas desde la terminal o scripts |
| Cognito, pool | `us-east-1_Nl7Rt5Wvb` (región `us-east-1`) |
| Cognito, cliente web | `1b2dff4a3bdm9sj34ug2k91n00` (público, sin secreto, flujo SRP) |

Qué cambia frente a local:
- **BFF:** en producción, el proxy manda solo `/api/v1/*` a la API. Todo lo demás, incluidas las rutas
  propias del BFF (`/api/session`, `/api/notice`, `/api/my-data`), va a Next.js. El contenedor de la
  interfaz recibe `BACKEND_URL=http://api:8000` (red interna), `NUKYRO_ORIGIN=https://nukyro.asolo.tech`,
  `MOCK_BACKEND=false` e `IDENTITY_PROVIDER=cognito`. Si el BFF necesita otra variable, hay que agregarla
  en `deploy/compose.prod.yaml` del backend.
- **Cuentas con Cognito real.** El registro, el inicio de sesión, la verificación del correo y la
  recuperación de contraseña se hacen contra el pool, por ejemplo con `aws-amplify` (Auth) o
  `amazon-cognito-identity-js` y el flujo SRP. Al registrarse se envían `email` y `nickname`, que es
  obligatorio. El backend recibe el **ID token** (no el access token) en `Authorization: Bearer`. El token
  dura 60 minutos: se renueva con el refresh token.
- **No hay emisor simulado.** Las cuentas de prueba se crean registrándose en la interfaz o con la CLI de AWS.
- **Documentos legales:** `GET /api/v1/entry` devuelve el Aviso v2.2 y los Términos v1.1 vigentes, con sus
  versiones (`2.2` y `1.1`). Son las que se envían en `POST /participants`.
- **Para publicar cambios:** basta con subir a `dev`. El servidor lo detecta y despliega solo en unos 2 a 10
  minutos (D-52). Si el build falla, producción sigue con la versión anterior; avisa a quien opera el backend. En producción, `/playground` y `/design-system` quedan
  desactivados (`NUKYO_PLAYGROUND_ENABLED=false`, `NUKYRO_PREVIEW_ENABLED=false`).
