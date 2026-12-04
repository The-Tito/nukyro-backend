#!/usr/bin/env python3
"""Comprobación de producción (T-31, E9). Uso: uv run --frozen python deploy/comprobar.py

Contra https://nukyro.asolo.tech y https://api.asolo.tech, con usuarios reales de Cognito creados
para la prueba (correo @example.com, sin envío de correos):
1. Seguridad: TLS y cabeceras, anti-CSRF, token ajeno, emisor simulado y base no expuestos.
2. Recorrido anónimo completo de DEMO-BECAS, con el desenlace esperado, y baja al final.
3. Cuenta con Cognito: login, aceptación, cuenta y sesión.
   En ambos modos se completa el pretest y se abre la primera decisión de cada práctica.
4. Administración con un usuario del grupo `admins`.
Los usuarios de prueba se borran de Cognito al terminar; su cuenta en la base queda sin token
válido y la retención la purga por inactividad. Se detiene en el primer fallo.
"""

import secrets
import socket
import sys
import uuid
from pathlib import Path

import boto3
import httpx
import jwt
from botocore.config import Config

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "tests"))
from evaluaciones import EVALUACIONES, ORDEN_FINAL  # noqa: E402
from recorridos import RECORRIDOS  # noqa: E402

WEB = "https://nukyro.asolo.tech"
API = "https://api.asolo.tech"
POOL, CLIENT = "us-east-1_Nl7Rt5Wvb", "1b2dff4a3bdm9sj34ug2k91n00"
RDS_HOST = "nukyro-prod.c4bm6mau2jni.us-east-1.rds.amazonaws.com"
EC2_IP = "44.211.114.30"
WRITE = {"Origin": WEB, "X-Nukyro-Request": "1"}
OUTCOME = "OUT_SOLID"
cognito = boto3.client(
    "cognito-idp",
    region_name="us-east-1",
    config=Config(retries={"max_attempts": 10, "mode": "standard"}, connect_timeout=10),
)
creados: list[str] = []
paso = 0


def ok(titulo: str, detalle: str = "") -> None:
    global paso
    paso += 1
    print(f"{paso:>2}. ✓ {titulo}" + (f": {detalle}" if detalle else ""), flush=True)


def falla(titulo: str, detalle: str) -> None:
    print(f"{paso + 1:>2}. ✗ {titulo}: {detalle}", flush=True)
    raise SystemExit(1)


def expect(response: httpx.Response, status: int, titulo: str):
    if response.status_code != status:
        falla(titulo, f"{response.status_code} {response.text[:300]}")
    if "json" not in response.headers.get("content-type", ""):
        return None
    return response.json()


def client(base: str, **kw) -> httpx.Client:
    return httpx.Client(base_url=base, timeout=30, transport=httpx.HTTPTransport(retries=3), **kw)


def usuario(grupo: str | None = None) -> tuple[str, str]:
    """Crea un usuario confirmado en Cognito y devuelve (correo, id_token)."""
    email = f"prueba-{uuid.uuid4().hex[:10]}@example.com"
    password = "Np1" + secrets.token_urlsafe(16)
    cognito.admin_create_user(
        UserPoolId=POOL,
        Username=email,
        MessageAction="SUPPRESS",
        UserAttributes=[
            {"Name": "email", "Value": email},
            {"Name": "email_verified", "Value": "true"},
            {"Name": "nickname", "Value": "Prueba de producción"},
        ],
    )
    creados.append(email)
    cognito.admin_set_user_password(
        UserPoolId=POOL, Username=email, Password=password, Permanent=True
    )
    if grupo:
        cognito.admin_add_user_to_group(UserPoolId=POOL, Username=email, GroupName=grupo)
    auth = cognito.admin_initiate_auth(
        UserPoolId=POOL,
        ClientId=CLIENT,
        AuthFlow="ADMIN_USER_PASSWORD_AUTH",
        AuthParameters={"USERNAME": email, "PASSWORD": password},
    )
    return email, auth["AuthenticationResult"]["IdToken"]


def cerrado(host: str, port: int) -> bool:
    try:
        socket.create_connection((host, port), timeout=5).close()
        return False
    except OSError:
        return True


