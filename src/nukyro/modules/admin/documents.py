"""Almacén local del documento de identidad de ARCO (A-11, RF-086, D-15).

Interfaz pequeña para cambiarla después por S3: guardar y borrar. El borrado es idempotente: si el
archivo ya no existe se toma por borrado, así que repetir el cierre de una solicitud es seguro.
"""

import os
import re
import secrets
from pathlib import Path
from uuid import UUID

MAX_BYTES = 5 * 1024 * 1024
# Tipo declarado -> (firma inicial del archivo, extensión)
SIGNATURES = {
    "application/pdf": (b"%PDF-", "pdf"),
    "image/png": (b"\x89PNG\r\n\x1a\n", "png"),
    "image/jpeg": (b"\xff\xd8\xff", "jpg"),
}
KEY = re.compile(r"[0-9a-f-]{36}/[0-9a-f]{32}\.(pdf|jpg|png)")


class InvalidDocument(Exception):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def extension_for(content_type: str | None, data: bytes) -> str:
    """Acepta solo PDF, JPG o PNG de hasta 5 MB cuyo contenido coincide con el tipo declarado."""
    declared = (content_type or "").split(";")[0].strip().lower()
    if declared not in SIGNATURES:
        raise InvalidDocument("invalid_document")
    if len(data) > MAX_BYTES:
        raise InvalidDocument("document_too_large")
    signature, extension = SIGNATURES[declared]
    if not data.startswith(signature):
        raise InvalidDocument("invalid_document")
    return extension


class LocalDocumentStore:
    def __init__(self, root: Path) -> None:
        self.root = root

    def _path(self, key: str) -> Path:
        if not KEY.fullmatch(key):
            raise ValueError("Clave de documento no válida")
        return self.root / key

    def save(self, request_id: UUID, data: bytes, extension: str) -> str:
        key = f"{request_id}/{secrets.token_hex(16)}.{extension}"
        path = self._path(key)
        path.parent.mkdir(mode=0o700, exist_ok=True)
        partial = path.with_name(path.name + ".partial")
        descriptor = os.open(partial, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            with os.fdopen(descriptor, "wb") as file:
                file.write(data)
                file.flush()
                os.fsync(file.fileno())
            os.replace(partial, path)
        except BaseException:
            partial.unlink(missing_ok=True)
            raise
        return key

    def exists(self, key: str) -> bool:
        return self._path(key).is_file()

    def delete(self, key: str) -> None:
        path = self._path(key)
        path.unlink(missing_ok=True)
        try:
            path.parent.rmdir()
        except OSError:
            pass  # la carpeta no está vacía o ya no existe
