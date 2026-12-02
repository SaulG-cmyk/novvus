"""Pruebas de los manifiestos novvus.toml de los seis módulos."""

from __future__ import annotations

from pathlib import Path

import pytest

from novvus_sdk.manifest import Manifest

MODULES = Path(__file__).resolve().parents[2] / "modules"
MANIFESTS = sorted(MODULES.glob("*/novvus.toml"))


def test_hay_seis_manifiestos() -> None:
    assert len(MANIFESTS) == 6


@pytest.mark.parametrize("path", MANIFESTS, ids=lambda p: p.parent.name)
def test_el_manifiesto_es_valido_y_coincide_con_su_directorio(path: Path) -> None:
    manifest = Manifest.load(path)
    assert manifest.module.id == path.parent.name
    assert manifest.module.version
    assert manifest.runtime.port > 0


@pytest.mark.parametrize("path", MANIFESTS, ids=lambda p: p.parent.name)
def test_cada_manifiesto_declara_permisos(path: Path) -> None:
    manifest = Manifest.load(path)
    assert manifest.permissions, f"{path.parent.name} no declara permisos"
