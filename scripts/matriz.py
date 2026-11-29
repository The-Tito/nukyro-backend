#!/usr/bin/env python3
"""Comprueba la matriz de aceptación contra las pruebas que pasaron en esta ejecución (T-26).

Uso: python3 scripts/matriz.py <salida SQL> <salida pytest>...

- pytest debe correr con `-rp`: el resumen trae una línea «PASSED ruta::prueba[parámetros]».
- Las pruebas SQL imprimen «PASS <id> ...»; en la matriz se nombran como `sql:<id>`.

Falla si un id del KG falta en la matriz o sobra, si un RF no tiene prueba, si una prueba
nombrada no pasó en esta ejecución o si un estado no es válido. Al final imprime el estado de
cada RF.
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ESTADOS = {
    "demostrado",
    "simulado",
    "interfaz_pendiente",
    "despliegue",
    "declarado",
    "fuera_de_alcance",
}
REQ = re.compile(r"(RF|RN|RNF|OR|RIU|RIH|RIS|RIC)-\d+")
PYTEST = re.compile(r"^PASSED (\S+?::[A-Za-z0-9_]+)(?:\[.*\])?\s*$")
SQL = re.compile(r"\bPASS (\S+)")


def aprobadas(salida_sql: Path, salidas_pytest: list[Path]) -> set[str]:
    hechas = {f"sql:{m.group(1)}" for m in SQL.finditer(salida_sql.read_text("utf-8", "replace"))}
    for salida in salidas_pytest:
        for linea in salida.read_text("utf-8", "replace").splitlines():
            m = PYTEST.match(linea.strip())
            if m:
                hechas.add(m.group(1))
    return hechas


def revisar(matriz: dict, kg_ids: set[str], hechas: set[str]) -> list[str]:
    errores = []
    for falta in sorted(kg_ids - set(matriz)):
        errores.append(f"{falta}: está en el KG y no en la matriz")
    for sobra in sorted(set(matriz) - kg_ids):
        errores.append(f"{sobra}: está en la matriz y no en el KG")
    for rid, entrada in matriz.items():
        if entrada.get("estado") not in ESTADOS:
            errores.append(f"{rid}: estado no válido «{entrada.get('estado')}»")
        pruebas = entrada.get("pruebas", [])
        if rid.startswith("RF-") and not pruebas:
            errores.append(f"{rid}: no tiene prueba")
        for prueba in pruebas:
            if prueba not in hechas:
                errores.append(f"{rid}: la prueba {prueba} no pasó en esta ejecución")
    return errores


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    kg = json.loads((RAIZ / "context/proyecto/kg.json").read_text("utf-8"))
    kg_ids = {n["id"] for n in kg["nodos"] if REQ.fullmatch(n["id"])}
    matriz = json.loads((RAIZ / "tests/aceptacion/matriz.json").read_text("utf-8"))[
        "requerimientos"
    ]
    errores = revisar(matriz, kg_ids, aprobadas(Path(argv[0]), [Path(a) for a in argv[1:]]))
    for error in errores:
        print(f"matriz: {error}", file=sys.stderr)
    rf = {k: v for k, v in matriz.items() if k.startswith("RF-")}
    print("RF por estado:", dict(sorted(Counter(v["estado"] for v in rf.values()).items())))
    for rid, entrada in rf.items():
        print(f"  {rid} {entrada['estado']} ({len(entrada['pruebas'])} prueba(s))")
    otros = Counter(v["estado"] for k, v in matriz.items() if not k.startswith("RF-"))
    print("RN, RNF, OR e interfaces por estado:", dict(sorted(otros.items())))
    return 1 if errores else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
