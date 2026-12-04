# Para defender

Preguntas probables por tarea o etapa, con respuesta que cita las decisiones (D-xx, ADR-xxx).

## T-01 · Adopción de la metodología

**¿Por qué el KG no tiene los nombres del equipo si es la única fuente de verdad?**
El repositorio es público (D-08) y lo publicado no se retira del todo. El KG conserva roles y relaciones con seudónimos; la identidad se consulta en los originales, que son solo locales (D-09, ADR-006).

**¿Seudonimizar es lo mismo que anonimizar?**
No. Con la universidad, la asignatura, la cuenta de GitHub o los documentos se puede volver a identificar a una persona. Se reduce la exposición, no se elimina (ADR-006).

**¿Cómo se sabe que un documento no cambió si no está en git?**
Para el archivo principal de cada documento, el KG guarda su sha256 y el validador lo compara donde existe docs/. Las copias, plantillas y fuentes LaTeX solo se comprueban por existencia. En un clon sin esa carpeta no lo comprueba y lo avisa (D-13, Regla 2).

## E2 · Base ejecutable y entrada

**¿Por qué una tabla sin identificadores puede no ser anónima?**
PostgreSQL guarda en cada fila la transacción que la escribió (`xmin`). Con el diseño viejo, un JOIN por `xmin` decía
quién eligió cada opción. Por eso los hechos se copian solo al cerrar y se reescriben en orden aleatorio (ADR-007).

**¿Por qué la primera sesión la decide la base y no la API?**
Dos inicios simultáneos veían «no hay sesión previa» y los dos quedaban como primera. El trigger bloquea la fila del
participante: el segundo espera y ya ve la sesión del primero (RN-18).

**¿Qué impide que otra página haga peticiones a nombre del participante?**
La cookie `__Host-` con SameSite y, en toda escritura, Origin exacto más una cabecera que otro origen no puede
enviar sin permiso. La excepción de los GET está declarada en ADR-008.

## E3 · Motor de simulación

**¿Por qué un reintento se busca antes de validar el nodo actual?**
Si la respuesta se pierde, la sesión ya avanzó. Validar primero el nodo rechazaría un reintento legítimo. Se devuelve
la decisión confirmada, aunque el reintento traiga otra alternativa (RN-14, defecto 1).

**¿Cómo sabe el sistema qué decisiones causaron un evento sin inventar causas?**
Guarda cada efecto con su valor anterior y nuevo. Una condición verdadera solo atribuye las decisiones que cambiaron
esa variable; una rama falsa o un efecto recortado sin cambio no cuentan (ADR-009).

**¿Cómo puede un examen correcto medir mal?**
Si la correcta es siempre la más larga o la misma clave, se aprueba sin saber. Por eso el orden cambia por sesión y
una prueba derrota una lista cerrada de estrategias ciegas. Eso no valida la calidad pedagógica: la revisa una persona.

## E4 · Experiencia educativa

**¿Por qué el resumen espera a que terminen las evaluaciones?**
Muestra causas y retroalimentación, o sea las respuestas de la causal. Antes daría 409 (defecto 11). Por lo mismo la
puntuación no sale al enviar cada evaluación.

**¿Cómo se sabe que alguien respondió la encuesta sin saber qué respondió?**
La sesión solo guarda un indicador. La respuesta entra por una función que reescribe la tabla completa en orden
aleatorio. El límite: si una sola persona respondió, su fila es evidente (ADR-007).

## E5 · Identidad y aislamiento

**¿Qué pasa si un token válido al empezar una petición vence antes de crear la cuenta?**
Al insertar una cuenta, la API verifica el mismo token dentro de la transacción. Si venció durante la espera,
devuelve 401 y revierte el alta. El plazo mínimo de A-06 cubre la vigencia de un token anterior al bloqueo (D-35).

**¿Cómo se decide qué sesión queda como primera al vincular?**
La base bloquea la cuenta y los participantes, traslada el progreso y recalcula la primera sesión de cada
escenario por fecha e id. Repetir la vinculación encuentra el secreto anterior invalidado (RF-076, RF-077).

**¿Cómo detecta la suite una ruta nueva sin un caso de acceso ajeno?**
Compara las rutas que FastAPI registra con el inventario. La integración usa ese inventario para probar las
peticiones del dueño y de otra persona, y verifica el rechazo de escrituras de origen ajeno (T-19).

## T-20 · Derechos del participante

**¿Cómo acredita su titularidad quien usa Nukyro sin cuenta?**
El servidor busca la huella del secreto de reanudación recibido en la cookie. La descarga y el borrado se limitan al participante que acredita esa cookie (RF-078).

**¿Qué ocurre cuando una persona se opone y después borra sus datos?**
La oposición se guarda en el participante. El borrado respeta ese estado y suprime la copia de nuevos hechos (RF-079, D-20).

**¿Por qué purgar una cuenta bloqueada solo borra?**
El bloqueo ya decidió si correspondía conservar una copia anónima. Purgar elimina los datos bloqueados cuando vence el plazo (RF-070, D-20).

## T-21 · Caducidad y purgas

