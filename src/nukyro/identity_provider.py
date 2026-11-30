"""Operaciones del proveedor de identidad que requieren consultar su estado.

Dos implementaciones con la misma interfaz (`has_identity`, `delete_identity`): el emisor simulado
en local (D-34) y Amazon Cognito en producción (D-50). `provider_from_env` elige según el entorno.
"""

import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import jwt


class ProviderUnavailable(Exception):
    """El proveedor no pudo confirmar el estado de la identidad."""


class LocalIdentityProvider:
    def __init__(self, url: str, admin_key: str = ""):
        self.url = url.rstrip("/")
        self.admin_key = admin_key

    def _send(self, request: Request, *, absent_status: int) -> bool:
        try:
            with urlopen(request, timeout=5) as response:  # noqa: S310 (URL del operador)
                if response.status == 200:
                    return True
        except HTTPError as error:
            if error.code == absent_status:
                return False
        except (URLError, OSError):
            pass
        raise ProviderUnavailable

    def has_identity(self, token: str) -> bool:
        request = Request(
            f"{self.url}/subjects/status",
            method="POST",
            headers={"Authorization": f"Bearer {token}"},
        )
        return self._send(request, absent_status=404)

    def delete_identity(self, subject: str) -> None:
        request = Request(
            f"{self.url}/subjects",
            data=json.dumps({"sub": subject}).encode(),
            method="DELETE",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.admin_key}",
            },
        )
        self._send(request, absent_status=404)


class CognitoIdentityProvider:
    """Amazon Cognito. El nombre de usuario del pool es el `sub` (pool con atributo de correo).

    Las credenciales salen del rol de la instancia: el permiso se limita a AdminGetUser y
    AdminDeleteUser sobre este pool.
    """

    def __init__(self, user_pool_id: str, client=None):
        self.user_pool_id = user_pool_id
        if client is None:
            import boto3  # solo en producción: en local no hace falta

            region = user_pool_id.split("_", 1)[0]
            client = boto3.client("cognito-idp", region_name=region)
        self.client = client

    def _call(self, operation: str, subject: str) -> bool:
        """True si la identidad existe y False si no. Cualquier otra falla: ProviderUnavailable."""
        try:
            getattr(self.client, operation)(UserPoolId=self.user_pool_id, Username=subject)
            return True
        except Exception as error:  # botocore.exceptions.ClientError o de red
            code = getattr(error, "response", {}).get("Error", {}).get("Code")
            if code == "UserNotFoundException":
                return False
            raise ProviderUnavailable from None

    def has_identity(self, token: str) -> bool:
        # El token ya pasó por OidcVerifier: aquí solo se lee su sujeto
        subject = jwt.decode(token, options={"verify_signature": False}).get("sub")
        if not isinstance(subject, str) or not subject:
            return False
        return self._call("admin_get_user", subject)

    def delete_identity(self, subject: str) -> None:
        self._call("admin_delete_user", subject)  # si ya no existía, el resultado es el mismo


def provider_from_env(env=None, *, with_admin_key: bool = False):
    """Cognito con NUKYRO_COGNITO_USER_POOL_ID; si no, el emisor local con su URL; si no, None."""
    env = os.environ if env is None else env
    pool = env.get("NUKYRO_COGNITO_USER_POOL_ID")
    if pool:
        return CognitoIdentityProvider(pool)
    url = env.get("NUKYRO_LOCAL_IDENTITY_URL")
    if not url:
        return None
    if with_admin_key:
        key = env.get("NUKYRO_LOCAL_IDENTITY_ADMIN_KEY")
        return LocalIdentityProvider(url, key) if key else None
    return LocalIdentityProvider(url)
