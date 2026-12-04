# Un filtro de contratación bajo revisión

Revisas un sistema ficticio que ordena postulaciones para un programa de formación laboral en México. El equipo detecta que la clasificación deja rezagadas a personas de algunas zonas y que una decisión automática podría cerrar su oportunidad de revisión.

## Objetivos e indicadores

- **Equidad del proceso de selección**. Detectar criterios indirectos y medir diferencias de acceso entre grupos.
- **Protección y revisión de postulaciones**. Diseñar revisión humana, explicaciones y correcciones con datos pertinentes.
- **Calidad verificable del proceso**. Usar evidencia representativa y definir condiciones de despliegue.

## Decisiones

Las alternativas en la tabla conservan el orden de las claves a, b y c. La primera suma 2 al indicador indicado, la segunda lo deja estable y la tercera resta 2. Los valores empiezan en 5 y se acotan entre 0 y 10.

| Decisión e indicador | Alternativas | Personas afectadas |
|---|---|---|
| D1. Definir qué cuenta como mérito (`fairness`) | Usar criterios ligados a tareas y examinar barreras de la prueba / Quitar el código postal y dejar pendiente la revisión de la prueba / Mantener ambos criterios porque ambos están disponibles | Personas postulantes y responsables de selección |
| D2. Preparar datos de prueba (`recourse`) | Preparar una muestra pertinente, con acceso limitado y datos minimizados / Ampliar la muestra manteniendo por ahora el acceso de todo el equipo / Usar el archivo completo de postulantes como conjunto compartido | Personas postulantes y equipo de análisis |
| D3. Diseñar el mecanismo de revisión (`recourse`) | Dar un motivo comprensible y un canal con plazo para corregir o pedir revisión / Dar un canal general que se atienda cuando haya capacidad / Ocultar el criterio y enviar solo un estado de descarte | Personas descartadas y responsables de revisión |
| D4. Evaluar por grupos (`fairness`) | Comparar tasas y errores por grupo con tamaños de muestra y contexto / Revisar manualmente una muestra pequeña de los grupos afectados / Usar únicamente la precisión total para aprobar la entrega | Personas de grupos con menor representación y analistas |
| D5. Ajustar el corte de selección (`reliability`) | Comparar alternativas con la misma rúbrica y medir a quién se excluye / Conservar el corte para una prueba supervisada y reunir evidencia / Cambiar a ese corte y registrar únicamente la ganancia global | Postulantes de cada sede y coordinación del programa |
| D6. Probar explicaciones y correcciones (`recourse`) | Probar de extremo a extremo el aviso, la corrección y la nueva revisión / Comprobar que se recibe el aviso y dejar documentada la prueba pendiente / Cerrar la prueba cuando se genere el primer reporte automático | Personas postulantes y personal revisor |
| D7. Decidir el alcance inicial (`fairness`) | Iniciar con recomendación supervisada y un criterio explícito para suspender / Mantener temporalmente la revisión manual para todos mientras se mide / Automatizar los descartes y revisar un informe al final de la convocatoria | Personas postulantes y coordinación de sedes |
| D8. Responder a un reclamo (`reliability`) | Preservar el registro, verificar el dato y revisar casos con el mismo origen del error / Resolver la solicitud individual e iniciar seguimiento por separado / Cerrar la solicitud porque la clasificación se generó de forma automática | Persona afectada, personal revisor y responsables del sistema |

## Evaluación y desenlaces

- Pretest y postest. Criterios indirectos, comparación de grupos, privacidad del análisis y revisión de descartes.
- Transferencia. Criterios y revisión aplicados a préstamos, becas, cursos y admisiones.
- Comprensión causal. Dos reactivos sobre avisos condicionados y uno por cada desenlace. Se presentan los que corresponden a la sesión.
- Referencias. REF-12 y REF-17.

Los umbrales, los avisos y el destino predeterminado se comprueban con los [recorridos esperados](../../../demo/recorridos-esperados-equidad.md). Indicadores en orden para la lectura de esos recorridos: fairness, recourse, reliability.
