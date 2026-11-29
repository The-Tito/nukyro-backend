"""Registro de bajas fuera de la base respaldada (T-27, A-12, RNF-14).

Restaurar un respaldo anterior a una baja devolvería a esa persona. Por eso cada baja pedida por la
persona se anota aquí antes de confirmarse en la base. Al restaurar se vuelven a aplicar
(`python -m nukyro.cli replay-erasures`). Solo se guarda el uuid interno, el tipo y la fecha, sin
correo ni nombre, y la retención borra las líneas con más de 7 días, la vida del respaldo más
antiguo. Las caducidades y los bloqueos por inactividad no se anotan: se repiten solos al correr la
retención después de restaurar.

Si el registro está configurado y no se puede escribir, la baja falla: es preferible a una baja que
un respaldo podría deshacer.
"""

import fcntl
import json
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID

KINDS = ("participant_erased", "participant_excluded", "account_cancelled", "account_revoked")
RETENTION = timedelta(days=7)


class ErasureLedger:
    def __init__(self, path: Path) -> None:
        self.path = path

    def record(self, kind: str, subject: UUID, at: datetime | None = None) -> None:
        if kind not in KINDS:
            raise ValueError(f"Tipo de baja desconocido: {kind}")
        moment = (at or datetime.now(UTC)).astimezone(UTC).isoformat()
        line = json.dumps({"kind": kind, "id": str(subject), "at": moment}) + "\n"
        with open(self.path, "a", encoding="utf-8") as file:
            fcntl.flock(file, fcntl.LOCK_EX)
            file.write(line)
            file.flush()
            os.fsync(file.fileno())

    def entries(self) -> list[dict]:
        if not self.path.exists():
            return []
        with open(self.path, encoding="utf-8") as file:
            fcntl.flock(file, fcntl.LOCK_SH)
            return [json.loads(line) for line in file if line.strip()]

    def prune(self, now: datetime) -> int:
        """Borra las líneas más viejas que el respaldo más antiguo que se conserva."""
        if not self.path.exists():
            return 0
        cutoff = now - RETENTION
        with open(self.path, "r+", encoding="utf-8") as file:
            fcntl.flock(file, fcntl.LOCK_EX)
            lines = [line for line in file if line.strip()]
            kept = [
                line for line in lines if datetime.fromisoformat(json.loads(line)["at"]) > cutoff
            ]
            file.seek(0)
            file.writelines(kept)
            file.truncate()
            file.flush()
            os.fsync(file.fileno())
        return len(lines) - len(kept)


def from_env() -> ErasureLedger | None:
    path = os.environ.get("NUKYRO_ERASURE_LEDGER")
    return ErasureLedger(Path(path)) if path else None