def seguridad() -> None:
    print("== Seguridad")
    with client(WEB) as w:
        r = w.get("/api/v1/health")
        expect(r, 200, "Salud por HTTPS")
        hsts = r.headers.get("strict-transport-security", "")
        if "max-age" not in hsts or r.headers.get("x-content-type-options") != "nosniff":
            falla("Cabeceras de seguridad", dict(r.headers))
        ok("HTTPS con HSTS y nosniff", hsts)
        expect(w.get("/"), 200, "Interfaz")
        ok("Interfaz en nukyro.asolo.tech")
        r = w.post("/api/v1/participants", json={}, headers={"Origin": WEB})
        expect(r, 403, "Sin X-Nukyro-Request")
        r = w.post(
            "/api/v1/participants", json={}, headers={**WRITE, "Origin": "https://otro.example"}
        )
        expect(r, 403, "Origin ajeno")
        ok("Anti-CSRF: sin cabecera o con Origin ajeno responde 403")
        forjado = jwt.encode(
            {
                "sub": "x",
                "iss": f"https://cognito-idp.us-east-1.amazonaws.com/{POOL}",
                "aud": CLIENT,
            },
            "clave-ajena",
            algorithm="HS256",
        )
        expect(
            w.get("/api/v1/account", headers={"Authorization": f"Bearer {forjado}"}),
            401,
            "Token ajeno",
        )
        ok("Token no firmado por Cognito: 401")
    with client(API) as a:
        expect(a.get("/api/v1/health"), 200, "API sola")
        expect(a.get("/"), 404, "Raíz de api.asolo.tech")
        ok("api.asolo.tech sirve solo /api/*")
    if not cerrado(EC2_IP, 8080) or not cerrado(EC2_IP, 22):
        falla("Puertos", "8080 o 22 responden desde internet")
    ok("Emisor simulado (8080) y SSH (22) cerrados desde internet")
    ip = socket.gethostbyname(RDS_HOST)
    if not ip.startswith("172.31.") or not cerrado(RDS_HOST, 5432):
        falla("RDS", f"{ip} o el 5432 accesible")
    ok("RDS privada", f"{RDS_HOST} resuelve a {ip}, sin acceso al 5432")


def practica(p: httpx.Client, scenario: dict, headers: dict) -> None:
    key = scenario["key"]
    body = {"scenario_key": key, "self_reported_first": False}
    session = expect(p.post("/api/v1/sessions", json=body, headers=headers), 201, key)
    if session["scenario"]["key"] != key or session["scenario"]["title"] != scenario["title"]:
        falla(key, "la sesión corresponde a otro caso")
    resource = f"/api/v1/sessions/{session['id']}"
    pretest = f"{resource}/assessments/pretest"
    questions = expect(p.get(pretest, headers=headers), 200, key)["questions"]
    for question in questions:
        expect(
            p.put(
                f"{pretest}/answers/{question['key']}",
                json={"option_key": question["options"][0]["key"]},
                headers=headers,
            ),
            200,
            key,
        )
    expect(p.post(f"{pretest}/submit", headers=headers), 200, key)
    expect(
        p.post(
            f"{resource}/advance",
            json={"from_node_key": session["current_node"]["key"]},
            headers=headers,
        ),
        200,
        key,
    )
    node = expect(p.get(resource, headers=headers), 200, key)["current_node"]
    if node["type"] != "decision":
        falla(key, f"se esperaba una decisión, llegó {node['type']}")
    ok(key, "pretest enviado y primera decisión disponible")


