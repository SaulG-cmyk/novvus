"""Pruebas de la capa de identidad, sin base de datos ni red.

Se ejecutan con `pytest academico/tests` desde la raíz del repositorio.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import auth_core


def test_hash_de_contrasena_ida_y_vuelta() -> None:
    hash_generado = auth_core.hash_password("ClaveSegura2026")
    assert hash_generado.startswith("scrypt$")
    assert auth_core.verify_password("ClaveSegura2026", hash_generado)
    assert not auth_core.verify_password("ClaveSegura2027", hash_generado)


def test_hash_invalido_no_lanza_excepcion() -> None:
    assert not auth_core.verify_password("x", "")
    assert not auth_core.verify_password("x", "texto-plano")


def test_politica_de_contrasena() -> None:
    assert auth_core.validar_password("Corta1") is not None
    assert auth_core.validar_password("solamenteletras") is not None
    assert auth_core.validar_password("1234567890") is not None
    assert auth_core.validar_password("ClaveSegura2026") is None


def test_tokens_son_opacos_y_unicos() -> None:
    primero = auth_core.nuevo_token()
    segundo = auth_core.nuevo_token()
    assert primero != segundo
    assert len(primero) >= 40
    assert auth_core.hash_token(primero) == auth_core.hash_token(primero)
    assert auth_core.hash_token(primero) != primero


def test_matriz_de_permisos_por_rol() -> None:
    assert auth_core.puede("admin", "facturacion", "admin")
    assert auth_core.puede("finanzas", "facturacion", "write")
    assert auth_core.puede("finanzas", "inventario", "read")
    assert not auth_core.puede("finanzas", "inventario", "write")
    assert auth_core.puede("almacen", "logistica", "write")
    assert not auth_core.puede("almacen", "reclutamiento", "read")
    assert auth_core.puede("lectura", "auditorias", "read")
    assert not auth_core.puede("lectura", "auditorias", "write")
    assert not auth_core.puede("inexistente", "facturacion", "read")
    assert not auth_core.puede("admin", "facturacion", "borrar")


def test_modulos_permitidos_respetan_el_orden() -> None:
    assert auth_core.modulos_permitidos("admin") == list(auth_core.MODULOS)
    assert auth_core.modulos_permitidos("rrhh") == ["automatizacion", "reclutamiento"]
    assert "reclutamiento" not in auth_core.modulos_permitidos("finanzas")


def test_los_roles_solo_referencian_modulos_conocidos() -> None:
    for definicion in auth_core.ROLES.values():
        for modulo in definicion["modulos"]:
            assert modulo == "*" or modulo in auth_core.MODULOS
    assert auth_core.es_admin("admin")
    assert not auth_core.es_admin("auditor")


def test_permisos_de_no_expone_la_definicion_interna() -> None:
    permisos = auth_core.permisos_de("finanzas")
    permisos["facturacion"].append("admin")
    assert not auth_core.puede("finanzas", "facturacion", "admin")
