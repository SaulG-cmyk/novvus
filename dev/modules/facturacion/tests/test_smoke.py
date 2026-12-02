"""Pruebas de humo del módulo facturación."""

from pathlib import Path

from novvus_sdk.manifest import Manifest


def test_manifest_is_valid() -> None:
    manifest = Manifest.load(Path(__file__).resolve().parents[1] / "novvus.toml")
    assert manifest.module.id == "facturacion"
