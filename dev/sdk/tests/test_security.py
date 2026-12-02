"""Pruebas del contrato de seguridad del SDK: firma HMAC y permisos."""

from __future__ import annotations

import hashlib
import hmac
from uuid import uuid4

import pytest
from fastapi import HTTPException

from novvus_sdk.context import RequestContext
from novvus_sdk.security import enforce, requires, sign

SECRET = "secreto-de-prueba"
USER = "00000000-0000-0000-0000-000000000001"
ORG = "01a1a51b-372e-74f3-b194-1b03e034628e"


def test_sign_is_deterministic() -> None:
    primera = sign(SECRET, USER, ORG, "*", 1700000000, "GET", "/api/x")
    segunda = sign(SECRET, USER, ORG, "*", 1700000000, "GET", "/api/x")
    assert primera == segunda
    assert len(primera) == 64
    assert all(c in "0123456789abcdef" for c in primera)


def test_sign_matches_hmac_sha256_of_the_canonical_string() -> None:
    canonical = f"{USER}\n{ORG}\n*\n1700000000\nGET\n/api/x"
    esperado = hmac.new(SECRET.encode(), canonical.encode(), hashlib.sha256).hexdigest()
    assert sign(SECRET, USER, ORG, "*", 1700000000, "GET", "/api/x") == esperado


def test_sign_changes_with_the_method_and_the_path() -> None:
    base = sign(SECRET, USER, ORG, "*", 1700000000, "GET", "/api/x")
    assert base != sign(SECRET, USER, ORG, "*", 1700000000, "POST", "/api/x")
    assert base != sign(SECRET, USER, ORG, "*", 1700000000, "GET", "/api/y")


def _context(*permissions: str) -> RequestContext:
    return RequestContext(org_id=uuid4(), user_id=None, permissions=frozenset(permissions))


def test_exact_permission_is_allowed() -> None:
    assert _context("facturacion.invoices.read").is_allowed("facturacion.invoices.read")


def test_wildcard_permission_is_allowed() -> None:
    assert _context("facturacion.*").is_allowed("facturacion.invoices.read")


def test_other_permission_is_denied() -> None:
    assert not _context("facturacion.invoices.read").is_allowed("facturacion.invoices.write")


def test_enforce_outside_a_request_raises_runtime_error() -> None:
    with pytest.raises(RuntimeError):
        enforce("facturacion.invoices.read")


def test_requires_rejects_synchronous_functions() -> None:
    with pytest.raises(TypeError):

        @requires("facturacion.invoices.read")
        def endpoint() -> None:  # pragma: no cover - el decorador falla antes
            return None


def test_requires_enforces_permission_inside_a_request() -> None:
    from novvus_sdk.context import reset_context, set_context

    token = set_context(_context("facturacion.*"))
    try:

        @requires("facturacion.invoices.write")
        async def endpoint() -> str:
            return "ok"

        import asyncio

        assert asyncio.run(endpoint()) == "ok"
    finally:
        reset_context(token)


def test_requires_raises_403_without_permission() -> None:
    import asyncio

    from novvus_sdk.context import reset_context, set_context

    token = set_context(_context("facturacion.invoices.read"))
    try:

        @requires("facturacion.invoices.write")
        async def endpoint() -> str:  # pragma: no cover - no se ejecuta
            return "ok"

        with pytest.raises(HTTPException) as fallo:
            asyncio.run(endpoint())
        assert fallo.value.status_code == 403
    finally:
        reset_context(token)
