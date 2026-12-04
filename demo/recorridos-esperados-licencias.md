# Recorridos esperados de DEMO-LICENCIAS

Los indicadores, en orden, son obligations, provenance, delivery. Empiezan en (5, 5, 5), se modifican en D2, D3, D5 para el primero, D1, D4, D6 para el segundo y D7, D8 para el tercero. Las claves terminadas en a suman 2, las b mantienen el valor y las c restan 2. Tras cada paso el recorte respeta el intervalo [0, 10].

Al salir de D6, el segundo indicador en 4 o menos activa EV_TESTS. Al salir de D7, el primero en 4 o menos activa EV_RELEASE. En D8, se pausa si el primero termina en 3 o menos, o si el segundo y el tercero terminan en 3 y 4 o menos a la vez. Si los tres terminan en 7 o más, se alcanza OUT_READY. Las demás combinaciones siguen el destino predeterminado OUT_LIMITED.

| Recorrido manual | Avisos | Valores finales | Desenlace |
|---|---|---|---|
| d1_a a d8_a | Ninguno | (10, 10, 9) | OUT_READY |
| d1_b a d8_b | Ninguno | (5, 5, 5) | OUT_LIMITED |
| d1_c a d8_c | EV_TESTS y EV_RELEASE | (0, 0, 1) | OUT_PAUSE |

En las tres rutas se elige la razón con sufijo a en cada decisión. Los reactivos causales incluyen el desenlace alcanzado y cada aviso observado. La prueba del motor compara también todas las combinaciones de alternativas.
