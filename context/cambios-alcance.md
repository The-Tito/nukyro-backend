# Cambios de alcance

| ID | Lo acordado | Lo que se hará | Motivo e impacto | Decisión | Estado |
|---|---|---|---|---|---|
| CA-01 | AWS con RDS y Cognito reales | Backend en Docker local con emisor simulado | Alcance elegido por el usuario; no demuestra la infraestructura | D-15 | retirado |
| CA-02 | Correos del Aviso | Sin envío propio en este plan | No bloquean el backend; CONF-18 sigue pendiente | D-18 | vigente |
| CA-03 | Escenario real de becas | Solo escenario de demostración | No valida pedagogía ni hipótesis | D-17 | vigente |
| CA-04 | Backend en Docker local con emisor simulado (CA-01) | Producción en AWS: EC2, RDS y Cognito, con nukyro.asolo.tech y api.asolo.tech | El usuario retoma el despliegue; retira CA-01 | D-50 | vigente |
