"""T-30: adaptador de Cognito para producción, con un doble del cliente de boto3 (D-50, D-35)."""

import jwt
import pytest

from nukyro.identity_provider import (
    CognitoIdentityProvider,
    LocalIdentityProvider,
    ProviderUnavailable,
    provider_from_env,
)

POOL = "us-east-1_Prueba123"


class ClientError(Exception):
    """Imita botocore.exceptions.ClientError: trae el código en `response`."""

    def __init__(self, code: str):
        super().__init__(code)
        self.response = {"Error": {"Code": code}}


class FakeCognito:
    def __init__(self, users=(), fail: str | None = None):
        self.users, self.fail, self.calls = set(users), fail, []

    def _lookup(self, op, UserPoolId, Username):
        self.calls.append((op, UserPoolId, Username))
        if self.fail:
            raise ClientError(self.fail) if self.fail != "network" else OSError("sin red")
        if Username not in self.users:
            raise ClientError("UserNotFoundException")

    def admin_get_user(self, **kw):
        self._lookup("get", **kw)

    def admin_delete_user(self, **kw):
        self._lookup("delete", **kw)
        self.users.discard(kw["Username"])


def token(sub: str | None) -> str:
    claims = {} if sub is None else {"sub": sub}
    return jwt.encode(claims, "no-importa", algorithm="HS256")


def test_identidad_existente_y_ausente():
    fake = FakeCognito(users={"sub-1"})
    provider = CognitoIdentityProvider(POOL, client=fake)
    assert provider.has_identity(token("sub-1")) is True
    assert provider.has_identity(token("sub-2")) is False
    assert fake.calls == [("get", POOL, "sub-1"), ("get", POOL, "sub-2")]


def test_token_sin_sujeto_no_consulta_al_proveedor():
    fake = FakeCognito()
    assert CognitoIdentityProvider(POOL, client=fake).has_identity(token(None)) is False
    assert fake.calls == []


def test_borrar_es_idempotente():
    fake = FakeCognito(users={"sub-1"})
    provider = CognitoIdentityProvider(POOL, client=fake)
    provider.delete_identity("sub-1")
    provider.delete_identity("sub-1")  # ya no existe: no es error
    assert fake.users == set()


@pytest.mark.parametrize("fail", ["AccessDeniedException", "TooManyRequestsException", "network"])
def test_cualquier_otra_falla_es_proveedor_no_disponible(fail):
    provider = CognitoIdentityProvider(POOL, client=FakeCognito(users={"sub-1"}, fail=fail))
    with pytest.raises(ProviderUnavailable):
        provider.has_identity(token("sub-1"))
    with pytest.raises(ProviderUnavailable):
        provider.delete_identity("sub-1")  # la purga no avanza si no se confirmó el borrado


def test_eleccion_del_proveedor_por_entorno(monkeypatch):
    monkeypatch.setattr(CognitoIdentityProvider, "__init__", lambda self, pool: None)
    cognito = provider_from_env(
        {"NUKYRO_COGNITO_USER_POOL_ID": POOL, "NUKYRO_LOCAL_IDENTITY_URL": "x"}
    )
    assert isinstance(cognito, CognitoIdentityProvider)
    assert isinstance(
        provider_from_env({"NUKYRO_LOCAL_IDENTITY_URL": "http://i"}), LocalIdentityProvider
    )
    assert provider_from_env({"NUKYRO_LOCAL_IDENTITY_URL": "http://i"}, with_admin_key=True) is None
    local = provider_from_env(
        {"NUKYRO_LOCAL_IDENTITY_URL": "http://i", "NUKYRO_LOCAL_IDENTITY_ADMIN_KEY": "k"},
        with_admin_key=True,
    )
    assert isinstance(local, LocalIdentityProvider) and local.admin_key == "k"
    assert provider_from_env({}) is None