def anonimo() -> None:
    print("== Recorrido anónimo")
    with client(WEB) as p:
        entry = expect(p.get("/api/v1/entry"), 200, "Entrada")
        versiones = {d["type"]: d["version"] for d in entry["documents"]}
        if entry.get("demo") is not False or versiones != {"privacy_notice": "2.2", "terms": "1.1"}:
            falla("Documentos vigentes", versiones)
        ok("Documentos vigentes", "Aviso 2.2 y Términos 1.1")
        accept = {
            "age_confirmed": True,
            "privacy_notice_version": versiones["privacy_notice"],
            "terms_version": versiones["terms"],
        }
        expect(
            p.post("/api/v1/participants", json={**accept, "age_confirmed": False}, headers=WRITE),
            422,
            "Sin edad",
        )
        expect(p.post("/api/v1/participants", json=accept, headers=WRITE), 201, "Aceptación")
        if not any(c.name == "__Host-nukyro_participant" for c in p.cookies.jar):
            falla("Cookie", "no llegó la cookie __Host-")
        ok("Tres casillas y cookie __Host-; sin la de edad responde 422")
        body = {"scenario_key": "DEMO-BECAS", "self_reported_first": False}
        sid = expect(p.post("/api/v1/sessions", json=body, headers=WRITE), 201, "Sesión")["id"]
        answers, _ = EVALUACIONES[OUTCOME]["pretest"]
        for q, o in answers.items():
            url = f"/api/v1/sessions/{sid}/assessments/pretest/answers/{q}"
            expect(p.put(url, json={"option_key": o}, headers=WRITE), 200, "Pre-test")
        expect(
            p.post(f"/api/v1/sessions/{sid}/assessments/pretest/submit", headers=WRITE),
            200,
            "Pre-test",
        )
        expect(
            p.post(
                f"/api/v1/sessions/{sid}/advance", json={"from_node_key": "intro"}, headers=WRITE
            ),
            200,
            "Avance",
        )
        for node, option, reasons, _, _ in RECORRIDOS[OUTCOME]["steps"]:
            body = {"node_key": node, "option_key": option, "reason_keys": reasons}
            expect(
                p.post(f"/api/v1/sessions/{sid}/decisions", json=body, headers=WRITE),
                200,
                f"Decisión {node}",
            )
        final = expect(p.get(f"/api/v1/sessions/{sid}"), 200, "Sesión")["current_node"]["key"]
        if final != OUTCOME:
            falla("Desenlace", f"{final} en lugar de {OUTCOME}")
        ok("Pre-test y decisiones decididas por el servidor", f"desenlace {final}")
        for kind in ORDEN_FINAL:
            for q, o in EVALUACIONES[OUTCOME][kind][0].items():
                url = f"/api/v1/sessions/{sid}/assessments/{kind}/answers/{q}"
                expect(p.put(url, json={"option_key": o}, headers=WRITE), 200, kind)
            expect(
                p.post(f"/api/v1/sessions/{sid}/assessments/{kind}/submit", headers=WRITE),
                200,
                kind,
            )
        summary = expect(p.get(f"/api/v1/sessions/{sid}/summary"), 200, "Resumen")
        ok(
            "Post-test, transferencia, causal y resumen",
            f"pre {summary['pretest_score']}, post {summary['posttest_score']}",
        )
        expect(
            p.post(f"/api/v1/sessions/{sid}/survey", json={"usefulness": 5}, headers=WRITE),
            201,
            "Encuesta",
        )
        for scenario in entry["scenarios"]:
            if scenario["key"] != "DEMO-BECAS":
                practica(p, scenario, WRITE)
        data = expect(p.get("/api/v1/participants/me/data"), 200, "Descarga")
        expect(p.delete("/api/v1/participants/me/data", headers=WRITE), 204, "Baja")
        expect(p.get("/api/v1/sessions"), 401, "Tras la baja")
        ok("Encuesta, descarga y baja", f"{len(data['sessions'])} sesiones; después 401")


def cuenta() -> None:
    print("== Cuenta con Cognito")
    _, token = usuario()
    creds = {**WRITE, "Authorization": f"Bearer {token}"}
    with client(WEB) as c:
        login = expect(c.post("/api/v1/account/login", json={}, headers=creds), 200, "Login")
        entry = expect(c.get("/api/v1/entry"), 200, "Entrada")
        v = {d["type"]: d["version"] for d in entry["documents"]}
        accept = {
            "age_confirmed": True,
            "privacy_notice_version": v["privacy_notice"],
            "terms_version": v["terms"],
        }
        expect(
            c.post("/api/v1/participants", json=accept, headers=creds), 201, "Aceptación con cuenta"
        )
        account = expect(c.get("/api/v1/account", headers=creds), 200, "Cuenta")
        body = {"scenario_key": "DEMO-BECAS", "self_reported_first": False}
        expect(c.post("/api/v1/sessions", json=body, headers=creds), 201, "Sesión con cuenta")
        ok(
            "Token real de Cognito: login, aceptación, cuenta y sesión",
            f"nickname «{account['nickname']}», nueva={not login['has_participant']}",
        )
        for scenario in entry["scenarios"]:
            if scenario["key"] != "DEMO-BECAS":
                practica(c, scenario, creds)


def administracion() -> None:
    print("== Administración")
    _, token = usuario("admins")
    admin = {**WRITE, "Authorization": f"Bearer {token}"}
    with client(WEB, headers=admin) as a:
        expect(a.get("/api/v1/admin/me"), 200, "Panel")
        scenarios = expect(a.get("/api/v1/admin/scenarios"), 200, "Contenido")["scenarios"]
        ok("Usuario del grupo admins en el panel", f"{len(scenarios)} escenario(s)")
    with client(WEB) as p:
        expect(
            p.get("/api/v1/sessions", headers={"Authorization": f"Bearer {token}"}),
            403,
            "Admin como participante",
        )
    ok("Un administrador no usa las rutas de participante (403)")


def main() -> int:
    try:
        seguridad()
        anonimo()
        cuenta()
        administracion()
        print(f"Comprobación completa: {paso} pasos")
        return 0
    finally:
        for email in creados:
            try:
                cognito.admin_delete_user(UserPoolId=POOL, Username=email)
            except Exception as error:  # se informa y se sigue limpiando
                print(f"no se pudo borrar {email} de Cognito: {type(error).__name__}")
        print(f"Usuarios de prueba borrados de Cognito: {len(creados)}")


if __name__ == "__main__":
    sys.exit(main())
