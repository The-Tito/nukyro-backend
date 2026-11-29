# E8 · Aceptación del backend

Verificación local por HTTPS con PostgreSQL 16 y el emisor de identidad simulado (D-15). `./scripts/verify`
prepara una base vacía, migra y ejecuta todas las suites. Al final comprueba la matriz de aceptación.

## T-26 · Matriz y sabotajes

| Criterio | Evidencia |
|---|---|
| Los 87 RF tienen prueba ejecutada y estado declarado | `scripts/matriz.py` dentro de `verify` lee el KG, `tests/aceptacion/matriz.json`, el resumen `PASSED` de pytest y el detalle `PASS` de las suites SQL. Falla si un RF no tiene prueba, si una prueba nombrada no pasó en esa ejecución o si un id del KG falta en la matriz. Sin resultados de pruebas, marca 271 pruebas como no ejecutadas. Resultado: 59 demostrados, 22 con interfaz pendiente y 6 simulados. RN, RNF, OR e interfaces: 22 demostrados, 17 con interfaz pendiente y 25 declarados. |
| Cada sabotaje hace fallar la suite | `scripts/sabotear.py` sobre `b66ca48`: **5 de 5 detectados**. Idempotencia falló en las unitarias; filtro de dueño y bloqueo de publicación, en integración; oposición, en SQL (D2-16, D2-17, D8-26, D8-29 y D8-33); umbral, en SQL (D8-34 y R-01). |

## T-27 · Seguridad y operación

| Criterio | Evidencia |
|---|---|
| P95 menor de 200 ms en P5 con 150 usuarios | [`test_carga.py`](integration/test_carga.py): 1 200 decisiones con pausa de 0,5 a 1,5 s, P95 de 13 a 15 ms y sin duplicados (D-47). Sin pausa: P95 de 211 a 238 ms, como dato. |
| Restaurar no resucita a quien se dio de baja | [`test_respaldo.py`](integration/test_respaldo.py): respaldo; luego borrado anónimo, oposición y cancelación ARCO; restauración en otra base. Quien se borró no vuelve, la oposición y el bloqueo se conservan, y el contenido y el calendario vuelven completos (A-12). |
| Registros sin datos personales (RNF-15) | [`test_registros.py`](integration/test_registros.py): la salida de la API no contiene correos, tokens, cookies ni textos. |
| Imágenes fijadas | Digest en los tres Dockerfile, en Compose y en `bd/pruebas/ejecutar.sh`. Las acciones de la CI ya estaban fijadas por SHA. |
| Dependencias (RNF-16) | `GUIA-LOCAL.md` §6 y `.github/dependabot.yml`: el usuario es responsable, con revisión mensual y críticas en 72 horas (A-13). |

## T-28 · Entrega

| Criterio | Evidencia |
|---|---|
| La guía funciona desde un clon limpio | `GUIA-LOCAL.md`; `verify` dos veces desde un clon limpio (EV-08). |
| RNF-16 con responsable y frecuencia | Ver T-27. |
| Recorrido guiado (A-14, D-46) | `scripts/recorrido.py`: 16 pasos por HTTPS, de la entrada a la baja y del panel al reporte, todos aprobados. |
| Contrato | `contrato/openapi.json` (34 rutas), comprobado en `verify`. |

**Deuda revisada.**
- **Siembra fallida:** la API no arranca y repetir la siembra no duplica (`test_sembrar_dos_veces_no_duplica`, guía §3).
- **`transfer_total` y `causal_total`:** cuentan las respuestas de intentos enviados. Con `requires_all_answers`, el valor por omisión, equivalen al total; si un conjunto futuro no lo exige, la proporción se calcula sobre lo respondido, y eso queda como residual.
- **Claves:** la clave del escenario no cambia al reemplazar (`scenario_key_mismatch`) y lo publicado no se edita.

**No probado:** AWS, Cognito real, la interfaz y los efectos legales de los plazos.
