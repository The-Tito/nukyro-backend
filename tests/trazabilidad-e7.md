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
| RF-087 | Las acciones del panel de contenido registran el id del administrador y de la entidad que corresponda. La purga conserva la fila que aún no cumple 90 días. | La bitácora guarda acciones y entidades cerradas, con detalle vacío. Un reemplazo fallido revierte sus cambios y el intento queda en el registro técnico. | [Integración del panel](integration/test_admin.py), [retención](integration/test_retention.py) y permisos SQL. T-25 cubrirá las acciones de ARCO. |

RF-069, RF-085 y RF-086 se comprueban con T-25, junto con la parte de RF-087 que corresponde a ARCO.

## Formato del documento

`POST /api/v1/admin/scenarios` y `PUT /api/v1/admin/scenario-versions/{version_id}` reciben el documento del
importador como cuerpo JSON. Las respuestas de creación, lectura, copia y reemplazo incluyen el documento en
`spec`. El documento exportado incluye los valores por defecto, mantiene el orden de las colecciones con
posición y ordena por clave las colecciones sin posición. La clave del escenario identifica el recurso.
