# Un portal que todas las personas puedan usar

Formas parte de un equipo que prepara un portal municipal ficticio para reservar talleres en México. Personas que usan lector de pantalla, teclado o conexión limitada descubren que no todas pueden completar la reserva. Debes priorizar las correcciones antes de abrir.

## Objetivos e indicadores

- **Acceso independiente al trámite**. Reconocer barreras de teclado, etiquetas, contraste y mensajes.
- **Cobertura de las pruebas**. Combinar pruebas automáticas, manuales y con personas usuarias.
- **Continuidad del servicio**. Priorizar correcciones y ofrecer alternativas dignas durante la entrega.

## Decisiones

Las alternativas en la tabla conservan el orden de las claves a, b y c. La primera suma 2 al indicador indicado, la segunda lo deja estable y la tercera resta 2. Los valores empiezan en 5 y se acotan entre 0 y 10.

| Decisión e indicador | Alternativas | Personas afectadas |
|---|---|---|
| D1. Definir cómo se mide el acceso (`access`) | Incluir recorrido por teclado, lector de pantalla y conexión limitada en los criterios / Añadir criterios de teclado y acordar cómo revisar los demás / Conservar solo el criterio de teléfono reciente para cumplir el plazo | Personas que usan teclado o tecnología de apoyo y responsables del portal |
| D2. Elegir formato para horarios (`access`) | Ofrecer los horarios como texto estructurado y actualizado / Agregar una lista textual provisional con responsables de actualizarla / Aumentar la resolución de la imagen y mantenerla como única fuente | Personas con baja visión, lector de pantalla o conexión lenta |
| D3. Operar el selector de talleres (`access`) | Usar un control con teclado y comprobar el foco al abrirlo y cerrarlo / Mantener un listado alternativo enlazado mientras se corrige el selector / Ocultar el indicador de foco para conservar el diseño | Personas que navegan con teclado o dispositivos de apoyo |
| D4. Guiar la corrección de errores (`delivery`) | Dar mensajes asociados a los campos y ubicar el foco donde pueda corregirse / Agregar un resumen textual general y corregir después cada asociación / Cambiar el rojo a un tono más saturado como único ajuste | Personas con daltonismo, baja visión o lector de pantalla |
| D5. Confirmar sin depender del color (`access`) | Agregar estados en texto y verificar contraste de los elementos / Agregar iconos distintos y preparar revisión con lectores de pantalla / Usar colores más intensos sin texto ni símbolos | Personas que no distinguen los colores y personal de atención |
| D6. Comprobar una reserva completa (`coverage`) | Combinar análisis automático con reserva manual por teclado y lector de pantalla / Revisar de manera manual los controles que la herramienta señaló / Cerrar las pruebas cuando el reporte automático se vea en verde | Personas usuarias con distintas formas de interacción y equipo de pruebas |
| D7. Abrir con barreras pendientes (`access`) | Corregir el bloqueo antes de abrir y garantizar un canal alternativo con el mismo plazo / Limitar la apertura a la parte verificada y vigilar la equivalencia del canal / Abrir todo y recomendar que otra persona haga la reserva | Personas que podrían perder su cupo y personal de atención |
| D8. Responder a una barrera reportada (`delivery`) | Reproducir el recorrido, avisar la medida temporal y añadir una prueba de regresión / Ofrecer atención directa y registrar la barrera para la siguiente revisión / Cerrar el reporte porque el sistema muestra un cambio visual | Persona que reportó y equipo de soporte |

## Evaluación y desenlaces

- Pretest y postest. Teclado, lector de pantalla, contenido estructurado, validaciones, color y pruebas de un trámite completo.
- Transferencia. Identificación y corrección de barreras en formularios y servicios de otras organizaciones ficticias.
- Comprensión causal. Dos reactivos sobre avisos condicionados y uno por cada desenlace. Se presentan los que corresponden a la sesión.
- Referencias. REF-12 y REF-10.

Los umbrales, los avisos y el destino predeterminado se comprueban con los [recorridos esperados](../../../demo/recorridos-esperados-accesibilidad.md). Indicadores en orden para la lectura de esos recorridos: access, coverage, delivery.
