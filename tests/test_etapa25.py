import json, pathlib, re, subprocess, sys, csv, collections

ROOT = pathlib.Path(__file__).resolve().parents[1]
CAT16 = ROOT / "catalog" / "capabilities" / "section16_installation.json"
CAT17 = ROOT / "catalog" / "capabilities" / "section17_additional.json"
LEDGER = ROOT / "inventory" / "ledger" / "inventory-reconciliation.tsv"
VERIFY = ROOT / "tools" / "ledger_extract" / "verify_catalog_coverage.py"

EXPECTED_IDS_16 = sorted([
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
])  # DESVIACIÓN: ame-wizard, drift-detection, error-handling, undo normalizados
EXPECTED_IDS_17 = sorted([
    "evo.automation","evo.changes.detect","evo.compatibility.versions","evo.controls.individual",
    "evo.diagnostics.install","evo.environment.report","evo.install.options","evo.iso.install",
    "evo.privilege.control","evo.program.update","evo.repair.windows","evo.settings.restore",
    "evo.state.registry","evo.trustedinstaller.operations","evo.usb.create",
])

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
    assert ids == EXPECTED_IDS_16, f"ids distintos: {ids}"

def test_section17_exists_and_15_caps():
    assert CAT17.is_file(), "section17_additional.json no existe"
    data = json.loads(CAT17.read_text(encoding='utf-8'))
    caps = data.get("capabilities", [])
    assert len(caps) == 15, f"esperado 15, got {len(caps)}"
    for c in caps:
        assert c["sectionId"] == 17, f"{c['id']} sectionId !=17"
        assert c["state"] == "Specified", f"{c['id']} state !=Specified"
        assert c.get("actions", []) == [], f"{c['id']} actions no vacío"
    ids = sorted(c["id"] for c in caps)
    assert ids == EXPECTED_IDS_17, f"ids distintos sec17: {ids}"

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

def test_ledger_seccion_17():
    rows = list(csv.DictReader(open(LEDGER, encoding='utf-8'), delimiter='\t'))
    sec17 = [r for r in rows if r["seccion"] == "17"]
    assert len(sec17) == 49, f"seccion 17 filas esperado 49 got {len(sec17)}"
    evo = [r for r in sec17 if r["status"] == "EVO-Exclusive"]
    assert len(evo) == 15, f"esperado 15 EVO sec17, got {len(evo)}"
    informative = [r for r in sec17 if r["status"] == "Informative-Header"]
    assert len(informative) == 32, f"esperado 32 Informative sec17, got {len(informative)}"

def test_verify_coverage_contiene_16_y_17():
    text = VERIFY.read_text(encoding='utf-8')
    assert 'COMPLETED_SECTIONS' in text
    assert re.search(r'COMPLETED_SECTIONS.*16', text, re.S), "COMPLETED_SECTIONS debe contener 16"
    assert re.search(r'COMPLETED_SECTIONS.*17', text, re.S), "COMPLETED_SECTIONS debe contener 17"
    for sec, line in [("16","530"),("16","537"),("16","552"),("16","555")]:
        pattern = rf'\(\s*"{sec}"\s*,\s*"{line}"\s*\)'
        assert re.search(pattern, text), f"DECLARED_SOURCES debe contener ({sec},{line})"

def test_subprocess_validators():
    result = subprocess.run([sys.executable, str(ROOT / "tools" / "ledger_extract" / "validate_reconciliation.py")], capture_output=True, text=True)
    assert result.returncode == 0, f"validate_reconciliation fallo: stdout={result.stdout} stderr={result.stderr}"
    result2 = subprocess.run([sys.executable, str(ROOT / "tools" / "ledger_extract" / "verify_catalog_coverage.py")], capture_output=True, text=True)
    assert result2.returncode == 0, f"verify_catalog_coverage fallo: stdout={result2.stdout} stderr={result2.stderr}"
