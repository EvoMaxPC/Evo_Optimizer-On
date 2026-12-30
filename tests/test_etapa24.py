import json, pathlib, re, subprocess, sys, csv, collections

ROOT = pathlib.Path(__file__).resolve().parents[1]
CAT16 = ROOT / "catalog" / "capabilities" / "section16_installation.json"
LEDGER = ROOT / "inventory" / "ledger" / "inventory-reconciliation.tsv"
VERIFY = ROOT / "tools" / "ledger_extract" / "verify_catalog_coverage.py"

EXPECTED_IDS = sorted([
    "component.servicing",
    "config.import-export",
    "detection.drift-detection",
    "health.check",
    "install.ame-wizard",
    "install.build.pipeline",
    "install.phase.appx-support",
    "install.phase.choices",
    "install.phase.components",
    "install.phase.environment",
    "install.phase.features",
    "install.phase.services",
    "install.phase.shell-refresh",
    "install.phase.software",
    "install.phase.tweaks",
    "install.pre-install",
    "iso.create",
    "iso.inject",
    "manager.playbook",
    "operations.log",
    "package.verification",
    "powershell.module-initialization",
    "presets.apply",
    "session.plan",
    "state.persistence",
    "system.error-handling",
    "system.undo",
    "system.upgrade",
    "tasks.background",
    "trustedinstaller.broker",
    "ui.initialization",
    "users.initialize",
    "windows.transition",
])  # DESVIACIÓN: ame-wizard, drift-detection, error-handling, undo normalizados a IDs válidos con punto

def test_section16_exists_and_33_caps():
    assert CAT16.is_file(), "section16_installation.json no existe"
    data = json.loads(CAT16.read_text(encoding='utf-8'))
    caps = data.get("capabilities", [])
    assert len(caps) == 33, f"esperado 33, got {len(caps)}"
    for c in caps:
        assert c["sectionId"] == 16, f"{c['id']} sectionId !=16"
        assert c["state"] == "Specified", f"{c['id']} state !=Specified"
        assert c.get("actions", []) == [], f"{c['id']} actions no vacío"
    ids = sorted(c["id"] for c in caps)
    assert ids == EXPECTED_IDS, f"ids distintos: {ids}"

def test_ledger_seccion_16():
    rows = list(csv.DictReader(open(LEDGER, encoding='utf-8'), delimiter='\t'))
    sec16 = [r for r in rows if r["seccion"] == "16"]
    assert len(sec16) == 44, f"seccion 16 filas esperado 44 got {len(sec16)}"
    by_line = {r["linea"]: r for r in sec16}
    for line in ["514", "527", "556", "557"]:
        assert by_line[line]["status"] == "Informative-Header", f"linea {line} debe ser Informative-Header"
    evo = [r for r in sec16 if r["status"] == "EVO-Exclusive"]
    assert len(evo) == 14, f"esperado 14 EVO, got {len(evo)}"
    mapped = [r for r in sec16 if r["status"] == "Mapped"]
    assert len(mapped) == 26, f"esperado 26 Mapped, got {len(mapped)}"
    assert by_line["537"]["mapped_ids"] == "atlas:effect:package/Executables/AtlasModules/Scripts/Install/Phases/Invoke-EnvironmentPhase.ps1::<top>#0"
    assert by_line["552"]["mapped_ids"] == "atlas:rust:app/src/services/atlas_state.rs"

def test_verify_coverage_contiene_16():
    text = VERIFY.read_text(encoding='utf-8')
    assert '"16"' in text or "'16'" in text or "16" in text, "VERIFY debe contener 16"
    assert 'COMPLETED_SECTIONS' in text
    assert re.search(r'COMPLETED_SECTIONS.*16', text, re.S), "COMPLETED_SECTIONS debe contener 16"
    expected_keys = [("16","530"),("16","531"),("16","532"),("16","533"),("16","534"),("16","535"),("16","536"),("16","537"),("16","538"),("16","539"),("16","540"),("16","541"),("16","542"),("16","543"),("16","544"),("16","545"),("16","546"),("16","547"),("16","548"),("16","549"),("16","550"),("16","551"),("16","552"),("16","553"),("16","554"),("16","555")]
    for sec, line in expected_keys:
        pattern = rf'\(\s*"{sec}"\s*,\s*"{line}"\s*\)'
        assert re.search(pattern, text), f"DECLARED_SOURCES debe contener ({sec},{line})"

def test_subprocess_validators():
    result = subprocess.run([sys.executable, str(ROOT / "tools" / "ledger_extract" / "validate_reconciliation.py")], capture_output=True, text=True)
    assert result.returncode == 0, f"validate_reconciliation fallo: stdout={result.stdout} stderr={result.stderr}"
    result2 = subprocess.run([sys.executable, str(ROOT / "tools" / "ledger_extract" / "verify_catalog_coverage.py")], capture_output=True, text=True)
    assert result2.returncode == 0, f"verify_catalog_coverage fallo: stdout={result2.stdout} stderr={result2.stderr}"
