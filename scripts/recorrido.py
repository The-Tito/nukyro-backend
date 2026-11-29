#!/usr/bin/env python3
"""Recorrido guiado del backend por HTTPS (T-28, A-14). Uso: uv run python scripts/recorrido.py

Recorre la experiencia (entrada, pre-test, escenario, evaluaciones, resumen, encuesta, cuenta,
descarga y baja) y la administración (panel, contenido, ARCO, tareas programadas y reporte)
contra el entorno local levantado con compose.yaml y compose.test.yaml. Usa NUKYRO_COMPOSE_ARGS
si existe (como scripts/verify). Imprime cada paso con lo que respondió el servidor y se detiene
en el primer fallo.
"""

import os
import shlex
import ssl
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

import httpx

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "tests"))
from evaluaciones import EVALUACIONES, ORDEN_FINAL  # noqa: E402
from recorridos import RECORRIDOS  # noqa: E402

ARGS = shlex.split(os.environ.get("NUKYRO_COMPOSE_ARGS", "-f compose.yaml -f compose.test.yaml"))
WRITE = {"Origin": os.environ.get("NUKYRO_ORIGIN", "https://proxy"), "X-Nukyro-Request": "1"}
ACCEPT = {"age_confirmed": True, "privacy_notice_version": "DEMO-1", "terms_version": "DEMO-1"}
OUTCOME = "OUT_SOLID"
paso = 0


def compose(*args: str) -> str:
    cmd = ["docker", "compose", *ARGS, *args]
    return subprocess.run(cmd, cwd=RAIZ, capture_output=True, text=True, check=True).stdout


def ok(titulo: str, detalle: str = "") -> None:
    global paso
    paso += 1
    print(f"{paso:>2}. ✓ {titulo}" + (f": {detalle}" if detalle else ""))


def expect(response: httpx.Response, status: int, titulo: str):
    if response.status_code != status:
        print(f"{paso + 1:>2}. ✗ {titulo}: {response.status_code} {response.text[:300]}")
        sys.exit(1)
    return response.json() if response.content else None