**¿Por qué el trabajo comprueba de nuevo el plazo bajo bloqueo?**
Una solicitud puede renovar la actividad entre el listado y el bloqueo de una fila. Al revalidar antes de cambiarla, la operación respeta la actividad más reciente (RF-080).

**¿Qué pasa si la identidad se elimina en el proveedor y falla el borrado local?**
La cuenta sigue bloqueada. El reintento acepta que la identidad ya no exista y termina la purga. Un token emitido durante el bloqueo tampoco puede crear una cuenta nueva con esa identidad (D-35).

## T-22 · Informe del piloto

**¿Por qué un cálculo en vivo y un informe cerrado dan garantías diferentes?**
El informe cerrado guarda un solo resultado. Analítica carece de permiso para pedir un segundo corte exacto y despejar cambios pequeños por diferencia (D-39).

**¿Cuándo se muestran los caminos del escenario?**
Solo si todos los grupos del desglose alcanzan diez participantes y hay al menos dos grupos. Una cifra total combinada con categorías visibles podría permitir deducir una categoría suprimida (RN-20).
## T-02 · Términos y Condiciones

**¿En qué momento se registran el Aviso y los Términos?**
Antes de la primera sesión en ambos modos. RF-073 pide la confirmación de edad, la lectura del Aviso y la aceptación de los Términos, con versiones, fecha y hora.

**¿Qué efecto tiene borrar la cookie de reanudación?**
Se pierde el acceso al avance sin cuenta. Su desvinculación ocurre al cumplirse 30 días sin actividad (RET-06). Si la persona vincula su avance a una cuenta, puede continuar con esa cuenta.

**¿Qué permite la publicación del código?**
Los Términos permiten consultar el código en el repositorio oficial. Los permisos aplicables y la legislación rigen su reutilización (DOC-TYC11 §4).

## T-23 y T-24 · Acceso administrativo y contenido

**¿Qué habilita el panel y qué aporta la tabla de administradores?**
El token validado acredita el grupo `admins`. La fila local permite atribuir las acciones y
deshabilitar el acceso de un administrador (RF-081, ADR-002).

**¿Qué pasa con la bitácora si falla un reemplazo?**
El reemplazo se revierte y el error queda en el registro técnico. Las operaciones confirmadas
registran su acción y los identificadores en la bitácora con detalle vacío (RF-087).

**¿Qué versión usa una sesión al publicarse un nuevo borrador?**
La sesión conserva la versión que fijó al inicio. Las sesiones nuevas usan la recién publicada
(RF-083, RN-15).

## T-25 · Derechos ARCO

**¿Por qué una solicitud no se puede aceptar sin verificar la identidad?**
Entregar o cambiar datos de otra persona sería una fuga. La base lo impide con un CHECK y registra quién verificó,
cuándo y con qué: documento o datos de la cuenta (RF-069, D-30, defecto 13).

**¿Qué pasa con el plazo de 20 días si falta información?**
Se requiere una sola vez, dentro de los 5 días siguientes a la recepción. El titular tiene 10 días; si responde,
los 20 vuelven a correr completos al día siguiente; si no, la solicitud queda como no presentada (Reglamento arts.
95 y 96, D-43).

**¿Por qué la limitación no borra nada?**
Limitar es pedir que se usen menos los datos, no eliminarlos. La cuenta conserva su historial, pero queda fuera de
reportes, estadísticas, encuesta y archivo agregado (`exclude_from_stats`). Lo ya archivado es anónimo y no se
puede retirar (D-30, ADR-007).

## E8 · Aceptación del backend

**¿Cómo se sabe que cada RF está probado y no solo declarado?**
`scripts/matriz.py` corre dentro de `verify` y cruza cada RF del KG con pruebas que pasaron en esa misma ejecución.
Si una prueba se borra o se renombra, `verify` falla (T-26).

**¿Por qué los sabotajes?**
Porque el mismo asistente escribió el código y las pruebas. Romper a propósito cinco reglas clave y ver que la suite
falla demuestra que las pruebas detectan el error y no solo confirman lo que ya hace el código.

**¿Cómo se evita que restaurar un respaldo devuelva a quien se dio de baja?**
Cada baja se anota fuera del respaldo, solo con uuid, tipo y fecha, antes de confirmarse. Al restaurar se vuelve a
aplicar y luego corre la retención. El registro se conserva 7 días, lo mismo que el respaldo (A-12).

## T-33 · Prácticas y selector

**¿Qué garantiza que una sesión de práctica no cambie de caso cuando se publica otro?** La interfaz envía la clave seleccionada y la API la resuelve al crear la sesión. La sesión queda ligada a esa versión. Las vistas toman de ella el título y la introducción.

**¿Cómo se comprobó que los tres desenlaces se pueden alcanzar?** Para cada caso se calcularon tres rutas a mano. Un evaluador independiente comparó las 6,561 combinaciones de cada caso con el motor y la integración jugó por la API las tres rutas documentadas.

**¿Por qué una persona del piloto debe empezar por Becas?** El informe usa una versión de DEMO-BECAS y RN-18 considera la primera sesión global de cada persona. Quien empiece por una práctica conserva esa sesión como su primera experiencia.
