"""Arranque de la API con varios procesos (T-27). Uso: python -m nukyro.serve

Con `uvicorn --workers`, cada proceso hereda un socket sin protocolo declarado y asyncio no le
activa TCP_NODELAY: la respuesta sale en dos escrituras y la segunda espera el ACK retrasado del
proxy (unos 40 ms por petición). Aquí cada proceso abre su propio socket TCP con SO_REUSEPORT (el
kernel reparte las conexiones) y asyncio sí activa TCP_NODELAY. Si un proceso termina, se detienen
todos y el contenedor sale con error en lugar de quedar a medias.
"""

import multiprocessing
import multiprocessing.connection
import os
import signal
import socket
import sys

import uvicorn

HOST, PORT = "0.0.0.0", 8000


def _socket() -> socket.socket:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
    sock.bind((HOST, PORT))
    return sock


def _worker() -> None:
    config = uvicorn.Config("nukyro.main:app", access_log=False, proxy_headers=False)
    uvicorn.Server(config).run(sockets=[_socket()])


def main() -> int:
    workers = int(os.environ.get("WEB_CONCURRENCY") or 1)
    if workers < 1:
        raise SystemExit("WEB_CONCURRENCY debe ser al menos 1")
    if workers == 1:
        _worker()
        return 0
    context = multiprocessing.get_context("spawn")
    children = [context.Process(target=_worker, daemon=False) for _ in range(workers)]
    for child in children:
        child.start()

    def stop(signum, _frame):
        for child in children:
            if child.is_alive():
                os.kill(child.pid, signal.SIGTERM)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    sentinels = {child.sentinel: child for child in children}
    status = 0
    while sentinels:
        ready = multiprocessing.connection.wait(list(sentinels))
        for sentinel in ready:
            child = sentinels.pop(sentinel)
            if child.exitcode:
                status = 1
            stop(signal.SIGTERM, None)  # uno terminó: se detienen los demás
    return status


if __name__ == "__main__":
    sys.exit(main())