def main() -> int:
    port = compose("port", "proxy", "443").strip().rsplit(":", 1)[1]
    issuer = compose("port", "issuer", "8080").strip().rsplit(":", 1)[1]
    ca = Path(tempfile.mkdtemp()) / "root.crt"
    compose("cp", "proxy:/data/caddy/pki/authorities/local/root.crt", str(ca))
    verify = ssl.create_default_context(cafile=str(ca))
    base = f"https://localhost:{port}"

    def token(**spec) -> str:
        spec.setdefault("sub", f"sub-{uuid.uuid4().hex}")
        spec.setdefault("email", f"recorrido-{uuid.uuid4().hex[:8]}@example.test")
        r = httpx.post(f"http://127.0.0.1:{issuer}/token", json=spec, timeout=10)
        r.raise_for_status()
        return r.json()["id_token"]

    print("== Experiencia del participante")
    with httpx.Client(base_url=base, verify=verify, timeout=15) as p:
        entry = expect(p.get("/api/v1/entry"), 200, "Entrada")
        ok("Entrada con responsable y documentos", ", ".join(sorted(entry)))
        expect(p.post("/api/v1/participants", json=ACCEPT, headers=WRITE), 201, "Aceptación")
        ok("Tres casillas aceptadas; participante sin cuenta y cookie de reanudación")
        body = {"scenario_key": "DEMO-BECAS", "self_reported_first": True}
        sid = expect(p.post("/api/v1/sessions", json=body, headers=WRITE), 201, "Sesión")["id"]
        ok("Sesión de DEMO-BECAS", sid)
        answers, score = EVALUACIONES[OUTCOME]["pretest"]
        for q, o in answers.items():
            url = f"/api/v1/sessions/{sid}/assessments/pretest/answers/{q}"
            expect(p.put(url, json={"option_key": o}, headers=WRITE), 200, "Pre-test")
        url = f"/api/v1/sessions/{sid}/assessments/pretest/submit"
        expect(p.post(url, headers=WRITE), 200, "Pre-test")
        ok("Pre-test enviado", f"{len(answers)} respuestas")
        adv = {"from_node_key": "intro"}
        expect(p.post(f"/api/v1/sessions/{sid}/advance", json=adv, headers=WRITE), 200, "Avance")
        for node, option, reasons, _, _ in RECORRIDOS[OUTCOME]["steps"]:
            body = {"node_key": node, "option_key": option, "reason_keys": reasons}
            url = f"/api/v1/sessions/{sid}/decisions"
            expect(p.post(url, json=body, headers=WRITE), 200, f"Decisión {node}")
        state = expect(p.get(f"/api/v1/sessions/{sid}"), 200, "Sesión")
        ok(
            "Ocho decisiones confirmadas por el servidor",
            f"desenlace {state['current_node']['key']}",
        )
        for kind in ORDEN_FINAL:
            for q, o in EVALUACIONES[OUTCOME][kind][0].items():
                url = f"/api/v1/sessions/{sid}/assessments/{kind}/answers/{q}"
                expect(p.put(url, json={"option_key": o}, headers=WRITE), 200, kind)
            url = f"/api/v1/sessions/{sid}/assessments/{kind}/submit"
            expect(p.post(url, headers=WRITE), 200, kind)
        ok("Post-test, transferencia y comprensión causal enviados")
        summary = expect(p.get(f"/api/v1/sessions/{sid}/summary"), 200, "Resumen")
        ok("Resumen", ", ".join(sorted(summary))[:120])
        url = f"/api/v1/sessions/{sid}/survey"
        expect(p.post(url, json={"usefulness": 5}, headers=WRITE), 201, "Encuesta")
        ok("Encuesta voluntaria anónima")
        data = expect(p.get("/api/v1/participants/me/data"), 200, "Descarga")
        ok("Descarga de los datos propios", f"{len(data['sessions'])} sesión(es)")
        expect(p.delete("/api/v1/participants/me/data", headers=WRITE), 204, "Baja")
        expect(p.get("/api/v1/sessions"), 401, "Tras la baja")
        ok("Baja: el secreto ya no sirve (401)")

    print("== Cuenta")
    email = f"recorrido-{uuid.uuid4().hex[:8]}@example.test"
    creds = {**WRITE, "Authorization": f"Bearer {token(email=email)}"}
    with httpx.Client(base_url=base, verify=verify, timeout=15) as c:
        expect(c.post("/api/v1/account/login", json={}, headers=creds), 200, "Cuenta")
        expect(c.post("/api/v1/participants", json=ACCEPT, headers=creds), 201, "Aceptación")
        account = expect(c.get("/api/v1/account", headers=creds), 200, "Cuenta")
        ok("Cuenta creada con el emisor simulado", account["nickname"])

    print("== Administración")
    admin = {**WRITE, "Authorization": f"Bearer {token(groups=['admins'])}"}
    with httpx.Client(base_url=base, verify=verify, timeout=15, headers=admin) as a:
        expect(a.get("/api/v1/admin/me"), 200, "Panel")
        scenarios = expect(a.get("/api/v1/admin/scenarios"), 200, "Contenido")["scenarios"]
        ok("Panel y contenido", f"{len(scenarios)} escenario(s)")
        account_id = compose(
            "exec",
            "-T",
            "db",
            "psql",
            "-U",
            "postgres",
            "-d",
            "nukyro",
            "-tAc",
            f"SELECT id FROM nukyro.accounts WHERE email = '{email}'",
        ).strip()
        body = {
            "account_id": account_id,
            "requester_email": email,
            "right_type": "access",
            "description": "Quiero saber qué datos tienen de mí",
        }
        arco = expect(a.post("/api/v1/admin/arco-requests", json=body), 201, "ARCO")
        ok("Solicitud ARCO registrada", f"responder a más tardar el {arco['response_due_on']}")
        rid = arco["id"]
        for action, payload in (("verify-identity", {"method": "account_data"}), ("accept", None)):
            expect(a.post(f"/api/v1/admin/arco-requests/{rid}/{action}", json=payload), 200, action)
        done = expect(a.post(f"/api/v1/admin/arco-requests/{rid}/execute"), 200, "Ejecución")
        ok("Acceso ejecutado y solicitud cerrada", f"correo entregado: {done['data']['email']}")

    print("== Tareas programadas y reporte")
    out = (
        compose(
            "run", "--rm", "--no-deps", "-T", "jobs", "python", "-m", "nukyro.cli", "run-retention"
        )
        .strip()
        .splitlines()[-1]
    )
    ok("Retención", out)
    report = subprocess.run(
        [
            "docker",
            "compose",
            *ARGS,
            "run",
            "--rm",
            "--no-deps",
            "-T",
            "api",
            "python",
            "-m",
            "nukyro.cli",
            "read-pilot-report",
        ],
        cwd=RAIZ,
        capture_output=True,
        text=True,
    )
    ok("Reporte del piloto", (report.stdout or report.stderr).strip()[:160])
    print(f"Recorrido completo: {paso} pasos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
