"""T-27: carga de P5 (decisiones) por HTTPS con 150 usuarios virtuales (RNF-09, RNF-17, D-47).

Criterio (context/evaluaciones/evaluacion-motor-bd.md): P95 menor de 200 ms en P5 con 150 usuarios.
Esa evaluación estima la carga real en 15 peticiones/s ya triplicada; aquí cada usuario piensa entre
0,5 y 1,5 s antes de decidir (unas 150 peticiones/s, diez veces esa estimación). Primero se
prepara a las 150 personas hasta D1 (sin medir); después juegan a la vez las 8 decisiones de
OUT_SOLID y repiten la última. Con NUKYRO_CARGA_PAUSA=0 se mide sin pausa, como dato y no
como criterio. El resultado depende del equipo: la prueba imprime P50, P95 y máximo.
"""

import asyncio
import os
import random
import ssl
import time

import httpx
from evaluaciones import EVALUACIONES
from recorridos import RECORRIDOS

from .conftest import ACCEPT, WRITE

USERS = int(os.environ.get("NUKYRO_CARGA_USUARIOS", "150"))
PAUSE = float(os.environ.get("NUKYRO_CARGA_PAUSA", "1.0"))  # pausa media para pensar, en segundos
P95_LIMIT = 0.200
STEPS = RECORRIDOS["OUT_SOLID"]["steps"]


async def prepare(client: httpx.AsyncClient) -> str:
    created = await client.post("/api/v1/participants", json=ACCEPT, headers=WRITE)
    assert created.status_code == 201
    body = {"scenario_key": "DEMO-BECAS", "self_reported_first": False}
    response = await client.post("/api/v1/sessions", json=body, headers=WRITE)
    assert response.status_code == 201, response.text
    sid = response.json()["id"]
    answers, _ = EVALUACIONES["OUT_SOLID"]["pretest"]
    for question, option in answers.items():
        url = f"/api/v1/sessions/{sid}/assessments/pretest/answers/{question}"
        answered = await client.put(url, json={"option_key": option}, headers=WRITE)
        assert answered.status_code == 200
    submit = await client.post(f"/api/v1/sessions/{sid}/assessments/pretest/submit", headers=WRITE)
    assert submit.status_code == 200, submit.text
    advance = await client.post(
        f"/api/v1/sessions/{sid}/advance", json={"from_node_key": "intro"}, headers=WRITE
    )
    assert advance.status_code == 200, advance.text
    return sid


async def play(client: httpx.AsyncClient, sid: str, start: asyncio.Event) -> list[float]:
    await start.wait()
    times = []
    await asyncio.sleep(random.uniform(0, PAUSE))  # cada quien empieza a su ritmo
    for node, option, reasons, _, _ in STEPS:
        await asyncio.sleep(random.uniform(0.5, 1.5) * PAUSE)
        body = {"node_key": node, "option_key": option, "reason_keys": reasons}
        began = time.perf_counter()
        response = await client.post(f"/api/v1/sessions/{sid}/decisions", json=body, headers=WRITE)
        times.append(time.perf_counter() - began)
        assert response.status_code == 200, (node, response.status_code, response.text)
    retry = await client.post(f"/api/v1/sessions/{sid}/decisions", json=body, headers=WRITE)
    assert retry.status_code == 200, retry.text
    return times


async def run(base: str, ca: str) -> tuple[list[str], list[float]]:
    context = ssl.create_default_context(cafile=ca)
    limits = httpx.Limits(max_connections=1)
    clients = [
        httpx.AsyncClient(base_url=base, verify=context, timeout=30, limits=limits)
        for _ in range(USERS)
    ]
    try:
        sids = []
        for batch in range(0, USERS, 25):  # la preparación no se mide
            sids += await asyncio.gather(*(prepare(c) for c in clients[batch : batch + 25]))
        start = asyncio.Event()
        tasks = [asyncio.create_task(play(c, s, start)) for c, s in zip(clients, sids, strict=True)]
        start.set()
        results = await asyncio.gather(*tasks)
    finally:
        await asyncio.gather(*(c.aclose() for c in clients))
    return sids, [t for times in results for t in times]


def percentile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(q * len(ordered)))]


def test_t27_p5_cumple_p95_menor_de_200_ms_con_150_usuarios(api_https, superuser):
    base, ca = api_https
    sids, times = asyncio.run(run(base, ca))
    p50, p95 = percentile(times, 0.50), percentile(times, 0.95)
    print(
        f"\nNUKYRO-CARGA usuarios={USERS} pausa_s={PAUSE} decisiones={len(times)} "
        f"p50_ms={p50 * 1000:.1f} p95_ms={p95 * 1000:.1f} max_ms={max(times) * 1000:.1f}"
    )
    assert len(times) == USERS * len(STEPS)
    # El reintento con carga no duplica: cada sesión tiene exactamente sus 8 decisiones
    counts = superuser.execute(
        "SELECT count(*) FROM nukyro.session_decisions WHERE session_id = ANY(%s::uuid[]) "
        "GROUP BY session_id",
        (sids,),
    ).fetchall()
    assert len(counts) == USERS and {c for (c,) in counts} == {len(STEPS)}
    assert p95 < P95_LIMIT, f"P95 de {p95 * 1000:.1f} ms"
