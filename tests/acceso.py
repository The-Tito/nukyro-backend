"""Inventario de rutas y su caso de acceso ajeno (T-19, ADR-008 §5 y §6).

Cada ruta de la API está aquí con su tipo. Una ruta nueva que no esté hace fallar
`tests/unit/test_inventario_rutas.py`; una escrita aquí entra sola en las pruebas de aislamiento,
de CSRF y de cuenta bloqueada (`tests/integration/test_aislamiento.py`).

- PUBLICA: sin identidad; no hay nada propio que proteger.
- ENTRADA: sin credenciales crea un participante nuevo y solo suyo; con ellas, usa el propio.
- PROPIA: el recurso es de quien llama y la ruta no recibe el id de otra persona. El caso de acceso
  ajeno es que cada quien ve lo suyo y nada más.
- ADMIN: requiere el grupo de administradores, nunca credenciales de participante.
- SESION: lleva `session_id`; lo ajeno y lo inexistente dan 404.
"""

PUBLICA, ENTRADA, PROPIA, SESION, ADMIN = "publica", "entrada", "propia", "sesion", "admin"

ACCEPT = {"age_confirmed": True, "privacy_notice_version": "DEMO-1", "terms_version": "DEMO-1"}
SCENARIO = {"scenario_key": "DEMO-BECAS", "self_reported_first": True}
S = "/api/v1/sessions/{session_id}"
A = "/api/v1/admin"
V = A + "/scenario-versions/{version_id}"
R = A + "/arco-requests"
Q = R + "/{request_id}"
ADMIN_IDS = {
    "scenario_id": "00000000-0000-4000-8000-000000000000",
    "version_id": "00000000-0000-4000-8000-000000000000",
    "request_id": "00000000-0000-4000-8000-000000000000",
}
ARCO = {
    "account_id": "00000000-0000-4000-8000-000000000000",
    "requester_email": "titular@example.test",
    "right_type": "access",
    "description": "Prueba de acceso",
}
SPEC = {
    "key": "prueba-acceso",
    "title": "Prueba de acceso",
    "introduction": "",
    "objectives": [],
    "variables": [],
    "references": [],
    "nodes": [],
    "rules": [],
    "question_sets": {},
}

# (método, ruta) -> (tipo, cuerpo de una petición válida en forma). {question_key} y {option_key}
# se completan con los del pre-test de la sesión de quien consulta.
RUTAS = {
    ("GET", "/api/v1/health"): (PUBLICA, None),
    ("GET", "/api/v1/entry"): (PUBLICA, None),
    ("POST", "/api/v1/participants"): (ENTRADA, ACCEPT),
    ("GET", "/api/v1/sessions"): (PROPIA, None),
    ("POST", "/api/v1/sessions"): (PROPIA, SCENARIO),
    ("GET", "/api/v1/account"): (PROPIA, None),
    ("POST", "/api/v1/account/login"): (PROPIA, {}),
    ("GET", "/api/v1/participants/me/data"): (PROPIA, None),
    ("DELETE", "/api/v1/participants/me/data"): (PROPIA, None),
    ("PUT", "/api/v1/participants/me/statistics-opposition"): (PROPIA, None),
    ("GET", S): (SESION, None),
    ("POST", S + "/decisions"): (
        SESION,
        {"node_key": "D01", "option_key": "A", "reason_keys": []},
    ),
    ("POST", S + "/advance"): (SESION, {"from_node_key": "intro"}),
    ("GET", S + "/assessments/{kind}"): (SESION, None),
    ("PUT", S + "/assessments/{kind}/answers/{question_key}"): (
        SESION,
        {"option_key": "{option_key}"},
    ),
    ("POST", S + "/assessments/{kind}/submit"): (SESION, None),
    ("GET", S + "/survey"): (SESION, None),
    ("POST", S + "/survey"): (SESION, {"usefulness": 3}),
    ("GET", S + "/summary"): (SESION, None),
    ("GET", A + "/me"): (ADMIN, None),
    ("GET", A + "/scenarios"): (ADMIN, None),
    ("POST", A + "/scenarios"): (ADMIN, SPEC),
    ("POST", A + "/scenarios/{scenario_id}/draft"): (ADMIN, None),
    ("GET", V): (ADMIN, None),
    ("PUT", V): (ADMIN, SPEC),
    ("POST", V + "/validate"): (ADMIN, None),
    ("POST", V + "/publish"): (ADMIN, None),
    ("POST", V + "/retire"): (ADMIN, None),
    ("DELETE", V): (ADMIN, None),
    ("POST", R): (ADMIN, ARCO),
    ("GET", R): (ADMIN, None),
    ("GET", Q): (ADMIN, None),
    ("POST", Q + "/request-info"): (ADMIN, None),
    ("POST", Q + "/info-received"): (ADMIN, None),
    ("PUT", Q + "/identity-document"): (ADMIN, None),
    ("POST", Q + "/verify-identity"): (ADMIN, {"method": "account_data"}),
    ("POST", Q + "/extend"): (ADMIN, {"deadline": "response", "reason": "data_location"}),
    ("POST", Q + "/accept"): (ADMIN, None),
    ("POST", Q + "/deny"): (ADMIN, {"reason": "data_not_held"}),
    ("POST", Q + "/withdraw"): (ADMIN, {"reason": "requester"}),
    ("POST", Q + "/execute"): (ADMIN, None),
}


def rutas_de(tipo: str):
    return [(m, p) for (m, p), (t, _) in RUTAS.items() if t == tipo]
