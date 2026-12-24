
import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from typing import Any

from dotenv import load_dotenv
from fastapi import Header, HTTPException

load_dotenv()

_secret = os.getenv("APP_SECRET")

if not _secret:
    raise RuntimeError(
        "APP_SECRET is missing. Add APP_SECRET to your backend .env file."
    )

_secret = _secret.encode("utf-8")


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt, 310_000
    )
    return (
        f"{base64.urlsafe_b64encode(salt).decode()}$"
        f"{base64.urlsafe_b64encode(digest).decode()}"
    )


def verify_password(password: str, stored: str) -> bool:
    try:
        salt_text, digest_text = stored.split("$", 1)
        salt = base64.urlsafe_b64decode(salt_text)
        expected = base64.urlsafe_b64decode(digest_text)
        actual = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), salt, 310_000
        )
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def create_token(user_id: str) -> str:
    now = int(time.time())

    header = _b64(json.dumps({
        "alg": "HS256",
        "typ": "JWT"
    }, separators=(",", ":")).encode())

    payload = _b64(json.dumps({
        "sub": user_id,
        "iat": now,
        "exp": now + 86400
    }, separators=(",", ":")).encode())

    message = f"{header}.{payload}".encode()

    signature = _b64(
        hmac.new(_secret, message, hashlib.sha256).digest()
    )

    return f"{header}.{payload}.{signature}"


def decode_token(token: str) -> dict[str, Any]:
    try:
        header, payload, signature = token.split(".")

        message = f"{header}.{payload}".encode()

        expected = _b64(
            hmac.new(_secret, message, hashlib.sha256).digest()
        )

        if not hmac.compare_digest(signature, expected):
            raise ValueError("Invalid signature")

        claims = json.loads(
            base64.urlsafe_b64decode(
                payload + "=" * (-len(payload) % 4)
            )
        )

        if claims.get("exp", 0) <= int(time.time()):
            raise ValueError("Expired token")

        if not claims.get("sub"):
            raise ValueError("Missing user ID")

        return claims

    except (
        ValueError,
        TypeError,
        json.JSONDecodeError,
        UnicodeDecodeError
    ) as exc:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token"
        ) from exc


def current_user(
    authorization: str | None = Header(default=None)
) -> dict[str, str]:

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    token = authorization[7:].strip()
    claims = decode_token(token)

    return {"id": str(claims["sub"])}
