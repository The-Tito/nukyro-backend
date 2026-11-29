#!/usr/bin/env python3
"""Exporta el contrato OpenAPI de la API a contrato/openapi.json (T-28). Con --check solo compara.

La API no publica /docs ni /openapi.json (ADR-008): el contrato vive en el repositorio y `verify`
exige que coincida con el código.
"""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

from nukyro.main import create_app  # noqa: E402

DESTINO = RAIZ / "contrato" / "openapi.json"


def main(argv: list[str]) -> int:
    app = create_app()
    app.title, app.version = "Nukyro API", "1.0.0"
    texto = json.dumps(app.openapi(), ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if "--check" in argv:
        if not DESTINO.exists() or DESTINO.read_text("utf-8") != texto:
            print("contrato/openapi.json no coincide con el código: python3 scripts/openapi.py")
            return 1
        print("Contrato OpenAPI al día")
        return 0
    DESTINO.write_text(texto, "utf-8")
    print(f"Escrito {DESTINO.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
