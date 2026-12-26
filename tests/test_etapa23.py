import json, pathlib, re, subprocess, sys, csv, collections

ROOT = pathlib.Path(__file__).resolve().parents[1]
CAT15 = ROOT / "catalog" / "capabilities" / "section15_applications.json"
CAT2 = ROOT / "catalog" / "capabilities" / "section2_debloat.json"
LEDGER = ROOT / "inventory" / "ledger" / "inventory-reconciliation.tsv"
VERIFY = ROOT / "tools" / "ledger_extract" / "verify_catalog_coverage.py"

EXPECTED_IDS = sorted([
    "apps.winget.install",
    "apps.choco.install",
    "apps.update",
    "apps.update-all",
    "apps.uninstall",
    "apps.catalog.categories",
    "apps.catalog.search",
    "apps.appx.install",
    "apps.appx.remove",
    "apps.appx.provisioned-remove",
    "apps.selection.import-export",
    "apps.catalog",
    "apps.picker",
    "apps.edge.manage",
    "apps.openshell.install",
    "apps.openshell.theme",
    "apps.toolbox.install",
    "apps.copilot.install",
    "apps.microsoft-store.restore",
    "apps.librewolf.init-user",
    "apps.appx.package-management",
])

def test_section15_exists_and_21_caps():
    assert CAT15.is_file(), "section15_applications.json no existe"
    data = json.loads(CAT15.read_text(encoding='utf-8'))
    caps = data.get("capabilities", [])
    assert len(caps) == 21, f"esperado 21, got {len(caps)}"
    for c in caps:
        assert c["sectionId"] == 15, f"{c['id']} sectionId !=15"
        assert c["state"] == "Specified", f"{c['id']} state !=Specified"
        assert c.get("actions", []) == [], f"{c['id']} actions no vacío"
    ids = sorted(c["id"] for c in caps)
    assert ids == EXPECTED_IDS, f"ids distintos: {ids}"

def test_conflicto_simetrico_copilot():
    data15 = json.loads(CAT15.read_text(encoding='utf-8'))
    cap_copilot = next(c for c in data15["capabilities"] if c["id"] == "apps.copilot.install")
    assert "debloat.copilot.remove" in cap_copilot.get("conflictsWith", []), "apps.copilot.install debe conflictuar con debloat.copilot.remove"
    data2 = json.loads(CAT2.read_text(encoding='utf-8'))
    cap_debloat = next(c for c in data2["capabilities"] if c["id"] == "debloat.copilot.remove")
    assert "apps.copilot.install" in cap_debloat.get("conflictsWith", []), "debloat.copilot.remove debe conflictuar con apps.copilot.install"

def test_ledger_seccion_15():
    rows = list(csv.DictReader(open(LEDGER, encoding='utf-8'), delimiter='\t'))
    sec15 = [r for r in rows if r["seccion"] == "15"]
    assert len(sec15) == 32, f"seccion 15 filas esperado 32 got {len(sec15)}"
    by_line = {r["linea"]: r for r in sec15}
    for line in ["481", "498", "499"]:
        assert by_line[line]["status"] == "Informative-Header", f"linea {line} debe ser Informative-Header"
    assert by_line["489"]["status"] == "Absent-At-Pin", "489 debe ser Absent-At-Pin"
    assert by_line["507"]["status"] == "Mapped-To-App", "507 debe ser Mapped-To-App"
    assert by_line["507"]["mapped_ids"] == "winutil:catalog-entry:nvclean", "507 mapped_ids debe ser winutil:catalog-entry:nvclean"
    mapped = [r for r in sec15 if r["status"] == "Mapped"]
    assert len(mapped) == 27, f"esperado 27 Mapped, got {len(mapped)}"

def test_verify_coverage_contiene_15():
    text = VERIFY.read_text(encoding='utf-8')
    assert '"15"' in text or "'15'" in text or "15" in text, "VERIFY debe contener 15"
    assert 'COMPLETED_SECTIONS' in text
    # Check that literal "15" is in COMPLETED_SECTIONS
    assert re.search(r'COMPLETED_SECTIONS.*15', text, re.S), "COMPLETED_SECTIONS debe contener 15"
    # Check DECLARED_SOURCES keys
    expected_keys = [("15","487"),("15","488"),("15","490"),("15","491"),("15","492"),("15","493"),("15","494"),("15","495"),("15","496"),("15","497"),("15","504"),("15","505"),("15","508"),("15","510")]
    for sec, line in expected_keys:
        pattern = rf'\(\s*"{sec}"\s*,\s*"{line}"\s*\)'
        assert re.search(pattern, text), f"DECLARED_SOURCES debe contener ({sec},{line})"

def test_subprocess_validators():
    result = subprocess.run([sys.executable, str(ROOT / "tools" / "ledger_extract" / "validate_reconciliation.py")], capture_output=True, text=True)
    assert result.returncode == 0, f"validate_reconciliation fallo: stdout={result.stdout} stderr={result.stderr}"
    result2 = subprocess.run([sys.executable, str(ROOT / "tools" / "ledger_extract" / "verify_catalog_coverage.py")], capture_output=True, text=True)
    assert result2.returncode == 0, f"verify_catalog_coverage fallo: stdout={result2.stdout} stderr={result2.stderr}"

def test_repair_winget_trust_provenance_es_script():
    from pathlib import Path
    import json
    d = json.loads((Path("catalog/capabilities/section14_repair_diagnostic.json")).read_text(encoding="utf-8"))
    cap = [c for c in d["capabilities"] if c["id"] == "repair.winget-trust-verification"][0]
    pv = cap["provenance"]
    assert "atlas:effect:.../Scripts/Entry/Test-TrustedWinget.ps1" not in pv
    assert "atlas:script:package/Executables/AtlasModules/Scripts/Entry/Test-TrustedWinget.ps1" in pv
