#!/usr/bin/env python3
"""Tests de la etapa 9C v4: correcciones de clasificaciones en la seccion 14.

Todo se mide sobre los artefactos reales del repositorio (catalog JSON +
herramientas de tools/ledger_extract/).
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from tools.ledger_extract.evo_exclusive_capabilities import (
    EVO_EXCLUSIVE_CAPABILITY_IDS,
)
from tools.ledger_extract.generate_coverage_matrix import load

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


def test_capacidades_evo_exclusivas_no_tienen_id_de_origen() -> None:
    data = load()
    source_tables = (
        "winutil-items",
        "winutil-apps",
        "atlas-toggles",
        "atlas-manifest",
        "atlas-reg-entries",
        "atlas-effects",
        "winutil-tweak-ops",
    )
    source_ids = {
        row["item_id"]
        for table in source_tables
        for row in data[table]
        if row.get("item_id")
    }
    assert EVO_EXCLUSIVE_CAPABILITY_IDS.isdisjoint(source_ids)


def test_capacidades_evo_exclusivas_existen_en_catalogo_y_lista_actualizada() -> None:
    catalog_ids = set()
    for path in sorted((ROOT / "catalog" / "capabilities").glob("*.json")):
        catalog_ids.update(_caps(path))
    assert EVO_EXCLUSIVE_CAPABILITY_IDS <= catalog_ids
    assert "repair.ntp-fix" in EVO_EXCLUSIVE_CAPABILITY_IDS
    assert "repair.windows-update-reset" not in EVO_EXCLUSIVE_CAPABILITY_IDS
    assert "updates.windows-update.reset" not in EVO_EXCLUSIVE_CAPABILITY_IDS


def test_no_auto_reboot_solo_declara_los_dos_efectos_de_registro_medidos() -> None:
    caps = _caps(CATALOG12)
    c = caps["updates.no-auto-reboot"]
    actions = c["actions"]
    assert {(a["valueName"], a["operation"], a["value"]) for a in actions} == {
        ("AUPowerManagement", "Set", "0"),
        ("NoAutoRebootWithLoggedOnUsers", "Set", "1"),
    }
    assert "AUOptions=4" in c["technicalNote"]
    assert "atlas:manifest:qol/windows-update/disable-auto-reboot" in c["provenance"]


def test_update_orchestrator_se_registra_aparte_de_no_auto_reboot() -> None:
    caps = _caps(CATALOG12)
    c = caps["updates.windows-update.mode-tasks-and-files"]
    assert c["state"] == "Specified"
    assert c["actions"] == []
    for task in ("Schedule Scan", "USO_UxBroker", "Reboot"):
        assert task in c["technicalNote"]
    assert "Disable-ScheduledTask" in c["technicalNote"]
    assert "Enable-ScheduledTask" in c["technicalNote"]
    assert len(caps["updates.no-auto-reboot"]["actions"]) == 2


def test_effects_composite_seccion14_separados_por_efecto_real() -> None:
    caps = _caps(CATALOG14)
    expected = {
        "452": "repair.system-corruption-scan",
        "468": "repair.atlas-network-defaults",
        "472": "repair.windows-components",
        "474": "privacy.telemetry.no-telemetry-package",
    }
    rows = [line.split("\t") for line in (ROOT / "inventory/ledger/inventory-reconciliation.tsv")
            .read_text(encoding="utf-8").splitlines()[1:]]
    for line_number, capability_id in expected.items():
        row = next(row for row in rows if row[0] == "14" and row[1] == line_number)
        assert row[4] == "Mapped"
        assert row[5] == capability_id
        assert capability_id in caps
        assert caps[capability_id]["state"] == "Specified"
        assert caps[capability_id]["actions"] == []
    assert "chkdsk /scan /perf, sfc /scannow y" in caps[expected["452"]]["technicalNote"]
    assert "DISM /Online" in caps[expected["472"]]["technicalNote"]
    assert "No detiene DiagTrack" in caps[expected["474"]]["technicalNote"]
    assert "repair.network-configuration-reset" != expected["468"]


def test_ntp_fix_no_se_confunde_con_configuracion_ntp_por_registro() -> None:
    caps = _caps(CATALOG14)
    ntp_fix = caps["repair.ntp-fix"]
    assert ntp_fix["state"] == "Specified"
    assert ntp_fix["actions"] == []
    assert "manualpeerlist" in ntp_fix["technicalNote"]
    section9 = _caps(ROOT / "catalog/capabilities/section9_system_registry.json")
    ntp_servers = section9["system.time.ntp-servers"]
    assert ntp_servers["id"] != ntp_fix["id"]
    assert any(action.get("valueName") == "NtpServer" for action in ntp_servers["actions"])
