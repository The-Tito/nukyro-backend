# Un lanzamiento con licencias pendientes

Eres responsable de la entrega de una aplicación de inventario que se instalará en equipos de clientes en México. Tu equipo adaptó código ajeno y prometió distribuir el instalador esta semana. Los nombres y los hechos de este caso son ficticios.

## Objetivos e indicadores

- **Cumplimiento de condiciones de distribución**. Identificar las condiciones aplicables antes de distribuir componentes y obras cubiertas.
- **Trazabilidad de componentes**. Documentar de dónde viene cada componente y qué versión se usó.
- **Preparación de la entrega**. Comparar alternativas de entrega y responder a incumplimientos documentados.

## Decisiones

Las alternativas en la tabla conservan el orden de las claves a, b y c. La primera suma 2 al indicador indicado, la segunda lo deja estable y la tercera resta 2. Los valores empiezan en 5 y se acotan entre 0 y 10.

| Decisión e indicador | Alternativas | Personas afectadas |
|---|---|---|
| D1. Inventario inicial (`provenance`) | Registrar paquetes y fragmentos con origen, versión y licencia / Revisar solo los paquetes declarados y reservar tiempo para el resto / Usar la lista de archivos propios del repositorio como inventario | Personas autoras y equipo de versiones |
| D2. Uso de un módulo modificado (`obligations`) | Revisar la licencia aplicable y ajustar la entrega de la fuente correspondiente / Mantener el módulo fuera del instalador mientras se revisa su uso / Entregar el binario con una mención del nombre del módulo | Personas titulares y clientes que recibirán una copia |
| D3. Compatibilidad con el compromiso comercial (`obligations`) | Verificar el alcance de la combinación y preparar una alternativa compatible / Entregar primero una versión reducida con componentes revisados / Suponer que los límites de cada archivo resuelven la compatibilidad | Equipo comercial, personas autoras y clientes |
| D4. Un fragmento sin origen (`provenance`) | Reconstruir el origen o reemplazar el fragmento con una alternativa documentada / Bloquear el archivo en la versión candidata y abrir una investigación / Tratar el fragmento como propio porque está en el repositorio | Personas autoras y responsables del mantenimiento |
| D5. Avisos del instalador (`obligations`) | Preparar los avisos exigidos y comprobar que acompañen cada versión / Generar un borrador de avisos y revisar a mano las dependencias principales / Mostrar solo el logotipo del producto en la documentación de entrega | Clientes, soporte y personas autoras |
| D6. Prueba de procedencia (`provenance`) | Cruzar el registro de componentes con el artefacto y conservar la evidencia / Validar la versión candidata y dejar registrada la comparación pendiente / Aceptar una captura del repositorio como única evidencia | Equipo de versiones y clientes |
| D7. Presión por liberar (`delivery`) | Negociar una entrega parcial verificada y avisar qué función queda pendiente / Aplazar todo hasta la siguiente ventana y acordar un seguimiento / Entregar lo planeado y pedir al cliente que espere los avisos | Cliente y equipo de soporte |
| D8. Reporte posterior (`delivery`) | Verificar qué versión se entregó y corregir de forma trazable el paquete y sus instrucciones / Responder con un plazo de revisión y registrar la consulta / Responder con el enlace genérico del producto y cerrar el reporte | Personas destinatarias, soporte y responsables de la entrega |

## Evaluación y desenlaces

- Pretest y postest. Origen y distribución de código ajeno, compatibilidad de condiciones y entrega trazable.
- Transferencia. Manifiesto, avisos y resolución de consultas en otros productos.
- Comprensión causal. Dos reactivos sobre avisos condicionados y uno por cada desenlace. Se presentan los que corresponden a la sesión.
- Referencias. REF-12 y REF-16.

Los umbrales, los avisos y el destino predeterminado se comprueban con los [recorridos esperados](../../../demo/recorridos-esperados-licencias.md). Indicadores en orden para la lectura de esos recorridos: obligations, provenance, delivery.
