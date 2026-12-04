"""Carga y valida las prácticas por la API de administración (T-33).

Ejecutar después de comprobar el selector en producción y respaldar la base.
PASO 1: PYTHONPATH=src uv run --frozen python deploy/publicar_practicas.py
PASO 2: el mismo comando con --publicar. Reutiliza solo versiones con contenido idéntico.
"""

import argparse
import sys

from comprobar import POOL, RAIZ, WEB, WRITE, client, cognito, creados, expect, falla, usuario

from nukyro.modules.admin.schemas import ScenarioSpec

PRACTICES = ("licencias", "equidad", "incidentes", "accesibilidad")
ADMIN = "/api/v1/admin"


def normalized(spec):
    data = ScenarioSpec.model_validate(spec).model_dump(mode="json", by_alias=True)
    for field in ("variables", "references", "rules"):
        data[field].sort(key=lambda item: item["key"])
    for node in data["nodes"]:
        if node["type"] == "decision":
            node["references"].sort()
    return data


def prepare(api, spec, existing):
    key = spec["key"]
    if key in existing:
        versions = existing[key]["versions"]
        if len(versions) != 1 or versions[0]["status"] not in {"draft", "published"}:
            falla(key, "hay versiones previas que requieren revisión")
        version = expect(api.get(f"{ADMIN}/scenario-versions/{versions[0]['id']}"), 200, key)
    else:
        version = expect(api.post(f"{ADMIN}/scenarios", json=spec), 201, key)
    if normalized(version["spec"]) != spec:
        falla(key, "el contenido guardado difiere del archivo local")
    path = f"{ADMIN}/scenario-versions/{version['id']}"
    if version["status"] == "published":
        print(f"{key}: ya publicado, contenido verificado", flush=True)
        return None
    result = expect(api.post(f"{path}/validate"), 200, key)
    if not result["valid"] or result["issues"]:
        falla(key, result["issues"])
    print(f"{key}: borrador {version['id']} validado", flush=True)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publicar", action="store_true")
    args = parser.parse_args()
    specs = [
        normalized(
            ScenarioSpec.model_validate_json(
                (RAIZ / "demo" / f"scenario-{name}.json").read_text(encoding="utf-8")
            ).model_dump(by_alias=True)
        )
        for name in PRACTICES
    ]
    try:
        _, token = usuario("admins")
        with client(WEB, headers={**WRITE, "Authorization": f"Bearer {token}"}) as api:
            rows = expect(api.get(f"{ADMIN}/scenarios"), 200, "Escenarios")["scenarios"]
            existing = {row["key"]: row for row in rows}
            prepared = [(spec["key"], prepare(api, spec, existing)) for spec in specs]
            if args.publicar:
                for key, path in prepared:
                    if path is not None:
                        expect(api.post(f"{path}/publish"), 200, key)
                        print(f"{key}: publicado", flush=True)
        return 0
    finally:
        for email in creados:
            cognito.admin_delete_user(UserPoolId=POOL, Username=email)


if __name__ == "__main__":
    sys.exit(main())
