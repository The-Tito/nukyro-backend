#!/usr/bin/env python3
"""Aplica cada sabotaje de tests/aceptacion/sabotajes.json y exige que ./scripts/verify falle
(T-26).

Uso: python3 scripts/sabotear.py [nombre ...]   (sin nombres, todos)

Cada sabotaje corre en un worktree temporal del commit actual; el árbol de trabajo no se toca.
Si cambia bd/schema.sql, se regenera la migración congelada para que falle una prueba y no la
comprobación del SQL. Imprime, por sabotaje, si `verify` falló, en qué paso y qué pruebas
fallaron. Sale con 1 si alguno pasó.
"""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FALLO = re.compile(r"^(FAILED \S+|.*\bFAIL [A-Z][\w-]*.*|verify FALLÓ en el paso: .*)$", re.M)


def correr(*cmd: str, cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def sabotear(sabotaje: dict, base: Path) -> bool:
    arbol = base / sabotaje["nombre"]
    correr("git", "worktree", "add", "--detach", str(arbol), "HEAD", cwd=RAIZ).check_returncode()
    try:
        for archivo, buscar, poner in sabotaje["cambios"]:
            ruta = arbol / archivo
            texto = ruta.read_text("utf-8")
            if texto.count(buscar) != 1:
                nombre = sabotaje["nombre"]
                print(f"  {nombre}: el texto a sabotear no aparece una sola vez en {archivo}")
                return False
            ruta.write_text(texto.replace(buscar, poner), "utf-8")
        if any(c[0] == "bd/schema.sql" for c in sabotaje["cambios"]):
            correr("python3", "scripts/freeze_schema.py", cwd=arbol).check_returncode()
        resultado = correr("./scripts/verify", cwd=arbol)
        salida = resultado.stdout + resultado.stderr
        (base / f"{sabotaje['nombre']}.log").write_text(salida, "utf-8")
        fallos = sorted(set(FALLO.findall(salida)))
        if resultado.returncode == 0:
            print(f"  {sabotaje['nombre']}: verify PASÓ con el sabotaje: la suite no lo detecta")
            return False
        print(f"  {sabotaje['nombre']}: verify falló ({sabotaje['regla']})")
        for linea in fallos[:8]:
            print(f"    {linea.strip()[:160]}")
        return True
    finally:
        correr("git", "worktree", "remove", "--force", str(arbol), cwd=RAIZ)


def main(nombres: list[str]) -> int:
    if correr("git", "status", "--porcelain", cwd=RAIZ).stdout.strip():
        print(
            "El árbol tiene cambios sin confirmar: los sabotajes corren sobre HEAD", file=sys.stderr
        )
    todos = json.loads((RAIZ / "tests/aceptacion/sabotajes.json").read_text("utf-8"))["sabotajes"]
    elegidos = [s for s in todos if not nombres or s["nombre"] in nombres]
    detectados = 0
    with tempfile.TemporaryDirectory(prefix="nukyro-sabotaje-") as tmp:
        for sabotaje in elegidos:
            detectados += sabotear(sabotaje, Path(tmp))
    print(f"sabotajes detectados: {detectados} de {len(elegidos)}")
    return 0 if detectados == len(elegidos) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
