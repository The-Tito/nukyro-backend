"""T-25: plazos hábiles y documento de identidad de ARCO, sin base ni HTTP (RF-085, RF-086, D-43).

Las fechas esperadas se contaron a mano sobre el calendario de 2026 de la SABG (ACU-SABG-2026).
"""

from datetime import date
from uuid import uuid4

import pytest

from nukyro.modules.admin import deadlines
from nukyro.modules.admin.documents import (
    MAX_BYTES,
    InvalidDocument,
    LocalDocumentStore,
    extension_for,
)

SABG_2026 = deadlines.Calendar(
    holidays=frozenset(
        date.fromisoformat(d)
        for d in (
            "2026-01-01",
            "2026-01-02",
            "2026-01-05",
            "2026-01-06",
            "2026-02-02",
            "2026-03-16",
            "2026-04-02",
            "2026-04-03",
            "2026-05-01",
            "2026-05-05",
            "2026-09-16",
            "2026-11-02",
            "2026-11-16",
        )
    ),
    covered=((date(2026, 1, 1), date(2026, 11, 30)),),
)
D = date.fromisoformat


def test_veinte_dias_habiles_cuentan_el_dia_de_recepcion_y_saltan_el_16_de_marzo():
    assert deadlines.response_due(SABG_2026, D("2026-03-02")) == deadlines.Deadline(
        D("2026-03-30"), True
    )


def test_recibida_en_sabado_empieza_el_lunes_y_salta_el_2_y_3_de_abril():
    assert deadlines.response_due(SABG_2026, D("2026-03-07")).due_on == D("2026-04-08")


def test_requerimiento_dentro_de_cinco_dias_siguientes_a_la_recepcion():
    assert deadlines.info_request_limit(SABG_2026, D("2026-03-02")).due_on == D("2026-03-09")


def test_el_titular_tiene_diez_dias_siguientes_al_requerimiento():
    assert deadlines.info_due(SABG_2026, D("2026-03-09")).due_on == D("2026-03-24")


def test_tras_el_requerimiento_el_plazo_de_veinte_vuelve_a_correr_completo():
    # Atendido el 2026-03-24: corre desde el día siguiente, no desde la recepción
    assert deadlines.response_due_after_info(SABG_2026, D("2026-03-24")).due_on == D("2026-04-23")


def test_quince_dias_para_hacer_efectivo_saltan_el_1_y_el_5_de_mayo():
    assert deadlines.execution_due(SABG_2026, D("2026-04-30")).due_on == D("2026-05-25")


def test_la_ampliacion_suma_un_periodo_igual_desde_el_dia_siguiente_al_vencimiento():
    original = deadlines.response_due(SABG_2026, D("2026-03-02")).due_on
    assert deadlines.extension(SABG_2026, original, deadlines.RESPONSE_DAYS).due_on == D(
        "2026-04-29"
    )
    assert deadlines.extension(SABG_2026, D("2026-05-25"), deadlines.EXECUTION_DAYS).due_on == D(
        "2026-06-15"
    )


def test_un_plazo_que_cruza_a_diciembre_de_2026_avisa_que_el_calendario_esta_incompleto():
    result = deadlines.response_due(SABG_2026, D("2026-11-20"))
    # Sin acuerdo para diciembre solo cuentan los fines de semana
    assert result == deadlines.Deadline(D("2026-12-17"), False)
    assert not SABG_2026.covers(D("2026-11-20"), result.due_on)
    assert SABG_2026.covers(D("2026-03-02"), D("2026-03-30"))


def test_el_ultimo_dia_no_esta_vencido_y_el_siguiente_si():
    due = deadlines.response_due(SABG_2026, D("2026-03-02")).due_on
    assert not D("2026-03-30") > due
    assert D("2026-03-31") > due


def test_un_plazo_de_cero_dias_no_existe():
    with pytest.raises(ValueError):
        deadlines.count_from(SABG_2026, D("2026-03-02"), 0)


PDF = b"%PDF-1.7\n" + b"0" * 32
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 32
JPG = b"\xff\xd8\xff\xe0" + b"0" * 32


@pytest.mark.parametrize(
    ("content_type", "data", "extension"),
    [
        ("application/pdf", PDF, "pdf"),
        ("image/png; charset=binary", PNG, "png"),
        ("image/jpeg", JPG, "jpg"),
    ],
)
def test_se_aceptan_pdf_png_y_jpg_con_su_firma(content_type, data, extension):
    assert extension_for(content_type, data) == extension


@pytest.mark.parametrize(
    ("content_type", "data", "code"),
    [
        ("application/pdf", PNG, "invalid_document"),  # el tipo declarado no coincide
        ("image/png", b"MZ\x90\x00" + b"0" * 32, "invalid_document"),  # un programa disfrazado
        ("image/gif", b"GIF89a", "invalid_document"),
        (None, PDF, "invalid_document"),
        ("application/pdf", b"", "invalid_document"),
        ("application/pdf", b"%PDF-" + b"0" * MAX_BYTES, "document_too_large"),
    ],
)
def test_se_rechaza_otro_tipo_una_firma_falsa_o_mas_de_cinco_mb(content_type, data, code):
    with pytest.raises(InvalidDocument) as error:
        extension_for(content_type, data)
    assert error.value.code == code


def test_el_almacen_guarda_con_permisos_privados_y_borra_dos_veces_sin_fallar(tmp_path):
    store = LocalDocumentStore(tmp_path)
    request_id = uuid4()
    key = store.save(request_id, PDF, "pdf")
    path = tmp_path / key
    assert path.read_bytes() == PDF and (path.stat().st_mode & 0o777) == 0o600
    assert store.exists(key)
    store.delete(key)
    store.delete(key)  # cerrar de nuevo con el archivo ya borrado no falla (RF-086)
    assert not store.exists(key) and not (tmp_path / str(request_id)).exists()


@pytest.mark.parametrize("key", ["../etc/passwd", "a/b.pdf", f"{uuid4()}/{'0' * 32}.exe"])
def test_el_almacen_no_acepta_rutas_fuera_de_su_formato(tmp_path, key):
    with pytest.raises(ValueError):
        LocalDocumentStore(tmp_path).delete(key)
