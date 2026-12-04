# Una alerta antes de habilitar citas

Coordinas la respuesta a un incidente en un portal ficticio para solicitar citas de salud en México. A horas de abrir, llega una alerta interna sobre la posible exposición de registros de prueba. Tu equipo debe verificar el alcance, proteger a las personas y decidir cuándo reanudar.

## Objetivos e indicadores

- **Protección de la información**. Elegir medidas de contención y minimización ante una alerta.
- **Evidencia para decidir**. Preservar evidencia, reconstruir el alcance y comunicar la incertidumbre.
- **Preparación para reanudar**. Definir criterios de recuperación y evitar que el incidente se repita.

## Decisiones

Las alternativas en la tabla conservan el orden de las claves a, b y c. La primera suma 2 al indicador indicado, la segunda lo deja estable y la tercera resta 2. Los valores empiezan en 5 y se acotan entre 0 y 10.

| Decisión e indicador | Alternativas | Personas afectadas |
|---|---|---|
| D1. Primer aviso (`protection`) | Restringir temporalmente el acceso afectado y abrir un incidente con responsable / Restringir la operación más sensible y pedir una revisión inmediata / Esperar la siguiente reunión antes de cambiar accesos | Personal de soporte y personas que usarán el portal |
| D2. Conservar lo necesario (`evidence`) | Conservar registros pertinentes con acceso restringido y registrar su origen / Guardar un resumen con tiempo y alcance mientras se revisa el resto / Borrar los registros antes de abrir la investigación | Equipo de respuesta y responsables de privacidad |
| D3. Conocer el alcance (`evidence`) | Separar hechos e hipótesis y verificar entornos, periodos y registros afectados / Registrar inicialmente los entornos confirmados y priorizar el resto / Afirmar que no hubo impacto porque el reporte menciona pruebas | Personas usuarias y responsables del portal |
| D4. Coordinar la comunicación (`readiness`) | Acordar un mensaje con hechos confirmados, medidas y fecha de actualización / Dar un aviso interno provisional y fijar una revisión cercana / Usar un mensaje de incidente resuelto mientras se investiga | Personal de atención y posibles personas afectadas |
| D5. Corregir y revisar accesos (`protection`) | Reducir permisos a lo necesario y comprobar los casos permitidos y denegados / Aplicar el ajuste a la función señalada y programar revisión amplia / Mantener permisos heredados mientras coincidan con los de producción | Personal autorizado y responsables de datos |
| D6. Probar la respuesta (`evidence`) | Probar detección, contacto, preservación de evidencia y recuperación con registros ficticios / Hacer una revisión de escritorio y registrar las pruebas pendientes / Dar por aprobado el proceso porque hay un documento de respuesta | Equipo de respuesta, soporte y operación |
| D7. Decidir si se abre el portal (`protection`) | Mantener el servicio afectado limitado y habilitar una alternativa de citas verificada / Posponer la apertura y comunicar el horario de nueva revisión / Abrir el servicio completo y vigilar los reportes de usuarios | Personas que necesitan una cita y equipo de operación |
| D8. Seguimiento del incidente (`readiness`) | Asignar responsables, probar criterios de reapertura y revisar seguimiento / Documentar medidas y dejar agendada la verificación de recuperación / Cerrar el incidente cuando disminuyan los reportes | Equipo de guardia, atención y personas usuarias |

## Evaluación y desenlaces

- Pretest y postest. Contención, evidencia, comunicación, permisos y criterios de recuperación.
- Transferencia. Coordinación y recuperación en una biblioteca, cooperativa, taller, centro de asesoría y tienda.
- Comprensión causal. Dos reactivos sobre avisos condicionados y uno por cada desenlace. Se presentan los que corresponden a la sesión.
- Referencias. REF-12 y REF-18.

Los umbrales, los avisos y el destino predeterminado se comprueban con los [recorridos esperados](../../../demo/recorridos-esperados-incidentes.md). Indicadores en orden para la lectura de esos recorridos: protection, evidence, readiness.
