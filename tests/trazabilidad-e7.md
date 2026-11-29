# E7 · Administración y ARCO

## T-23 y T-24

Verificación local por HTTPS con PostgreSQL 16 y el emisor de identidad simulado (D-15).
El comando `./scripts/verify` prepara una base vacía, migra y ejecuta las suites completas.

| RF | Caso positivo | Caso negativo | Evidencia |
|---|---|---|---|
| RF-081 | El grupo `admins` obtiene su identificador estable en `GET /me`. | Cada ruta rechaza cookie y token de participante. `GET /me` rechaza un administrador inactivo y un token vencido. Las escrituras requieren las cabeceras de origen. | [Integración del panel](integration/test_admin.py), [matriz de rutas](acceso.py) e [inventario unitario](unit/test_inventario_rutas.py). |
| RF-082 | Un solo documento crea o reemplaza un borrador conservando su id. La exportación permite volver a importar el documento, incluidos los campos opcionales. | Un campo desconocido, una referencia inexistente o un cambio de clave del escenario fallan. El contenido previo se conserva. Una versión publicada o retirada responde 409 al editarla. | [Integración del panel](integration/test_admin.py). |
| RF-083 | Un escenario creado por API llega a `completed` en la API de participantes. La segunda publicación retira la primera y solo las sesiones nuevas usan la segunda. | Publicar sin pre-test válido falla. Editar o borrar una versión publicada falla. | [Caja negra](blackbox/test_admin.py), [integración del panel](integration/test_admin.py) y [publicación](integration/test_publishing.py). |
| RF-084 | La copia conserva el contenido y registra la versión de origen. Retirar conserva la versión y borrar elimina únicamente el borrador. | Dos copias concurrentes dejan un solo borrador. Una versión retirada rechaza edición y borrado. | [Integración del panel](integration/test_admin.py) y [caja negra](blackbox/test_admin.py). |
| RF-087 | Las acciones del panel de contenido registran el id del administrador y de la entidad que corresponda. La purga conserva la fila que aún no cumple 90 días. | La bitácora guarda acciones y entidades cerradas, con detalle vacío. Un reemplazo fallido revierte sus cambios y el intento queda en el registro técnico. | [Integración del panel](integration/test_admin.py), [retención](integration/test_retention.py) y permisos SQL. Las acciones de ARCO, en T-25. |

## T-25

Mismo entorno local. Las pruebas `D13-*` de `bd/pruebas/pruebas-defectos.sql` se corrieron primero en rojo contra
`d619b6b` ([evidencia](../bd/pruebas/evidencia-rojo.md)). Las fechas de plazo se preparan en la base para probar el
último día sin esperar semanas; la API nunca se salta la guarda.

| RF | Caso positivo | Caso negativo | Evidencia |
|---|---|---|---|
| RF-069 | Una solicitud de una cuenta se acepta tras verificar la identidad con los datos de la cuenta o con su documento, y se ejecuta. | Sin verificación no se acepta (409 `identity_not_verified`) ni se ejecuta; verificar con documento sin haberlo recibido falla; una solicitud sin cuenta no se registra (422 y SQL D13-29). Negar por identidad no acreditada no exige verificarla. | [Integración de ARCO](integration/test_arco.py) y SQL D13-01 a D13-08. |
| RF-085 | El alta calcula 20 días hábiles con el calendario de la SABG; el requerimiento fija 10 días y reinicia los 20 al responder; cada plazo se amplía una vez por un periodo igual. Los seis derechos se ejecutan el último día de su plazo y dejan su efecto. | Un día después el plazo aparece vencido y ya no se amplía; una segunda ampliación, un segundo requerimiento, un requerimiento fuera de 5 días, una solicitud «no presentada» antes de tiempo, un salto de estado y dos aceptaciones simultáneas fallan o dejan una sola. Un derecho sin su efecto no se marca como ejecutado. | [Unitarias de plazos](unit/test_arco.py), [integración de ARCO](integration/test_arco.py) y SQL D13-06 a D13-28. |
| RF-086 | El documento PDF, JPG o PNG se guarda con permisos privados y se borra al cerrar por ejecución, negativa o desistimiento. | Otro tipo, una firma falsa o más de 5 MB se rechazan; un segundo documento da 409; cerrar con el archivo ya borrado no falla; la base no permite cerrar con clave. | [Unitarias](unit/test_arco.py), [integración](integration/test_arco.py) y SQL T15. |
| RF-087 | Cada acción de ARCO deja una fila con el administrador, la acción y el id de la solicitud. | La bitácora no guarda el correo ni la descripción: el detalle queda vacío. | [Integración de ARCO](integration/test_arco.py). |

RET-07: la purga borra la solicitud cerrada al cumplir 12 meses, conserva la que le falta un microsegundo y la
abierta, y repetirla no borra más ([integración](integration/test_arco.py), SQL D13-34 y D13-35).

**No probado:** Cognito real (la rectificación exige que el administrador confirme el cambio en el proveedor) y S3
(el almacén es local, D-15). Tampoco se probaron los efectos legales de los plazos ni el calendario de diciembre de
2026 en adelante, que aún no tiene acuerdo publicado.

## Formato del documento

`POST /api/v1/admin/scenarios` y `PUT /api/v1/admin/scenario-versions/{version_id}` reciben el documento del
importador como cuerpo JSON. Las respuestas de creación, lectura, copia y reemplazo incluyen el documento en
`spec`. El documento exportado incluye los valores por defecto, mantiene el orden de las colecciones con
posición y ordena por clave las colecciones sin posición. La clave del escenario identifica el recurso.
