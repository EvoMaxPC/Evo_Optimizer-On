#!/usr/bin/env python3
"""Tests de la etapa 9C v4: correcciones de clasificaciones en la seccion 14.

Todo se mide sobre los artefactos reales del repositorio (catalog JSON +
herramientas de tools/ledger_extract/).
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CATALOG14 = ROOT / "catalog" / "capabilities" / "section14_repair_diagnostic.json"
CATALOG12 = ROOT / "catalog" / "capabilities" / "section12_windows_update.json"


def _caps(path: Path) -> dict[str, dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return {c["id"]: c for c in data["capabilities"]}


def test_ntp_fix_esta_en_catalogo_seccion14_con_clasificacion_correcta() -> None:
    caps = _caps(CATALOG14)
    assert "repair.ntp-fix" in caps, "repair.ntp-fix debe existir en seccion 14"
    c = caps["repair.ntp-fix"]
    assert c["reversibility"] == "NothingToRestore", c["id"]
    assert c["risk"] == "Low", c["id"]
    assert c["confirmation"] == "SimpleClick", c["id"]


def test_windows_update_reset_esta_en_catalogo_seccion12() -> None:
    caps = _caps(CATALOG12)
    assert "updates.windows-update.reset" in caps, (
        "updates.windows-update.reset debe existir en seccion 12"
    )


def test_windows_update_reset_no_esta_en_catalogo_seccion14() -> None:
    caps = _caps(CATALOG14)
    assert "repair.windows-update-reset" not in caps, (
        "repair.windows-update-reset fue eliminado de seccion 14"
    )
    assert "updates.windows-update.reset" not in caps, (
        "updates.windows-update.reset pertenece a seccion 12, no a seccion 14"
    )


def test_explorer_restart_y_microsoft_store_reset_son_nothing_to_restore() -> None:
    caps = _caps(CATALOG14)
    for cid in ("repair.explorer-restart", "repair.microsoft-store-reset"):
        assert cid in caps, cid
        c = caps[cid]
        assert c["reversibility"] == "NothingToRestore", cid
        assert c["risk"] == "Low", cid
        assert c["confirmation"] == "SimpleClick", cid
